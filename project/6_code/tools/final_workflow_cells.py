"""final_workflow_cells.py -- the code cells of notebooks/final_workflow/ where they differ from process_texts.py (Rai, 2026-12-13, V2-0497):
only the workflow that was used. Earlier detectors, the choice between detectors, selection code that is not run, and checks against
earlier settings are left out. Every comparison is with the final models. build_process_notebooks.py calls final_specs()."""
from __future__ import annotations

import copy

FINAL_RUNS = ["d4741280c7", "1c09c8c53f", "8e2a325430"]                        # the three detectors of the combined detector
EXTRA_RECORDS = [
    *[(f"ops/results/runs/{r}.json", f"results/runs/{r}.json") for r in FINAL_RUNS],
    *[(f"runs/detector/{r}/results.csv", f"results/detector_runs/{r}/results.csv") for r in FINAL_RUNS],
    *[(f"ops/results/rehearsal_det_val30_a8/{r}_whole.preds.json", f"results/det_val30_cpu/{r}_whole.preds.json") for r in FINAL_RUNS],
]
MD = ("md", "text in final_workflow_texts.py")

SETS_CHECK = r'''
def same_list(new_dir, old_dir):
    new, old = pd.read_csv(new_dir / "manifest.csv"), pd.read_csv(old_dir / "manifest.csv")
    if list(new.path) != list(old.path):
        return False
    for path, h_new, h_old in zip(new.path, new.sha256, old.sha256):
        f = (new_dir / path).resolve()
        if h_new == h_old or (f.name == "manifest.csv" and same_list(f.parent, (old_dir / path).resolve().parent)):
            continue
        if not (f.is_file() and windows_sha256(f) == h_old):
            return False
    return True


SETS = ("detector-armC", "detector-armD", "detector-armE", "detector-armE3x")
display(pd.concat([compare(DATA / f, ROOT / "data" / f) for f in SETS]))
print("file lists equivalent to the originals:", {f: same_list(DATA / f, ROOT / "data" / f) for f in SETS})
rows = []
for name, what in (("detector-armC", "set C, first 50 images"), ("detector-armD", "set D, second 50 images"),
                   ("detector-armE", "set E, third 50 images")):
    b = pd.read_csv(DATA / name / "boxes_log.csv")
    for boxer, g in b.groupby("boxer"):
        rows.append({"images": what, "boxed by": boxer, "images boxed": len(g), "colony boxes": int(g.n_boxes.sum()),
                     "images with no colony": int((g.n_boxes == 0).sum())})
display(pd.DataFrame(rows))
print((OUT_3X / "data.yaml").read_text(encoding="utf-8"))
'''

TRAIN_TABLE = r'''
rows, comp = [], []
for n, s in zip(new, fin["detectors"]):
    o = json.loads((RECORDS / "results" / "runs" / f"{s['run_id']}.json").read_text(encoding="utf-8"))
    rows.append({"seed": n["seed"], "new run": n["run_id"], "original run": s["run_id"], "training list": n["data_yaml"],
                 "epochs run (original)": f"{n['epochs_run']} ({o['epochs_run']})",
                 "best epoch (original)": f"{n['best_epoch']} ({o['best_epoch']})",
                 "recall": round(n["val_recall"], 4), "original recall": round(o["val_recall"], 4),
                 "mAP50": round(n["val_mAP50"], 4), "original mAP50": round(o["val_mAP50"], 4),
                 "training minutes": round((n.get("train_seconds") or n["wall_seconds"]) / 60), "GPU": n["versions"].get("gpu", "none")})
    comp += [{"step": "07", "measure": f"detector seed {s['seed']}: mAP50 on the Roboflow validation split",
              "original": round(o["val_mAP50"], 4), "new": round(n["val_mAP50"], 4)},
             {"step": "07", "measure": f"detector seed {s['seed']}: recall on the Roboflow validation split",
              "original": round(o["val_recall"], 4), "new": round(n["val_recall"], 4)}]
(REPRO / "comparison.json").write_text(json.dumps(comp, indent=1), encoding="utf-8")
pd.DataFrame(rows)
'''

TRAIN_CURVES = r'''
fig, ax = plt.subplots(figsize=(7.5, 3.6))
for n, s, color in zip(new, fin["detectors"], SERIES):
    for path, style, who in ((REPRO / "runs" / "detector" / n["run_id"] / "results.csv", "-", "new"),
                             (RECORDS / "results" / "detector_runs" / s["run_id"] / "results.csv", "--", "original")):
        r = pd.read_csv(path)
        r.columns = [c.strip() for c in r.columns]
        ax.plot(r["epoch"], r["metrics/mAP50(B)"], style, color=color, marker="o" if who == "new" else None, markersize=2,
                label=f"seed {s['seed']}, {who}")
ax.set_xlabel("epoch")
ax.set_ylabel("mAP50, Roboflow validation split")
ax.legend(fontsize=7)
plt.tight_layout()
'''

PREDICT = r'''
fin = json.loads((RECORDS / "configs" / "final_detector_e3x_combined.json").read_text(encoding="utf-8"))
recs = {r["seed"]: r for r in (json.loads(p.read_text(encoding="utf-8"))
                               for p in sorted(need(OUT_ROOT / "07_detector_training" / "results" / "runs", "07").glob("*.json")))
        if r.get("status") == "done"}
gt = load_gt(PKG / "eval" / "det_val30_gt.json")
if QUICK_CHECK:
    keep = [k for names in gt["parts"].values() for k in names[:2]]
    gt = {**gt, "parts": {p: names[:2] for p, names in gt["parts"].items()}, "images": {k: gt["images"][k] for k in keep}}
    print("QUICK CHECK: 4 of the 30 images; the numbers below mean nothing")
fresh(REPRO)
new_preds, original_preds, rows = [], [], []
for s in fin["detectors"]:
    if s["seed"] not in recs:
        raise SystemExit(f"no finished run for seed {s['seed']}: run notebook 07 of this set first")
    n = recs[s["seed"]]
    new_preds.append(predict_files(str(ROOT / n["best_weights"]), gt, fin["inference"]["mode"], fin["inference"]["imgsz"], "cpu",
                                   REPRO / f"{n['run_id']}_whole.preds.json"))
    original_preds.append(json.loads((RECORDS / "results" / "det_val30_cpu" / f"{s['run_id']}_whole.preds.json").read_text(encoding="utf-8")))
    rows.append({"seed": s["seed"], "new run": n["run_id"], "original run": s["run_id"], "images": len(gt["images"]),
                 "boxes found by the new detector": sum(len(new_preds[-1]["images"][k]["conf"]) for k in gt["images"]),
                 "boxes found by the original detector": sum(len(original_preds[-1]["images"][k]["conf"]) for k in gt["images"])})
pd.DataFrame(rows)
'''

COMBINE = r'''
rule = fin["combine"]
original, made = [threshold_and_loo(combine_all(p, gt["images"], rule["box_iou"], rule["min_detectors"]), gt, fin["threshold_floor"])
                  for p in (original_preds, new_preds)]
print("the original predictions give the final threshold again:",
      "(not checked in the quick check)" if QUICK_CHECK else abs(original["threshold"] - fin["threshold"]) < 1e-9)
setup = {"_status": "Made by notebook 08 of final_workflow: the three detectors of notebook 07 combined, with the threshold set on the 30 "
                    "validation images.",
         "detectors": [{"run_id": recs[s["seed"]]["run_id"], "seed": s["seed"], "weights": recs[s["seed"]]["best_weights"],
                        "weights_sha256": file_sha256(ROOT / recs[s["seed"]]["best_weights"])} for s in fin["detectors"]],
         **{k: fin[k] for k in ("inference", "combine", "threshold_floor", "threshold_rule")},
         "threshold": made["threshold"], "det_val30": made}
(REPRO / "final_detector_e3x_combined_new.json").write_text(json.dumps(setup, indent=1), encoding="utf-8")
comp = [{"step": "08", "measure": "combined detector: threshold", "original": original["threshold"], "new": made["threshold"]}]
for key, how in (("pooled_RPF1", "threshold set on all 30 images"), ("leave_one_photo_out_RPF1", "each image scored with a threshold set on the others")):
    comp += [{"step": "08", "measure": f"combined detector: {name} ({how})", "original": original[key][i], "new": made[key][i]}
             for i, name in enumerate(("recall", "precision", "F1-score"))]
(REPRO / "comparison.json").write_text(json.dumps(comp, indent=1), encoding="utf-8")
pd.DataFrame(comp).drop(columns="step")
'''

WHERE_FROM = r'''
b20 = pd.read_csv(ROOT / "data" / "stage2-crops" / "b20" / "labels_consensus.csv")
used = b20[b20.status == "used"]
pm = pd.read_csv(LIB / "path_map.csv")
pm["quadrat_key"] = pm.station + "|" + pm.transect + "|" + pm.quadrat.astype(str)
on_list = set(pm.loc[pm.source_relpath.map(norm).isin(set(pd.read_csv(EXCLUDED)["processed_relpath"].map(norm))), "new_relpath"])
sel = pd.read_csv(PKG / "selection.csv")
fb = pd.read_csv(ROOT / "data" / "For_Boxing" / "selection.csv")
where = used.image.isin(set(pool.new_relpath)).map({True: "in the pool", False: "outside the pool"}).rename("patches")
display(pd.crosstab(used.batch, where, margins=True, margins_name="total"))
roles = {"detector validation images": set(sel.loc[sel.det_split == "det_val", "v2_relpath"]) | set(fb.loc[fb.split == "val", "new_relpath"]),
         "detector test images (the first 20)": set(sel.loc[sel.det_split == "det_test", "v2_relpath"]),
         "detector test images (the later 10)": set(fb.loc[fb.split == "test", "new_relpath"]),
         "Stage 2 test images outside the detector's set": set(pd.read_csv(ROOT / "data" / "stage2-crops" / "a10_test_photos.csv").image)}
display(pd.DataFrame([{"images": name, "used in Stage 2 training": used.loc[(used.split == "train") & used.image.isin(v), "image"].nunique(),
                       "used in Stage 2 validation": used.loc[(used.split == "val") & used.image.isin(v), "image"].nunique()}
                      for name, v in roles.items()]))
both = used.groupby("quadrat_key").split.nunique()
print(f"images with patches in both splits: {int((used.groupby('image').split.nunique() > 1).sum())}; "
      f"quadrats with patches in both splits: {int((both > 1).sum())} of {len(both)}")
'''

BOTH_STAGES = r'''
b20 = pd.read_csv(ROOT / "data" / "stage2-crops" / "b20" / "labels_consensus.csv")
images = set(b20.loc[b20.status == "used", "image"])
sel = pd.read_csv(ROOT / "data" / "Detector-Boxing" / "selection.csv")
second = pd.read_csv(ROOT / "data" / "Detector-Boxing" / "Box-Training-2" / "selection2.csv")
third = pd.read_csv(ROOT / "data" / "For_Boxing" / "selection.csv")
detector_train = set(sel.loc[sel.det_split == "det_train", "v2_relpath"]) | set(second.new_relpath) | set(third.loc[third.split == "train", "new_relpath"])
stage2_test = set(sel.loc[sel.det_split == "det_test", "v2_relpath"]) | set(pd.read_csv(ROOT / "data" / "stage2-crops" / "a10_test_photos.csv").image)
print(f"images with patches in the training file: {len(images)}; also used to train the detector: {len(images & detector_train)}; "
      f"Stage 2 test images: {len(images & stage2_test)}")
print("Stage 2 test images among the detector's training images:", len(stage2_test & detector_train))
'''

SHEETS = r'''
fresh(REPRO)
for n in range(1, 7):
    for rel in (f"data/stage2-crops/batch{n}/crops.csv", f"data/stage2-crops/batch{n}/batch{n}_key.csv"):
        copy_in(rel, REPRO)
    for f in sorted((ROOT / "data" / "Stage2-Labelling" / f"Batch-{n}").glob("*.csv")):
        copy_in(f.relative_to(ROOT).as_posix(), REPRO)
for f in ("labels.csv", "labels_a16.csv", "review_a16.json"):
    copy_in(f"data/stage2-crops/batch7/{f}", REPRO)
V2 = REPRO
single("batch3", REPRO / "data/Stage2-Labelling/Batch-3/key_private.csv")
for n in (4, 5, 6):
    single(f"batch{n}")
updates = REPRO / "data/stage2-crops/batch3/repeats.csv"
batch("batch1", "A", updates, "_a8")
batch("batch2", "B", updates, "_a8")
batch("batch2", "A", updates, "_a8")
for n in (4, 5, 6):
    review(f"batch{n}")
'''

COMPARE_LABELS = r'''
orig = ROOT / "data" / "stage2-crops"
made = [f"batch{n}/{f}" for n in (3, 4, 5, 6) for f in ("labels.csv", "splits.csv")] + ["batch3/repeats.csv",
        "batch1/labels_refA_a8.csv", "batch2/labels_refB_a8.csv", "batch2/labels_refA_a8.csv"]
made += [f"batch{n}/{f}" for n in (4, 5, 6) for f in ("labels_a16.csv", "review_a16.json")]
made += [f"{b}/{p.name}" for b in ("b16", "b17") for p in sorted((S2 / b).glob("*.csv"))]
display(pd.concat([compare(S2 / f, orig / f) for f in made]).reset_index(drop=True))
'''

LABEL_NUMBERS = r'''
rows = []
for n in (4, 5, 6, 7):
    r = json.loads((S2 / f"batch{n}" / "review_a16.json").read_text(encoding="utf-8"))
    rows.append({"batch": n if n < 7 else "7 (training part)", "patches": r["n"], "labels changed": r["changed"], "labels kept": r["n"] - r["changed"]})
display(pd.DataFrame(rows))
rows = []
for n in (1, 2):
    a = json.loads((ROOT / "data" / "stage2-crops" / f"batch{n}" / "agreement.json").read_text(encoding="utf-8"))
    rows.append({"batch": n, "patches labeled by both": a["n"], "same label": round(a["raw_agreement"], 3),
                 "kappa, all codes": round(a["kappa_6"], 3), "kappa, health classes": round(a["kappa_health"], 3)})
pd.DataFrame(rows)
'''


def sub(text: str, *pairs) -> str:
    for a, b in pairs:
        if a not in text:
            raise SystemExit(f"final_workflow_cells.py: text to replace not found: {a[:80]!r}")
        text = text.replace(a, b)
    return text


def one(items, start):
    """The single code item of process_texts.py whose code holds this text."""
    got = [it for it in items if it[0] == "code" and start in it[1]]
    if len(got) != 1:
        raise SystemExit(f"final_workflow_cells.py: {len(got)} code cells hold {start!r}")
    return got[0][1]


def code(text):
    return ("code", text)


def slc(rel, names, *exclude):
    return ("slice", rel, names, MD[1], *exclude)


def final_specs(specs: list[dict]) -> list[dict]:
    by = {s["file"][:2]: copy.copy(s) for s in specs}
    it = {k: list(s["items"]) for k, s in by.items()}
    setup = {k: next(x for x in v if x[0] == "setup") for k, v in it.items()}

    it["05"] = [code(x[1].replace('"final_detector.json"', '"final_detector_e3x_combined.json"')) if x[0] == "code" else x for x in it["05"]]
    it["06"] = [code(SETS_CHECK) if x[0] == "code" and "def same_list" in x[1] else x for x in it["06"]]

    old = it["07"]
    start = sub(one(old, "data_yaml = ROOT"), ('"final_detector.json"', '"final_detector_e3x_combined.json"'))
    run = sub(one(old, "new = [train_one("), ('fin["seeds"]', 'fin["detectors"]'))
    it["07"] = [MD, setup["07"], next(x for x in old if x[0] == "slice"), MD, code(start), code(run), MD, code(TRAIN_TABLE), MD, code(TRAIN_CURVES)]

    it["08"] = [MD, setup["08"], slc("ops/tools/eval_coralnet.py", ["load_gt"]), slc("ops/tools/eval_coralnet.py", ["predict"]),
                slc("ops/tools/detector_a8.py", ["predict_files"]), MD, code(PREDICT),
                slc("ops/tools/eval_coralnet.py", ["per_image_records"]),
                slc("ops/tools/combined_detector.py", ["combine_all", "threshold_and_loo"]), MD, code(COMBINE)]

    it["09"] = [code(WHERE_FROM) if x[0] == "code" and "b16 = pd.read_csv" in x[1] else x for x in it["09"]]

    cut = sub(one(it["10"], "BATCHES = {"), ("range(1, 7)", "range(1, 10)"),
              ("fresh(REPRO / \"patches\")", "LIB = ROOT / \"data\" / \"Coralnet\"\nfresh(REPRO)"))
    it["10"] = [MD, setup["10"], slc("ops/tools/make_stage2_crops.py", ["crop_box"]),
                slc("ops/tools/make_stage2_batch.py", ["save_crop_and_view"]), MD, code(cut), MD, code(BOTH_STAGES)]
    by["10"]["imports"] = []

    old = it["11"]
    s = [x for x in old if x[0] == "slice"]
    it["11"] = [MD, setup["11"], s[0], s[1], MD, code(SHEETS), s[2], code(one(old, 'OUT = S2 / "b16"')), s[3], code(one(old, 'OUT = S2 / "b17"')),
                MD, code(COMPARE_LABELS), MD, code(LABEL_NUMBERS), s[4], code(one(old, "made = label_chain(")), MD,
                code(one(old, "rev = review_table()"))]

    it["12"] = [code(sub(x[1], ("v2_untrained_12", "v2_final_12"), ("A20 schema: boxes.csv = these", "patch table: boxes.csv lists these"),
                         ("   # V2-0339 (Rai)", ""), (" (Codex A20 check)", ""), ("Codex A20 check: the", "the"),
                         ("   # Codex A20 layout: data/a20/<mode>/labels.csv", ""), ("the frozen setup", "the final setup"),
                         ('"frozen run"', '"original run"'), ('"frozen":', '"patches in the original run":'), ("(frozen)", "(original)"),
                         ('"frozen score"', '"original score"'), ('lab = pd.read_csv(A20 / "labels_source.csv")\n',
                          'lab = pd.read_csv(A20 / "labels_source.csv")\n'
                          'assert lab.equals(pd.read_csv(src)), "the labels differ from those of notebook 11"\n')))
                if x[0] == "code" and "OUTLINE = dict(" in x[1] else
                (code(sub(x[1], (", frozen", ", original"))) if x[0] == "code" and "history.csv" in x[1] and "OUTLINE" not in x[1] else x)
                for x in it["12"]]
    it["13"] = [code(sub(x[1], ("frozen(", "original("), ("the frozen outputs do not give the frozen threshold", "the original outputs do not give the final threshold"),
                         ("frozen {len", "original {len"), ("frozen Gray (final_stage2_gray_b20.json)", "original models"), ("new Gray (this set)", "new models"),
                         ("new seed {task_seed} alone (8 versions)", "new models, seed {task_seed} alone"),
                         (" Not the frozen Stage 2 \"\n                        \"(notebooks/records/configs/final_stage2_gray_b20.json); never scored on a test.", ""),
                         ("           # the outline cleaning notebook 12 trained with (V2-0339)", ""),
                         ("coral patches thrown away", "coral patches labeled OTHERS"), ("Stage 2 Gray: ", "Stage 2: ")))
                if x[0] == "code" and "setup_new = {" in x[1] else x for x in it["13"]]
    it["14"] = [code(sub(x[1], (" colonies found by E3x combined of this set ({n_boxes[photo]} by the original detector, D3x seed 0)", " colonies found")))
                if x[0] == "code" and "CombinedDetector(det_file)" in x[1] else x for x in it["14"]]
    for k, s in by.items():
        s["items"] = it[k]
    return [by[s["file"][:2]] for s in specs]
