"""
build_process_notebooks.py -- build the process notebooks in notebooks/ (Rai, 2026-10-26, V2-0157): the adopted workflow only, one
notebook per step, each re-running its step into reproduction/ and comparing the result with the original files. Two sets (Rai,
2026-10-27): notebooks/old_workflow/ uses the saved trained models; notebooks/final_workflow/ trains the models again from their
starting weights (07, 12 on a GPU) and every later step uses the new models. A working tool, not evidence.

  & $env:THESIS_PY ops/tools/build_process_notebooks.py                        build both sets; execute old_workflow 00-14
  & $env:THESIS_PY ops/tools/build_process_notebooks.py --set old_workflow --only 02 05
  & $env:THESIS_PY ops/tools/build_process_notebooks.py --no-run               build without executing (only for checking the builder)
  & $env:THESIS_PY ops/tools/build_process_notebooks.py --set final_workflow --quick-check DIR [--only 07 08 ...]
        also execute the untrained set with V2_QUICK_CHECK=1 (one training round on a few pictures, on the processor) and write the
        executed copies to DIR; the notebooks in notebooks/final_workflow/ are always saved without outputs (they are run for real
        on a GPU, see notebooks/ENVIRONMENT.md)

Code cells show only the parts of the working files that a step uses (the named functions, everything they depend on in the same
file, and the file's imports), with comments and docstrings removed; each such cell is identical (Python syntax tree) to those parts
of the working file, which notebook 00 checks live against the copies in notebooks/lib (and against ops/ when present).
notebooks/records/ holds the settings and saved results the steps need, so that notebooks/ + data/ + runs/ + models/ run on their own.
"""
from __future__ import annotations

import argparse
import ast
import os
import shutil
import sys
from pathlib import Path

import nbformat
import numpy as np
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

V2 = Path(__file__).resolve().parents[2]
OUT = V2 / "notebooks"
LIB = OUT / "lib"
RECORDS = OUT / "records"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_notebooks import PROJECT, _names, project_imports, strip_source  # noqa: E402
from process_texts import (FINAL_STAGE2_RUNS, IMPORTED_CODE, LIBS_CODE, LIBS_MD,  # noqa: E402
                           RECORD_FILES, REQUIREMENTS, SETS, setup_code)
from final_workflow_cells import EXTRA_RECORDS, final_specs  # noqa: E402
from final_workflow_texts import ENVIRONMENT, LIB_SHORT, README, TEXTS as FINAL_TEXTS  # noqa: E402

SETS = {**SETS, "final_workflow": final_specs(SETS["final_workflow"])}      # only the workflow that was used (Rai, V2-0497)
NOTEBOOKS = [s for specs in SETS.values() for s in specs]
RECORD_FILES = [*RECORD_FILES, *EXTRA_RECORDS]


def short_texts(nb: nbformat.NotebookNode, file: str) -> None:
    """final_workflow set (Rai, 2026-12-13): replace the generated markdown with the short texts of final_workflow_texts.py, in order."""
    md = [c for c in nb.cells if c.cell_type == "markdown"]
    new = FINAL_TEXTS[file]
    if len(md) != len(new):
        raise SystemExit(f"final_workflow_texts.py: {file} has {len(md)} markdown cells, the texts list {len(new)}")
    for cell, text in zip(md, new):
        if "{names}" in text:
            if not cell.source.startswith("**Shared code files.**"):
                raise SystemExit(f"final_workflow_texts.py: {file}: a {{names}} text does not stand at the shared-files cell")
            names = cell.source.split("imports ", 1)[1].split(". Copies", 1)[0].split(": ", 1)[1]
            text = text.format(names=names)
        cell.source = text.strip()


def body_of(rel: str) -> tuple[list[ast.stmt], list[str]]:
    code = strip_source((V2 / rel).read_text(encoding="utf-8"))
    return ast.parse(code).body, code.splitlines()


def slice_nodes(rel: str, names: list[str], exclude: tuple = (), shown_before: set[int] | None = None) -> list[int]:
    """Top-level nodes of the stripped file: the named definitions, every module-level definition they use (recursively), and the
    file's imports and sys.path lines. Nodes an earlier cell of the same notebook already showed (shown_before) are not repeated;
    the imports come with the file's first cell only."""
    body, _ = body_of(rel)
    before = shown_before or set()
    where: dict[str, list[int]] = {}
    for i, n in enumerate(body):
        for nm in _names(n):
            where.setdefault(nm, []).append(i)
    keep, todo = set(), list(names)
    while todo:
        nm = todo.pop()
        if nm not in where:
            raise SystemExit(f"{rel}: {nm!r} is not defined at module level")
        for i in where[nm]:
            if i in keep or i in before:
                continue
            keep.add(i)
            todo += [x.id for x in ast.walk(body[i]) if isinstance(x, ast.Name) and x.id in where and x.id not in exclude]
    imports = set() if before else {i for i, n in enumerate(body) if isinstance(n, (ast.Import, ast.ImportFrom))
                                    or (isinstance(n, ast.Expr) and "sys.path" in ast.unparse(n))}
    return sorted(keep | imports)


def slice_code(rel: str, idx: list[int]) -> str:
    body, lines = body_of(rel)
    out, prev_import = [], False
    for i in idx:
        n = body[i]
        start = min([n.lineno] + [d.lineno for d in getattr(n, "decorator_list", [])])
        seg = "\n".join(lines[start - 1:n.end_lineno])
        is_import = isinstance(n, (ast.Import, ast.ImportFrom)) or (isinstance(n, ast.Expr) and "sys.path" in ast.unparse(n))
        sep = "\n" if (prev_import and is_import) or not out else ("\n\n\n" if isinstance(n, (ast.FunctionDef, ast.ClassDef)) else "\n\n")
        out.append(sep + seg if out else seg)
        prev_import = is_import
    code = "".join(out).strip("\n") + "\n"
    ref = ast.Module(body=[ast.parse("\n".join(lines)).body[i] for i in idx], type_ignores=[])
    if ast.dump(ast.parse(code)) != ast.dump(ref):
        raise SystemExit(f"{rel}: slice differs from the working file")
    return code


def shown(spec: dict) -> list[str]:
    return [it[1] for it in spec["items"] if it[0] == "slice"]


def needed(spec: dict) -> list[str]:
    """Project modules the shown slices import, directly or through other project modules, plus the notebook's own imports."""
    todo, seen = [m for rel in shown(spec) for m in project_imports(V2 / rel)] + list(spec.get("imports", [])), set()
    while todo:
        m = todo.pop()
        if m not in seen:
            seen.add(m)
            todo += sorted(project_imports(PROJECT[m]))
    return sorted(seen)


def copy_path(m: str, imported: set[str] | None = None) -> Path:
    """ops/x.py -> notebooks/x.py, ops/tools/x.py -> notebooks/lib/x.py: the same depth below the project folder, so each copy finds
    the project folder exactly like the working file."""
    p = PROJECT[m]
    return OUT / p.name if p.parent.name == "ops" else LIB / p.name


def refresh_copies() -> tuple[dict, set]:
    imported = {m for s in NOTEBOOKS for m in needed(s)}
    allm = imported | {Path(r).stem for s in NOTEBOOKS for r in shown(s)}
    LIB.mkdir(parents=True, exist_ok=True)
    targets = {m: copy_path(m) for m in allm}
    for p in [*LIB.glob("*.py"), *OUT.glob("*.py")]:
        if p not in targets.values():
            p.unlink()                                                  # a copy this builder made earlier and nothing needs now
    for m, t in targets.items():
        shutil.copy2(PROJECT[m], t)
    return targets, imported


def refresh_records() -> None:
    if RECORDS.exists():
        shutil.rmtree(RECORDS)                                          # generated by this builder only
    for src, dst in RECORD_FILES:
        (RECORDS / dst).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(V2 / src, RECORDS / dst)
    import hashlib
    import pandas as pd
    lab = pd.read_csv(V2 / "data" / "stage2-crops" / "b16" / "labels_consensus.csv")       # the crop lists of stage2_a12_a14.load_crops
    lists = {"holdout": ["holdout"], "all_val": ["val", "holdout"]}
    tag = {k: hashlib.sha256("|".join(lab[(lab.status == "used") & lab.split.isin(v)].crop_id).encode()).hexdigest()[:10]
           for k, v in lists.items()}
    pz = np.load(V2 / "ops" / "results" / "stage2_a12_a14_probs.npz")      # the six final models' outputs on the b16 val patches
    keep = {k: pz[k] for k in pz.files if k.split("|")[1] in FINAL_STAGE2_RUNS and tag.get(k.split("|")[0]) == k.split("|")[2]}
    if len(keep) != 2 * len(FINAL_STAGE2_RUNS):
        raise SystemExit(f"expected {2 * len(FINAL_STAGE2_RUNS)} stored model outputs, found {sorted(keep)}")
    np.savez_compressed(RECORDS / "results" / "final_setup_probs.npz", **keep)


def build(spec: dict, set_name: str) -> nbformat.NotebookNode:
    cells, need, libs_done = [], needed(spec), False
    done: dict[str, set[int]] = {}
    current_file = None
    for it in spec["items"]:
        kind = it[0]
        if kind == "md":
            cells.append(new_markdown_cell(it[1].strip()))
        elif kind in ("code", "setup"):
            cells.append(new_code_cell((it[1] if kind == "code" else setup_code(it[1], set_name)).strip()))
            if need and not libs_done:
                names = ", ".join(f"`{PROJECT[m].name}`" for m in need)
                cells.append(new_markdown_cell(LIBS_MD.format(n=len(need), names=names).strip()))
                cells.append(new_code_cell(LIBS_CODE.format(imports="\n".join(f"import {m}" for m in need)).strip()))
                libs_done = True
        elif kind == "slice":
            rel, names, md = it[1], it[2], it[3]
            exclude = it[4] if len(it) > 4 else ()
            idx = slice_nodes(rel, names, exclude, done.get(rel))
            if not idx:
                raise SystemExit(f"{spec['file']}: slice {names} of {rel} adds nothing new")
            done.setdefault(rel, set()).update(idx)
            copy = copy_path(Path(rel).stem).relative_to(V2).as_posix()
            if md.strip():
                cells.append(new_markdown_cell(md.strip()))
            if copy != current_file:
                setup = new_code_cell(f'__file__ = str(ROOT / "{copy}")')
                setup.metadata["v2"] = {"setup": rel}
                cells.append(setup)
                current_file = copy
            c = new_code_cell(slice_code(rel, idx).strip())
            c.metadata["v2"] = {"source": rel, "nodes": idx, "copy": copy}
            cells.append(c)
        else:
            raise SystemExit(f"unknown item {kind}")
    if need:
        cells.append(new_markdown_cell("**Which code files this notebook imported** (all should come from the notebooks folder)."))
        cells.append(new_code_cell(IMPORTED_CODE.strip()))
    nb = new_notebook(cells=cells)
    nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    nb.metadata["language_info"] = {"name": "python"}
    return nb


def write_readme(targets: dict, imported: set) -> None:
    """README and ENVIRONMENT describe final_workflow only (old_workflow stays local; Rai, 2026-12-13, V2-0491)."""
    missing = sorted(set(targets) - set(LIB_SHORT))
    if missing:
        raise SystemExit(f"README: no description for {missing} (LIB_SHORT in final_workflow_texts.py)")
    rows = []
    for m in sorted(targets, key=lambda m: (targets[m].parent != LIB, m)):
        used = [s["file"][:2] for s in SETS["final_workflow"] if PROJECT[m].relative_to(V2).as_posix() in shown(s) or m in needed(s)]
        if used:
            rows.append(f"| `{targets[m].relative_to(OUT).as_posix()}` | {LIB_SHORT[m]} | {', '.join(used)} |")
    (OUT / "README.md").write_text(README + "\n".join(rows) + "\n", encoding="utf-8")
    import subprocess
    freeze = subprocess.run([sys.executable, "-m", "pip", "freeze"], capture_output=True, text=True, check=True).stdout
    if "@ file" in freeze or "-e " in freeze:
        raise SystemExit("pip freeze lists a local package; requirements.txt would not install elsewhere")
    (OUT / "requirements.txt").write_text(REQUIREMENTS + freeze, encoding="utf-8")
    (OUT / "ENVIRONMENT.md").write_text(ENVIRONMENT, encoding="utf-8")


def write_gitignore(targets: dict) -> None:
    """notebooks/.gitignore: the fixed lines, then the copies and records that only old_workflow uses (it stays local)."""
    import json
    import re
    text = "\n".join(c.source for s in SETS["final_workflow"] for c in build(s, "final_workflow").cells if c.cell_type == "code")
    used = {m for s in SETS["final_workflow"] for m in needed(s)} | {Path(r).stem for s in SETS["final_workflow"] for r in shown(s)}
    old = [targets[m].relative_to(OUT).as_posix() for m in sorted(targets) if m not in used]
    cfg = {n: json.loads((V2 / "ops" / "configs" / f"{n}.json").read_text(encoding="utf-8"))
           for n in ("final_detector_e3x_combined", "final_stage2_gray_b20")}
    runs = {d["run_id"] for d in cfg["final_detector_e3x_combined"]["detectors"]}
    runs |= {s[k] for s in cfg["final_stage2_gray_b20"]["seeds"] for k in ("filter_run", "health_run")}
    for p in sorted(x for x in RECORDS.rglob("*") if x.is_file()):
        rel = p.relative_to(RECORDS).as_posix()
        of_run = re.search(r"(?<![0-9a-f])[0-9a-f]{10}(?![0-9a-f])", rel)
        if rel == "configs/final_detector.json" or (of_run.group() not in runs if of_run else p.name not in text):
            old.append(p.relative_to(OUT).as_posix())
    f, mark = OUT / ".gitignore", "# Files that only the old notebook set uses (written by the builder).\n"
    fixed = f.read_text(encoding="utf-8").split(mark)[0].rstrip("\n")
    f.write_text(fixed + "\n" + mark + "\n".join(old) + "\n", encoding="utf-8", newline="\n")


def execute(nb: nbformat.NotebookNode, folder: Path) -> None:
    """Runs with the notebook's own set folder as the working folder (the notebooks find the project folder two levels up)."""
    from nbclient import NotebookClient
    NotebookClient(nb, timeout=None, kernel_name="python3", resources={"metadata": {"path": str(folder)}}).execute()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--set", nargs="*", choices=list(SETS), help="default: both")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--no-run", action="store_true")
    ap.add_argument("--quick-check", type=Path, metavar="DIR")
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    targets, imported = refresh_copies()
    refresh_records()
    write_readme(targets, imported)
    write_gitignore(targets)
    print(f"{len(targets)} code files copied, records refreshed, README.md + requirements.txt written", flush=True)
    if a.quick_check:
        a.quick_check.mkdir(parents=True, exist_ok=True)
        os.environ["V2_QUICK_CHECK"] = "1"                              # read by the setup cell of the untrained set only
    for set_name in a.set or list(SETS):
        folder = OUT / set_name
        folder.mkdir(exist_ok=True)
        for spec in SETS[set_name]:
            if a.only is not None and spec["file"][:2] not in a.only:
                continue
            nb = build(spec, set_name)
            if set_name == "final_workflow":
                short_texts(nb, spec["file"])
            run = set_name == "old_workflow" and not a.no_run
            if run:
                execute(nb, folder)
            nbformat.write(nb, folder / spec["file"])
            print(f"written {set_name}/{spec['file']} ({len(nb.cells)} cells{', executed' if run else ''})", flush=True)
            if set_name == "final_workflow" and a.quick_check:
                try:
                    execute(nb, folder)
                finally:
                    nbformat.write(nb, a.quick_check / spec["file"])
                print(f"  quick check passed -> {a.quick_check / spec['file']}", flush=True)


if __name__ == "__main__":
    main()
