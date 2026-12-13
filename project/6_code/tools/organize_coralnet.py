"""
organize_coralnet.py -- give Pipeline-V2/data/Coralnet one systematic folder layout (Rai, 2026-10-16):

    Coralnet/<Site>/<Depth>/<YYYY-MM>/<Transect>/<photo file>      e.g. Coral-Garden/Deep/2024-07/T1/GOPR2931.JPG

  Site      Coral-Garden | Giant-Clam | Harka-Piloto | Sapangan        (Title-Case-With-Hyphens, from metadata 'Monitoring Station')
  Depth     Deep | Shallow                                             (station suffix D/S; for stations without one, metadata 'Depth' in m:
                                                                        < 6 m Shallow, else Deep; a suffix that disagrees with the depth stops the script)
  YYYY-MM   survey month from metadata 'Date'
  Transect  T1 | T2 | T3                                               (metadata 'Transect number')
  Photo file names are NOT changed: they are the join key with metadata.csv and version 1.

Everything comes from metadata.csv, never from the old folder names (they were inconsistent, and the Giant Clam folders said _D for a
3.5-4 m shallow station). Before any move it writes data/Coralnet/path_map.csv (new path, old path in data/Coralnet-Final, station,
site, depth, month, transect, quadrat). Files are moved within the drive (bytes and dates unchanged); crop_log.csv and
data/Detector-Boxing/selection.csv get the new paths (old paths kept in a column), with backups in ops/work/backups/.

  & $env:THESIS_PY ops/tools/organize_coralnet.py            dry run: prints the new layout, changes nothing
  & $env:THESIS_PY ops/tools/organize_coralnet.py --apply    writes path_map.csv, moves the files, updates the two CSVs
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import shutil
import sys
from pathlib import Path

import pandas as pd

V2 = Path(__file__).resolve().parents[2]
D = V2 / "data" / "Coralnet"
BACKUPS = V2 / "ops" / "work" / "backups"
SITES = {"coral garden": "Coral-Garden", "giant clam": "Giant-Clam", "harka piloto": "Harka-Piloto", "sapangan": "Sapangan"}
SHALLOW_MAX_M = 6.0


def photo_name(s: str) -> str:
    s = str(s).replace("\\", "/")
    last = s.split("/")[-1]
    return (last if "/" in s else re.sub(r"^.*_(?=[^_]+$)", "", last)).upper()


def site_depth(station: str, depth_m: float) -> tuple[str, str]:
    """'Coral Garden D' -> ('Coral-Garden', 'Deep'); 'Giant Clam' (3.5 m) -> ('Giant-Clam', 'Shallow')."""
    st = station.strip()
    m = re.match(r"^(.*?)(?:\s+([DS]))?$", st)
    base, suffix = m.group(1).strip().lower(), m.group(2)
    if base not in SITES:
        raise SystemExit(f"unknown station {station!r}")
    by_depth = "Shallow" if float(depth_m) < SHALLOW_MAX_M else "Deep"
    if suffix:
        by_suffix = "Deep" if suffix == "D" else "Shallow"
        if by_suffix != by_depth:
            raise SystemExit(f"station {station!r} says {by_suffix} but metadata depth is {depth_m} m")
        return SITES[base], by_suffix
    return SITES[base], by_depth


def plan(md: pd.DataFrame, files: list[Path], root: Path) -> pd.DataFrame:
    md = md.copy()
    md["photo"] = md["Name"].map(photo_name)
    if not md["photo"].is_unique:
        raise SystemExit("photo names in metadata.csv are not unique")
    df = pd.DataFrame({"old_relpath": [str(p.relative_to(root)).replace("\\", "/") for p in files]})
    df["photo"] = df["old_relpath"].str.split("/").str[-1]
    df = df.merge(md, left_on=df["photo"].str.upper(), right_on="photo", how="left", suffixes=("", "_md")).drop(columns=["key_0"], errors="ignore")
    if df["Monitoring Station"].isna().any():
        raise SystemExit(f"images without a metadata row: {df.loc[df['Monitoring Station'].isna(), 'old_relpath'].head(3).tolist()}")
    sd = [site_depth(s, d) for s, d in zip(df["Monitoring Station"], df["Depth"])]
    df["site"], df["depth"] = [a for a, _ in sd], [b for _, b in sd]
    df["month"] = df["Date"].astype(str).str[:7]
    df["transect"] = df["Transect number"].astype(str).str.strip().str.upper()
    if not df["transect"].str.fullmatch(r"T\d").all() or not df["month"].str.fullmatch(r"\d{4}-\d{2}").all():
        raise SystemExit("unexpected transect or date values in metadata.csv")
    df["new_relpath"] = df["site"] + "/" + df["depth"] + "/" + df["month"] + "/" + df["transect"] + "/" + df["photo"]
    if not df["new_relpath"].is_unique:
        raise SystemExit("two images would get the same new path")
    return df


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    files = sorted(p for p in D.rglob("*") if p.is_file() and p.suffix.upper() == ".JPG")
    df = plan(pd.read_csv(D / "metadata.csv"), files, D)
    moves = df[df["old_relpath"] != df["new_relpath"]]
    print(f"{len(df)} images; {len(moves)} to move")
    print(df.groupby(["site", "depth", "month", "transect"]).size().rename("images").to_string())
    if not a.apply:
        print("dry run: nothing changed (use --apply)")
        return
    if (D / "path_map.csv").exists():
        raise SystemExit("path_map.csv exists: the folder was already organized")
    ts = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    BACKUPS.mkdir(parents=True, exist_ok=True)
    out = df.rename(columns={"Monitoring Station": "station", "Quadrat number": "quadrat", "Date": "date", "Depth": "depth_m"})
    out["source_relpath"] = out["old_relpath"]           # the same relative path in <Thesis>/data/Coralnet-Final (bottom-cropped copy, not kept with V2)
    out[["new_relpath", "source_relpath", "photo", "station", "site", "depth", "depth_m", "month", "date", "transect", "quadrat"]] \
        .to_csv(D / "path_map.csv", index=False)
    for r in moves.itertuples(index=False):
        src, dst = D / r.old_relpath, D / r.new_relpath
        if dst.exists():
            raise SystemExit(f"target exists: {dst}")
        dst.parent.mkdir(parents=True, exist_ok=True)
        os.replace(src, dst)                             # same volume: a rename, bytes and dates unchanged
    for d in sorted((p for p in D.rglob("*") if p.is_dir()), key=lambda p: len(p.parts), reverse=True):
        if not any(d.iterdir()):
            d.rmdir()
    new_of = dict(zip(df["old_relpath"], df["new_relpath"]))
    cl = D / "crop_log.csv"
    shutil.copy2(cl, BACKUPS / f"crop_log.csv.{ts}")
    log = pd.read_csv(cl)
    log.insert(1, "source_relpath", log["file"])
    log["file"] = log["file"].map(new_of)
    if log["file"].isna().any():
        raise SystemExit("crop_log.csv has rows without a new path")
    log.to_csv(cl, index=False)
    sel_p = V2 / "data" / "Detector-Boxing" / "selection.csv"
    if sel_p.exists():
        shutil.copy2(sel_p, BACKUPS / f"Detector-Boxing_selection.csv.{ts}")
        sel = pd.read_csv(sel_p)
        sel["v2_relpath"] = sel["src"].map(new_of)
        if sel["v2_relpath"].isna().any():
            raise SystemExit("Detector-Boxing selection rows without a new path")
        sel.to_csv(sel_p, index=False)
    left = sorted(p for p in D.rglob("*") if p.is_file() and p.suffix.upper() == ".JPG")
    assert len(left) == len(files) and all((D / p).exists() for p in df["new_relpath"])
    print(f"done: {len(moves)} moved; path_map.csv written; crop_log.csv and Detector-Boxing/selection.csv updated (backups *.{ts})")


if __name__ == "__main__":
    main()
