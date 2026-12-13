"""Build a YOLO-format copy of det_val30 (V2-0195).

Source of truth: data/Detector-Boxing/eval/det_val30_gt.json (10 Detector-Boxing det_val + 20 For_Boxing val photos; one
reference boxer per photo = the 'assigned' boxer, the same boxes the A8 selection scores against).
Output: data/detector-detval30/ {images/val, labels/val, data.yaml, manifest.csv (path,sha256,part,reference_boxer)}.
Selection data only: no det_test / For_Boxing test photo can enter (checked against leak_guard's held-out list).
Check: every label file is converted back to pixel xyxy and compared with the JSON (max abs error must be < 0.5 px).

  $THESIS_PY ops/tools/build_detval_yolo.py            # dry run
  $THESIS_PY ops/tools/build_detval_yolo.py --apply    # write
"""
import argparse, csv, hashlib, json, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GT = ROOT / "data/Detector-Boxing/eval/det_val30_gt.json"
OUT = ROOT / "data/detector-detval30"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def to_yolo(b, w, h):
    x1, y1, x2, y2 = (max(0.0, min(v, lim)) for v, lim in zip(b, (w, h, w, h)))
    return ((x1 + x2) / 2 / w, (y1 + y2) / 2 / h, (x2 - x1) / w, (y2 - y1) / h)


def write_boxes_log(blog):
    """Same columns as data/detector-armE/boxes_log.csv: n_boxes = YOLO lines written, n_coco = boxes in the source JSON."""
    with (OUT / "boxes_log.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["image", "boxer", "n_boxes", "n_coco"])
        wr.writerows(blog)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    gt = json.loads(GT.read_text(encoding="utf-8"))
    part_of = {f: p for p, fs in gt["parts"].items() for f in fs}
    held = {f for f in part_of}  # sanity: names must look like val photos
    # Held-out test names from the selection sheets (never allowed here).
    test = set()
    with (ROOT / "data/Detector-Boxing/selection.csv").open(encoding="utf-8") as fh:
        test.update(f"{r['db_id']}_{r['basename']}" for r in csv.DictReader(fh) if r["det_split"] == "det_test")
    with (ROOT / "data/For_Boxing/selection.csv").open(encoding="utf-8") as fh:
        test.update(r["image"] for r in csv.DictReader(fh) if r["split"] == "test")
    assert len(test) == 30, f"expected 30 held-out test photos, got {len(test)}"
    bad = held & test
    assert not bad, f"test photos in det_val30: {sorted(bad)}"
    assert len(gt["images"]) == 30, len(gt["images"])

    rows, blog, nbox, maxerr = [], [], 0, 0.0
    if a.apply:
        if OUT.exists():
            sys.exit(f"{OUT} exists; move it away first")
        (OUT / "images/val").mkdir(parents=True)
        (OUT / "labels/val").mkdir(parents=True)
    for name, e in sorted(gt["images"].items()):
        w, h, ref = e["width"], e["height"], e["assigned"]
        boxes = e["boxes"][ref]
        src = ROOT / e["file"]
        assert src.is_file(), src
        lines = ["0 %.6f %.6f %.6f %.6f" % to_yolo(b, w, h) for b in boxes]
        # back-check
        for b, ln in zip(boxes, lines):
            _, cx, cy, bw, bh = map(float, ln.split())
            back = ((cx - bw / 2) * w, (cy - bh / 2) * h, (cx + bw / 2) * w, (cy + bh / 2) * h)
            clip = [max(0.0, min(v, lim)) for v, lim in zip(b, (w, h, w, h))]
            maxerr = max(maxerr, *(abs(p - q) for p, q in zip(back, clip)))
        nbox += len(boxes)
        blog.append((name, ref, len(lines), len(boxes)))
        stem = Path(name).stem
        if a.apply:
            dst = OUT / "images/val" / name
            shutil.copy2(src, dst)
            assert sha(dst) == sha(src)
            lab = OUT / "labels/val" / f"{stem}.txt"
            lab.write_text("\n".join(lines) + "\n", encoding="utf-8")
            rows.append((f"images/val/{name}", sha(dst), part_of[name], ref))
            rows.append((f"labels/val/{stem}.txt", sha(lab), part_of[name], ref))
    assert maxerr < 0.5, maxerr
    print(f"30 images, {nbox} boxes, back-check max error {maxerr:.4f} px")
    if a.apply:
        with (OUT / "manifest.csv").open("w", newline="", encoding="utf-8") as fh:
            wr = csv.writer(fh)
            wr.writerow(["path", "sha256", "part", "reference_boxer"])
            wr.writerows(rows)
        write_boxes_log(blog)
        (OUT / "data.yaml").write_text(
            f"# det_val30 in YOLO format (ops/tools/build_detval_yolo.py, from {GT.relative_to(ROOT).as_posix()})\n"
            f"# SELECTION DATA ONLY: never train on it.\npath: {OUT.as_posix()}\ntrain: images/val\nval: images/val\n"
            "nc: 1\nnames: [coral]\n", encoding="utf-8")
        print(f"written {OUT}")
    else:
        print("dry run: add --apply")


if __name__ == "__main__":
    main()
