"""Unit tests for ops/tools/stage2_labels.py and ops/train_stage2.py helpers (synthetic data only).
Run: & $env:THESIS_PY Pipeline-V2\\ops\\tests\\test_stage2.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage2_labels as sl  # noqa: E402
import train_stage2 as ts  # noqa: E402


def test_kappa():
    a = pd.Series(["LC", "LC", "DC", "DC"])
    assert sl.kappa(a, a) == 1.0
    assert sl.kappa(a, pd.Series(["DC", "DC", "LC", "LC"])) == -1.0          # always opposite: po 0, pe 0.5
    assert sl.kappa(pd.Series(["LC", "LC", "LC", "DC"]), pd.Series(["LC", "LC", "DC", "DC"])) == 0.5


def test_quadrat_splits_pool_wide():
    """The persisted split covers every pool quadrat once (+ only the batch 4-6 quadrats added under amendment A8, V2-0095),
    ~20% val in every site x depth, and maps crops by quadrat."""
    import make_stage2_crops as mc
    q = mc.quadrat_splits()
    pool = set(mc.pool_images().quadrat_key)
    b456 = set().union(*(set(pd.read_csv(sl.V2 / "data" / "stage2-crops" / f"batch{n}" / "images.csv").quadrat_key) for n in (4, 5, 6)))
    assert q.quadrat_key.is_unique and pool <= set(q.quadrat_key) and set(q.quadrat_key) - pool <= b456
    frac = q.groupby(["site", "depth"]).split.apply(lambda s: (s == "val").mean())
    assert frac.between(0.18, 0.22).all(), frac
    df = q.sample(10, random_state=0)[["quadrat_key"]]
    assert (sl.split_by_quadrat(df).values == q.set_index("quadrat_key").loc[df.quadrat_key, "split"].values).all()


def test_status_rules():
    assert sl.status(["LC"]) == ("LC", "used")
    assert sl.status(["LC", "LC"]) == ("LC", "used")
    assert sl.status(["LC", "DC"]) == ("", "excluded: labellers disagree")
    assert sl.status(["UNSURE"]) == ("", "excluded: UNSURE")
    assert sl.status(["UNSURE", "LC"]) == ("", "excluded: one labeller UNSURE")


def test_single_labeller_and_repeats():
    """A8: a one-labeller batch with repeats of an earlier batch; the newer label replaces the earlier one only in a suffixed file
    (temp dirs only)."""
    import tempfile
    root = Path(tempfile.mkdtemp())
    s2, lab = root / "data" / "stage2-crops", root / "data" / "Stage2-Labelling"
    for d in (s2 / "batch8", s2 / "batch9", lab / "Batch-8", lab / "Batch-9"):
        d.mkdir(parents=True)
    meta = dict(image="p.JPG", site="S", depth="D", month="2024-07")
    pd.DataFrame([dict(crop_id=c, quadrat_key=q, selected=True, **meta) for c, q in (("e1", "q1"), ("e2", "q2"), ("e3", "q1"))]
                 ).to_csv(s2 / "batch8" / "crops.csv", index=False)
    pd.DataFrame([dict(crop_id=c, quadrat_key=q, selected=s, **meta) for c, q, s in (("n1", "q1", True), ("n2", "q2", True),
                                                                                   ("n3", "q2", False))]).to_csv(s2 / "batch9" / "crops.csv", index=False)
    pd.DataFrame(dict(label_id=["E1", "E2", "E3", "E4"], crop_id=["e1", "e2", "e2", "e3"], labeller=["A", "A", "B", "B"])
                 ).to_csv(s2 / "batch8" / "batch8_key.csv", index=False)
    (lab / "Batch-8" / "labels_A.csv").write_text("label_id,label,comment\nE1,PB,\nE2,DC,\n")
    (lab / "Batch-8" / "labels_B.csv").write_text("label_id,label,comment\nE3,LC,\nE4,DCA,\n")
    key9 = pd.DataFrame(dict(crop_id=["n1", "n2", "e1", "e2"], batch=["batch9", "batch9", "batch8", "batch8"],
                             kind=["new", "new", "repeat", "repeat"], matthew_earlier_label=["", "", "PB", "DC"],
                             label_id=["N1", "N2", "R1", "R2"]))
    key9.to_csv(lab / "Batch-9" / "key.csv", index=False)
    (lab / "Batch-9" / "labels_A.csv").write_text("label_id,label,comment\nN1,LC,\nN2,UNSURE,dark\nR1,OTHERS,\nR2,LC,\n")
    old = sl.V2, sl.quadrat_splits
    sl.V2, sl.quadrat_splits = root, lambda: pd.DataFrame(dict(quadrat_key=["q1", "q2"], split=["train", "val"]))
    try:
        key9.to_csv(lab / "Batch-9" / "key_private.csv", index=False)
        try:                                                                       # a package key exists: no silent default key
            sl.single("batch9")
        except SystemExit as e:
            assert "--key" in str(e)
        else:
            raise AssertionError("the default key was used although the package has key_private.csv")
        sl.single("batch9", lab / "Batch-9" / "key.csv")
        d = pd.read_csv(s2 / "batch9" / "labels.csv").set_index("crop_id")
        assert list(d.index) == ["n1", "n2"] and d.loc["n1", "status"] == "used" and d.loc["n2", "status"] == "excluded: UNSURE"
        assert d.split.tolist() == ["train", "val"]
        r = pd.read_csv(s2 / "batch9" / "repeats.csv")
        assert r.earlier.tolist() == ["PB", "DC"] and r.newer.tolist() == ["OTHERS", "LC"]
        sl.batch("batch8", "B", s2 / "batch9" / "repeats.csv", "_a8")
        b = pd.read_csv(s2 / "batch8" / "labels_refB_a8.csv").set_index("crop_id")
        assert b.loc["e1", "label"] == "OTHERS"                                  # single A label replaced
        assert b.loc["e2", "label"] == "LC" and not b.loc["e2", "reference_override"]   # A now agrees with B
        assert not (s2 / "batch8" / "labels.csv").exists() and not (s2 / "batch8" / "agreement.json").exists()
        assert (lab / "Batch-8" / "labels_A.csv").read_text().endswith("E2,DC,\n")   # the returned sheet is untouched
        (lab / "Batch-8" / "labels_A.csv").write_text("label_id,label,comment\nE1,LC,\nE2,DC,\n")   # sheet changed since
        try:
            sl.batch("batch8", "B", s2 / "batch9" / "repeats.csv", "_a8")
        except SystemExit as e:
            assert "earlier label" in str(e)
        else:
            raise AssertionError("an update was applied over a changed sheet label")
    finally:
        sl.V2, sl.quadrat_splits = old


def test_batch7_split():
    """A10 + A11: the mixed Batch-7 sheet is split by the full key; A11 crops are 'train' whatever their quadrat, Part B goes only to the
    test folder, UNSURE is excluded, and nothing is overwritten (temp dirs only)."""
    import tempfile
    root = Path(tempfile.mkdtemp())
    s2, pkg = root / "data" / "stage2-crops", root / "data" / "Stage2-Labelling" / "Batch-7"
    tb, tr = s2 / "test" / "part_b", s2 / "batch7"
    for d in (tb, tr, pkg):
        d.mkdir(parents=True)
    meta = dict(image="p.JPG", site="S", depth="D", month="2024-07", quadrat_key="q_val")
    pd.DataFrame([dict(crop_id=c, selected=s, **meta) for c, s in (("b1", True), ("b2", True), ("b3", False))]).to_csv(tb / "crops.csv", index=False)
    pd.DataFrame([dict(crop_id=c, selected=True, **meta) for c in ("t1", "t2")]).to_csv(tr / "crops.csv", index=False)
    pd.DataFrame(dict(label_id=["S7-0001", "S7-0002", "S7-0003", "S7-0004"], crop_id=["t1", "b1", "b2", "t2"], part=["A11", "B", "B", "A11"])
                 ).to_csv(tb / "batch7_key_full.csv", index=False)
    pd.DataFrame(dict(label_id=["S7-0001", "S7-0004"], crop_id=["t1", "t2"], labeller="A")).to_csv(tr / "batch7_key.csv", index=False)
    (pkg / "labels_A.csv").write_text("label_id,label,comment,labeller_name,date\nS7-0001,dc,,M,x\nS7-0002,LC,,M,x\n"
                                      "S7-0003,UNSURE,dark,M,x\nS7-0004,OTHERS,,M,x\n")
    old = sl.V2
    sl.V2 = root
    try:
        sl.seven()
        a = pd.read_csv(tr / "labels.csv").set_index("crop_id")
        assert list(a.index) == ["t1", "t2"] and a.label.tolist() == ["DC", "OTHERS"] and (a.split == "train").all()
        b = pd.read_csv(tb / "labels.csv").set_index("crop_id")
        assert list(b.index) == ["b1", "b2"] and b.loc["b1", "status"] == "used" and b.loc["b2", "status"] == "excluded: UNSURE"
        assert (b.split == "test").all() and not (tb / "splits.csv").exists()
        try:
            sl.seven()
        except SystemExit as e:
            assert "not overwritten" in str(e)
        else:
            raise AssertionError("existing Batch-7 label files were overwritten")
    finally:
        sl.V2 = old


def test_trainer_refuses_test_labels():
    try:
        ts.run_one("health", ts.V2 / "data/stage2-crops/test/labels.csv", ts.V2 / "data/stage2-crops/test/crops", 0, "cpu", True)
    except SystemExit as e:
        assert "never used for training" in str(e)
    else:
        raise AssertionError("test labels were accepted")


def test_test_runner_views_and_parts():
    """V2-0138: dihedral index 4 is the old L3 flip; classify() = identity per seed and the mean over seeds x views for the ensemble;
    block() scores per seed + ensemble; part_b() refuses UNSURE (temp dirs only, tiny fake models)."""
    import tempfile
    import torch
    import run_stage2_test as rt
    x = torch.arange(2 * 3 * 4 * 4, dtype=torch.float32).reshape(2, 3, 4, 4)
    v = rt.dihedral(x)
    assert len(v) == 8 and torch.equal(v[0], x) and torch.equal(v[4], torch.flip(x, dims=[3]))

    class Fake(torch.nn.Module):                                       # logits from the mean of the top-left pixel: view-dependent
        def __init__(self, k, scale):
            super().__init__()
            self.k, self.scale = k, scale

        def forward(self, z):
            return torch.stack([z[:, 0, 0, 0] * self.scale * (i + 1) / 100 for i in range(self.k)], 1)
    nets = {0: (Fake(2, 1.0), Fake(4, 1.0), 0.5), 1: (Fake(2, 2.0), Fake(4, 0.5), 0.6)}
    per, ens = rt.classify(nets, rt.VIEWS["D8"], x, torch.device("cpu"))
    want_id = torch.softmax(nets[0][1](x), 1).numpy()
    assert np.allclose(per[0][1], want_id) and np.allclose(per[0][0], torch.softmax(nets[0][0](x), 1).numpy()[:, 1])
    want_ens = np.mean([np.mean([torch.softmax(nets[s][1](vv), 1).numpy() for vv in v], 0) for s in (0, 1)], 0)
    assert np.allclose(ens[1], want_ens)
    _, l3 = rt.classify(nets, rt.VIEWS["hflip"], x, torch.device("cpu"))
    want_l3 = np.mean([(torch.softmax(nets[s][1](x), 1).numpy() + torch.softmax(nets[s][1](torch.flip(x, dims=[3])), 1).numpy()) / 2
                       for s in (0, 1)], 0)
    assert np.allclose(l3[1], want_l3)                                 # same as the A5 L3 code it replaces
    rows = pd.DataFrame(dict(image=["a", "a", "b", "b"], label=["LC", "PB", "DC", "DCA"], pred=["LC", "PB", "DC", ""]))
    b = rt.block({0: rows, 1: rows}, rows)
    assert b["n_scored"] == 3 and b["ensemble"]["scores"]["macro_f1"] == b["per_seed"]["0"]["macro_f1"]
    root = Path(tempfile.mkdtemp())
    (root / "c").mkdir()
    for c in ("p1", "p2"):
        (root / "c" / f"{c}.jpg").write_bytes(c.encode())
    shas = [rt.sha(root / "c" / f"{c}.jpg") for c in ("p1", "p2")]
    cfg = dict(part_b=dict(labels="l.csv", crops_csv="k.csv", crops_dir="c"))
    pd.DataFrame(dict(crop_id=["p1", "p2"], label=["LC", "UNSURE"], status=["used", "used"], image=["i", "i"])).to_csv(root / "l.csv", index=False)
    pd.DataFrame(dict(crop_id=["p1", "p2"], cx1=[0, 0], cy1=[0, 0], cx2=[300, 100], cy2=[200, 100], sha256=shas)).to_csv(root / "k.csv", index=False)
    old = rt.V2
    rt.V2 = root
    try:
        for bad, msg in ((["LC", "UNSURE"], "UNSURE"), (["LC", ""], "UNSURE")):          # UNSURE or empty label among used rows
            pd.DataFrame(dict(crop_id=["p1", "p2"], label=bad, status=["used", "used"], image=["i", "i"])).to_csv(root / "l.csv", index=False)
            try:
                rt.part_b(cfg)
            except SystemExit as e:
                assert msg in str(e)
            else:
                raise AssertionError(f"Part B accepted labels {bad}")
        pd.DataFrame(dict(crop_id=["p1", "p2"], label=["LC", "DC"], status=["used", "excluded: UNSURE"], image=["i", "i"])
                     ).to_csv(root / "l.csv", index=False)
        d = rt.part_b(cfg)
        assert d.crop_id.tolist() == ["p1"] and d.crop_long_side.tolist() == [300]
        (root / "c" / "p1.jpg").write_bytes(b"changed")                               # a crop changed after it was made
        try:
            rt.part_b(cfg)
        except SystemExit as e:
            assert "changed" in str(e)
        else:
            raise AssertionError("Part B accepted a changed crop file")
        rows.assign(part="A", long_side=[300.0, 100.0, 250.0, np.nan]).to_csv(root / "p.csv", index=False)
        back = rt.read_pred(root / "p.csv")                                            # a missed box stays '' after saving
        assert back.pred.tolist() == ["LC", "PB", "DC", ""] and np.isnan(back.long_side.iloc[3])
        assert rt.scores(back)["n_matched"] == 3
    finally:
        rt.V2 = old


def test_test_runner_evaluate():
    """V2-0140: the test-only scoring from saved prediction files: A10 headline = the ensemble's pooled Part A + B macro-F1 (not the seed
    mean), PASS >= 0.60, the >= 224 px subset and the count below it; a missed Part A box has no crop size (synthetic files only)."""
    import tempfile
    import run_stage2_test as rt
    a = pd.DataFrame(dict(image=["DB001", "DB001", "DB002", "DB002"], label=["LC", "PB", "DC", "OTHERS"], pred=["LC", "LC", "DC", ""],
                          part="A", long_side=[300.0, 150.0, 260.0, np.nan]))
    b = pd.DataFrame(dict(image=["S/x.JPG", "S/x.JPG", "S/y.JPG", "S/y.JPG"], label=["DCA", "LC", "PB", "DC"],
                          pred=["DCA", "LC", "PB", "DCA"], part="B", long_side=[400.0, 100.0, 230.0, 500.0]))
    good = pd.concat([a, b])
    orig = rt.boot
    rt.boot = lambda ps, n=20, seed=0: orig(ps, n, seed)              # a short bootstrap keeps the test quick
    try:
        for ens, head, verdict in ((good, 0.7, "PASS"), (good.assign(pred=np.where(good.pred == "", "", "LC")), 1 / 9, "FAIL")):
            work = Path(tempfile.mkdtemp())
            for s in (0, 1, 2):
                good.to_csv(work / f"predictions_seed{s}.csv", index=False)
            ens.to_csv(work / "predictions_ensemble.csv", index=False)
            r = rt.evaluate(work, [0, 1, 2], True, False)
            assert r["headline_macro_f1"] == round(head, 4) and r["a10_verdict"] == verdict     # by hand: LC 0.8, PB/DC/DCA 2/3
            assert r["pooled"]["n_reference"] == 8 and r["pooled"]["n_scored"] == 7 and r["n_lt224"] == 2
            assert abs(r["pooled"]["mean"]["macro_f1"] - 0.7) < 1e-9                             # the seeds are the good file
        for part, want in (("part_a", 5 / 9), ("part_b", 2 / 3), ("pooled_ge224", 5 / 6)):    # Part A has no DCA: nanmean
            assert abs(r[part]["per_seed"]["0"]["macro_f1"] - want) < 1e-9 and r[part]["mean"]["macro_f1"] == round(want, 4)
        assert r["pooled_ge224"]["n_reference"] == 5
    finally:
        rt.boot = orig


def test_test_runner_checkpoints():
    """V2-0142: unit files are written whole or not at all, a cut-off file reads as 'not done', the start rules never run the test twice
    or silently continue a stopped one, cascade() keeps missed boxes as '', and a recomputed unit must match before a resume."""
    import tempfile
    import run_stage2_test as rt
    root = Path(tempfile.mkdtemp())
    rt.save_json(root / "u.json", {"a": [1.5, float("nan")]})
    back = rt.load_json(root / "u.json")
    assert back["a"][0] == 1.5 and np.isnan(back["a"][1]) and not (root / "u.json.tmp").exists()
    (root / "cut.json").write_text('{"kind": "A", "rows": [', encoding="utf-8")       # a shutdown in the middle of a plain write
    assert rt.load_json(root / "cut.json") is None and rt.load_json(root / "none.json") is None
    out, work = root / "stage2_test", root / "stage2_test.partial"

    def refused(*args, msg):
        try:
            rt.start_state(*args)
        except SystemExit as e:
            assert msg in str(e), str(e)
        else:
            raise AssertionError(f"start_state{args[:2]} was not refused")
    assert rt.start_state(True, False, out, work) == "fresh"
    refused(True, True, out, work, msg="no stopped run")
    (work / "units").mkdir(parents=True)
    assert rt.start_state(True, False, out, work) == "fresh"                           # stopped before anything was computed
    (work / "units" / "A_000.json").write_text("{}", encoding="utf-8")
    refused(True, False, out, work, msg="--resume")                                    # a stopped test is never restarted silently
    refused(True, True, out, work, msg="no stopped run")                               # no run_info.json: nothing to resume
    (work / "units" / "A_000.json").unlink()
    (work / "run_info.json").write_text("{}", encoding="utf-8")
    refused(True, False, out, work, msg="--resume")
    assert rt.start_state(True, True, out, work) == "resume"
    out.mkdir()
    refused(True, True, out, work, msg="already been run once")
    refused(True, False, out, work, msg="already been run once")
    nets = {0: (None, None, 0.5), 1: (None, None, 0.6)}
    ph = np.array([[0.7, 0.1, 0.1, 0.1], [0.1, 0.1, 0.1, 0.7]])
    per = {0: (np.array([0.2, 0.55]), ph), 1: (np.array([0.2, 0.55]), ph)}
    meta = [dict(image="i", label=lab, pred="", part="A", long_side=s) for lab, s in (("LC", 300.0), ("PB", float("nan")), ("DCA", 250.0))]
    u = rt.cascade(nets, per, per[0], 0.5, True, [0, None, 1], meta)                  # the 2nd reference box was missed
    assert [r["pred"] for r in u["rows"]["0"]] == ["LC", "", "OTHERS"] and [r["pred"] for r in u["rows"]["1"]] == ["LC", "", "DCA"]
    assert u["probs"]["0"][1] is None and u["probs"]["0"][0] == [0.2, 0.7, 0.1, 0.1, 0.1] and len(u["ens_rows"]) == 3
    none = rt.cascade(nets, {}, None, 0.5, True, [None] * 3, meta)                     # a photo without any matched box
    assert all(r["pred"] == "" for r in none["rows"]["0"] + none["ens_rows"])
    rt.save_json(root / "unit.json", u)
    assert rt.same_unit(rt.load_json(root / "unit.json"), u) == (True, 0.0)            # the JSON round trip changes nothing
    v = rt.cascade(nets, per, (per[0][0] + 1e-3, ph), 0.5, True, [0, None, 1], meta)
    assert not rt.same_unit(u, v)[0]                                                   # a 1e-3 change is refused
    w = rt.cascade(nets, {0: per[0], 1: (np.array([0.2, 0.65]), ph)}, per[0], 0.5, True, [0, None, 1], meta)
    assert not rt.same_unit(u, w)[0]


def test_results_lock():
    """V2-0131: runs trained in parallel append to stage2_runs.csv one at a time; a held lock blocks a second writer, then is released."""
    with ts.results_lock():
        try:
            with ts.results_lock(timeout=0.5):
                raise AssertionError("a second writer got the lock")
        except SystemExit as e:
            assert "held" in str(e)
    with ts.results_lock(timeout=1):
        pass


def test_exif_kept_per_crop(tmp=None):
    """Two crops and one view of the same photo: every source tag kept, sizes updated, provenance only on the crops (regression V2-0049)."""
    import tempfile
    from PIL import Image
    import exif_crop as xc
    import make_stage2_crops as mc
    from crop_coralnet import exif_tags
    src_path = mc.LIB / mc.pool_images().new_relpath.iloc[0]
    src = Image.open(src_path)
    im = src.convert("RGB")
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        xc.save_with_exif(src, im.crop((0, 0, 100, 80)), d / "c1.jpg", document_name="crop 1", quality=95)
        xc.save_with_exif(src, im.crop((50, 50, 250, 150)), d / "c2.jpg", document_name="crop 2", quality=95)
        xc.save_with_exif(src, im.crop((0, 0, 300, 300)).resize((150, 150)), d / "v.jpg", quality=92)
        ref = exif_tags(Image.open(src_path).getexif())
        for name, doc, size in (("c1", "crop 1", (100, 80)), ("c2", "crop 2", (200, 100)), ("v", None, (150, 150))):
            e = Image.open(d / f"{name}.jpg").getexif()
            got = exif_tags(e)
            assert all(got.get(k) == v for k, v in ref.items() if k not in ("exif:40962", "exif:40963")), name
            assert (e.get_ifd(0x8769)[0xA002], e.get_ifd(0x8769)[0xA003]) == size, name
            assert e.get(0x010D) == doc, (name, e.get(0x010D))
    assert 0x010D not in Image.open(src_path).getexif(), "source EXIF object was modified"


def test_task_frame():
    lab = pd.DataFrame(dict(crop_id=list("abcdef"), label=["LC", "PB", "DC", "DCA", "OTHERS", ""],
                            status=["used"] * 5 + ["excluded: UNSURE"], split="train"))
    f = ts.task_frame(lab, "filter")
    assert f.cls.tolist() == ["CORAL"] * 4 + ["OTHERS"] and f.y.tolist() == [0, 0, 0, 0, 1]
    h = ts.task_frame(lab, "health")
    assert h.cls.tolist() == ["LC", "PB", "DC", "DCA"] and h.y.tolist() == [0, 1, 2, 3]


def test_metrics():
    m = ts.metrics(np.array([0, 0, 1, 1]), np.array([0, 1, 1, 1]), 2)
    assert m["confusion"] == [[1, 1], [0, 2]] and m["recall"] == [0.5, 1.0] and abs(m["balanced_acc"] - 0.75) < 1e-9
    assert abs(m["macro_f1"] - (2 / 3 + 0.8) / 2) < 1e-9


def test_letterbox():
    from PIL import Image
    im = ts.letterbox(Image.new("RGB", (400, 100), (255, 0, 0)), 224)
    assert im.size == (224, 224) and im.getpixel((112, 112)) == (255, 0, 0) and im.getpixel((112, 5)) != (255, 0, 0)


def test_sheet_with_app_columns():
    """Sheets written by the annotation web app (extra labeller_name/date/full_photo columns, quoted comments) still read."""
    import tempfile
    p = Path(tempfile.mkdtemp()) / "labels_A.csv"
    p.write_text('label_id,label,comment,labeller_name,date\nT-0001,lc,,X,2026-10-18\nT-0002,UNSURE,"two, ""colonies""",X,2026-10-18\n')
    d = sl.read_sheet(p)
    assert list(d.label) == ["LC", "UNSURE"] and d.comment[1] == 'two, "colonies"'


def test_webapp_manifest():
    """The web app shows every label_id of every sheet, with its own view, and a box inside its full photo; no photo names leak."""
    import json
    v2 = Path(__file__).resolve().parents[2]
    app = v2 / "webapp" / "simpleAnnotation" / "src"
    if not (app / "stage2_manifest.json").exists():
        print("skip (no web app manifest)")
        return
    text = (app / "stage2_manifest.json").read_text()
    assert "GOPR" not in text and "DB0" not in text and ".JPG" not in text
    m = json.loads(text)
    import make_stage2_webapp as mw
    for task, pkg in ((t, mw.PKGS[t]) for t in m["tasks"]):
        for x in mw.labellers(task):
            rows = m["tasks"][task]["labellers"][x]
            sheet = pd.read_csv(v2 / "data" / "Stage2-Labelling" / pkg / f"labels_{x}.csv", dtype=str)
            assert set(rows) == set(sheet.label_id), (task, x)
            app_sheet = pd.read_csv(app.parent / "sheets" / task / f"labels_{x}.csv", dtype=str)
            assert list(app_sheet.label_id) == list(sheet.label_id), (task, x)
            for lid, e in rows.items():
                v = app / "assets" / "stage2" / task / x / f"{lid}.jpg"
                assert v.read_bytes() == (v2 / "data" / "Stage2-Labelling" / pkg / f"Labeller-{x}" / f"{lid}.jpg").read_bytes()
                w, h = m["full"][e["f"]]["w"], m["full"][e["f"]]["h"]
                x1, y1, x2, y2 = e["b"]
                assert 0 <= x1 < x2 <= w + 1 and 0 <= y1 < y2 <= h + 1, (task, x, lid)
                assert (app / "assets" / "stage2" / "full" / f"{e['f']}.jpg").exists()


def test_webapp_collect():
    """--collect copies a valid returned sheet (with backup) and refuses wrong ids, unknown codes or fewer labels (temp dirs only)."""
    import tempfile
    import make_stage2_webapp as mw
    root = Path(tempfile.mkdtemp())
    (root / "ops" / "work" / "backups").mkdir(parents=True)
    plain = ["batch7"]                                   # a task whose returned sheet replaces the package sheet
    pkg = {t: root / f"labels_{t}.csv" for t in plain + ["review4"]}
    for p in pkg.values():
        p.write_text("label_id,label,comment\nS1-0001,,\nS1-0002,,\n")
    old = mw.V2, mw.package_sheet, mw.review_sheet, mw.APP_TASKS
    mw.V2, mw.package_sheet, mw.APP_TASKS = root, lambda task, x: pkg[task], plain
    try:
        ret = root / "ret" / "sheets"
        for t in plain + ["review4"]:
            (ret / t).mkdir(parents=True)
        def returned(text):
            for t in mw.APP_TASKS:
                (ret / t / "labels_A.csv").write_text(text)
        def refused(text):
            returned(text)
            try:
                mw.collect(root / "ret", "A")
            except SystemExit:
                return True
            return False
        assert refused("label_id,label,comment\nS1-0001,LC,\nS1-0003,LC,\n")                       # wrong ids
        assert refused("label_id,label,comment\nS1-0001,XX,\nS1-0002,LC,\n")                       # unknown code
        assert all(p.read_text().startswith("label_id,label,comment\nS1-0001,,") for p in pkg.values())
        returned("label_id,label,comment,labeller_name,date\nS1-0001,LC,,X,2026-10-19\nS1-0002,UNSURE,dark,X,2026-10-19\n")
        mw.collect(root / "ret", "A")
        assert all("S1-0002,UNSURE,dark" in pkg[t].read_text() for t in plain)
        assert len(list((root / "ops" / "work" / "backups").iterdir())) == len(plain)
        assert refused("label_id,label,comment\nS1-0001,LC,\nS1-0002,,\n")                         # fewer labels than the package

        # Review task (V2-0251): the returned sheet goes to its own file; the package sheet is never written.
        pkg["review4"].write_text("label_id,label,comment\nS1-0001,PB,\nS1-0002,DC,\n")
        before = pkg["review4"].read_text()
        rev = root / "review4_labels_A_review.csv"
        mw.APP_TASKS, mw.review_sheet = ["review4"], lambda task, x: rev
        assert list(mw.blank_review("review4", "A").label_before) == ["PB", "DC"]
        assert refused("label_id,label,comment\nS1-0001,PB,\nS1-0002,DC,\n")                       # no label_before: not a review sheet
        assert refused("label_id,label,comment,label_before,comment_before\nS1-0001,PB,,LC,\nS1-0002,DC,,DC,\n")  # earlier label altered
        returned("label_id,label,comment,label_before,comment_before\nS1-0001,LC,,PB,\nS1-0002,,,DC,\n")
        mw.collect(root / "ret", "A")
        assert pkg["review4"].read_text() == before and "S1-0001,LC,,PB" in rev.read_text()
        assert refused("label_id,label,comment,label_before,comment_before\nS1-0001,,,PB,\nS1-0002,,,DC,\n")  # fewer than stored
    finally:
        mw.V2, mw.package_sheet, mw.review_sheet, mw.APP_TASKS = old


def test_review_a16():
    """A16: a review -> labels_a16.csv with the saved labels, the rest kept, the first-round splits; a sheet missing a patch, an
    altered earlier label or an unknown code is refused; labels.csv is left alone (temp copy of batch 4; quadrat_splits.csv read
    from the project)."""
    import json
    import shutil
    import tempfile
    import stage2_labels as sl
    v2 = Path(__file__).resolve().parents[2]
    root = Path(tempfile.mkdtemp())
    for rel in ("data/Stage2-Labelling/Batch-4/labels_A.csv", "data/stage2-crops/batch4/batch4_key.csv",
                "data/stage2-crops/batch4/crops.csv", "data/stage2-crops/batch4/labels.csv"):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(v2 / rel, root / rel)
    first = pd.read_csv(root / "data/Stage2-Labelling/Batch-4/labels_A.csv", dtype=str).fillna("")
    # V2-0256: only changed (or re-pressed) labels are saved; an empty label keeps the earlier one
    rev = pd.DataFrame({"label_id": first.label_id, "label": "", "comment": "", "label_before": first.label, "comment_before": ""})
    rev.loc[0, "label"] = "OTHERS" if first.label[0] != "OTHERS" else "LC"                 # one changed label
    rev.loc[1, "label"] = first.label[1]                                                  # one re-pressed (same) label
    sheet = root / "data/Stage2-Labelling/Batch-4/labels_A_review.csv"
    old, sl.V2 = sl.V2, root
    try:
        def refused():
            try:
                sl.review("batch4")
            except SystemExit:
                return True
            return False
        rev.drop(index=5).to_csv(sheet, index=False)                                      # a patch missing from the sheet
        assert refused()
        rev.assign(label_before=rev.label_before.where(rev.index != 2, "DCA" if rev.label_before[2] != "DCA" else "LC")).to_csv(sheet, index=False)
        assert refused()                                                                  # earlier label altered
        rev.assign(label=rev.label.where(rev.index != 3, "XX")).to_csv(sheet, index=False)
        assert refused()                                                                  # unknown code
        rev.to_csv(sheet, index=False)
        sl.review("batch4")
        out = pd.read_csv(root / "data/stage2-crops/batch4/labels_a16.csv", dtype=str).fillna("")
        o1 = pd.read_csv(root / "data/stage2-crops/batch4/labels.csv", dtype=str).fillna("")
        key = pd.read_csv(root / "data/stage2-crops/batch4/batch4_key.csv", dtype=str)
        c0 = key.set_index("label_id").crop_id[rev.label_id[0]]
        assert out.set_index("crop_id").label[c0] == rev.label[0] and (out.set_index("crop_id").split == o1.set_index("crop_id").split).all()
        assert (o1.set_index("crop_id").label.drop(c0) == out.set_index("crop_id").label.drop(c0)).all()   # the rest kept
        r = json.loads((root / "data/stage2-crops/batch4/review_a16.json").read_text())
        assert (r["saved"], r["changed"], r["kept"]) == (2, 1, len(first) - 2)
        assert refused()                                                                  # labels_a16.csv exists: not overwritten
    finally:
        sl.V2 = old


def test_review_batch7_parts():
    """A16 revision V2-0257: batch 7 is reviewed whole; the training part and the Part B test part go to separate files, and the
    test part's summary holds counts only (synthetic files in a temp folder; no project label is read)."""
    import json
    import tempfile
    import stage2_labels as sl
    root = Path(tempfile.mkdtemp())
    s2, pkg = root / "data" / "stage2-crops", root / "data" / "Stage2-Labelling" / "Batch-7"
    for d in (s2 / "batch7", s2 / "test" / "part_b", pkg):
        d.mkdir(parents=True)
    pd.DataFrame({"label_id": ["S7-1", "S7-2", "S7-3", "S7-4"], "crop_id": ["t1", "t2", "b1", "b2"],
                  "part": ["A11", "A11", "B", "B"]}).to_csv(s2 / "test" / "part_b" / "batch7_key_full.csv", index=False)
    meta = dict(image="x.JPG", site="s", depth="d", month="2024-07", quadrat_key="q", double=False)
    pd.DataFrame([dict(crop_id=c, label=l, status="used", labels=l, split="train", **meta) for c, l in (("t1", "LC"), ("t2", "OTHERS"))]
                 ).to_csv(s2 / "batch7" / "labels.csv", index=False)
    pd.DataFrame([dict(crop_id=c, label=l, status="used", labels=l, split="test", **meta) for c, l in (("b1", "PB"), ("b2", "DC"))]
                 ).to_csv(s2 / "test" / "part_b" / "labels.csv", index=False)
    good = pd.DataFrame({"label_id": ["S7-1", "S7-2", "S7-3", "S7-4"], "label": ["", "LC", "LC", ""], "comment": "",
                         "label_before": ["LC", "OTHERS", "PB", "DC"], "comment_before": ""})
    old, sl.V2 = sl.V2, root

    def refused():
        try:
            sl.review("batch7")
        except SystemExit:
            return True
        return False
    try:
        good.drop(index=3).to_csv(pkg / "labels_A_review.csv", index=False)               # a Part B patch missing from the sheet
        assert refused()
        good.assign(label_before=["LC", "OTHERS", "LC", "DC"]).to_csv(pkg / "labels_A_review.csv", index=False)
        assert refused()                                                                  # a Part B earlier label altered
        good.to_csv(pkg / "labels_A_review.csv", index=False)
        (s2 / "test" / "part_b" / "labels_a16.csv").write_text("x\n")                     # one output exists: nothing written
        assert refused() and not (s2 / "batch7" / "labels_a16.csv").exists()
        (s2 / "test" / "part_b" / "labels_a16.csv").unlink()
        sl.review("batch7")
    finally:
        sl.V2 = old
    tr = pd.read_csv(s2 / "batch7" / "labels_a16.csv").set_index("crop_id")
    te = pd.read_csv(s2 / "test" / "part_b" / "labels_a16.csv").set_index("crop_id")
    assert tr.label.to_dict() == {"t1": "LC", "t2": "LC"} and set(tr.split) == {"train"}
    assert te.label.to_dict() == {"b1": "LC", "b2": "DC"} and set(te.split) == {"test"}
    jt = json.loads((s2 / "test" / "part_b" / "review_a16.json").read_text())
    assert (jt["saved"], jt["changed"], jt["kept"]) == (1, 1, 1) and "earlier_to_saved" not in jt     # no classes for test labels
    assert "earlier_to_saved" in json.loads((s2 / "batch7" / "review_a16.json").read_text())
    assert pd.read_csv(s2 / "test" / "part_b" / "labels.csv").set_index("crop_id").label.to_dict() == {"b1": "PB", "b2": "DC"}


def test_b17_rules():
    """A16 training file (real labels, nothing written): the pre-review b17 passes the checks; a changed batch-1 label, a test
    photo, a set-aside split or a photo in two splits is refused."""
    import make_stage2_b17 as b
    b16 = pd.read_csv(b.S2 / "b16" / "labels_consensus.csv")
    df = b.combined(b.PRE_REVIEW)
    ch = b.check(df, b16)
    assert (ch.split_b16 == "holdout").sum() == 357 and set(ch.loc[ch.label_changed, "batch"]) <= {"batch2"}
    i1 = df.index[(df.batch == "batch1") & (df.label == "LC")][0]
    i7 = df.index[df.batch == "batch7"][0]
    tp = sorted(b.test_photos())[0]
    bad = [df.assign(label=df.label.where(df.index != i1, "PB")),
           df.assign(image=df.image.where(df.index != i7, tp)),
           df.assign(split=df.split.where(df.index != i1, "holdout")),
           df.assign(split=df.split.where(df.index != df.index[(df.batch == "batch7")][1], "val")),
           df.drop(index=i7),                                                             # batch 7 short of its 848 patches
           df.assign(label=df.label.where(~((df.batch == "batch2") & df.crop_id.isin(ch.loc[ch.label_changed, "crop_id"])), "OTHERS"))]
    for d in bad:
        try:
            b.check(d, b16)
        except AssertionError:
            continue
        raise AssertionError("b17 check accepted a broken file")


if __name__ == "__main__":
    tests = [test_kappa, test_quadrat_splits_pool_wide, test_status_rules, test_single_labeller_and_repeats, test_batch7_split,
             test_trainer_refuses_test_labels, test_results_lock, test_test_runner_views_and_parts, test_test_runner_evaluate,
             test_test_runner_checkpoints,
             test_exif_kept_per_crop, test_task_frame, test_metrics, test_letterbox,
             test_sheet_with_app_columns, test_webapp_manifest, test_webapp_collect, test_review_a16, test_review_batch7_parts,
             test_b17_rules]
    for t in tests:
        t()
        print("ok  ", t.__name__)
    print(f"{len(tests)} tests passed")
