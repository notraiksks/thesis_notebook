"""
survey_ingest.py -- V2-0386: load the Colab results of survey_batch.py into the CoralDAC web app (laptop, no GPU).

For every photo in <results>/chunk_###.zip: display + thumbnail WebP -> R2 bucket coraldac-public (display/<id>.webp,
thumb/<id>.webp), one row in photos (id = file stem, source 'archive', no owner, status 'done', station / date / transect / quadrat
from data/Coralnet/path_map.csv), its detections (boxes and outlines normalised 0..1, exactly as modal_app.Worker.analyse writes
them) and photo_private.original_name. Photos already in the database are replaced (same id), so the script can be re-run.

Keys are read from a file OUTSIDE the Thesis folder (default %USERPROFILE%\\.coraldac.env, lines NAME=value):
  SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY, R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY
They are never printed or written anywhere.

  & $env:THESIS_PY webapp/serving/survey_ingest.py --results "G:/My Drive/Thesis/V2-Colab/coraldac_survey/out"            # check only
  & $env:THESIS_PY webapp/serving/survey_ingest.py --results ... --apply [--limit N]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import hmac
import json
import os
import re
import sys
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

import requests

HERE = Path(__file__).resolve().parent
V2 = HERE.parents[1]
PATH_MAP = V2 / "data" / "Coralnet" / "path_map.csv"
LEDGER = V2 / "ops" / "work" / "survey_ingest" / "done.txt"
BUCKET = "coraldac-public"
NEEDED = ["SUPABASE_URL", "SUPABASE_SERVICE_ROLE_KEY", "R2_ACCOUNT_ID", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY"]
CAMERA = "GoPro 9"                                   # data/Coralnet/metadata.csv, column Camera (one value for the survey)


def read_keys(path: Path) -> dict[str, str]:
    if V2.parent.resolve() in path.resolve().parents:
        sys.exit("the key file must not be inside the Thesis folder")
    if not path.is_file():
        sys.exit(f"key file not found: {path}\nCreate it with these lines (values from the Vercel project settings):\n  "
                 + "\n  ".join(f"{k}=..." for k in NEEDED))
    keys = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        m = re.match(r"\s*(?:export\s+)?([A-Z0-9_]+)\s*=\s*(.*?)\s*$", line)
        if m:
            keys[m.group(1)] = m.group(2).strip("\"'")
    keys.setdefault("SUPABASE_URL", keys.get("NEXT_PUBLIC_SUPABASE_URL", ""))
    missing = [k for k in NEEDED if not keys.get(k)]
    if missing:
        sys.exit(f"{path} lacks: {', '.join(missing)}")
    return keys


# ------------------------------------------------------------------------------------------------------------- R2 (S3 API, SigV4)
def _hm(key: bytes, msg: str) -> bytes:
    return hmac.new(key, msg.encode(), hashlib.sha256).digest()


def r2_put(s: requests.Session, k: dict, key: str, body: bytes, content_type: str) -> None:
    host = f"{k['R2_ACCOUNT_ID']}.r2.cloudflarestorage.com"
    now = datetime.now(timezone.utc)
    amz, day = now.strftime("%Y%m%dT%H%M%SZ"), now.strftime("%Y%m%d")
    payload = hashlib.sha256(body).hexdigest()
    uri = f"/{BUCKET}/{quote(key, safe='/')}"
    headers = {"content-type": content_type, "host": host, "x-amz-content-sha256": payload, "x-amz-date": amz}
    signed = ";".join(sorted(headers))
    canonical = "\n".join(["PUT", uri, "", "".join(f"{h}:{headers[h]}\n" for h in sorted(headers)), signed, payload])
    scope = f"{day}/auto/s3/aws4_request"
    to_sign = "\n".join(["AWS4-HMAC-SHA256", amz, scope, hashlib.sha256(canonical.encode()).hexdigest()])
    sk = _hm(_hm(_hm(_hm(("AWS4" + k["R2_SECRET_ACCESS_KEY"]).encode(), day), "auto"), "s3"), "aws4_request")
    sig = hmac.new(sk, to_sign.encode(), hashlib.sha256).hexdigest()
    auth = f"AWS4-HMAC-SHA256 Credential={k['R2_ACCESS_KEY_ID']}/{scope}, SignedHeaders={signed}, Signature={sig}"
    for attempt in range(4):
        try:
            r = s.put(f"https://{host}{uri}", data=body, headers={**{h: v for h, v in headers.items() if h != "host"},
                                                                  "Authorization": auth}, timeout=120)
        except (requests.ConnectionError, requests.Timeout):
            if attempt == 3:
                raise
            s.close()
            time.sleep(2 * (attempt + 1))
            continue
        if r.status_code == 200:
            return
        if r.status_code < 500 or attempt == 3:
            sys.exit(f"R2 refused {key}: HTTP {r.status_code} {r.text[:200]}")
        time.sleep(2 * (attempt + 1))


# ------------------------------------------------------------------------------------------------------------- Supabase (REST)
class Supabase:
    def __init__(self, k: dict):
        key = k["SUPABASE_SERVICE_ROLE_KEY"]
        self.rest = k["SUPABASE_URL"].rstrip("/") + "/rest/v1"
        self.s = requests.Session()
        self.s.headers.update({"apikey": key, "Content-Type": "application/json"})
        if not key.startswith("sb_"):
            self.s.headers["Authorization"] = f"Bearer {key}"

    def call(self, method: str, path: str, prefer: str = "return=minimal", **kw):
        # a pooled connection left idle while the pictures upload can be closed by the server: retry on a fresh one (V2-0391)
        for attempt in range(5):
            try:
                r = self.s.request(method, f"{self.rest}/{path}", headers={"Prefer": prefer}, timeout=120, **kw)
            except (requests.ConnectionError, requests.Timeout) as e:
                if attempt == 4:
                    raise
                print(f"  Supabase {method} {path.split('?')[0]}: {type(e).__name__}, retrying", flush=True)
                self.s.close()
                time.sleep(3 * (attempt + 1))
                continue
            if r.status_code >= 500 and attempt < 4:
                time.sleep(3 * (attempt + 1))
                continue
            break
        if r.status_code >= 300:
            sys.exit(f"Supabase {method} {path.split('?')[0]}: HTTP {r.status_code} {r.text[:300]}")
        return r

    def count(self, table: str, query: str) -> int:
        r = self.call("GET", f"{table}?{query}&select=id&limit=1", prefer="count=exact")
        return int(r.headers["content-range"].split("/")[-1])


# ------------------------------------------------------------------------------------------------------------- rows
def slug(s: str) -> str:
    return re.sub(r"(^-|-$)", "", re.sub(r"[^a-z0-9]+", "-", s.lower()))


def metadata() -> dict[str, dict]:
    with open(PATH_MAP, newline="", encoding="utf-8") as f:
        return {Path(r["new_relpath"]).stem: r for r in csv.DictReader(f)}


def station_id(meta_row: dict, stations: dict[str, dict]) -> str:
    """the web app's station id (lib/archive.ts: slug of the survey's station name; single-depth sites have no -d / -s)"""
    a = slug(meta_row["station"])
    for cand in (a, re.sub(r"-[ds]$", "", a)):
        if cand in stations:
            return cand
    sys.exit(f"station {meta_row['station']!r} is not in the database: {sorted(stations)}")


def rows_for(res: dict, m: dict, st: dict, sid: str, now: str) -> tuple[dict, dict, list[dict]]:
    pid, w, h = res["id"], res["image"]["width"], res["image"]["height"]
    photo = {"id": pid, "owner": None, "source": "archive", "status": "done", "station_id": sid, "lat": st["lat"], "lng": st["lng"],
             "location_source": "station", "taken_on": m["date"], "transect": m["transect"], "quadrat": int(float(m["quadrat"])),
             "width": w, "height": h, "camera": CAMERA, "original_key": None, "display_key": f"display/{pid}.webp",
             "thumb_key": f"thumb/{pid}.webp", "model_version_id": res["model_bundle"], "seconds": res["seconds"], "attempts": 1,
             "error": None, "done_at": now}
    private = {"photo_id": pid, "original_name": Path(res["relpath"]).name, "sha256": res.get("sha256")}
    dets = []
    for i, d in enumerate(res["detections"], 1):        # = modal_app.Worker.analyse
        x, y, bw, bh = d["box"]
        dets.append({"photo_id": pid, "label": f"D{i:02d}", "box_x": x / w, "box_y": y / h, "box_w": bw / w, "box_h": bh / h,
                     "det_conf": d["det_conf"], "filter": d["filter"], "filter_conf": d["filter_conf"], "p_others": d["p_others"],
                     "health": d.get("health"), "health_conf": d.get("health_conf"), "p_lc": d["p_LC"], "p_pb": d["p_PB"],
                     "p_dc": d["p_DC"], "p_dca": d["p_DCA"], "mask_fallback": d["mask_fallback"],
                     "mask": [[round(px / w, 5), round(py / h, 5)] for px, py in d["mask"]] or None})
    return photo, private, dets


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--results", type=Path, required=True, help="folder with chunk_###.zip from survey_batch.py --colab-run")
    ap.add_argument("--keys", type=Path, default=Path(os.environ.get("USERPROFILE", str(Path.home()))) / ".coraldac.env")
    ap.add_argument("--limit", type=int, default=0, help="only the first N photos (pilot)")
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    chunks = sorted(a.results.glob("chunk_*.zip"))
    if not chunks:
        sys.exit(f"no chunk_*.zip in {a.results}")
    meta = metadata()
    # ---- check every chunk before anything is sent
    plan, n_det, errors = [], 0, []
    for z in chunks:
        with zipfile.ZipFile(z) as zf:
            names = set(zf.namelist())
            errors += json.loads(zf.read("errors.json")) if "errors.json" in names else []
            for n in sorted(x for x in names if x.startswith("json/")):
                pid = Path(n).stem
                assert pid in meta, f"{pid}: not in path_map.csv"
                assert {f"display/{pid}.webp", f"thumb/{pid}.webp"} <= names, f"{pid}: picture copies missing in {z.name}"
                res = json.loads(zf.read(n))
                assert res["id"] == pid and Path(res["relpath"]).stem == pid
                n_det += len(res["detections"])
                plan.append((z, pid))
    assert len({p for _, p in plan}) == len(plan), "a photo is in two chunks"
    if a.limit:
        plan = plan[:a.limit]
    print(f"{len(chunks)} chunks: {len(plan)} photos to load, {n_det} detections in all chunks, {len(errors)} photos failed on Colab")
    for e in errors[:10]:
        print("  failed on Colab:", e["id"], e["error"][:100])
    if not a.apply:
        print("check only: add --apply to upload")
        return
    keys = read_keys(a.keys)
    sb, r2 = Supabase(keys), requests.Session()
    stations = {s["id"]: s for s in sb.call("GET", "stations?select=id,lat,lng", prefer="").json()}
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    done = set(LEDGER.read_text(encoding="utf-8").split()) if LEDGER.exists() else set()
    registered, t0, sent = set(), time.time(), 0
    by_chunk: dict[Path, list[str]] = {}
    for z, pid in plan:
        if pid not in done:
            by_chunk.setdefault(z, []).append(pid)
    for z, pids in by_chunk.items():
        photos, privates, dets = [], [], []
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        with zipfile.ZipFile(z) as zf:
            for pid in pids:
                res = json.loads(zf.read(f"json/{pid}.json"))
                if res["model_bundle"] not in registered:
                    mv = res["models"]
                    sb.call("POST", "model_versions", prefer="resolution=ignore-duplicates,return=minimal",
                            json={"id": res["model_bundle"], "detector": mv["detector"], "filter": mv["filter"],
                                  "classifier": mv["classifier"], "config_hash": "42f4825b65"})
                    registered.add(res["model_bundle"])
                for kind in ("display", "thumb"):
                    r2_put(r2, keys, f"{kind}/{pid}.webp", zf.read(f"{kind}/{pid}.webp"), "image/webp")
                m = meta[pid]
                sid = station_id(m, stations)
                p, pp, d = rows_for(res, m, stations[sid], sid, now)
                photos.append(p); privates.append(pp); dets += d
        ids = ",".join(f'"{p}"' for p in pids)
        sb.call("POST", "photos?on_conflict=id", prefer="resolution=merge-duplicates,return=minimal", json=photos)
        sb.call("POST", "photo_private?on_conflict=photo_id", prefer="resolution=merge-duplicates,return=minimal", json=privates)
        sb.call("DELETE", f"detections?photo_id=in.({ids})")
        for i in range(0, len(dets), 500):
            sb.call("POST", "detections", json=dets[i:i + 500])
        with open(LEDGER, "a", encoding="utf-8") as f:
            f.write("\n".join(pids) + "\n")
        sent += len(pids)
        print(f"{z.name}: {len(pids)} photos, {len(dets)} detections | {sent} sent, {(time.time() - t0) / sent:.1f} s/photo", flush=True)
    print(f"in the database now: {sb.count('photos', 'source=eq.archive&status=eq.done')} archive photos; "
          f"sent this run {sent}, skipped (already sent) {len(plan) - sent}")


if __name__ == "__main__":
    main()
