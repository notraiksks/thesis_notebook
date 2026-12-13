"""
modal_app.py -- V2-0371: the CoralDAC GPU worker on Modal (P1 of the V2-0360 plan).

Runs the FINAL pipeline exactly as ops/tools/coraldac_api.py does on the laptop (E3x combined detector -> Gray b20 Stage 2,
ops/configs/final_stage2_gray_b20.json 42f4825b65), from the model bundle made by make_bundle.py and stored in the Modal Volume
"coraldac-models" (/<bundle_id>/..., the active id in /ACTIVE). Every weight's sha256 is re-checked when the models load.

  modal deploy webapp/serving/modal_app.py                       # web endpoints + worker
  modal run webapp/serving/modal_app.py::smoke --photos a.jpg,b.jpg --out ops/results/coraldac_modal_parity/modal
Endpoints: POST <jobs url> {"photo_id": "..."} with header x-coraldac-secret = MODAL_SHARED_SECRET -> starts analyse(photo_id);
           GET <health url> -> active bundle id (does not start a GPU).
analyse(photo_id): Supabase photos row (status running) -> original from R2 coraldac-originals -> pipeline -> display + thumbnail
WebP to coraldac-public -> detections (box normalised 0..1) -> photos row done (or failed with the error). Secret "coraldac" holds
SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY, R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, MODAL_SHARED_SECRET.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
REQS = HERE.parents[1] / "notebooks" / "requirements.txt"      # the project's exact environment (torch 2.14.1+cu130, ultralytics 8.4.173)
DEFAULT_BUNDLE = "9387462fbf"   # V2-0471 (was 134563ead9; differs only in ops/tools/coraldac_api.py)
GPU = os.environ.get("CORALDAC_GPU", "T4")

app = modal.App("coraldac")
models = modal.Volume.from_name("coraldac-models", create_if_missing=True)
secret = modal.Secret.from_name("coraldac")

gpu_image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("libglib2.0-0")
    .add_local_file(str(REQS), "/tmp/requirements.txt", copy=True)
    .run_commands("pip install --no-deps -r /tmp/requirements.txt")
    .pip_install("boto3==1.40.0", "requests==2.34.2")
    .env({"YOLO_OFFLINE": "1", "YOLO_VERBOSE": "False"})
)
web_image = modal.Image.debian_slim(python_version="3.12").pip_install("fastapi[standard]")


def _bundle_id() -> str:
    p = Path("/bundle/ACTIVE")
    return p.read_text().strip() if p.exists() else DEFAULT_BUNDLE


@app.cls(gpu=GPU, image=gpu_image, volumes={"/bundle": models}, secrets=[secret], timeout=900, scaledown_window=300,
         max_containers=2)
class Worker:
    @modal.enter()
    def load(self):
        self.bundle = _bundle_id()
        root = Path("/bundle") / self.bundle
        manifest = json.loads((root / "MANIFEST.json").read_text())
        sys.path.insert(0, str(root / "ops" / "tools"))
        import coraldac_api
        self.api = coraldac_api
        self.pipe = coraldac_api.Pipeline("cuda")
        self.manifest = manifest

    # ---------- parity / smoke ----------
    @modal.method()
    def classify_bytes(self, data: bytes) -> dict:
        res = self.pipe.classify(data)
        res["bundle"] = self.bundle
        return res

    # ---------- production job ----------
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

    def _register_model(self, s, rest) -> None:
        m = self.pipe.models
        s.post(f"{rest}/model_versions", headers={"Prefer": "resolution=ignore-duplicates,return=minimal"},
               json={"id": self.bundle, "detector": m["detector"], "filter": m["filter"], "classifier": m["classifier"],
                     "config_hash": self.manifest.get("stage2_config_hash")}).raise_for_status()

    @modal.method()
    def analyse(self, photo_id: str) -> str:
        import io
        from PIL import Image, ImageOps
        s, rest = self._sb()
        q = f"{rest}/photos?id=eq.{photo_id}"
        rows = s.get(q + "&select=id,status,original_key,attempts").json()
        if not rows:
            return "missing"
        row = rows[0]
        if row["status"] == "done":
            return "done already"
        s.patch(q, json={"status": "running", "attempts": row["attempts"] + 1, "error": None}).raise_for_status()
        try:
            r2 = self._r2()
            data = r2.get_object(Bucket="coraldac-originals", Key=row["original_key"])["Body"].read()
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
                r2.put_object(Bucket="coraldac-public", Key=keys[kind], Body=buf.getvalue(), ContentType="image/webp")
            dets = []
            for i, d in enumerate(res["detections"], 1):
                x, y, bw, bh = d["box"]
                dets.append({"photo_id": photo_id, "label": f"D{i:02d}", "box_x": x / w, "box_y": y / h, "box_w": bw / w,
                             "box_h": bh / h, "det_conf": d["det_conf"], "filter": d["filter"], "filter_conf": d["filter_conf"],
                             "p_others": d["p_others"], "health": d.get("health"), "health_conf": d.get("health_conf"),
                             "p_lc": d["p_LC"], "p_pb": d["p_PB"], "p_dc": d["p_DC"], "p_dca": d["p_DCA"],
                             "mask_fallback": d["mask_fallback"],
                             "mask": [[round(px / w, 5), round(py / h, 5)] for px, py in d["mask"]] or None})
            self._register_model(s, rest)
            s.delete(f"{rest}/detections?photo_id=eq.{photo_id}").raise_for_status()
            if dets:
                s.post(f"{rest}/detections", json=dets).raise_for_status()
            x0, y0, x1, y1 = res["image"]["analysed_region"]           # V2-0471: the part of the photo the models checked
            s.patch(q, json={"status": "done", "width": w, "height": h, "seconds": res["seconds"],
                             "analysed_region": [round(x0 / w, 5), round(y0 / h, 5), round(x1 / w, 5), round(y1 / h, 5)],
                             "model_version_id": self.bundle, "display_key": keys["display"], "thumb_key": keys["thumb"],
                             "done_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}).raise_for_status()
            return f"done: {len(dets)} detections in {res['seconds']} s"
        except Exception as e:  # noqa: BLE001
            s.patch(q, json={"status": "failed", "error": f"{type(e).__name__}: {e}"[:500]})
            raise


# ---------- web endpoints (CPU only, no GPU start) ----------
with web_image.imports():
    from fastapi import HTTPException, Request


@app.function(image=web_image, secrets=[secret])
@modal.fastapi_endpoint(method="POST")
async def jobs(request: Request) -> dict:
    import hmac
    given = request.headers.get("x-coraldac-secret", "")
    if not hmac.compare_digest(given.encode(), os.environ["MODAL_SHARED_SECRET"].encode()):
        raise HTTPException(status_code=401, detail="bad secret")
    photo_id = str((await request.json()).get("photo_id", ""))
    if not photo_id or len(photo_id) > 64:
        raise HTTPException(status_code=400, detail="photo_id missing")
    call = Worker().analyse.spawn(photo_id)
    return {"queued": photo_id, "call_id": call.object_id}


@app.function(image=web_image, volumes={"/bundle": models})
@modal.fastapi_endpoint(method="GET")
def health() -> dict:
    return {"ok": True, "bundle": _bundle_id(), "gpu": GPU}


@app.local_entrypoint()
def smoke(photos: str, out: str = "ops/results/coraldac_modal_parity/modal"):
    o = Path(out)
    o.mkdir(parents=True, exist_ok=True)
    w = Worker()
    for p in map(Path, photos.split(",")):
        t = time.time()
        res = w.classify_bytes.remote(p.read_bytes())
        res["wall_seconds"] = round(time.time() - t, 1)
        (o / f"{p.stem}.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
        print(f"{p.stem}: {len(res['detections'])} detections, pipeline {res['seconds']} s, wall {res['wall_seconds']} s")
