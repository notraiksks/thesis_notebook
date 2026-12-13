# Box-Training-2: 50 more training images (batch 6)

The first 50 training images raised the detector's recall on the validation images, and tests showed that more CoralNet
training images should raise it further. These 50 are new pictures from new quadrats (never test or validation quadrats).
Each image is boxed by **one** researcher only.

| Folder | Images |
|---|---|
| `Boxer-A/` | 25 |
| `Boxer-B/` | 25 |

- **Same rules as before** (`../README.md`): every hard coral colony, alive or dead (LC, PB, DC, DCA); one tight box per colony;
  colony cut by the edge = box the visible part; skip colonies narrower than ~1% of the image width (~26 px); never box soft coral,
  sponges, algae-only patches, rubble, sand, the PVC frame or the tape; work blind to any detector output.
  An image with no hard coral gets no box (that is fine; note it in the sheet).
- Tool: cvat.ai, **a new task per boxer**. Export **COCO** to NEW folders:
  `Detector-Boxing/labels/A_train2/instances_default.json` and `Detector-Boxing/labels/B_train2/instances_default.json`.
  **Do not overwrite `labels/A`, `labels/B`, `labels/A_train` or `labels/B_train`.**
- Keep the image file names. Fill in `box_training2_sheet.csv` (`boxed_by`, `date_boxed`, `comment`).

These are copies of images in `data/Coralnet` (identical files; `selection2.csv` lists their origin).
