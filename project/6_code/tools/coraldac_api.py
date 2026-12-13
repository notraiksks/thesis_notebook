"""
coraldac_api.py -- V2-0327: the classifier API of the CoralDAC web app (webapp/CoralDAC, lib/classify.ts) serving the FINAL setup:
E3x combined detector (ops/configs/final_detector_e3x_combined.json) -> Gray Stage 2 (ops/configs/final_stage2_gray_b20.json, 42f4825b65 [V2-0354; earlier final_stage2_gray.json 95643e7e62]:
RGB CORAL/OTHERS filter, SAM 2.1 outline, background-gray health model, D8 x 3 seeds). Same code path as stage2_a20.run_pipeline.

  & $env:THESIS_PY ops/tools/coraldac_api.py [--port 8000] [--device cpu]
  then in webapp/CoralDAC:  $env:NEXT_PUBLIC_API_URL = "http://localhost:8000"; npm run dev

Endpoints (CORS open, for the local web app):
  GET  /health    -> {"ok": true, "models": {...}, "device": ...}
  POST /classify  multipart field "file" (one JPEG/PNG photo) ->
       {"detections": [{"box": [x, y, w, h] (pixels of the uploaded photo), "det_conf", "filter": "CORAL"|"OTHERS", "filter_conf",
                        "health"?: "LC"|"PB"|"DC"|"DCA", "health_conf"?, "p_others", "p_LC", "p_PB", "p_DC", "p_DCA", "mask_fallback",
                        "mask": [[x, y], ...] (colony outline used for the gray background, pixels of the uploaded photo)}],
        "models": {"detector", "filter", "classifier"}, "image": {"width", "height", "analysed_region": [x0, y0, x1, y1],
        "preprocessing"}, "seconds"}
Preprocessing = the CoralNet preparation of the project (crop_coralnet.py, crop "B"): a non-square photo loses the top 10% of its height
and is cut to the centred square; boxes are mapped back to the uploaded photo (x + x0, y + y0). A square photo is used as it is. EXIF
orientation is applied first. Uploads are processed in a temporary folder and deleted; nothing is stored.
V2-0471 (Rai, 2026-11-18): a photo at a raw CoralNet camera size (GoPro 5184x3888, Olympus TG-5 4000x3000) first gets the earlier
CoralNet trim (2.5% off the left, right and top, everything below 78% of the height: PVC bar and blurry bottom), then crop "B", in
one cut (raw_box); this reproduces the 4924x2936 / 3800x2265 trimmed sizes and the crop_log offsets of data/Coralnet.
"""
from __future__ import annotations

import argparse
import email.parser
import email.policy
import io
import json
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
V2 = HERE.parents[1]
sys.path[:0] = [str(HERE), str(V2 / "ops")]
CFG_DET = V2 / "ops/configs/final_detector_e3x_combined.json"
CFG_S2 = V2 / "ops/configs/final_stage2_gray_b20.json"   # V2-0354 final (earlier: final_stage2_gray.json 95643e7e62)
MAX_BYTES = 25 * 1024 * 1024
HEALTH = ["LC", "PB", "DC", "DCA"]


def square_b(w: int, h: int) -> tuple[int, int, int, int]:
    """crop_coralnet.crop_box (crop "B"): top 10% removed, centred square over the remaining height."""
    top = round(0.10 * h)
    s = h - top
    x0 = (w - s) // 2
    return x0, top, x0 + s, h


# Raw camera sizes of the CoralNet photos (Rai, V2-0471). Before V2 they were trimmed: 2.5% off the left, right and top, and
# everything below 78% of the height (PVC bar, blurry bottom): 5184x3888 -> 4924x2936, 4000x3000 -> 3800x2265.
RAW_SIZES = {(5184, 3888), (4000, 3000)}


def raw_trim(w: int, h: int) -> tuple[int, int, int, int]:
    m = round(0.025 * w)
    return m, round(0.025 * h), w - m, round(0.78 * h)


def raw_box(w: int, h: int) -> tuple[int, int, int, int]:
    """The earlier CoralNet trim, then crop "B" (square_b), as one cut in the raw photo's pixels."""
    tx0, ty0, tx1, ty1 = raw_trim(w, h)
    x0, y0, x1, y1 = square_b(tx1 - tx0, ty1 - ty0)
    return tx0 + x0, ty0 + y0, tx0 + x1, ty0 + y1


def prepare(data: bytes, tmp: Path) -> tuple[Path, dict]:
    """Writes the photo the pipeline sees (JPEG) and returns its path and how it maps to the upload."""
    sys.path.insert(0, str(V2 / "ops" / "tools"))
    im = Image.open(io.BytesIO(data))
    fmt, orient = im.format, im.getexif().get(274, 1)
    w, h = ImageOps.exif_transpose(im).size if orient != 1 else im.size
    out = tmp / "photo.jpg"
    if (w, h) in RAW_SIZES:
        c = raw_box(w, h)
        if fmt == "JPEG" and orient == 1:                      # near-lossless: the source's own quantisation tables
            from PIL import JpegImagePlugin
            kw = dict(format="JPEG", qtables=im.quantization)
            sub = JpegImagePlugin.get_sampling(im)
            if sub != -1:
                kw["subsampling"] = sub
            im.crop(c).save(out, **kw)
        else:
            ImageOps.exif_transpose(im).convert("RGB").crop(c).save(out, format="JPEG", quality=95)
        return out, dict(width=w, height=h, analysed_region=list(c),
                         preprocessing="raw CoralNet camera photo: CoralNet trim (PVC bar and blurry edges) + square crop")
    if fmt == "JPEG" and orient == 1 and w != h:
        from crop_coralnet import crop_bytes                     # the exact project preparation (EXIF kept, own quantisation tables)
        try:
            res, rec = crop_bytes(data)
            out.write_bytes(res)
            return out, dict(width=w, height=h, analysed_region=[rec["x0"], rec["y0"], rec["x1"], rec["y1"]],
                             preprocessing="CoralNet square crop (top 10% removed, centred square)")
        except Exception:  # noqa: BLE001                      # missing/unusual EXIF: same crop, plain re-save below
            pass
    if fmt == "JPEG" and orient == 1 and w == h:
        out.write_bytes(data)
        return out, dict(width=w, height=h, analysed_region=[0, 0, w, h], preprocessing="none (square photo)")
    rgb = ImageOps.exif_transpose(im).convert("RGB")
    c = square_b(w, h) if w != h else (0, 0, w, h)
    rgb.crop(c).save(out, format="JPEG", quality=95)
    return out, dict(width=w, height=h, analysed_region=list(c),
                     preprocessing=f"{fmt}{' rotated by EXIF' if orient != 1 else ''}, re-saved as JPEG q95"
                                   + (", CoralNet square crop" if w != h else ""))


class Pipeline:
    def __init__(self, device: str):
        from combined_detector import CombinedDetector
        from stage2_a20 import GrayStage2
        t = time.time()
        self.det = CombinedDetector(CFG_DET)
        self.s2 = GrayStage2(CFG_S2, device)
        self.device = device
        d, s = json.loads(CFG_DET.read_text(encoding="utf-8")), self.s2.cfg
        import hashlib
        hs = hashlib.sha256(CFG_S2.read_bytes()).hexdigest()[:10]
        self.models = {"detector": f"YOLOv8m x3 combined (E3x), threshold {d['threshold']:.3f}",
                       "filter": f"ResNet50 CORAL/OTHERS x{len(s['seeds'])} seeds, D8, threshold {s['filter_threshold_p_others']:.3f}",
                       "classifier": f"ResNet50 background-gray LC/PB/DC/DCA x{len(s['seeds'])} seeds, D8, SAM 2.1 outline (config {hs})"}
        self.lock = threading.Lock()
        print(f"models loaded in {time.time() - t:.0f} s on {device}", flush=True)

    def classify(self, data: bytes) -> dict:
        t = time.time()
        with tempfile.TemporaryDirectory() as tmp, self.lock:
            path, info = prepare(data, Path(tmp))
            found = self.det.photo(path)
            boxes = [list(map(float, b)) for b in found["boxes"]]
            with Image.open(path) as im:
                photo = im.convert("RGB")
            rows = self.s2.classify(photo, boxes, return_masks=True)
        x0, y0 = info["analysed_region"][:2]
        dets = []
        for r, conf in zip(rows, found["conf"]):
            others = r["label"] == "OTHERS"
            d = {"box": [r["x1"] + x0, r["y1"] + y0, r["x2"] - r["x1"], r["y2"] - r["y1"]], "det_conf": round(float(conf), 4),
                 "filter": "OTHERS" if others else "CORAL",
                 "filter_conf": round(r["p_others"] if others else 1 - r["p_others"], 4),
                 "p_others": round(r["p_others"], 4), **{f"p_{c}": round(r[f"p_{c}"], 4) for c in HEALTH},
                 "mask_fallback": bool(r["mask_fallback"]),
                 "mask": [[x + x0, y + y0] for x, y in r.get("mask_polygon", [])]}
            if not others:
                d.update(health=r["label"], health_conf=round(r[f"p_{r['label']}"], 4))
            dets.append(d)
        return {"detections": dets, "models": self.models, "image": info, "seconds": round(time.time() - t, 1)}


def parse_file(headers, body: bytes) -> bytes | None:
    msg = email.parser.BytesParser(policy=email.policy.HTTP).parsebytes(
        b"Content-Type: " + headers.get("Content-Type", "").encode() + b"\r\n\r\n" + body)
    if not msg.is_multipart():
        return None
    for part in msg.iter_parts():
        if part.get_param("name", header="content-disposition") == "file":
            return part.get_payload(decode=True)
    return None


def handler(pipe: Pipeline):
    class H(BaseHTTPRequestHandler):
        def _send(self, code: int, obj: dict) -> None:
            b = json.dumps(obj).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(b)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(b)

        def do_OPTIONS(self):  # noqa: N802 (CORS preflight)
            self.send_response(204)
            for k, v in (("Access-Control-Allow-Origin", "*"), ("Access-Control-Allow-Methods", "GET, POST, OPTIONS"),
                         ("Access-Control-Allow-Headers", "Content-Type")):
                self.send_header(k, v)
            self.end_headers()

        def do_GET(self):  # noqa: N802
            if self.path.rstrip("/") == "/health":
                self._send(200, {"ok": True, "models": pipe.models, "device": pipe.device})
            else:
                self._send(404, {"error": "not found"})

        def do_POST(self):  # noqa: N802
            if self.path.rstrip("/") != "/classify":
                return self._send(404, {"error": "not found"})
            n = int(self.headers.get("Content-Length", 0))
            if not 0 < n <= MAX_BYTES:
                return self._send(413, {"error": f"upload must be 1 byte to {MAX_BYTES // 2**20} MB"})
            data = parse_file(self.headers, self.rfile.read(n))
            if not data:
                return self._send(400, {"error": "multipart field 'file' missing"})
            try:
                res = pipe.classify(data)
            except Exception as e:  # noqa: BLE001
                return self._send(422, {"error": f"{type(e).__name__}: {e}"})
            print(f"classified: {len(res['detections'])} colonies in {res['seconds']} s", flush=True)
            self._send(200, res)

        def log_message(self, fmt, *args):
            pass
    return H


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--device", default="cpu")
    a = ap.parse_args()
    pipe = Pipeline(a.device)
    srv = ThreadingHTTPServer((a.host, a.port), handler(pipe))
    print(f"CoralDAC classifier API on http://{a.host}:{a.port} (POST /classify, GET /health)", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
