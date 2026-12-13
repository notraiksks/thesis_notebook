"""
make_test_blocklist.py -- V2-0373: fingerprints of every test-photo file name for the CoralDAC upload route (test photos are never
uploaded or analysed). Reads ops/results/coralnet_photo_roles.csv (names and roles only; no labels, no predictions) and writes
webapp/CoralDAC/lib/server/test-photo-hashes.json = sorted sha256 of the upper-case file stem (e.g. "GOPR2963"), so the app repository
does not list which photos are test photos. Same stem in another folder is blocked too (conservative).
  & $env:THESIS_PY webapp/serving/make_test_blocklist.py
"""
import hashlib
import json
from pathlib import Path

import pandas as pd

V2 = Path(__file__).resolve().parents[2]
TEST = ["det_test", "s2_test_partA", "s2_test_partB"]
roles = pd.read_csv(V2 / "ops/results/coralnet_photo_roles.csv")
cols = [c for c in TEST if c in roles.columns]
assert len(cols) == len(TEST), f"role columns missing: {set(TEST) - set(cols)}"
test = roles[roles[cols].fillna(False).astype(bool).any(axis=1)]
stems = sorted({Path(p).stem.upper() for p in test.new_relpath})
hashes = sorted({hashlib.sha256(s.encode()).hexdigest() for s in stems})
out = V2 / "webapp/CoralDAC/lib/server/test-photo-hashes.json"
out.write_text(json.dumps({"about": "sha256 of upper-case file stems of Pipeline-V2 test photos (make_test_blocklist.py)",
                           "hashes": hashes}, indent=0), encoding="utf-8")
print(f"{len(test)} test photos, {len(stems)} distinct stems -> {out}")
