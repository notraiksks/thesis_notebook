# Detector-Boxing (Pipeline-V2): 80 square-cropped CoralNet images to box

**Box these images, not the ones in `Improvement/Detector-Boxing`.** These are the same 80 pictures, cut with the V2 square crop
(top 10% and both sides removed, decision V2-D011), so the boxes are drawn on exactly the frames the V2 pipeline processes.
The images keep their **original colours** (a colour-normalised version was tried and rejected by Rai on 2026-10-16, V2-D016).
Built 2026-10-16 by `ops/tools/build_boxing_v2.py` (log V2-0009).

**Start with `Box-Today/`**: the 30 images of batches 1-2 (20 test + 10 validation), already split by boxer (V2-0017).

## What is in this folder
| File | Contents |
|---|---|
| `images/DB001_<file>.JPG` ... `DB080_<file>.JPG` | The 80 images, 2642 x 2642 px (one older-camera image: 2039 x 2039) |
| `selection.csv` | Which image is which (site, station, transect, quadrat, month, detector split, batch, boxer) and the crop offsets `crop_x0`, `crop_y0`, `crop_side`. **For Rai and Claude; not needed by the boxers** |
| `boxer_sheet.csv` | One row per image: boxer and batch. Fill in `boxed_by`, `date_boxed`, `comment` |

## Splits (unchanged from the selection)
`det_test` 20 (images with no annotated patch, evaluated once at the end), `det_val` 10 (choosing settings), `det_train` 50 (training).
Never the 180-image CoralNet test cohort. One image per quadrat.

## Rules for the boxers
Same as `Phase_2/GT-Boxing/PROTOCOL.md`, including the biologists' feedback there:
1. Box every **hard coral colony**, alive or dead (LC, PB, DC, DCA). Do not box soft coral, sponges, algae-only patches, rubble, sand,
   the PVC frame or the measuring tape (the tape is still visible in some images; never box it).
2. **One tight box per colony.** A colony cut by the image edge: box the visible part. Touching colonies: separate boxes if you can tell them apart.
3. **Skip colonies narrower than about 1% of the image width** (about 26 px here).
4. **Work blind:** do not open detector visuals, patch folders or label files while boxing.
5. Tool: cvat.ai. Export as **COCO** (`instances_default.json`) into a `labels/` folder here; keep the image file names.

## Order and boxers
- **Batch 1** = the 20 test images, **batch 2** = the 10 validation images, then batches 3-5 = training images (15, 15, 20).
- `boxer` column: A or B (35 each, both cover all four sites). **`A+B` (10 test images): both boxers box them separately**, without
  seeing each other's boxes, exported as two files (for example `labels/A/` and `labels/B/`); they measure agreement between boxers.

## Effort
Roughly 2,000-2,500 boxes in total [ASSUMPTION: the crop keeps about half of each original photo].
