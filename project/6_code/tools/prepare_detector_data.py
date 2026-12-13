"""
prepare_detector_data.py -- build the single-class YOLO detector dataset of Pipeline-V2 from the downloaded Roboflow exports
(Coral Quadrat 2 + Coral Quadrat MD).

Steps (rules in configs/datasets.json; every count goes to the report):
  1. Read each export (data.yaml class names, images, YOLO labels). Class ids are mapped BY NAME, never by number, and an
     unexpected class name stops the script (the XD38M lesson). Polygon labels are converted to their bounding box.
  2. Boxes: drop the mushroom class (out of scope); drop whole-frame boxes (w and h > 0.85: a habitat, not a colony); clip
     coordinates within 0.001 of the frame, drop boxes further out or of zero size; every kept box becomes class 0 'coral'.
     Images left without boxes stay as negative examples.
  3. Copies (the same picture): same original file stem within a dataset (Roboflow augmentation), same stem across datasets
     when the images also look alike, identical bytes, or dHash distance <= copy_dhash_max. ONE copy is kept: preferably from
     an upstream valid/test split (never augmented by Roboflow), then by dataset_priority.
  4. Groups: copies and near-duplicates under flips/rotations (dHash <= group_dhash_max) form a group. A group always goes to
     one split. Split 80/10/10 by group, seeded, stratified by source dataset.
  5. CoralNet leak check: any image resembling a CoralNet test-cohort image or a Detector-Boxing image is excluded and listed.
  6. Integrity asserts, then (only with --apply) write data/detector/{images,labels}/{train,val,test}, data.yaml (no 'path'
     key, so it resolves next to itself on any drive letter), manifest.csv, report.json, report.md.

Usage:
  & $env:THESIS_PY Pipeline-V2\\ops\\tools\\prepare_detector_data.py           # dry run: report only, writes nothing
  & $env:THESIS_PY Pipeline-V2\\ops\\tools\\prepare_detector_data.py --apply   # writes data/detector (refuses to overwrite)
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v2common as vc  # noqa: E402

EPS = 1e-3
UPSTREAM_SPLITS = {"train": "train", "valid": "valid", "val": "valid", "test": "test"}


# ----------------------------------------------------------------------------------------------------------- reading
def find_exports(cfg: dict, raw: Path) -> list[tuple[dict, Path, dict]]:
    out = []
    for ds in cfg["datasets"]:
        vdirs = sorted(p for p in (raw / ds["name"]).iterdir() if (p / "download_info.json").exists()) if (raw / ds["name"]).exists() else []
        if ds.get("download"):                                    # folder chosen in datasets.json, e.g. "fork-v1"
            vdirs = [p for p in vdirs if p.name == ds["download"]]
        elif ds.get("version") is not None:
            vdirs = [p for p in vdirs if p.name == f"v{ds['version']}"]
        if not vdirs:
            raise SystemExit(f"no download found for {ds['name']} in {raw / ds['name']} (run download_roboflow.py)")
        if len(vdirs) > 1:
            raise SystemExit(f"{ds['name']}: several versions downloaded {[p.name for p in vdirs]}; set 'version' in datasets.json")
        info = json.loads((vdirs[0] / "download_info.json").read_text(encoding="utf-8"))
        yamls = sorted((vdirs[0] / "export").rglob("data.yaml"))
        if len(yamls) != 1:
            raise SystemExit(f"{ds['name']}: expected one data.yaml in the export, found {len(yamls)}")
        out.append((ds, yamls[0].parent, info))
    return out


def parse_label_line(line: str):
    """-> (class_id, x1, y1, x2, y2) normalized, kind ('box'|'polygon'), or None if malformed."""
    t = line.split()
    if not t:
        return None
    try:
        cid = int(float(t[0]))
        v = [float(x) for x in t[1:]]
    except ValueError:
        return None
    if len(v) == 4:
        cx, cy, w, h = v
        return cid, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, "box"
    if len(v) >= 6 and len(v) % 2 == 0:
        xs, ys = v[0::2], v[1::2]
        return cid, min(xs), min(ys), max(xs), max(ys), "polygon"
    return None


def read_export(ds: dict, root: Path, cfg: dict, stats: Counter) -> list[dict]:
    meta = yaml.safe_load((root / "data.yaml").read_text(encoding="utf-8"))
    names = meta["names"]
    names = {int(k): v for k, v in names.items()} if isinstance(names, dict) else dict(enumerate(names))
    names = {k: vc.norm_class(v) for k, v in names.items()}
    expected = set(cfg["expected_classes"])
    unknown = sorted(set(names.values()) - expected)
    if unknown:
        raise SystemExit(f"{ds['name']}: class names not in expected_classes: {unknown}. Check them, then update datasets.json.")
    recs = []
    for sd in sorted(p for p in root.iterdir() if p.is_dir() and p.name.lower() in UPSTREAM_SPLITS):
        imgs = sorted(p for p in (sd / "images").glob("*") if p.suffix.lower() in vc.IMG_EXT)
        for ip in imgs:
            lp = sd / "labels" / (ip.stem + ".txt")
            boxes = []
            if not lp.exists():
                stats[f"{ds['name']}|label_file_missing"] += 1
            else:
                for line in lp.read_text(encoding="utf-8").splitlines():
                    if not line.strip():
                        continue
                    r = parse_label_line(line)
                    if r is None:
                        stats[f"{ds['name']}|malformed_line"] += 1
                        continue
                    cid, x1, y1, x2, y2, kind = r
                    if cid not in names:
                        raise SystemExit(f"{lp}: class id {cid} not in data.yaml names")
                    stats[f"{ds['name']}|{kind}"] += 1
                    boxes.append([names[cid], x1, y1, x2, y2])
            with Image.open(ip) as im:
                w, h = im.size
            recs.append(dict(dataset=ds["name"], short=ds["short"], upstream_split=UPSTREAM_SPLITS[sd.name.lower()],
                             path=ip, file=ip.name, stem=vc.original_stem(ip.name), width=w, height=h, raw_boxes=boxes))
    return recs


# ----------------------------------------------------------------------------------------------------------- boxes
def clean_boxes(rec: dict, cfg: dict, stats: Counter) -> None:
    drop = {vc.norm_class(c) for c in cfg["drop_classes"]}
    wf = cfg["remove_whole_frame_boxes"]
    out, c = [], Counter()
    for name, x1, y1, x2, y2 in rec["raw_boxes"]:
        c[f"class|{name}"] += 1
        if name in drop:
            c["dropped_class"] += 1
            continue
        if min(x1, y1) < -EPS or max(x2, y2) > 1 + EPS:
            c["dropped_out_of_range"] += 1
            continue
        nx1, ny1, nx2, ny2 = (min(max(v, 0.0), 1.0) for v in (x1, y1, x2, y2))
        if (nx1, ny1, nx2, ny2) != (x1, y1, x2, y2):
            c["clipped"] += 1
        bw, bh = nx2 - nx1, ny2 - ny1
        if bw <= 0 or bh <= 0:
            c["dropped_zero_size"] += 1
            continue
        if wf["enabled"] and bw > wf["min_w"] and bh > wf["min_h"]:
            c["dropped_whole_frame"] += 1
            continue
        out.append((nx1, ny1, nx2, ny2))
    rec["boxes"] = out
    rec["box_counts"] = dict(c)
    for k, v in c.items():
        stats[f"{rec['dataset']}|{k}"] += v


# ----------------------------------------------------------------------------------------------------------- dedup + split
def link_copies_and_groups(recs: list[dict], cfg: dict) -> tuple[list[int], list[int], dict]:
    n = len(recs)
    H = np.array([r["hashes"] for r in recs], dtype=np.uint64)          # (n, 8)
    d_id = vc.hamming_matrix(H[:, 0], H[:, 0])
    d_di = vc.min_dihedral_distance(H[:, 0], H)
    d_di = np.minimum(d_di, d_di.T)
    cmax, gmax = cfg["dedup"]["copy_dhash_max"], cfg["dedup"]["group_dhash_max"]
    uf_c = vc.UnionFind(n)
    info = Counter()
    by_stem: dict[str, list[int]] = {}
    for i, r in enumerate(recs):
        by_stem.setdefault(r["stem"], []).append(i)
    for idx in by_stem.values():
        for a in idx:
            for b in idx:
                if a >= b:
                    continue
                same_ds = recs[a]["dataset"] == recs[b]["dataset"]
                if same_ds or d_di[a, b] <= gmax:
                    uf_c.union(a, b)
                    info["copy_by_stem_same_dataset" if same_ds else "copy_by_stem_cross_dataset"] += 1
                    if same_ds and d_di[a, b] > 20:
                        info["same_stem_but_dissimilar(review)"] += 1
                else:
                    info["same_stem_cross_dataset_NOT_linked(different picture)"] += 1
    sha_first: dict[str, int] = {}
    for i, r in enumerate(recs):
        if r["sha256"] in sha_first:
            uf_c.union(i, sha_first[r["sha256"]])
            info["copy_by_identical_bytes"] += 1
        else:
            sha_first[r["sha256"]] = i
    ii, jj = np.where(np.triu(d_id <= cmax, k=1))
    for a, b in zip(ii, jj):
        if uf_c.find(a) != uf_c.find(b):
            info["copy_by_dhash"] += 1
        uf_c.union(int(a), int(b))
    copy_of = [uf_c.find(i) for i in range(n)]
    uf_g = vc.UnionFind(n)
    for i in range(n):
        uf_g.union(i, copy_of[i])
    ii, jj = np.where(np.triu(d_di <= gmax, k=1))
    for a, b in zip(ii, jj):
        uf_g.union(int(a), int(b))
    group_of = [uf_g.find(i) for i in range(n)]
    return copy_of, group_of, dict(info)


def choose_representatives(recs: list[dict], copy_of: list[int], cfg: dict) -> list[bool]:
    prio = {name: k for k, name in enumerate(cfg["dataset_priority"])}
    best: dict[int, int] = {}
    def rank(i):
        r = recs[i]
        return (0 if r["upstream_split"] in ("valid", "test") else 1, prio.get(r["dataset"], 99), r["dataset"], r["file"])
    for i, c in enumerate(copy_of):
        if c not in best or rank(i) < rank(best[c]):
            best[c] = i
    keep = set(best.values())
    return [i in keep for i in range(len(recs))]


def assign_splits(df: pd.DataFrame, cfg: dict) -> pd.Series:
    """df: kept rows with columns group, dataset. Groups are shuffled (seeded) per stratum (the group's majority dataset)
    and filled into test, then val, then train until each reaches its share of the stratum's images."""
    sp = cfg["split"]
    rng = np.random.default_rng(sp["seed"])
    g = df.groupby("group").agg(n=("group", "size"), dataset=("dataset", lambda s: s.value_counts().index[0]))
    split_of = {}
    for _, gg in g.groupby("dataset"):
        order = rng.permutation(gg.index.to_numpy())
        total = gg["n"].sum()
        targets = [("test", sp["test"] * total), ("val", sp["val"] * total)]
        filled = {"test": 0, "val": 0}
        for grp in order:
            dest = "train"
            for name, tgt in targets:
                if filled[name] < tgt:
                    dest = name
                    filled[name] += gg.at[grp, "n"]
                    break
            split_of[grp] = dest
    return df["group"].map(split_of)


# ----------------------------------------------------------------------------------------------------------- coralnet check
def coralnet_reference_images() -> list[Path]:
    refs = []
    for folder in (*vc.LOOKALIKE_FOLDERS, vc.V2 / "data" / "Detector-Boxing" / "images"):      # + the cropped V2 package (V2-0009)
        if folder.exists():
            refs += [p for p in folder.rglob("*") if p.suffix.lower() in vc.IMG_EXT]
    return refs


# ----------------------------------------------------------------------------------------------------------- main
def build(cfg: dict, raw: Path, ref_images: list[Path] | None = None) -> tuple[pd.DataFrame, dict]:
    stats: Counter = Counter()
    recs = []
    exports = find_exports(cfg, raw)
    for ds, root, _ in exports:
        recs += read_export(ds, root, cfg, stats)
    if not recs:
        raise SystemExit("no images found in the exports")
    for r in recs:
        clean_boxes(r, cfg, stats)
        r["sha256"] = vc.sha256_file(r["path"])
        r["hashes"] = vc.dhashes(r["path"])
    copy_of, group_of, dedup_info = link_copies_and_groups(recs, cfg)
    keep = choose_representatives(recs, copy_of, cfg)

    # CoralNet leak check (on every image, kept or not)
    refs = coralnet_reference_images() if ref_images is None else ref_images
    leak = [False] * len(recs)
    leak_rows = []
    if refs:
        RH = np.array([vc.dhashes(p) for p in refs], dtype=np.uint64)
        H0 = np.array([r["hashes"][0] for r in recs], dtype=np.uint64)
        d = vc.min_dihedral_distance(H0, RH)
        reviewed = set((cfg["coralnet_leak_check"].get("reviewed_not_coralnet") or {}).get("stems", []))
        for i in np.where(d.min(1) <= cfg["coralnet_leak_check"]["dhash_max"])[0]:
            j = int(d[i].argmin())
            ok = recs[i]["stem"] in reviewed          # inspected by eye: a different scene, kept (still listed in the report)
            leak[i] = not ok
            leak_rows.append(dict(dataset=recs[i]["dataset"], file=recs[i]["file"], coralnet_image=str(refs[j]),
                                  distance=int(d[i, j]), reviewed_not_coralnet=ok))
    # a leak excludes the whole group
    leak_groups = {group_of[i] for i, f in enumerate(leak) if f}

    rows = []
    for i, r in enumerate(recs):
        rows.append(dict(dataset=r["dataset"], short=r["short"], upstream_split=r["upstream_split"], file=r["file"],
                         stem=r["stem"], sha256=r["sha256"], width=r["width"], height=r["height"],
                         copy=copy_of[i], group=group_of[i], kept=keep[i] and group_of[i] not in leak_groups,
                         excluded_reason=("coralnet_lookalike" if group_of[i] in leak_groups else
                                          ("" if keep[i] else "copy_of_kept_image")),
                         n_boxes_raw=len(r["raw_boxes"]), n_boxes=len(r["boxes"]),
                         n_dropped_class=r["box_counts"].get("dropped_class", 0),
                         n_dropped_whole_frame=r["box_counts"].get("dropped_whole_frame", 0),
                         boxes=r["boxes"], path=str(r["path"])))
    df = pd.DataFrame(rows)
    kept = df[df["kept"]].copy()
    df.loc[kept.index, "split"] = assign_splits(kept, cfg)
    df["new_name"] = ""
    df.loc[df["kept"], "new_name"] = [f"{s}__{st}__{h[:8]}{Path(f).suffix.lower()}"
                                      for s, st, h, f in df.loc[df["kept"], ["short", "stem", "sha256", "file"]].itertuples(index=False)]
    check(df)
    rep = report(df, stats, dedup_info, leak_rows, exports, cfg)
    return df, rep


def check(df: pd.DataFrame) -> None:
    k = df[df["kept"]]
    assert k["split"].isin(["train", "val", "test"]).all()
    assert (k.groupby("group")["split"].nunique() == 1).all(), "a group spans two splits"
    assert (k.groupby("sha256")["split"].nunique() == 1).all() and k["sha256"].is_unique, "identical bytes kept twice"
    assert (k.groupby("copy").size() == 1).all(), "two copies of one picture kept"
    assert k["new_name"].is_unique
    assert not k["excluded_reason"].eq("coralnet_lookalike").any(), "a CoralNet look-alike was kept"
    assert set(df.loc[df["excluded_reason"].eq("coralnet_lookalike"), "group"]).isdisjoint(k["group"]), "look-alike group kept"
    for bx in k["boxes"]:
        for x1, y1, x2, y2 in bx:
            assert 0 <= x1 < x2 <= 1 and 0 <= y1 < y2 <= 1


def report(df, stats, dedup_info, leak_rows, exports, cfg) -> dict:
    k = df[df["kept"]]
    def box_stats(sub):
        wh = [(x2 - x1, y2 - y1) for bx in sub["boxes"] for x1, y1, x2, y2 in bx]
        if not wh:
            return {}
        a = np.array(wh)
        return dict(n_boxes=len(a), median_w=round(float(np.median(a[:, 0])), 3), median_h=round(float(np.median(a[:, 1])), 3),
                    share_w_below_1pct=round(float((a[:, 0] < 0.01).mean()), 4))
    rep = dict(
        created=datetime.now().isoformat(timespec="seconds"),
        downloads=[dict(dataset=ds["name"], version=info.get("version"), zip_sha256=info.get("zip_sha256"),
                        augmentation=(info.get("version_meta") or {}).get("augmentation")) for ds, _, info in exports],
        images_read=int(len(df)),
        images_by_dataset_and_upstream_split=df.groupby(["dataset", "upstream_split"]).size().to_dict(),
        label_stats=dict(sorted(stats.items())),
        dedup=dedup_info,
        excluded=df.loc[~df["kept"], "excluded_reason"].value_counts().to_dict(),
        coralnet_lookalikes=leak_rows,
        kept_images=int(len(k)),
        kept_by_split=k["split"].value_counts().to_dict(),
        kept_by_split_and_dataset=k.groupby(["split", "dataset"]).size().to_dict(),
        empty_images_by_split=k[k["n_boxes"] == 0]["split"].value_counts().to_dict(),
        boxes_by_split={s: box_stats(k[k["split"] == s]) for s in ("train", "val", "test")},
        groups=dict(n=int(k["group"].nunique()), largest=int(k.groupby("group").size().max())),
        config=cfg,
    )
    rep["images_by_dataset_and_upstream_split"] = {"|".join(map(str, kk)): int(v) for kk, v in rep["images_by_dataset_and_upstream_split"].items()}
    rep["kept_by_split_and_dataset"] = {"|".join(map(str, kk)): int(v) for kk, v in rep["kept_by_split_and_dataset"].items()}
    return rep


def write(df: pd.DataFrame, rep: dict, out: Path, cfg: dict) -> None:
    if out.exists():
        raise SystemExit(f"{out} exists; refusing to overwrite (move or delete it first, and log why)")
    k = df[df["kept"]]
    for s in ("train", "val", "test"):
        (out / "images" / s).mkdir(parents=True)
        (out / "labels" / s).mkdir(parents=True)
    for r in k.itertuples(index=False):
        shutil.copy2(r.path, out / "images" / r.split / r.new_name)
        lines = [f"0 {(x1 + x2) / 2:.6f} {(y1 + y2) / 2:.6f} {x2 - x1:.6f} {y2 - y1:.6f}" for x1, y1, x2, y2 in r.boxes]
        (out / "labels" / r.split / (Path(r.new_name).stem + ".txt")).write_text("\n".join(lines) + ("\n" if lines else ""),
                                                                                 encoding="utf-8")
    # no 'path' key: Ultralytics then resolves train/val/test next to this file, whatever the drive letter
    (out / "data.yaml").write_text(yaml.safe_dump({"train": "images/train", "val": "images/val", "test": "images/test",
                                                   "nc": 1, "names": {0: cfg["target_class"]}}, sort_keys=False), encoding="utf-8")
    man = df.drop(columns=["boxes"]).copy()
    man["path"] = man["path"].map(lambda p: str(Path(p).relative_to(vc.V2)) if Path(p).is_relative_to(vc.V2) else p)
    man.to_csv(out / "manifest.csv", index=False)
    (out / "report.json").write_text(json.dumps(rep, indent=1, default=str), encoding="utf-8")
    (out / "report.md").write_text(report_md(rep), encoding="utf-8")


def report_md(rep: dict) -> str:
    lines = ["# Detector dataset report", "", f"Created {rep['created']} by ops/tools/prepare_detector_data.py", "",
             "| Item | Value |", "|---|---|"]
    for key in ("downloads", "images_read", "images_by_dataset_and_upstream_split", "dedup", "excluded", "kept_images",
                "kept_by_split", "kept_by_split_and_dataset", "empty_images_by_split", "boxes_by_split", "groups"):
        lines.append(f"| {key} | `{json.dumps(rep[key], default=str)}` |")
    lines += ["", "## Label statistics", "", "| Key | Count |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in rep["label_stats"].items()]
    lines += ["", "## CoralNet look-alikes (excluded with their group)", ""]
    lines += [f"- {r['dataset']} {r['file']} ~ {r['coralnet_image']} (distance {r['distance']})"
              f"{' - reviewed: different scene, KEPT' if r.get('reviewed_not_coralnet') else ' - EXCLUDED'}"
              for r in rep["coralnet_lookalikes"]] or ["- none"]
    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="write data/detector (default: dry run)")
    a = ap.parse_args()
    cfg = vc.load_config()
    df, rep = build(cfg, vc.RAW)
    print(json.dumps({k: rep[k] for k in ("images_read", "dedup", "excluded", "kept_images", "kept_by_split",
                                          "empty_images_by_split", "boxes_by_split", "groups")}, indent=1, default=str))
    print(f"CoralNet look-alikes: {len(rep['coralnet_lookalikes'])}")
    if not a.apply:
        print("dry run: nothing written (use --apply)")
        return
    write(df, rep, vc.DETECTOR_DATA, cfg)
    print(f"wrote {vc.DETECTOR_DATA}")


if __name__ == "__main__":
    main()
