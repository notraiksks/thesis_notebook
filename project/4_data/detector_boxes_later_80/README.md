# For_Boxing: 80 new CoralNet images for the detector boxes

80 new pictures from quadrats that were never boxed before and hold no Stage 2 test photo. The file name starts with `FB###`;
`selection.csv` says which split each image belongs to. **The biologists do not need to know the split; box every image the same way.**

| Split | Images | Boxed by |
|---|---|---|
| Training | 50 (FB001-FB050) | one biologist each (25 A, 25 B) |
| Validation | 20 (FB051-FB070) | one biologist each (10 A, 10 B) |
| Test | 10 (FB071-FB080) | 5 by both (to measure agreement), 5 by one (3 A, 2 B) |

| Folder | Images |
|---|---|
| `Boxer-A/` (Matthew) | 43 |
| `Boxer-B/` (Janice) | 42 |

- **Same rules as before** (`../Detector-Boxing/README.md`): every hard coral colony, alive or dead (LC, PB, DC, DCA); one tight box
  per colony; colony cut by the edge = box the visible part; skip colonies narrower than ~1% of the image width (~26 px); never box
  soft coral, sponges, algae-only patches, rubble, sand, the PVC frame or the tape. An image
  with no hard coral gets no box (note it in the sheet).
- Tool: cvat.ai, **a new task per boxer**. Export **COCO** (`instances_default.json`) to `labels/A/` and `labels/B/` in this folder.
  Keep the image file names. Fill in `boxing_sheet.csv` (`boxed_by`, `date_boxed`, `comment`).

How the images were chosen (`ops/tools/make_for_boxing.py`, `ops/LOG.md` V2-0182): one image per quadrat, so no quadrat is in two
splits; each split spread over the six site x depth groups and both months; training images from Stage 2 training quadrats,
validation and test images from Stage 2 validation quadrats (so they can also check the full pipeline on unseen quadrats). These are
copies of images in `data/Coralnet` (identical files, original colours, EXIF kept); `selection.csv` lists their origin.

## Added 2026-10-31 (`ops/LOG.md` V2-0190)

- `Boxer-A-extra/` (FB074, FB078): the two photos in Janice's folder that were not boxed; Matthew boxes them (Rai) and exports COCO to
  `labels/A-extra/`.
- The returned boxes are copied, split by role, next to the earlier exports in `../Detector-Boxing/labels/` (`A_train3`, `B_train3`,
  `A_val2`, `B_val2`, `A_test2`; record: `for_boxing_placement.json`) by `ops/tools/for_boxing_labels.py place`. The exports in
  `labels/A` and `labels/B` stay exactly as returned.
