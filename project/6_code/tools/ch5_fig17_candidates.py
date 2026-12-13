"""ch5_fig17_candidates.py -- V2-0415: final-pipeline output on a few Stage 2 VALIDATION photos, to choose the Chapter 5
Figure 17 example. Same code path as coraldac_demo_archive.py (coraldac_api.Pipeline.classify on the photo bytes).
Candidates = validation photos whose validation labels contain all four health classes (6-20 labelled patches); labels are
used only to choose candidates. Every photo is checked against the held-out photos (Stage 2 test, detector val/test).

  & $env:THESIS_PY ops/tools/ch5_fig17_candidates.py --device cpu     # resumable, ops/results/ch5_fig17_candidates/<stem>.json
"""
import argparse, hashlib, json, sys, time
from datetime import datetime
from pathlib import Path
HERE = Path(__file__).resolve().parent; V2 = HERE.parents[1]
sys.path[:0] = [str(HERE), str(V2 / "ops")]
import coraldac_demo_archive as da

PHOTOS = ["Harka-Piloto/Shallow/2024-07/T1/GOPR3872.JPG", "Harka-Piloto/Shallow/2024-07/T1/GOPR3897.JPG",
          "Harka-Piloto/Shallow/2024-07/T2/GOPR3779.JPG", "Coral-Garden/Deep/2024-07/T2/GOPR3019.JPG"]
OUT = V2 / "ops" / "results" / "ch5_fig17_candidates"

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--device", default="cpu"); a = ap.parse_args()
    test, rel = da.held_out()
    for p in PHOTOS:
        assert p not in rel and (Path(p).stem.upper(), p.split("/")[2]) not in test, f"held-out photo: {p}"
    OUT.mkdir(parents=True, exist_ok=True)
    todo = [p for p in PHOTOS if not (OUT / f"{Path(p).stem}.json").exists()]
    print(f"{len(todo)} to run on {a.device}", flush=True)
    if not todo: return
    from coraldac_api import Pipeline
    pipe = Pipeline(a.device)
    for p in todo:
        t = time.time(); data = (da.CORALNET / p).read_bytes(); res = pipe.classify(data)
        res.update(photo=p, photo_sha256=hashlib.sha256(data).hexdigest(), device=a.device, finished=datetime.now().isoformat(timespec="seconds"))
        (OUT / f"{Path(p).stem}.json").write_text(json.dumps(res), encoding="utf-8")
        print(f"{p}: {len(res['detections'])} detections, {time.time() - t:.0f} s", flush=True)
    print("ALL DONE", flush=True)

if __name__ == "__main__":
    main()
