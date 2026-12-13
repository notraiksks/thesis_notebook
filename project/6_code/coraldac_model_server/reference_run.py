"""
reference_run.py -- V2-0371: laptop reference outputs for the Modal parity check (validation photos only, never test photos).

Runs ops/tools/coraldac_api.Pipeline (the code the bundle copies) from a given root on CPU and writes one JSON per photo.
  & $env:THESIS_PY webapp/serving/reference_run.py --out ops/results/coraldac_modal_parity/laptop <photo> [<photo> ...]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

V2 = Path(__file__).resolve().parents[2]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(V2), help="Pipeline-V2 folder or an unpacked bundle")
    ap.add_argument("--out", required=True)
    ap.add_argument("--device", default="cpu")
    ap.add_argument("photos", nargs="+")
    a = ap.parse_args()
    sys.path.insert(0, str(Path(a.root) / "ops" / "tools"))
    import coraldac_api  # noqa: E402
    pipe = coraldac_api.Pipeline(a.device)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for p in map(Path, a.photos):
        res = pipe.classify(p.read_bytes())
        (out / f"{p.stem}.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
        print(f"{p.stem}: {len(res['detections'])} detections, {res['seconds']} s", flush=True)


if __name__ == "__main__":
    main()
