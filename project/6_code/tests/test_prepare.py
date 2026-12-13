"""Unit tests for Pipeline-V2 detector-data preparation, on small synthetic Roboflow-style exports (no real data, no network).
Run: & $env:THESIS_PY Pipeline-V2\\ops\\tests\\test_prepare.py"""
import json
import sys
import tempfile
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import v2common as vc  # noqa: E402
import prepare_detector_data as pdd  # noqa: E402

NAMES = ["Acropora Branching", "Acropora Tabulate", "Encrusting", "Foliose", "Massive", "Non-acropora branching",
         "Submassive", "mushroom"]


def test_cfg():
    """The real config, but reading the synthetic exports' folder (v1) instead of the real 'download' folder."""
    cfg = vc.load_config()
    for ds in cfg["datasets"]:
        ds.pop("download", None)
        ds["version"] = None
    return cfg


def pattern(seed: int, size: int = 160) -> Image.Image:
    rng = np.random.default_rng(seed)
    small = (rng.random((12, 12, 3)) * 255).astype(np.uint8)
    return Image.fromarray(small).resize((size, size), Image.BILINEAR)


def make_export(raw: Path, name: str, items: list, names=NAMES) -> None:
    """items: (split, filename, PIL image, label lines)."""
    root = raw / name / "v1"
    exp = root / "export"
    for split, fn, im, lines in items:
        (exp / split / "images").mkdir(parents=True, exist_ok=True)
        (exp / split / "labels").mkdir(parents=True, exist_ok=True)
        im.save(exp / split / "images" / fn, quality=95)
        (exp / split / "labels" / (Path(fn).stem + ".txt")).write_text("\n".join(lines) + "\n")
    (exp / "data.yaml").write_text(yaml.safe_dump({"names": names, "nc": len(names)}))
    (root / "download_info.json").write_text(json.dumps({"version": 1, "zip_sha256": "x"}))


def base_items(prefix: str, seed0: int, n: int):
    return [("train", f"{prefix}{i}_jpg.rf.{i:08x}.jpg", pattern(seed0 + i), ["2 0.5 0.5 0.2 0.2"]) for i in range(n)]


def setup(tmp: Path):
    a_items = base_items("a", 1000, 30)
    b_items = base_items("b", 5000, 30)
    shared = pattern(42)
    a_items += [
        ("train", "q1_jpg.rf.aaaaaaaa.jpg", shared, ["0 0.5 0.5 0.2 0.2", "7 0.3 0.3 0.1 0.1"]),                 # + mushroom
        ("train", "q1_jpg.rf.bbbbbbbb.jpg", shared.transpose(Image.FLIP_LEFT_RIGHT), ["0 0.5 0.5 0.2 0.2"]),       # Roboflow aug copy
        ("train", "onlymush_jpg.rf.cccccccc.jpg", pattern(43), ["7 0.5 0.5 0.3 0.3"]),                             # only mushroom
        ("train", "frame_jpg.rf.dddddddd.jpg", pattern(44), ["4 0.5 0.5 0.95 0.95", "4 0.2 0.2 0.1 0.1"]),         # whole frame
        ("train", "poly_jpg.rf.eeeeeeee.jpg", pattern(45), ["3 0.1 0.1 0.3 0.1 0.3 0.4 0.1 0.4"]),                 # polygon
        ("train", "range_jpg.rf.ffffffff.jpg", pattern(46), ["1 0.9995 0.5 0.002 0.2", "1 1.3 0.5 0.2 0.2"]),       # clip / out
        ("train", "img_1_jpg.rf.11111111.jpg", pattern(47), ["2 0.5 0.5 0.2 0.2"]),                               # name clash
        ("train", "leak_jpg.rf.22222222.jpg", pattern(48), ["2 0.5 0.5 0.2 0.2"]),                                # CoralNet look-alike
    ]
    b_items += [
        ("valid", "q1_jpg.rf.99999999.jpg", shared, ["0 0.5 0.5 0.2 0.2"]),                                        # same picture, valid
        ("train", "img_1_jpg.rf.33333333.jpg", pattern(49), ["2 0.5 0.5 0.2 0.2"]),                               # different picture
    ]
    raw = tmp / "raw"
    make_export(raw, "coral-quadrat-2", a_items)
    make_export(raw, "coral-quadrat-md", b_items)
    ref = tmp / "coralnet_ref.jpg"
    pattern(48).resize((400, 400)).save(ref, quality=90)
    return raw, [ref]


def run(tmp):
    raw, refs = setup(tmp)
    cfg = test_cfg()
    df, rep = pdd.build(cfg, raw, ref_images=refs)
    return df, rep, cfg


def row(df, file):
    r = df[df["file"] == file]
    assert len(r) == 1, file
    return r.iloc[0]


def test_classes_mushroom_whole_frame_polygon_range():
    with tempfile.TemporaryDirectory() as t:
        df, rep, _ = run(Path(t))
        assert row(df, "q1_jpg.rf.99999999.jpg")["n_boxes"] == 1
        m = row(df, "onlymush_jpg.rf.cccccccc.jpg")
        assert m["n_boxes"] == 0 and m["kept"], "mushroom-only image must stay as a negative"
        f = row(df, "frame_jpg.rf.dddddddd.jpg")
        assert f["n_boxes"] == 1 and f["n_dropped_whole_frame"] == 1
        p = row(df, "poly_jpg.rf.eeeeeeee.jpg")
        (x1, y1, x2, y2), = p["boxes"]
        assert np.allclose([x1, y1, x2, y2], [0.1, 0.1, 0.3, 0.4])
        r = row(df, "range_jpg.rf.ffffffff.jpg")
        assert r["n_boxes"] == 1 and max(b[2] for b in r["boxes"]) <= 1.0
        assert rep["label_stats"]["coral-quadrat-2|dropped_out_of_range"] == 1
        assert rep["label_stats"]["coral-quadrat-2|clipped"] == 1
        assert rep["label_stats"]["coral-quadrat-2|class|mushroom"] == 2


def test_copies_cross_dataset_and_name_clash():
    with tempfile.TemporaryDirectory() as t:
        df, _, _ = run(Path(t))
        q = df[df["stem"] == "q1"]
        assert len(q) == 3 and q["copy"].nunique() == 1 and q["kept"].sum() == 1
        assert q[q["kept"]].iloc[0]["upstream_split"] == "valid", "prefer the never-augmented valid/test copy"
        c = df[df["stem"] == "img_1"]
        assert c["copy"].nunique() == 2 and c["kept"].sum() == 2, "same file name, different picture: both kept"


def test_split_integrity_and_leak():
    with tempfile.TemporaryDirectory() as t:
        df, rep, _ = run(Path(t))
        k = df[df["kept"]]
        assert (k.groupby("group")["split"].nunique() == 1).all()
        assert set(k["split"]) == {"train", "val", "test"}
        leak = row(df, "leak_jpg.rf.22222222.jpg")
        assert not leak["kept"] and leak["excluded_reason"] == "coralnet_lookalike"
        assert len(rep["coralnet_lookalikes"]) == 1


def test_reviewed_lookalike_is_kept():
    with tempfile.TemporaryDirectory() as t:
        raw, refs = setup(Path(t))
        cfg = test_cfg()
        cfg["coralnet_leak_check"]["reviewed_not_coralnet"] = {"stems": ["leak"], "evidence": "test"}
        df, rep = pdd.build(cfg, raw, ref_images=refs)
        r = row(df, "leak_jpg.rf.22222222.jpg")
        assert r["kept"] and rep["coralnet_lookalikes"][0]["reviewed_not_coralnet"] is True


def test_unknown_class_stops():
    with tempfile.TemporaryDirectory() as t:
        raw = Path(t) / "raw"
        make_export(raw, "coral-quadrat-2", base_items("a", 1, 3), names=NAMES[:-1] + ["sponge"])
        make_export(raw, "coral-quadrat-md", base_items("b", 9, 3))
        try:
            pdd.build(test_cfg(), raw, ref_images=[])
        except SystemExit as e:
            assert "sponge" in str(e)
        else:
            raise AssertionError("unknown class name must stop the script")


def test_write_outputs():
    with tempfile.TemporaryDirectory() as t:
        df, rep, cfg = run(Path(t))
        out = Path(t) / "detector"
        pdd.write(df, rep, out, cfg)
        y = yaml.safe_load((out / "data.yaml").read_text())
        assert "path" not in y and y["nc"] == 1 and y["names"] == {0: "coral"}
        labels = [l for p in (out / "labels").rglob("*.txt") for l in p.read_text().splitlines()]
        assert labels and all(l.split()[0] == "0" for l in labels)
        n_img = sum(1 for _ in (out / "images").rglob("*.jpg"))
        assert n_img == int(df["kept"].sum()) == sum(1 for _ in (out / "labels").rglob("*.txt"))
        try:
            pdd.write(df, rep, out, cfg)
        except SystemExit:
            pass
        else:
            raise AssertionError("must refuse to overwrite")


def test_original_stem_and_hash_helpers():
    assert vc.original_stem("GOPR1234_JPG.rf.0a1b2c3d4e5f.jpg") == "gopr1234"
    assert vc.original_stem("IMG_7_jpeg.rf.abcdef0123.jpg") == "img_7"
    assert vc.norm_class("Non-acropora branching") == "non acropora branching"
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / "x.jpg"
        pattern(7).save(p)
        h = vc.dhashes(p)
        q = Path(t) / "y.jpg"
        pattern(7).transpose(Image.ROTATE_90).save(q)
        hq = vc.dhashes(q)
        d = vc.min_dihedral_distance(np.array([hq[0]], dtype=np.uint64), np.array([h], dtype=np.uint64))
        assert d[0, 0] <= 4, "a rotated copy must match one of the 8 variants"


def test_download_safe_extract_refuses_traversal():
    import zipfile
    import download_roboflow as dr
    with tempfile.TemporaryDirectory() as t:
        good, bad = Path(t) / "good.zip", Path(t) / "bad.zip"
        with zipfile.ZipFile(good, "w") as z:
            z.writestr("train/images/a.jpg", b"x")
        with zipfile.ZipFile(bad, "w") as z:
            z.writestr("../evil.txt", b"x")
        with zipfile.ZipFile(good) as z:
            assert dr.safe_extract(z, Path(t) / "out1") == 1
        with zipfile.ZipFile(bad) as z:
            try:
                dr.safe_extract(z, Path(t) / "out2")
            except SystemExit:
                pass
            else:
                raise AssertionError("path traversal must be refused")
        assert not (Path(t) / "evil.txt").exists()


def test_key_from_env_file_formats():
    import download_roboflow as dr
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / ".env"
        for content in ("ROBOFLOW_API_KEY=abc123\n", "# c\nOTHER=x\nexport ROBOFLOW_KEY=\"abc123\"\n", "API_KEY='abc123'\n", "abc123\n",
                        "ROBOFLOW_API_KEY=abc123/\n"):
            p.write_text(content)
            assert dr.key_from_env_file(p) == "abc123", content
        p.write_text("OTHER=SECRETVALUE1\nMORE=SECRETVALUE2\n")
        try:
            dr.key_from_env_file(p)
        except SystemExit as e:
            assert "SECRETVALUE" not in str(e), "no value may appear in the error"
        else:
            raise AssertionError("a file without a key must stop")


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for f in fns:
        f()
        print("ok  ", f.__name__)
    print(f"{len(fns)} tests passed")
