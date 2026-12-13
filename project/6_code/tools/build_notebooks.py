"""
build_notebooks.py -- build the evidence notebooks in notebooks/ (Rai, 2026-10-26, V2-0153/V2-0154). A working tool, not evidence.

  & $env:THESIS_PY ops/tools/build_notebooks.py                 build and execute notebooks 00-08
  & $env:THESIS_PY ops/tools/build_notebooks.py --only 03 05    selected notebooks
  & $env:THESIS_PY ops/tools/build_notebooks.py --no-run        build without executing

Each code file shown in a notebook is copied from the working .py file with its comments and docstrings removed (explanations go into
markdown cells) and without the command-line entry block (`if __name__ == "__main__":`). The builder refuses a notebook whose code is
not identical (Python syntax tree) to the working file; notebook 00 repeats that check live. Results cells only read saved results or
recompute cheap numbers from saved files: nothing is trained and no test is run.
V2-0155 (Rai): the shared .py files the notebook code imports are copied into the notebooks folder (ops/tools/x.py -> notebooks/lib/x.py,
ops/x.py -> notebooks/x.py: the same depth, so each copy finds the project folder exactly like the original) and every notebook imports
those copies; its last cell lists the files it imported. Copies are refreshed on every build; notebook 00 checks them byte for byte.
"""
from __future__ import annotations

import argparse
import ast
import io
import shutil
import sys
import tokenize
from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

V2 = Path(__file__).resolve().parents[2]
OUT = V2 / "notebooks"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from notebook_texts import LIB_DOCS, NOTEBOOKS  # noqa: E402

PROJECT = {p.stem: p for p in [*(V2 / "ops" / "tools").glob("*.py"), *(V2 / "ops").glob("*.py")]}


def project_imports(path: Path) -> set[str]:
    names = set()
    for n in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(n, ast.Import):
            names |= {a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module and n.level == 0:
            names.add(n.module.split(".")[0])
    return {m for m in names if m in PROJECT and m != path.stem}


def needed_modules(shown: list[str]) -> list[str]:
    """Every project module the shown code imports, directly or through another project module."""
    todo, seen = [m for rel in shown for m in project_imports(V2 / rel)], set()
    while todo:
        m = todo.pop()
        if m not in seen:
            seen.add(m)
            todo += sorted(project_imports(PROJECT[m]))
    return sorted(seen)


def copy_path(m: str) -> Path:
    p = PROJECT[m]
    return OUT / "lib" / p.name if p.parent.name == "tools" else OUT / p.name


def shown_modules(spec: dict) -> list[str]:
    return [item[1] for item in spec["items"] if item[0] in ("module", "module_text")]


def refresh_copies() -> list[str]:
    need = sorted({m for spec in NOTEBOOKS for m in needed_modules(shown_modules(spec))})
    (OUT / "lib").mkdir(parents=True, exist_ok=True)
    keep = {copy_path(m) for m in need}
    for p in [*(OUT / "lib").glob("*.py"), *OUT.glob("*.py")]:
        if p not in keep:
            p.unlink()                                                  # a copy this builder made earlier and no notebook needs now
    for m in need:
        shutil.copy2(PROJECT[m], copy_path(m))
    return need


def importers(m: str, files: list[Path]) -> list[tuple[str, list[str]]]:
    """(file, names it uses) for every file in `files` that imports module m."""
    out = []
    for f in files:
        if f.stem == m:
            continue
        tree = ast.parse(f.read_text(encoding="utf-8"))
        names = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.ImportFrom) and n.module == m:
                names |= {a.name for a in n.names}
            elif isinstance(n, ast.Import):
                for a in n.names:
                    if a.name == m:
                        alias = a.asname or a.name
                        names |= {x.attr for x in ast.walk(tree)
                                  if isinstance(x, ast.Attribute) and isinstance(x.value, ast.Name) and x.value.id == alias}
        if any(isinstance(n, ast.ImportFrom) and n.module == m or isinstance(n, ast.Import) and any(a.name == m for a in n.names)
               for n in ast.walk(tree)):
            out.append((f.name, sorted(names)))
    return out


README_HEAD = """# Shared code files of the notebooks

The notebooks show the project's code in their cells. Some of that code **imports shared code files**. Copies of those files are kept
in this folder, so that the notebooks folder holds every piece of code its notebooks need.

- `lib/` holds copies of files from `ops/tools/`; `train_stage2.py` (in this folder) is a copy of `ops/train_stage2.py`. Each copy sits
  at the same depth below the project folder as its original, so it finds the project's data and results exactly like the original.
- They are **byte-for-byte copies** of the working files (notebook `00_index` checks this every time it runs), refreshed whenever the
  notebooks are rebuilt (`ops/tools/build_notebooks.py`). Do not edit them here: change the working file, then rebuild.
- Each notebook imports these copies (the cell right after its setup cell), and its last cell lists the files it actually imported.
- Nothing here trains a model or runs a test when imported: importing only defines functions and settings.

## The files

| File | What it does | Used in notebooks | Why the notebooks need it |
|---|---|---|---|
"""

README_DETAIL = """
## Who imports what

Generated from the code: for each notebook, which code file imports the shared file, and which of its functions or settings it uses.

| File | Notebook | Imported by | Uses |
|---|---|---|---|
"""


def write_readme(need: list[str]) -> None:
    missing = sorted(set(need) - set(LIB_DOCS))
    if missing:
        raise SystemExit(f"README: no description for {missing} (add it to LIB_DOCS in notebook_texts.py)")
    used_in = {m: [s["file"][:-6] for s in NOTEBOOKS if m in needed_modules(shown_modules(s))] for m in need}
    rows, detail = [], []
    order = sorted(need, key=lambda m: (copy_path(m).parent != OUT / "lib", m))
    for m in order:
        rel = copy_path(m).relative_to(OUT).as_posix()
        what, why = LIB_DOCS[m]
        rows.append(f"| `{rel}` | {what} | {', '.join(f'`{n}`' for n in used_in[m])} | {why} |")
        for s in NOTEBOOKS:
            if m not in needed_modules(shown_modules(s)):
                continue
            files = [V2 / r for r in shown_modules(s)] + [PROJECT[x] for x in needed_modules(shown_modules(s))]
            for f, names in importers(m, files):
                detail.append(f"| `{rel}` | `{s['file'][:-6]}` | `{f}` | {', '.join(f'`{x}`' for x in names) or '(module itself)'} |")
    (OUT / "README.md").write_text(README_HEAD + "\n".join(rows) + "\n" + README_DETAIL + "\n".join(dict.fromkeys(detail)) + "\n",
                                   encoding="utf-8")


LIBS_MD = """
**Shared code files.** The code in this notebook imports {n} shared code file(s): {names}. Copies of them sit in the notebooks folder
(`notebooks/lib/` for files from `ops/tools/`, `notebooks/` for files from `ops/`), byte-for-byte identical to the working files
(checked in notebook `00_index`). The next cell makes this notebook import those copies; the last cell lists what it imported.
"""

LIBS_CODE = """
import sys

sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT / "notebooks" / "lib"), str(ROOT / "notebooks")]
{imports}
"""

IMPORTED_CODE = r'''
loaded = {n: Path(m.__file__).resolve() for n, m in list(sys.modules.items())
          if n not in ("__main__", "__mp_main__") and getattr(m, "__file__", None) and Path(m.__file__).resolve().is_relative_to(ROOT)}
used = pd.DataFrame([{"module": n, "file": p.relative_to(ROOT).as_posix()} for n, p in sorted(loaded.items())])
print("all imported from the notebooks folder:", all(f.startswith("notebooks/") for f in used.file))
used
'''


def _docstrings(tree: ast.AST) -> list[tuple[ast.Expr, bool]]:
    out = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            b = node.body
            if b and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant) and isinstance(b[0].value.value, str):
                out.append((b[0], len(b) == 1))
    return out


def reference_dump(text: str) -> str:
    """The working file as the notebook must reproduce it: docstrings and the __main__ block removed."""
    tree = ast.parse(text)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            b = node.body
            if b and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant) and isinstance(b[0].value.value, str):
                node.body = b[1:] or [ast.Pass()]
    tree.body = [n for n in tree.body if not (isinstance(n, ast.If) and "__main__" in ast.unparse(n.test))]
    return ast.dump(tree)


def strip_source(text: str) -> str:
    tree = ast.parse(text)
    lines = text.splitlines()
    drop, replace = set(), {}
    for n in tree.body:
        if isinstance(n, ast.If) and "__main__" in ast.unparse(n.test):
            drop.update(range(n.lineno, n.end_lineno + 1))
    for node, only in _docstrings(tree):
        if only:
            replace[node.lineno] = " " * node.col_offset + "pass"
            drop.update(range(node.lineno + 1, node.end_lineno + 1))
        else:
            drop.update(range(node.lineno, node.end_lineno + 1))
    comment_at, inside = {}, set()
    for tok in tokenize.generate_tokens(io.StringIO(text).readline):
        if tok.type == tokenize.COMMENT:
            comment_at[tok.start[0]] = tok.start[1]
        elif tok.end[0] > tok.start[0] and tok.type in (tokenize.STRING, getattr(tokenize, "FSTRING_MIDDLE", -1)):
            inside.update(range(tok.start[0] + 1, tok.end[0] + 1))       # continuation lines of a multi-line string: keep as they are
    out = []
    for i, ln in enumerate(lines, 1):
        if i in replace:
            out.append((replace[i], False))
            continue
        if i in drop:
            continue
        if i in inside:
            out.append((ln, True))
            continue
        if i in comment_at:
            ln = ln[:comment_at[i]]
            if not ln.strip():
                continue
        out.append((ln.rstrip(), False))
    res = []
    for ln, keep in out:
        if not keep and not ln.strip() and res and not res[-1][0].strip() and not res[-1][1]:
            continue
        res.append((ln, keep))
    code = "\n".join(ln for ln, _ in res).strip("\n") + "\n"
    if ast.dump(ast.parse(code)) != reference_dump(text):
        raise SystemExit("stripping changed the code")
    return code


def _names(n: ast.stmt) -> list[str]:
    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return [n.name]
    if isinstance(n, ast.Assign):
        return [x.id for t in n.targets for x in ast.walk(t) if isinstance(x, ast.Name)]
    if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name):
        return [n.target.id]
    return []


def split_code(code: str, bounds: list[str]) -> list[str]:
    tree = ast.parse(code)
    lines = code.splitlines()
    starts = []
    for name in bounds:
        node = next((n for n in tree.body if name in _names(n)), None)
        if node is None:
            raise SystemExit(f"section boundary {name!r} not found")
        starts.append(min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])]))
    if starts != sorted(starts):
        raise SystemExit(f"section boundaries out of order: {bounds}")
    cuts = [1] + starts + [len(lines) + 1]
    return ["\n".join(lines[a - 1:b - 1]).strip("\n") for a, b in zip(cuts, cuts[1:])]


def module_cells(rel: str, sections: list[tuple[str | None, str]], text_only: bool = False) -> list:
    text = (V2 / rel).read_text(encoding="utf-8")
    code = strip_source(text)
    if text_only:
        cell = new_markdown_cell(sections[0][1].strip() + f"\n\n```python\n{code}```")
        cell.metadata["v2"] = {"source": rel, "part": 0, "of": 1, "text_only": True}
        return [cell]
    parts = split_code(code, [b for b, _ in sections[1:]])
    if ast.dump(ast.parse("\n\n".join(parts))) != reference_dump(text):
        raise SystemExit(f"{rel}: notebook code differs from the working file")
    setup = new_code_cell(f'__file__ = str(ROOT / "{rel}")')
    setup.metadata["v2"] = {"setup": rel}
    cells = [setup]
    for k, ((_, md), src) in enumerate(zip(sections, parts)):
        if md.strip():
            cells.append(new_markdown_cell(md.strip()))
        c = new_code_cell(src)
        c.metadata["v2"] = {"source": rel, "part": k, "of": len(parts)}
        cells.append(c)
    return cells


def build(spec: dict) -> nbformat.NotebookNode:
    cells, need, libs_done = [], needed_modules(shown_modules(spec)), False
    for item in spec["items"]:
        kind = item[0]
        if kind == "md":
            cells.append(new_markdown_cell(item[1].strip()))
        elif kind == "code":
            cells.append(new_code_cell(item[1].strip()))
            if need and not libs_done:                                  # right after the setup cell
                names = ", ".join(f"`{PROJECT[m].relative_to(V2).as_posix()}`" for m in need)
                cells.append(new_markdown_cell(LIBS_MD.format(n=len(need), names=names).strip()))
                cells.append(new_code_cell(LIBS_CODE.format(imports="\n".join(f"import {m}" for m in need)).strip()))
                libs_done = True
        elif kind == "module":
            cells += module_cells(item[1], item[2])
        elif kind == "module_text":
            cells += module_cells(item[1], [(None, item[2])], text_only=True)
        else:
            raise SystemExit(f"unknown item {kind}")
    if need:
        cells.append(new_markdown_cell("**Which code files this notebook imported** (all should come from the notebooks folder)."))
        cells.append(new_code_cell(IMPORTED_CODE.strip()))
    nb = new_notebook(cells=cells)
    nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    nb.metadata["language_info"] = {"name": "python"}
    return nb


def execute(nb: nbformat.NotebookNode) -> None:
    from nbclient import NotebookClient
    NotebookClient(nb, timeout=900, kernel_name="python3", resources={"metadata": {"path": str(OUT)}}).execute()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", nargs="*", help="notebook numbers, e.g. 03 05")
    ap.add_argument("--no-run", action="store_true")
    a = ap.parse_args()
    sys.exit("superseded (V2-0157): the evidence notebooks are archived in ops/archive/evidence_notebooks_20261026/ and notebooks/ "
             "now holds the process notebooks (ops/tools/build_process_notebooks.py). This builder is kept for its helpers.")
    OUT.mkdir(exist_ok=True)
    need = refresh_copies()
    write_readme(need)
    print(f"{len(need)} shared code files copied into notebooks/ (README.md written): {', '.join(need)}", flush=True)
    for spec in NOTEBOOKS:
        if a.only and spec["file"][:2] not in a.only:
            continue
        nb = build(spec)
        if not a.no_run:
            execute(nb)
        nbformat.write(nb, OUT / spec["file"])
        print(f"written {spec['file']} ({len(nb.cells)} cells{'' if a.no_run else ', executed'})", flush=True)


if __name__ == "__main__":
    main()
