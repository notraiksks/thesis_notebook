"""
make_bundle.py -- V2-0371: the model bundle of the CoralDAC GPU worker (webapp/serving/modal_app.py).

Copies, in the Pipeline-V2 folder layout, exactly what ops/tools/coraldac_api.py loads for the FINAL pipeline:
  detector ops/configs/final_detector_e3x_combined.json (3 E3x seeds) -> Stage 2 ops/configs/final_stage2_gray_b20.json (42f4825b65:
  3 RGB filters + 3 background-gray health models, SAM 2.1 base), plus the code files and data/external/external_inputs.json
  (read by v2common at import). No data, no labels, no test material.
Writes <out>/<bundle_id>/... and <out>/<bundle_id>/MANIFEST.json (sha256 of every file); bundle_id = first 10 hex of the sha256 of the
sorted "path sha256" lines. Each weight's sha256 is checked against its frozen config before copying.

  & $env:THESIS_PY webapp/serving/make_bundle.py [--out ops/work/modal_bundle]
Then (G6, Rai's approval): modal volume put coraldac-models <out>/<bundle_id> /<bundle_id>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from pathlib import Path

V2 = Path(__file__).resolve().parents[2]
CFG_DET = "ops/configs/final_detector_e3x_combined.json"
CFG_S2 = "ops/configs/final_stage2_gray_b20.json"
CODE = ["ops/tools/coraldac_api.py", "ops/tools/combined_detector.py", "ops/tools/eval_coralnet.py", "ops/tools/stage2_a20.py",
        "ops/tools/v2common.py", "ops/tools/crop_coralnet.py", "ops/train_stage2.py", "data/external/external_inputs.json"]


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def weights() -> list[tuple[str, str]]:
    """(relative path, frozen sha256) of every weight file named by the two final configs."""
    d = json.loads((V2 / CFG_DET).read_text(encoding="utf-8"))
    s = json.loads((V2 / CFG_S2).read_text(encoding="utf-8"))
    out = [(m["weights"], m["weights_sha256"]) for m in d["detectors"]]
    out += [(s["sam"]["weights"], s["sam"]["sha256"])]
    for seed in s["seeds"]:
        for t in ("filter", "health"):
            out.append((seed[f"{t}_weights"], seed[f"{t}_weights_sha256"]))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(V2 / "ops/work/modal_bundle"))
    a = ap.parse_args()
    files: dict[str, str] = {}
    for rel, frozen in weights():
        got = sha256(V2 / rel)
        assert got == frozen, f"{rel}: sha256 {got[:10]} differs from the frozen config ({frozen[:10]})"
        files[rel] = got
    for rel in [CFG_DET, CFG_S2, *CODE]:
        files[rel] = sha256(V2 / rel)
    lines = "\n".join(f"{p} {h}" for p, h in sorted(files.items()))
    bundle_id = hashlib.sha256(lines.encode()).hexdigest()[:10]
    dest = Path(a.out) / bundle_id
    for rel in files:
        t = dest / rel
        t.parent.mkdir(parents=True, exist_ok=True)
        if not t.exists() or sha256(t) != files[rel]:
            shutil.copy2(V2 / rel, t)
        assert sha256(t) == files[rel], f"copy of {rel} differs"
    s2_hash = json.loads((V2 / CFG_S2).read_text(encoding="utf-8")).get("config_hash")
    manifest = {"bundle_id": bundle_id, "detector_config": CFG_DET, "stage2_config": CFG_S2, "stage2_config_hash": s2_hash,
                "files": files, "bytes": sum((V2 / r).stat().st_size for r in files)}
    (dest / "MANIFEST.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    print(f"bundle {bundle_id}: {len(files)} files, {manifest['bytes'] / 1e9:.2f} GB -> {dest}")
    print(f"upload (G6): modal volume put coraldac-models \"{dest}\" /{bundle_id}")


if __name__ == "__main__":
    main()
