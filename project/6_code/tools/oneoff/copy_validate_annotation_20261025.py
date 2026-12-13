"""Copy Matthew's batch 3-6 crops (plain crops, not the red-box pictures) into the shared Drive folder Validate_Annotation,
one subfolder per class (LC/PB/DC/DCA). OTHERS has no folder and is not copied. Rai's request, 2026-10-25.

Labels: data/stage2-crops/batchN/labels.csv (A8 files, V2-0100/0101), cross-checked against Matthew's sheet
(data/Stage2-Labelling/Batch-N/labels_A.csv) joined with its key (Batch-3: key_private.csv; batch 4-6: batchN_key.csv).
The 60 batch-3 repeats are batch 1/2 crops; they are only reported (where they already sit in Drive), never copied.
Never overwrites; existing T-* files (Stage 2 test pictures) are not opened or listed.

  dry run: & $env:THESIS_PY ops/tools/oneoff/copy_validate_annotation_20261025.py
  copy   : & $env:THESIS_PY ops/tools/oneoff/copy_validate_annotation_20261025.py --apply
"""
import argparse, collections, hashlib, json, shutil
from pathlib import Path
import pandas as pd

R = Path(__file__).resolve().parents[3]
C = R / "data" / "stage2-crops"
L = R / "data" / "Stage2-Labelling"
D = Path(r"G:\My Drive\Thesis-File-Sharing\Validate_Annotation")
OUT = R / "ops" / "reports" / "validate_annotation_20261025"
FOLDERS = {"LC": "Living Coral (LC)", "PB": "Partially Bleached (PB)", "DC": "Dead Coral (DC)", "DCA": "Dead Coral with Algae (DCA)"}


def md5(p):
    return hashlib.md5(p.read_bytes()).hexdigest()


def sheet_labels(n):
    """crop_id -> label straight from Matthew's sheet and the package key (independent of labels.csv)."""
    lab = pd.read_csv(L / f"Batch-{n}" / "labels_A.csv", dtype=str)
    assert set(lab["labeller_name"].str.strip()) == {"Matthew"}, f"batch{n}: labeller_name not only Matthew"
    assert not lab["label_id"].duplicated().any(), f"batch{n}: duplicate label_id"
    if n == 3:  # batchN_key.csv of batch 3 is stale (V2-0101); the package key is the right one
        key = pd.read_csv(L / "Batch-3" / "key_private.csv", dtype=str)
        key = key[key["kind"] == "new"]
    else:
        key = pd.read_csv(C / f"batch{n}" / f"batch{n}_key.csv", dtype=str)
    m = key[["label_id", "crop_id"]].merge(lab[["label_id", "label"]], on="label_id", how="left", validate="one_to_one")
    assert m["label"].notna().all(), f"batch{n}: key rows without a label"
    return m.set_index("crop_id")["label"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    for name in FOLDERS.values():
        assert (D / name).is_dir(), f"missing Drive folder {name}"

    where = collections.defaultdict(list)  # crop stem -> class folders it already sits in (T-* skipped)
    for cls, name in FOLDERS.items():
        for p in (D / name).iterdir():
            if p.is_file() and p.name != "desktop.ini" and not p.name.startswith("T-"):
                where[p.stem].append(cls)

    rows, summary = [], {}
    for n in [3, 4, 5, 6]:
        b = f"batch{n}"
        lab = pd.read_csv(C / b / "labels.csv", dtype=str)
        assert len(lab) == 1000 and not lab["crop_id"].duplicated().any(), f"{b}: labels.csv not 1,000 unique crops"
        sheet = sheet_labels(n)
        assert set(sheet.index) == set(lab["crop_id"]), f"{b}: sheet/key crops differ from labels.csv"
        diff = int((lab.set_index("crop_id")["label"] != sheet.reindex(lab["crop_id"]).values).sum())
        assert diff == 0, f"{b}: {diff} labels differ between labels.csv and the sheet"
        cnt = collections.Counter()
        for crop_id, label in zip(lab["crop_id"], lab["label"]):
            if label not in FOLDERS:
                cnt[f"skip_{label}"] += 1
                rows.append(dict(batch=b, crop_id=crop_id, label=label, action=f"skip_{label}", dst=""))
                continue
            src = C / b / "crops" / f"{crop_id}.jpg"
            assert src.is_file(), f"missing crop {src}"
            dst = D / FOLDERS[label] / src.name
            other = [c for c in where.get(crop_id, []) if c != label]
            if other:
                action = "conflict_in_other_folder:" + "+".join(other)
            elif dst.exists():
                action = "already_present" if md5(dst) == md5(src) else "conflict_different_bytes"
            elif a.apply:
                shutil.copy2(src, dst)
                assert md5(dst) == md5(src), f"copy mismatch {dst}"
                action = "copied"
            else:
                action = "would_copy"
            cnt[action] += 1
            cnt[f"{label}_{'present' if action in ('copied', 'would_copy', 'already_present') else 'not_placed'}"] += 1
            rows.append(dict(batch=b, crop_id=crop_id, label=label, action=action, dst=str(dst)))
        summary[b] = dict(sorted(cnt.items()))

    rep = pd.read_csv(C / "batch3" / "repeats.csv", dtype=str)
    rc = collections.Counter()
    for crop_id, newer in zip(rep["crop_id"], rep["newer"]):
        here = where.get(crop_id, [])
        rc["newer_OTHERS" if newer not in FOLDERS else
           "in_newer_label_folder" if here == [newer] else
           "not_in_drive" if not here else "in_other_folder"] += 1
    summary["batch3_repeats_report_only"] = dict(sorted(rc.items()))

    if a.apply:
        OUT.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(rows).to_csv(OUT / "manifest.csv", index=False)
        (OUT / "summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
