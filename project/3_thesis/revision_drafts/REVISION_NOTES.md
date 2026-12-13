# Notes for transferring `Chapters_4-6_Revision.md` (not part of the paper)

Written 2026-10-27 from the project records: process notebooks 00-14 (`notebooks/trained_models/`), frozen configs
(`notebooks/records/configs/`), run records and result files (`notebooks/records/results/`, `ops/results/stage2_test/`),
`data/detector/report.json`, `data/Coralnet/*.csv`, `data/stage2-crops/b16/labels_consensus.csv`.

## 1. Placeholders to fill

| Placeholder | Where | What to put |
|---|---|---|
| `[FULL NAME A]` | 4.2.1, 4.2.2.6, 4.8.1, Table [6] (`[A]`) | Biologist A (Matthew): boxer A, labeller A, reference for batch 1, sole labeller of batches 3-6 and of the test labels |
| `[FULL NAME B]` | 4.2.1, 4.2.2.6, 4.8.1, Table [6] (`[B]`) | Biologist B (Janice): boxer B, labeller B (batches 1-2), reference for batch 2, confirmed the Part A test labels |
| `[PROCESSOR MODEL]` | Table [9] | The laptop is a Lenovo ThinkPad T480 (notebooks/ENVIRONMENT.md); its CPU model is not recorded in the project files |
| Objectives 5 and 6 row | Table [20] | Fill when the web application sections are written |

Table and new figure numbers are in brackets (`Table [1]`..`[20]`, `Figure [10]`..`[13]`): renumber them to fit the full
document. Existing figures keep their numbers (Figure 2, 4, 5, 9).

## 2. Figures

| Figure | Action | Source |
|---|---|---|
| Figure 2 (conceptual framework) | Keep for now (low priority). Note: the current Lucid figure still has the post-processing and web-app boxes (Per-image Class Tally ... Web Application Interface), which the text no longer describes | Lucid document b39cd034 |
| Figure 4 (CoralNet samples) | Keep | current image |
| Figure 5 | **Replace**: the current image shows the old XD38M dataset (aquarium-style corals). Use 1-3 Coral Quadrat 2 / MD pictures with their boxes | `data/detector/images/train` + labels |
| Figure 9 (confusion matrix) | **Update**: the current 4×4 matrix needs a fifth row and column for OTHERS | text in 4.8.3 |
| Figure [10] | New: Roboflow picture and its tinted copy | output of `notebooks/trained_models/04_tinted_copies.ipynb` ("One example") |
| Figure [11] | New: detector validation mAP50 per epoch, 3 seeds | output of `notebooks/trained_models/07_detector_training.ipynb` |
| Figure [12] | New: filter / health validation score per epoch | output of `notebooks/trained_models/12_stage2_training.ipynb` |
| Figure [13] | New: the whole pipeline on one validation image (15 colonies) | output of `notebooks/trained_models/14_stage2_test.ipynb` (section 2) |

## 3. What was removed or replaced (your choices: web app out for now; failed experiments out; no amendments)

- Removed: old 4.2.2.5-4.2.2.8 (per-image tally, coordinate normalization, heatmap, web application), all of 4.3 (it was
  only the web app's requirements), 4.8.4-4.8.6 (geospatial, heatmap, web workflow checks), 5.1.2 Website Output Verification.
- Renumbered: old 4.8.7 Integrated Pipeline Testing is now 4.8.4. Old 4.8.8 System Evaluation (outcome claims) was replaced by
  4.8.5 Reproducibility of the Results; the evaluation against objectives is now in 6.3.
- Dropped because they were not part of the adopted workflow: XD38M, the 70/10/20 CoralNet split and the 80/20 stratified
  patch split, the central region-of-interest restriction (replaced by the square crop), Albumentations, Roboflow's Remove
  Duplicates tool, the five-expert list, "visual inspection of ten test images", processing-time analysis, SGD / batch 32 /
  100 epochs / patience 10 for YOLO, Adam / 30 epochs / patience 5 for ResNet50.
- Facts corrected against the files: 1,798 -> 1,796 CoralNet images (the copy used holds 1,796); image size 5184 × 3888 ->
  4,924 × 2,936 (1,750 images) and 3,800 × 2,265 (46 images); the single coordinate 13.51231°N, 120.9573°E dropped (the
  stations lie between 13.44-13.53°N and 120.95-121.22°E).
- Kept on purpose (results, not experiments): the detector's test recall 0.558 did not meet the 0.60 target. Leaving it out
  would misreport the result.
- Never mentioned: amendments, pre-registration IDs, the approval phrase, the exclusion list, earlier label versions,
  batch 7 / A11, tried-and-rejected options (colour normalization, tiling, TTA variants, yolov8s, 5 seeds, small-patch removal).
  "Rules set with the thesis adviser before testing" is used instead of "pre-registration".

## 3b. Corrected after the independent number check (numbers-checker, about 95 items matched)

- Biologist agreement now uses their first, independent labels: batch 1 66% / κ 0.51 / 0.54 (was 70% / 0.57 / 0.58,
  values after labeller A's later relabelling); batch 2 health κ 0.79 (was 0.80). The test row (κ 0.42) was already the first pass.
- Images used by both stages: 60 (was 67, which counted images drawn, not images that supplied labelled patches).
- Set-aside score 0.732 removed: it holds only with a threshold re-set on those 357 patches; at the frozen threshold it is 0.723.
  The 1,267-patch validation table (0.734) is unaffected.
- Test boxes: 577 boxes drawn on the 20 test images = 391 distinct colonies (Table [6]).
- Part A labels: [A] corrected 19 of the 391 labels after the consensus meeting, before the test, blind to the models (now stated).
- Part B: "not used in any earlier step" -> "had not supplied any training box or patch"; 11 Part B images had lent only their
  average colour to the tinted copies (now stated in 5.1.1).
- Quadrat overlap now disclosed (5.1.1, 6.3): 12 of the 20 test images and 80 of 147 Part B quadrats share a quadrat number with
  training patches from the other survey month; the test images themselves were never trained on, and 7 of 7 such pairs checked
  showed different scenes. The quadrat definition in 4.2.2.7 was reworded accordingly.
- Where the tests ran: the detector test ran on the laptop; in the Stage 2 (pipeline) test the detector ran on the Colab CPU and the
  classifier on the L4 (4.2.2.5, 5.2.1, Table [9]).
- Unsupported claim removed: biologists hardly ever disagreed on DC vs DCA (1 of 391), so the DC/DCA "border" was replaced by PB vs DC
  (5.4.2, recommendation 3). DCA detection rate qualified (seed 0, 47 colonies). Pass mark worded as "the reference value given by
  the thesis adviser". Enrichment quota "topped up at random" (OTHERS fell short). Process notebooks described as rebuilding data,
  checking models and recomputing scores (they do not retrain in the trained_models set).
- Detector GPU time "under two hours" kept (recorded 1.70 h; about 1.85 h with seed 2's resumed segment).

## 4. Knock-on changes elsewhere in the paper (outside Chapters 4-6; not edited)

- Abstract: still says "This proposal seeks to...", "globally sourced detection datasets", heatmaps and web interface.
- 1.2.2 objective 4 names mAP and accuracy; the study's main measures are recall/precision/F1/AP50 and macro-F1 (accuracy is
  reported for reference in 5.4.2). Objectives 5 and 6 (heatmap, web map) are not covered by the revised chapters yet.
- 1.4 Scope: names XD38M; says augmentation uses "hue adjustments" (the classifier never changes hue; only the detector's
  built-in augmentation shifts hue slightly); describes the heatmap and web map.
- Title page date (August 2025).

## 5. Citations to add to the bibliography

- CoralNet (2024): already cited in the proposal.
- LifeFormAnnotation (2025). *Coral Quadrat 2* (Version 9) [Dataset]. Roboflow Universe. CC BY 4.0. (version created 2025-03-16)
- LifeFormAnnotation (2026). *Coral Quadrat MD* (Version 7) [Dataset]. Roboflow Universe. CC BY 4.0. (version created 2026-05-08)
- Landis, J. R., & Koch, G. G. (1977). The measurement of observer agreement for categorical data. *Biometrics, 33*(1), 159-174.
  (used for "moderate" / "substantial" agreement in 5.1.1)
- Check the dataset URLs and the exact Roboflow citation format on the dataset pages before adding them.

## 6. Writing style applied

Taken from Chapters 1 and 4 of the proposal: formal third person ("the researchers", "the study"); each chapter and section
opens with a one-paragraph purpose statement; class names written in full with the abbreviation on first use in a section,
in the Chapter 1 form (Living Coral (LC), Partially Bleached (PB), Dead Coral (DC), Dead Coral with Algae (DCA)); APA
citations; numbered pipeline steps in 4.1; formulas followed by "where ..."; bold run-in labels for paragraph topics
(as in 1.3). Adjusted for a thesis project: past tense for what was done, fewer intensifiers ("comprehensive",
"sophisticated", "rigorous"), shorter sentences, technical terms explained once (difference hash, LAB colour space,
macro-F1, end-to-end recall). Internal codes are replaced by plain names: det_val = "CoralNet validation images",
det_test = "CoralNet test images", quadrat val = "Roboflow validation split", holdout = "set-aside patches",
D8 = "eight versions" (4 rotations × mirror), D3x = "final training set".
