"""
coraldac_worker.py -- V2-0474: the CoralDAC analysis worker for Google Colab (or any computer), replacing the Modal worker.

Same work as modal_app.py Worker.analyse (that file stays as the record of the Modal plan): it runs the FINAL pipeline from the model
bundle (E3x combined detector -> Gray b20 Stage 2, ops/tools/coraldac_api.py), but instead of being called by the app it PULLS jobs:
  every few seconds: oldest photo with status "queued" (fewer than 3 attempts) -> claimed by switching it to "running" only if it is
  still queued (so two workers never take the same photo) -> original from R2 coraldac-originals -> pipeline -> display + thumbnail
  WebP to coraldac-public -> detections -> photos row "done" (or "failed" with the error).
  every 30 s (own thread): row "colab" in public.worker_heartbeat (0007); CoralDAC opens uploads while it is fresh. Deleted on exit.
Stops after --max-hours, or after --idle-hours without a photo, so a forgotten notebook does not use up Colab compute units.

Credentials come from environment variables only (never files in the Thesis folder): SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY,
R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY. On Colab the notebook reads them from Colab Secrets.

  python coraldac_worker.py --bundle /content/bundle/9387462fbf [--device auto] [--max-hours 3] [--idle-hours 1] [--once]
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import sys
import threading
import time
from pathlib import Path

WORKER_ID = os.environ.get("CORALDAC_WORKER_ID", "colab")
HEARTBEAT_S = 30
POLL_S = 5


def now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def check_bundle(root: Path) -> str:
    """Every file of the bundle against MANIFEST.json (sha256); returns the bundle id."""
    man = json.loads((root / "MANIFEST.json").read_text(encoding="utf-8"))
    files = man["files"]
    for rel, want in files.items():
        h = hashlib.sha256()
        with open(root / rel, "rb") as f:
            for b in iter(lambda: f.read(1 << 20), b""):
                h.update(b)
        if h.hexdigest() != want:
            raise SystemExit(f"bundle file changed: {rel} (re-copy the bundle)")
    print(f"bundle {man['bundle_id']}: {len(files)} files verified", flush=True)
    return man["bundle_id"]


class Worker:
    def __init__(self, root: Path, device: str):
        self.bundle = check_bundle(root)
        self.manifest = json.loads((root / "MANIFEST.json").read_text(encoding="utf-8"))
        sys.path.insert(0, str(root / "ops" / "tools"))
        import coraldac_api
        if device == "auto":
            import torch
            device = "cuda" if torch.cuda.is_available() else "cpu"
        self.device = device
        self.pipe = coraldac_api.Pipeline(device)
        self.s, self.rest = self._sb()
        self.r2 = self._r2()
        self.stop = threading.Event()

    # ---------- services ----------
    def _sb(self):
        import requests
        url, key = os.environ["SUPABASE_URL"].rstrip("/"), os.environ["SUPABASE_SERVICE_ROLE_KEY"]
        h = {"apikey": key, "Content-Type": "application/json", "Prefer": "return=minimal"}
        if not key.startswith("sb_"):
            h["Authorization"] = f"Bearer {key}"
        s = requests.Session()
        s.headers.update(h)
        return s, f"{url}/rest/v1"

    def _r2(self):
        import boto3
        return boto3.client("s3", endpoint_url=f"https://{os.environ['R2_ACCOUNT_ID']}.r2.cloudflarestorage.com",
                            aws_access_key_id=os.environ["R2_ACCESS_KEY_ID"],
                            aws_secret_access_key=os.environ["R2_SECRET_ACCESS_KEY"], region_name="auto")

    # ---------- heartbeat ----------
    def beat(self) -> None:
        self.s.post(f"{self.rest}/worker_heartbeat", headers={"Prefer": "resolution=merge-duplicates,return=minimal"},
                    json={"id": WORKER_ID, "last_seen": now_iso(), "bundle": self.bundle, "device": self.device},
                    timeout=20).raise_for_status()

    def _beat_loop(self) -> None:
        while not self.stop.wait(HEARTBEAT_S):
            try:
                self.beat()
            except Exception as e:  # noqa: BLE001 (a missed beat only closes uploads for a moment)
                print(f"heartbeat failed: {e}", flush=True)

    def offline(self) -> None:
        self.stop.set()
        try:
            self.s.delete(f"{self.rest}/worker_heartbeat?id=eq.{WORKER_ID}", timeout=20).raise_for_status()
            print("worker marked offline: CoralDAC uploads are paused again", flush=True)
        except Exception as e:  # noqa: BLE001
            print(f"could not mark offline ({e}); uploads close by themselves within 90 s", flush=True)

    # ---------- jobs ----------
    def claim(self) -> dict | None:
        """The oldest queued photo, switched to running only if it is still queued (an atomic conditional update)."""
        rows = self.s.get(f"{self.rest}/photos?status=eq.queued&attempts=lt.3&select=id,attempts,original_key"
                          "&order=created_at.asc&limit=1", timeout=20).json()
        if not rows:
            return None
        row = rows[0]
        got = self.s.patch(f"{self.rest}/photos?id=eq.{row['id']}&status=eq.queued",
                           headers={"Prefer": "return=representation"},
                           json={"status": "running", "attempts": row["attempts"] + 1, "error": None}, timeout=20)
        got.raise_for_status()
        return row if got.json() else None

    def register_model(self) -> None:
        m = self.pipe.models
        self.s.post(f"{self.rest}/model_versions", headers={"Prefer": "resolution=ignore-duplicates,return=minimal"},
                    json={"id": self.bundle, "detector": m["detector"], "filter": m["filter"], "classifier": m["classifier"],
                          "config_hash": self.manifest.get("stage2_config_hash")}, timeout=20).raise_for_status()

    def analyse(self, row: dict) -> str:
        from PIL import Image, ImageOps
        photo_id = row["id"]
        q = f"{self.rest}/photos?id=eq.{photo_id}"
        try:
            data = self.r2.get_object(Bucket="coraldac-originals", Key=row["original_key"])["Body"].read()
            res = self.pipe.classify(data)
            w, h = res["image"]["width"], res["image"]["height"]
            im = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
            keys = {}
            for kind, side in (("display", 2048), ("thumb", 480)):
                c = im.copy()
                c.thumbnail((side, side))
                buf = io.BytesIO()
                c.save(buf, format="WEBP", quality=85)
                keys[kind] = f"{kind}/{photo_id}.webp"
                self.r2.put_object(Bucket="coraldac-public", Key=keys[kind], Body=buf.getvalue(), ContentType="image/webp")
            dets = []
            for i, d in enumerate(res["detections"], 1):
                x, y, bw, bh = d["box"]
                dets.append({"photo_id": photo_id, "label": f"D{i:02d}", "box_x": x / w, "box_y": y / h, "box_w": bw / w,
                             "box_h": bh / h, "det_conf": d["det_conf"], "filter": d["filter"], "filter_conf": d["filter_conf"],
                             "p_others": d["p_others"], "health": d.get("health"), "health_conf": d.get("health_conf"),
                             "p_lc": d["p_LC"], "p_pb": d["p_PB"], "p_dc": d["p_DC"], "p_dca": d["p_DCA"],
                             "mask_fallback": d["mask_fallback"],
                             "mask": [[round(px / w, 5), round(py / h, 5)] for px, py in d["mask"]] or None})
            self.register_model()
            self.s.delete(f"{self.rest}/detections?photo_id=eq.{photo_id}", timeout=20).raise_for_status()
            if dets:
                self.s.post(f"{self.rest}/detections", json=dets, timeout=60).raise_for_status()
            x0, y0, x1, y1 = res["image"]["analysed_region"]           # V2-0471: the part of the photo the models checked
            self.s.patch(q, json={"status": "done", "width": w, "height": h, "seconds": res["seconds"],
                                  "analysed_region": [round(x0 / w, 5), round(y0 / h, 5), round(x1 / w, 5), round(y1 / h, 5)],
                                  "model_version_id": self.bundle, "display_key": keys["display"], "thumb_key": keys["thumb"],
                                  "done_at": now_iso()}, timeout=20).raise_for_status()
            return f"done: {len(dets)} detections in {res['seconds']} s"
        except Exception as e:  # noqa: BLE001 (the photo is marked failed with the reason; the worker keeps going)
            try:
                self.s.patch(q, json={"status": "failed", "error": f"{type(e).__name__}: {e}"[:500]}, timeout=20)
            except Exception:  # noqa: BLE001
                pass
            return f"FAILED: {type(e).__name__}: {e}"

    def run(self, max_hours: float, idle_hours: float, once: bool) -> None:
        self.beat()
        threading.Thread(target=self._beat_loop, daemon=True).start()
        print(f"worker online ({self.device}, bundle {self.bundle}): CoralDAC uploads are open. Stop: interrupt this cell.", flush=True)
        start = last_job = time.time()
        n = 0
        try:
            while True:
                if time.time() - start > max_hours * 3600:
                    print(f"stopping: {max_hours} h limit reached", flush=True)
                    break
                if time.time() - last_job > idle_hours * 3600:
                    print(f"stopping: no photo for {idle_hours} h", flush=True)
                    break
                try:
                    row = self.claim()
                except Exception as e:  # noqa: BLE001 (network hiccup: try again)
                    print(f"{now_iso()} could not check the queue: {e}", flush=True)
                    row = None
                if row is None:
                    if once:
                        break
                    time.sleep(POLL_S)
                    continue
                n += 1
                print(f"{now_iso()} photo {row['id']}: {self.analyse(row)}", flush=True)
                last_job = time.time()
        except KeyboardInterrupt:
            print("stopped by hand", flush=True)
        finally:
            self.offline()
            print(f"{n} photo(s) analysed this session", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bundle", required=True, type=Path, help="folder of one model bundle (holds MANIFEST.json)")
    ap.add_argument("--device", default="auto", choices=["auto", "cuda", "cpu"])
    ap.add_argument("--max-hours", type=float, default=3.0)
    ap.add_argument("--idle-hours", type=float, default=1.0)
    ap.add_argument("--once", action="store_true", help="stop as soon as the queue is empty")
    a = ap.parse_args()
    missing = [k for k in ("SUPABASE_URL", "SUPABASE_SERVICE_ROLE_KEY", "R2_ACCOUNT_ID", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY")
               if not os.environ.get(k)]
    if missing:
        raise SystemExit("missing settings: " + ", ".join(missing))
    Worker(a.bundle, a.device).run(a.max_hours, a.idle_hours, a.once)


if __name__ == "__main__":
    main()
