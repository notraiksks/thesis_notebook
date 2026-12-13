"""Read-only: camera model per month (training photos) and July/August pairs of the same quadrat (training squares only)."""
from pathlib import Path
import pandas as pd
from PIL import Image, ImageDraw, ExifTags
R = Path(r"D:\Documents\Thesis\Pipeline-V2"); C = R/"data"/"stage2-crops"; CN = R/"data"/"Coralnet"
OUT = Path(r"C:\Users\Admin\AppData\Local\Temp\claude\D--Documents-Thesis-Pipeline-V2\73baf549-d60f-4a18-8e39-05b8f4e1e84e\scratchpad")
db = pd.read_csv(R/"data"/"Detector-Boxing"/"selection.csv", dtype=str)
blocked = set(db[db.det_split.isin(["det_test", "det_val"])].quadrat_key)
rows = []
for n in range(1, 7):
    d = pd.read_csv(C/f"batch{n}"/"crops.csv", dtype=str, usecols=["image", "quadrat_key", "month"]).drop_duplicates("image")
    d["batch"] = n; rows.append(d)
ph = pd.concat(rows).drop_duplicates("image")
ph = ph[~ph.quadrat_key.isin(blocked)]
tag = {v: k for k, v in ExifTags.TAGS.items()}
def exif(p):
    try:
        e = Image.open(p).getexif(); return f"{e.get(tag['Make'],'?')} {e.get(tag['Model'],'?')}".strip()
    except Exception as ex: return f"ERR {ex.__class__.__name__}"
ph["camera"] = [exif(CN/p) for p in ph.image]
print("training photos:", len(ph)); print(ph.groupby(["month", "camera"]).size().to_string())
both = ph.groupby("quadrat_key").month.nunique(); pairs = both[both == 2].index.tolist()
print("training quadrats with both months:", len(pairs), "of", ph.quadrat_key.nunique())
sel = [q for q in pairs][:: max(1, len(pairs)//3)][:3]
W = 700; tiles = []
for q in sel:
    a = ph[(ph.quadrat_key == q)].sort_values("month").groupby("month").first()
    ims = [Image.open(CN/a.loc[m, "image"]).convert("RGB") for m in a.index]
    ims = [im.resize((W, int(W*im.height/im.width))) for im in ims]
    row = Image.new("RGB", (2*W+10, ims[0].height+30), "white"); dr = ImageDraw.Draw(row)
    for i, (im, m) in enumerate(zip(ims, a.index)):
        row.paste(im, (i*(W+10), 30)); dr.text((i*(W+10)+5, 8), f"{q}  {m}  {a.loc[m,'image'].split('/')[-1]}", fill="black")
    tiles.append(row)
sheet = Image.new("RGB", (tiles[0].width, sum(t.height for t in tiles)+10*len(tiles)), "white"); y = 0
for t in tiles: sheet.paste(t, (0, y)); y += t.height+10
sheet.save(OUT/"same_quadrat_july_august.jpg", quality=85); print("saved", OUT/"same_quadrat_july_august.jpg", sel)
