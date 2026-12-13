"""Read-only audit: crop files vs crops.csv (sha256, size), pixel parity with the source photo, EXIF provenance, per batch."""
import hashlib, random
from pathlib import Path
import numpy as np, pandas as pd
from PIL import Image
R = Path(r"D:\Documents\Thesis\Pipeline-V2"); S = R/"data"/"stage2-crops"; CN = R/"data"/"Coralnet"
for b in ["batch1","batch2","batch3","batch4","batch5","batch6"]:
    c = pd.read_csv(S/b/"crops.csv"); c = c[c.selected.astype(str).str.lower()=="true"]
    bad_sha = sum(hashlib.sha256((S/b/"crops"/f"{r.crop_id}.jpg").read_bytes()).hexdigest() != r.sha256 for r in c.itertuples()) if "sha256" in c else "n/a"
    smp = c.sample(15, random_state=1); psnr=[]; sizes=[]; exif_doc=0; size_mis=0
    for r in smp.itertuples():
        im = Image.open(S/b/"crops"/f"{r.crop_id}.jpg"); w,h = im.size
        if (w,h) != (int(round(r.cx2-r.cx1)), int(round(r.cy2-r.cy1))): size_mis += 1
        exif_doc += 0x010D in im.getexif()
        src = Image.open(CN/r.image).convert("RGB").crop((int(r.cx1),int(r.cy1),int(r.cx2),int(r.cy2)))
        a = np.asarray(im.convert("RGB"),float); s = np.asarray(src.resize(im.size),float)
        mse = ((a-s)**2).mean(); psnr.append(99 if mse==0 else 10*np.log10(255**2/mse))
    q = [Image.open(S/b/"crops"/f"{r.crop_id}.jpg") for r in smp.itertuples()]
    print(f"{b}: selected {len(c)} | sha256 mismatches {bad_sha} | size!=box(15) {size_mis} | PSNR vs source min {min(psnr):.1f} median {np.median(psnr):.1f} dB"
          f" | EXIF DocumentName {exif_doc}/15 | pad ratio (crop w / box w) {np.median([(r.cx2-r.cx1)/(r.x2-r.x1) for r in smp.itertuples()]):.2f}"
          f" | box conf min {c.conf.min():.4f}")
