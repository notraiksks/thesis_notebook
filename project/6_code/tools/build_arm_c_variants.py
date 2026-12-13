"""
build_arm_c_variants.py -- training sets of amendments A5 and A6 (does more CoralNet training data help?), built from data/detector-armC.

  data/detector-armC25/  A5 learning curve: data/detector-tint + 25 of the 50 det_train CoralNet images (every second image in db_id
                         order, i.e. DB031, DB033, ...; fixed before any result). Images and labels are copied.
  data/detector-armC3x/  A6 weighting: data/detector-tint + the 50 CoralNet images listed three times in data.yaml (Ultralytics keeps
                         repeated files, so each CoralNet image is drawn 3x as often per epoch). No copies: only data.yaml + manifest.csv.

  & $env:THESIS_PY ops/tools/build_arm_c_variants.py --apply     (refuses to overwrite)
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v2common as vc  # noqa: E402

DATA = vc.V2 / "data"
ARMC = DATA / "detector-armC"
YAML_TAIL = "val: ../detector/images/val\ntest: ../detector/images/test\nnc: 1\nnames:\n  0: coral\n"


def subset25() -> list[Path]:
    imgs = sorted((ARMC / "images" / "train").glob("*.JPG"), key=lambda p: p.name)
    assert len(imgs) == 50, len(imgs)
    return imgs[::2]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    sub = subset25()
    boxes = sum(len((ARMC / "labels" / "train" / f"{p.stem}.txt").read_text().splitlines()) for p in sub)
    print(f"A5 subset: {len(sub)} images, {boxes} boxes: {[p.name.split('_')[0] for p in sub]}")
    if not a.apply:
        print("dry run: add --apply")
        return
    base = [dict(path=f"../{p.relative_to(DATA).as_posix()}", sha256=vc.sha256_file(p))
            for p in (ARMC / "manifest.csv", ARMC / "data.yaml")]

    out = DATA / "detector-armC25"
    if out.exists():
        sys.exit(f"{out} exists; refusing to overwrite")
    (out / "images" / "train").mkdir(parents=True)
    (out / "labels" / "train").mkdir(parents=True)
    man = list(base)
    for p in sub:
        lab = ARMC / "labels" / "train" / f"{p.stem}.txt"
        for src, dst in ((p, out / "images" / "train" / p.name), (lab, out / "labels" / "train" / lab.name)):
            shutil.copy2(src, dst)
            man.append(dict(path=dst.relative_to(out).as_posix(), sha256=vc.sha256_file(dst)))
    pd.DataFrame(man).to_csv(out / "manifest.csv", index=False)
    (out / "data.yaml").write_text("train:\n  - ../detector/images/train\n  - ../detector-tint/images/train\n  - images/train\n" + YAML_TAIL,
                                   encoding="utf-8")

    out = DATA / "detector-armC3x"
    if out.exists():
        sys.exit(f"{out} exists; refusing to overwrite")
    out.mkdir()
    (out / "data.yaml").write_text("train:\n  - ../detector/images/train\n  - ../detector-tint/images/train\n"
                                   + "  - ../detector-armC/images/train\n" * 3 + YAML_TAIL, encoding="utf-8")
    pd.DataFrame(base + [dict(path="repeat", sha256="detector-armC/images/train x3")]).to_csv(out / "manifest.csv", index=False)
    print("written: data/detector-armC25, data/detector-armC3x")


if __name__ == "__main__":
    main()
