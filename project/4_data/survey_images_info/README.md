# Coralnet (Pipeline-V2): square-cropped CoralNet survey images

1,796 photo-quadrat images from the CoralNet survey (Blue Alliance; Puerto Galera and Calapan, July and August 2024), square-cropped
for Pipeline-V2 (rule B: top 10% and both sides removed; 4924x2936 -> 2642x2642, Olympus TG-5 images 3800x2265 -> 2039x2039).
Source chain (Rai, 2026-12-05): raw originals in `D:\THESIS_LATEST\[Original] CoralNet.7z` (outside this folder) -> bottom-cropped
copy `<Thesis>/data/Coralnet-Final` (made before V2; the bottom-crop step is not recorded in V2) -> square crop here (`crop_log.csv`:
source path in Coralnet-Final, crop box and sha256 of each source file). Coralnet-Final is not kept with Pipeline-V2.

## Naming convention (binding for this folder and any CoralNet data added later)

```
Coralnet/<Site>/<Depth>/<YYYY-MM>/<Transect>/<photo file>
e.g.  Coral-Garden/Deep/2024-07/T1/GOPR2931.JPG
```

| Level | Values | Rule |
|---|---|---|
| Site | `Coral-Garden`, `Giant-Clam`, `Harka-Piloto`, `Sapangan` | Title-Case-With-Hyphens, from `metadata.csv` *Monitoring Station* |
| Depth | `Deep`, `Shallow` | Station suffix D / S; stations without one (Giant Clam, Sapangan) by the recorded depth: < 6 m = Shallow |
| Month | `2024-07`, `2024-08` | ISO year-month of the survey *Date* (sorts correctly) |
| Transect | `T1`, `T2`, `T3` | *Transect number* |
| Photo | `GOPR####.JPG`, `P#######.JPG` | **Never renamed**: the camera file name is the join key with `metadata.csv`, version 1 and the boxing package |

Rules:
- Folder names come from `metadata.csv`, never from old folder names or by hand. Use `ops/tools/organize_coralnet.py` (dry run first).
- No spaces, no parentheses, no month names, no abbreviations in folder names.
- Current layout: 4 sites, 6 stations (Coral-Garden Deep/Shallow, Giant-Clam Shallow, Harka-Piloto Deep/Shallow, Sapangan Deep),
  2 months, 3 transects = 36 folders of up to 50 images.

## Files in this folder
| File | Contents |
|---|---|
| `metadata.csv` | Original CoralNet metadata (unchanged copy of `<Thesis>/data/metadata.csv`) |
| `path_map.csv` | For every image: `new_relpath` (here), `source_relpath` (same image in `data/Coralnet-Final`), photo, station, site, depth, depth in m, month, date, transect, quadrat |
| `crop_log.csv` | For every image: `file` (path here), `source_relpath`, original size, crop box `x0 y0 x1 y1`, side, sha256 before/after, PSNR, EXIF tags kept. A point in a cropped image maps to the original photo by `x + x0`, `y + y0` |

Notes: Coral-Garden/Deep/2024-08/T2 holds 48 images and one quadrat number appears twice there (as in the source data);
Coral-Garden/Deep/2024-08/T3 and Coral-Garden/Shallow/2024-08/T1 hold 49 (one image missing in the source survey).
