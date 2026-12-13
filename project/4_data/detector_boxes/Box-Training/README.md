# Box-Training: the 50 training images (batches 3-5)

These CoralNet images will be added to the detector's training data (pre-registered amendment A2, "arm C"), so the detector
finally learns from real CoralNet pictures. Each image is boxed by **one** biologist only (no double boxing here).

| Folder | Images | Batches |
|---|---|---|
| `Boxer-A/` | 25 | 3 (6), 4 (6), 5 (13) |
| `Boxer-B/` | 25 | 3 (9), 4 (9), 5 (7) |

- **Same rules as before** (`../README.md`): every hard coral colony, alive or dead (LC, PB, DC, DCA); one tight box per colony;
  colony cut by the edge = box the visible part; skip colonies narrower than ~1% of the image width (~26 px); never box soft coral,
  sponges, algae-only patches, rubble, sand, the PVC frame or the tape; work blind to any detector output.
- Tool: cvat.ai, **a new task per boxer** (do not add these to the earlier test/validation task). Export **COCO** to a NEW folder:
  `Detector-Boxing/labels/A_train/instances_default.json` and `Detector-Boxing/labels/B_train/instances_default.json`.
  **Do not overwrite `labels/A` or `labels/B`** (those are the test and validation boxes).
- Keep the image file names. Fill in `box_training_sheet.csv` (`boxed_by`, `date_boxed`, `comment`).
- Order: batch 3, then 4, then 5. Partial delivery is fine (e.g. batch 3 first), but arm C is trained once all 50 are in.

These are copies of the images in `../images/` (identical files).
