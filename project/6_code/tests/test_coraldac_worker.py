"""V2-0474: webapp/serving/coraldac_worker.py job handling against a fake Supabase REST API and a fake R2 (no network, no models)."""
import io
import json
import re
import sys
import threading
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "webapp" / "serving"))
import coraldac_worker as cw  # noqa: E402


class Resp:
    def __init__(self, data=None, code=200):
        self.data, self.status_code = data, code

    def json(self):
        return self.data

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")


class FakeRest:
    """Just enough of PostgREST for the worker: photos, detections, model_versions, worker_heartbeat."""
    def __init__(self, photos):
        self.photos = {p["id"]: dict(p) for p in photos}
        self.detections, self.models, self.beats, self.calls = [], [], {}, []

    @staticmethod
    def _filters(url):
        return dict(re.findall(r"[?&](\w+)=(?:eq|lt)\.([^&]+)", url))

    def get(self, url, **kw):
        self.calls.append(("GET", url))
        rows = [p for p in sorted(self.photos.values(), key=lambda p: p["created_at"])
                if p["status"] == "queued" and p["attempts"] < 3]
        return Resp([{k: p[k] for k in ("id", "attempts", "original_key")} for p in rows[:1]])

    def patch(self, url, json=None, **kw):
        self.calls.append(("PATCH", url, json))
        f = self._filters(url)
        p = self.photos.get(f["id"])
        if p is None or ("status" in f and p["status"] != f["status"]):
            return Resp([])
        p.update(json)
        return Resp([p])

    def post(self, url, json=None, **kw):
        self.calls.append(("POST", url))
        if url.endswith("/detections"):
            self.detections += json
        elif url.endswith("/model_versions"):
            self.models.append(json)
        elif url.endswith("/worker_heartbeat"):
            self.beats[json["id"]] = json
        return Resp()

    def delete(self, url, **kw):
        self.calls.append(("DELETE", url))
        f = self._filters(url)
        if "photo_id" in f:
            self.detections = [d for d in self.detections if d["photo_id"] != f["photo_id"]]
        if url.split("?")[0].endswith("/worker_heartbeat"):
            self.beats.pop(f["id"], None)
        return Resp()


class FakeR2:
    def __init__(self, data):
        self.data, self.put = data, {}

    def get_object(self, Bucket, Key):  # noqa: N803
        assert Bucket == "coraldac-originals"
        return {"Body": io.BytesIO(self.data[Key])}

    def put_object(self, Bucket, Key, Body, ContentType):  # noqa: N803
        self.put[(Bucket, Key)] = Body


class FakePipe:
    models = {"detector": "d", "filter": "f", "classifier": "c"}

    def __init__(self, fail=False):
        self.fail = fail

    def classify(self, data):
        if self.fail:
            raise ValueError("broken photo")
        return {"seconds": 1.0, "image": {"width": 400, "height": 300, "analysed_region": [50, 0, 350, 300]},
                "detections": [{"box": [100, 50, 40, 30], "det_conf": 0.9, "filter": "CORAL", "filter_conf": 0.8, "p_others": 0.2,
                                "health": "LC", "health_conf": 0.7, "p_LC": 0.7, "p_PB": 0.1, "p_DC": 0.1, "p_DCA": 0.1,
                                "mask_fallback": False, "mask": [[100, 50], [140, 50], [140, 80]]}]}


def jpeg():
    b = io.BytesIO()
    Image.new("RGB", (400, 300), (10, 80, 90)).save(b, "JPEG")
    return b.getvalue()


def make_worker(photos, fail=False):
    w = object.__new__(cw.Worker)
    w.bundle, w.manifest, w.device = "9387462fbf", {"stage2_config_hash": None}, "cpu"
    w.s, w.rest = FakeRest(photos), "https://x/rest/v1"
    w.r2 = FakeR2({p["original_key"]: jpeg() for p in photos})
    w.pipe = FakePipe(fail)
    w.stop = threading.Event()
    return w


PHOTOS = [{"id": "b", "status": "queued", "attempts": 0, "original_key": "originals/b.jpg", "created_at": "2026-11-26T02:00:00Z"},
          {"id": "a", "status": "queued", "attempts": 0, "original_key": "originals/a.jpg", "created_at": "2026-11-26T01:00:00Z"},
          {"id": "c", "status": "queued", "attempts": 3, "original_key": "originals/c.jpg", "created_at": "2026-11-26T00:00:00Z"},
          {"id": "d", "status": "done", "attempts": 1, "original_key": "originals/d.jpg", "created_at": "2026-11-25T00:00:00Z"}]


def test_queue_processed_oldest_first_and_offline_at_end():
    w = make_worker(PHOTOS)
    w.run(max_hours=1, idle_hours=1, once=True)
    p = w.s.photos
    assert p["a"]["status"] == p["b"]["status"] == "done"
    assert p["c"]["status"] == "queued" and p["c"]["attempts"] == 3       # 3 attempts: left for the sweeper to fail
    assert p["d"]["status"] == "done" and p["d"]["attempts"] == 1          # finished photos are not touched
    claims = [c[1] for c in w.s.calls if c[0] == "PATCH" and "status=eq.queued" in c[1]]
    assert claims[0].endswith("id=eq.a&status=eq.queued")                  # oldest first, conditional claim
    assert p["a"]["attempts"] == 1 and p["a"]["analysed_region"] == [0.125, 0.0, 0.875, 1.0]
    assert p["a"]["display_key"] == "display/a.webp" and ("coraldac-public", "thumb/a.webp") in w.r2.put
    d = [x for x in w.s.detections if x["photo_id"] == "a"]
    assert len(d) == 1 and d[0]["label"] == "D01" and d[0]["box_x"] == 0.25 and d[0]["mask"][1] == [0.35, 0.16667]
    assert w.s.beats == {}                                                 # heartbeat removed on exit: uploads close
    assert any(c[0] == "DELETE" and "worker_heartbeat" in c[1] for c in w.s.calls)


def test_claim_lost_to_another_worker():
    w = make_worker(PHOTOS[1:2])
    real = w.s.get

    def get_then_taken(url, **kw):
        r = real(url, **kw)
        w.s.photos["a"]["status"] = "running"                              # someone else claimed it in between
        return r
    w.s.get = get_then_taken
    assert w.claim() is None and w.s.photos["a"]["attempts"] == 0


def test_failed_photo_marked_and_worker_continues():
    w = make_worker(PHOTOS[:2], fail=True)
    w.run(max_hours=1, idle_hours=1, once=True)
    for k in ("a", "b"):
        assert w.s.photos[k]["status"] == "failed" and "broken photo" in w.s.photos[k]["error"]
    assert w.s.detections == []


def test_notebook_cell_compiles():
    nb = json.loads((Path(cw.__file__).parent / "colab" / "CoralDAC_worker.ipynb").read_text(encoding="utf-8"))
    code = "".join(next(c for c in nb["cells"] if c["cell_type"] == "code")["source"])
    compile(code, "notebook", "exec")
    assert "runtime.unassign()" in code and "userdata.get" in code


if __name__ == "__main__":
    tests = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for t in tests:
        t()
        print("ok  ", t.__name__)
    print(f"{len(tests)} tests passed")
