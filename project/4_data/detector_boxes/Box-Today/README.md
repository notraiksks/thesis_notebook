# Box-Today: the 30 images to box first

These are the images needed before the detector can be chosen and tested: **batch 1 (20 test images)** and **batch 2 (10 validation
images)**. The other 50 images (training, batches 3-5) can wait.

| Folder | Images | Of which test | Of which validation |
|---|---|---|---|
| `Boxer-A/` | 20 | 15 | 5 |
| `Boxer-B/` | 20 | 15 | 5 |

- **10 test images are in BOTH folders on purpose.** Each boxer boxes them separately, without looking at the other's boxes; this
  measures how much two experts agree. (`double_boxed = True` in the sheet.)
- Each boxer covers all four sites.
- Rules: same as `../README.md` (hard coral colonies only, any health state; one tight box per colony; skip colonies narrower than
  ~1% of the image width; never box the tape or the PVC frame; work blind to any detector output).
- Tool: cvat.ai. Export **COCO** per boxer: `labels/A/instances_default.json` and `labels/B/instances_default.json` (inside
  `Detector-Boxing/`), keeping the image file names.
- Fill in `box_today_sheet.csv` (`boxed_by`, `date_boxed`, `comment`) for every row.

These are copies of the images in `../images/` (identical files); nothing else changes.
