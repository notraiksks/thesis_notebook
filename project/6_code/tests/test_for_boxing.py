"""Unit tests for ops/tools/for_boxing_labels.py (synthetic photos and exports in a temporary folder; no project labels).
Run: & $env:THESIS_PY Pipeline-V2\\ops\\tests\\test_for_boxing.py"""
import json
import shutil
import sys
import tempfile
from pathlib import Path

import pandas as pd
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import for_boxing_labels as fl  # noqa: E402
import v2common as vc  # noqa: E402

CATS = [{"id": 1, "name": "coral", "supercategory": ""}]
PHOTOS = [("FB001", "train", "A"), ("FB051", "val", "B"), ("FB071", "test", "A+B"), ("FB074", "test", "B")]


def make_fb(root: Path) -> pd.DataFrame:
    rows = []
    for fb, split, boxer in PHOTOS:
        name = f"{fb}_X.JPG"
        for b in boxer.split("+"):
            (root / f"Boxer-{b}").mkdir(parents=True, exist_ok=True)
            Image.new("RGB", (64, 64), (len(rows) * 40, 90, 120)).save(root / f"Boxer-{b}" / name)
        rows.append(dict(fb_id=fb, image=name, split=split, boxer=boxer, sha256=vc.sha256_file(root / f"Boxer-{boxer[0]}" / name)))
    sel = pd.DataFrame(rows)
    sel["key"] = sel.image.str.lower()
    return sel


def export(root: Path, src: str, photos: dict) -> None:
    """photos: {FB id: number of boxes}; CVAT style: lower-case .jpg names, ids from 1."""
    images, anns = [], []
    for n, (fb, k) in enumerate(photos.items(), 1):
        images.append({"id": n, "file_name": f"{fb}_X.jpg", "width": 64, "height": 64})
        anns += [{"id": len(anns) + 1, "image_id": n, "category_id": 1, "bbox": [1, 2, 10, 10], "attributes": {"rotation": 0.0}}
                 for _ in range(k)]
    p = root / "labels" / src / "instances_default.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"categories": CATS, "images": images, "annotations": anns}), encoding="utf-8")


def setup(tmp: Path):
    fl.FB, fl.PKG, fl.BACKUPS = tmp / "fb", tmp / "pkg", tmp / "backups"
    sel = make_fb(fl.FB)
    fl.selection = lambda: sel.copy()
    export(fl.FB, "A", {"FB001": 2, "FB071": 3})
    export(fl.FB, "B", {"FB051": 1, "FB071": 4})
    return sel


def exits(fn) -> bool:
    try:
        fn()
    except SystemExit:
        return True
    return False


def test_coco_subset_renumbers():
    rows = [dict(fb_id="FB002", im={"id": 7, "file_name": "b"}, anns=[{"id": 30, "image_id": 7}]),
            dict(fb_id="FB001", im={"id": 3, "file_name": "a"}, anns=[{"id": 11, "image_id": 3}, {"id": 12, "image_id": 3}])]
    c = fl.coco_subset(rows, CATS)
    assert [i["file_name"] for i in c["images"]] == ["a", "b"] and [i["id"] for i in c["images"]] == [1, 2]
    assert [(a["id"], a["image_id"]) for a in c["annotations"]] == [(1, 1), (2, 1), (3, 2)]


def test_plan_roles_and_matthew_reference():
    with tempfile.TemporaryDirectory() as t:
        setup(Path(t))
        p = fl.plan()
        assert {k: [r["fb_id"] for r in v] for k, v in p["placed"].items()} == {"A_train3": ["FB001"], "B_val2": ["FB051"],
                                                                               "A_test2": ["FB071"]}
        assert p["missing"] == ["FB074_X.JPG"], "a B-only test photo without Matthew's boxes waits for A-extra"
        assert len(p["not_used"]) == 1 and "FB071" in p["not_used"][0], "Janice's test boxes are not used"
        export(fl.FB, "A-extra", {"FB074": 0})
        p = fl.plan()
        assert [(r["fb_id"], r["source"]) for r in p["placed"]["A_test2"]] == [("FB071", "A"), ("FB074", "A-extra")] and not p["missing"]


def test_plan_refuses_wrong_boxer_and_strays():
    with tempfile.TemporaryDirectory() as t:
        setup(Path(t))
        export(fl.FB, "A", {"FB001": 2, "FB071": 3, "FB051": 1})
        assert exits(fl.plan), "a val photo of Janice in Matthew's export"
        export(fl.FB, "A", {"FB001": 2, "FB071": 3})
        export(fl.FB, "A-extra", {"FB001": 1})
        assert exits(fl.plan), "A-extra may only hold FB074/FB078"


def test_place_writes_and_protects():
    with tempfile.TemporaryDirectory() as t:
        setup(Path(t))
        rec = fl.place(apply=True)
        out = fl.PKG / "labels" / "A_test2" / "instances_default.json"
        c = json.loads(out.read_text(encoding="utf-8"))
        assert len(c["images"]) == 1 and len(c["annotations"]) == 3 and rec["outputs"]["A_test2"]["boxes"] == 3
        export(fl.FB, "A-extra", {"FB074": 2})
        fl.place(apply=True)
        assert len(json.loads(out.read_text(encoding="utf-8"))["images"]) == 2 and any(fl.BACKUPS.iterdir()), "rewritten after a backup"
        (fl.PKG / "labels" / fl.RECORD).unlink()
        export(fl.FB, "A-extra", {"FB074": 1})
        assert exits(lambda: fl.place(apply=True)), "a different file not recorded as made by the tool is never overwritten"


def test_extra_handover_folder():
    with tempfile.TemporaryDirectory() as t:
        fl.FB = Path(t) / "fb"
        sel = make_fb(fl.FB)
        extra_row = sel[sel.fb_id == "FB074"].assign(fb_id="FB078", image="FB078_X.JPG", key="fb078_x.jpg")
        shutil.copy2(fl.FB / "Boxer-B" / "FB074_X.JPG", fl.FB / "Boxer-B" / "FB078_X.JPG")
        sel = pd.concat([sel, extra_row], ignore_index=True)
        fl.selection = lambda: sel.copy()
        pd.DataFrame([dict(boxer_folder="Boxer-B", image=n, role="test (evaluated once)", double_boxed=False, site="S", depth="D",
                           boxed_by="", date_boxed="", comment="") for n in ("FB074_X.JPG", "FB078_X.JPG")]) \
            .to_csv(fl.FB / "boxing_sheet.csv", index=False)
        assert not (fl.FB / "labels").exists(), "a freshly made package has no labels/ folder yet"
        fl.extra(True)
        assert sorted(p.name for p in (fl.FB / "Boxer-A-extra").glob("*.JPG")) == ["FB074_X.JPG", "FB078_X.JPG"]
        assert (fl.FB / "labels" / "A-extra").is_dir()
        assert exits(lambda: fl.extra(True)), "never overwrites"


def test_det_val30():
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        fl.PKG = tmp / "pkg"
        sel = pd.DataFrame([dict(fb_id=f"FB{51 + i:03d}", image=f"FB{51 + i:03d}_X.JPG", split="val", boxer="AB"[i % 2]) for i in range(20)])
        sel["key"] = sel.image.str.lower()
        fl.selection = lambda: sel.copy()
        for b in "AB":
            export(fl.PKG, f"{b}_val2", {r.fb_id: 1 for r in sel.itertuples() if r.boxer == b})
        base = {"split": "det_val", "iou_match": 0.5,
                "images": {f"DB{i:03d}_Y.JPG": {"width": 64, "height": 64, "assigned": "A", "boxes": {"A": [[0, 0, 5, 5]]}} for i in range(10)}}
        (tmp / "base.json").write_text(json.dumps(base), encoding="utf-8")
        g = json.loads(fl.build_det_val30(tmp / "base.json", tmp / "out.json").read_text(encoding="utf-8"))
        assert g["split"] == "det_val" and len(g["images"]) == 30
        e = g["images"]["FB052_X.JPG"]
        assert e["assigned"] == "B" and e["boxes"] == {"B": [[1, 2, 11, 12]]} and e["file"] == "data/For_Boxing/Boxer-B/FB052_X.JPG"
        assert g["images"]["DB000_Y.JPG"]["file"] == "data/Detector-Boxing/images/DB000_Y.JPG"


if __name__ == "__main__":
    tests = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for fn in tests:
        fn()
        print(f"ok   {fn.__name__}")
    print(f"{len(tests)} tests passed")
