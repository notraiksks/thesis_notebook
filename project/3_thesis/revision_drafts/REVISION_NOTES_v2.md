# Notes for transferring `Chapters_4-6_Revision_v2.md` (not part of the paper)

Written 2026-11-10 from the project records: `ops/LOG.md` (V2-0174..V2-0326), `ops/STATUS.md`, `ops/DEVIATIONS.md`,
`ops/configs/final_detector_e3x_combined.json`, `ops/configs/final_stage2_gray.json`, result summaries in `ops/results/`
(listed in section 8), `ops/reports/gray_adviser/report.txt`, `data/stage2-crops/b19_review20261107/labels_consensus.csv`
(training/validation labels only), `ops/results/coralnet_photo_roles.csv`, `ops/tools/stage2_a20.py`, `ops/tools/e2e_gray_val.py`,
and `webapp/CoralDAC` (CHANGES.md v8-v8.2, `lib/`, `components/`, `app/about`). The first revision (`Chapters_4-6_Revision.md`,
`REVISION_NOTES.md`) is unchanged; this file follows its structure. No test label file or per-patch test prediction was opened; test
numbers come from aggregate fields of result summaries.

## 1. Placeholders to fill

| Placeholder | Where | What to put |
|---|---|---|
| `[FULL NAME A]` | 4.2.1, 4.2.2.3, 4.2.2.6, 4.8.1, Table [7] (`[A]`) | Biologist A (Matthew): boxer A, labeller A, reference for disagreements in batches 1 and 2, sole labeller of batches 3-8, all reviews, test labels, the 10 newer test images' boxes |
| `[FULL NAME B]` | 4.2.1, 4.8.1, Table [7] (`[B]`) | Biologist B (Janice): boxer B, labeller B (batches 1-2), confirmed the Part A labels |
| "he or she" | 4.2.2.6 | Replace with the right pronoun for biologist A |
| `[PROCESSOR MODEL]` | Table [11] | ThinkPad T480 CPU model (not in the project files) |
| `[NOT RECORDED]` | Table [11] | Python version on Colab for the classifier training and the T4 test scoring is not in the run records (torch/torchvision are). Fill from the Colab logs or drop the cell |
| `[VERIFY BEFORE SUBMISSION ...]` | 5.1.1, last sentence | The first revision said "all 65 checks identical" (trained_models, first frozen setup). The trained_models set has not been re-run for the final setup; the untrained_models 11-14 + 00 quick check passed on the CPU (V2-0315), notebook 12 retrain not run yet (V2-0325: Drive re-pack failed, deferred). Fill after a real run, or reword |
| `[E2E PENDING ...]` | 5.4.3 (Tables [22], [23] and paragraph), 5.4.4, 6.1 "Complete pipeline", 6.2, Table [24] row 4 | From `ops/results/e2e_gray_val/result.json` after `e2e_gray_val.py --score` (run V2-0326 on the laptop CPU, 4 of 268 photos done at 09:41 on 2026-11-10). Fields: `coverage_all`, `coverage_per_label`, `NEW_matched` (macro-F1, CI), OLD macro-F1, `NEW_minus_OLD_macro_f1` (CI), `NEW_end_to_end_recall`, `NEW_end_to_end_mean_health_recall`, `timing.median_seconds_per_photo`. Have numbers-checker re-derive them |
| `[WEB APP PENDING ...]` | 4.3.2 (backend, Figure [15]), 4.3.3 (storage), 4.8.5, 5.1.2 Table [10] and Figure [16], 6.1, Table [24] rows 5-6, recommendation 7 | Everything that depends on the real `/classify` backend: framework, machine, response time per photo, screenshots, the verification results |
| Objectives 5 and 6 wording | Table [24] | Paste the exact wording of objectives 5 and 6 from Section 1.2.2 (not in the project files) |

Timing note for `[E2E PENDING: median seconds per photo]`: the per-photo time recorded by `e2e_gray_val.py` covers the detector on the
whole photo plus SAM and the classifier on the MATCHED boxes only, plus the second classification of the stored patches (the comparison
path). It is therefore not the time of a plain pipeline run on all detected boxes. For a clean "seconds per photo", time
`stage2_a20.py --photos` (`run_pipeline`, all detected boxes) on a few photos, or report the E2E figure with this note. Earlier laptop
measurement: about 17-20 s per colony on the T480 CPU (V2-0315, notebooks/ENVIRONMENT.md).

Table and new figure numbers are in brackets; renumber to fit the full document. Tables were renumbered from the first revision
because Table [3] (web-app requirements) and new Stage 2 tables were inserted.

## 2. Figures

| Figure | Action | Source |
|---|---|---|
| Figure 2 (conceptual framework) | **Replace** with the revised Lucid page (V2-0327, 2026-11-10: "Combined Detector", "Background Gray (SAM)" step, web-app chain kept); Rai to review | Lucid document b39cd034, page "Conceptual Framework"; export `writeup/conceptual_framework_lucid_v2.png` |
| Figure 4, Figure 5, Figure [10] | As in REVISION_NOTES.md (Figure 5 still to replace) | — |
| Figure 9 (confusion matrix) | 5×5 with OTHERS, as before | — |
| Figure [11] | **Remake** for the final three detectors (seeds d4741280c7 / 1c09c8c53f / 8e2a325430) | `reproduction/untrained_models/07_detector_training` (results.csv per run) or notebook 07 of untrained_models |
| Figure [12] | **Remake** for the six final Stage 2 runs | `ops/results/a20_run_review/runs/{filter_s0..2,gray_s0..2}/history.csv` (do not plot rgb_s*) |
| Figure [13] | **Remake** with the final pipeline on one validation image | `ops/tools/stage2_a20.py --photos <photo>` or notebook 14 of untrained_models |
| Figure [14] | New: background-gray examples | `ops/reports/gray_adviser/gray_examples_1.png` (2 rows: original / background gray; validation patches LC GOPR3779_2024-07_000, PB GOPR5616_2024-08_005, DC GOPR3460_2024-07_000, DCA GOPR4927_2024-08_000). Do NOT use `*_full.png` (shows full-patch grayscale, never trained) |
| Figure [15], [16] | New: web-app screenshots | [WEB APP PENDING] once `/classify` is connected (current screens show simulated classes) |

## 3. What changed versus the first revision, and why

| Section | First revision (27 Oct) | This revision | Why |
|---|---|---|---|
| 4.1 | One YOLOv8m detector; cascade; steps 1-6 | Three detectors combined; SAM outline + grayscale background before the health classifier; counting and web app; step 7 web app | Final workflow (final_detector_e3x_combined.json, final_stage2_gray.json); web app back in scope (Rai) |
| 4.2.1, 4.2.2.3 | 130 boxed images; val 10 / test 20 / train 100 | 210 images in two packages; val 30 / test 30 / train 150; second package pre-filled with detector boxes and reviewed | For_Boxing package (V2-0182..0191) used by the final detector |
| 4.2.2.5 | Single detector per seed, own threshold 0.447 etc. | 150 CoralNet images x3 in training; "Combining the three detectors" paragraph; threshold 0.514 (highest recall at precision >= 0.67 on 30 val images) | Final detector |
| 4.2.2.6 | Six batches; batch-2 disagreements -> B | Eight batches (7: 848; 8: 2,000); disagreements of both batches -> A; three review rounds (batches 4-7 review with earlier label shown, 110 changes; 300 unclear relabelled, 134 changes; 474 validation patches reviewed with model answers shown, 171 changed, 13 UNSURE) | Final labels b19_review20261107. The model-visible validation review is disclosed (contract: model-assisted labels are never ground truth) |
| 4.2.2.7 | 4,779 / 910 / 357 set aside | 7,599 / 1,245; no set-aside (merged into validation); patches < 100 px excluded (37) | Final split |
| 4.2.2.8 | Both models on the plain patch | Health classifier on the grayscale-background patch (SAM 2.1 base, box prompt, < 5% fallback); counts 6,578 / 1,051 | final_stage2_gray.json |
| 4.2.2.9 | Threshold 0.737 on 1,267 patches | Threshold 0.711 on 1,245 patches; paragraph on the 0.02 rule not met and the choice after the test was seen | Honesty items required by final_stage2_gray.json "reporting_rule" and DEVIATIONS 2026-11-09 |
| 4.3 (new) | Removed | Requirements (Table [3]), design (stack, colours, `/classify` contract, count formulas, heatmap), workflow | Web app in scope; from webapp/CoralDAC |
| 4.8.1 | Test run once | Detector: three detectors tested once, combined afterwards, scored on same 30; 20 images had served before. Classifier test: first used for an earlier frozen version, Part B labels reviewed (43 changed), final scored a second time = re-use | Honesty items (CLAUDE.md, V2-0221/0257/0310) |
| 4.8.2 | Mean of 3 seeds | Combined detector; leave-one-image-out validation added | Final detector |
| 4.8.4 | Part A end to end on the test | (a) classifier on stored test patches (Part A = biologists' boxes, so classifier only); (b) complete pipeline on 268 validation images | The re-used test was classifier-only (result.json "scope": no detector inference); end-to-end of the final setup only on validation (V2-0320/0326) |
| 4.8.5 (new) | — | Web-app verification method | Web app in scope |
| 4.8.6 | Reproducibility | + model fingerprints, untrained_models retrain set | notebooks/untrained_models |
| 5.1.1 | Tables of 6 batches, test data incl. Part B class counts | Updated tables; Part B class counts removed; integrity checks recomputed for the final data | Part B key changed (reviewed); its class counts must not be printed (G1 handling) |
| 5.1.2 (new) | Removed | Website output verification table (all pending) | Web app in scope |
| 5.2 | First detector / first Stage 2 runs | Final runs (Tables [12], [14], [15]-[17]) | Final setup |
| 5.3 | Single vs ensemble on the test; Part A end-to-end table | Single vs combined detector and single vs ensemble classifier on validation; Part A vs B (classifier only); validation vs test | No per-seed scores exist for the re-used test |
| 5.4 | Detector test 0.558; pipeline test 0.724; test confusion matrix | Combined detector 0.739; classifier re-used test 0.806 (per-class table, no test confusion matrix); E2E on validation (pending); sample image (pending) | Final setup; the pooled test confusion matrix would show the reviewed Part B class distribution, so it is left out |
| 6 | First results | Updated summary, context, objectives table incl. 5-6, limitations (re-uses, model-visible review, pre-fill, n_train), recommendations (fresh test; filter; area via SAM; deployment) | Final workflow |

### 3b. Never mentioned (same rules as the first revision)

Amendment codes (A8, A16-A22), pre-registration ids, the approval phrase, V2-xxxx entries, internal names (E3x, D3x, S100, b17-b19,
Gray/RGB as names, det_val30, For_Boxing, Part A/B are kept only because the first revision already uses them as plain names), the
exploration branches, tried-and-rejected options (background removal, mask channel, colour correction, small-patch-only experiment, the
plain-colour health models trained with the final setup, full-patch grayscale, 45 combination variants, the other operating points),
the first detector's test score (0.558) and the first classifier test score (0.724) (see open decisions 1 and 2).
The earlier setup is named once as "the earlier one" in 4.2.2.9 because the 0.02 rule refers to it (open decision 3).

## 4. Knock-on changes elsewhere in the paper (outside Chapters 4-6; not edited)

- Everything listed in REVISION_NOTES.md section 4 still applies (Abstract, 1.2.2 objective 4, 1.4 Scope, title page date).
- 1.4 Scope / Chapter 3 terms: add SAM 2.1 (segmentation used to grey the background) and the combined detector; the web app is now in
  scope, so the heatmap / web-map terms of Chapter 3 stay.
- Chapter 2 (`Chapter_2_Revision.md`): add a short related-work note on SAM / promptable segmentation and on model ensembling of
  detectors, if the chapter discusses methods used.
- Chapter 3 "YOLOv8 is the latest" (see Chapter_2_REVISION_NOTES.md) still open.

## 5. Citations to add to the bibliography

Check every entry against the source before adding (none opened in this session).
- Ravi, N., Gabeur, V., Hu, Y.-T., Hu, R., Ryali, C., Ma, T., ... & Feichtenhofer, C. (2024). SAM 2: Segment anything in images and
  videos. arXiv:2408.00714. (cited in 4.2.2.8; the model used is SAM 2.1 base through Ultralytics, `models/pretrained/sam2.1_b.pt`)
- Okabe, M., & Ito, K. (2008). *Color Universal Design (CUD): How to make figures and presentations that are friendly to colorblind
  people.* (cited in 4.3.2 for the class colours; web document, check the exact form)
- Kept from the first revision: CoralNet (2024), LifeFormAnnotation (2025, 2026), Landis & Koch (1977).
- Optional, if the frameworks are cited: Next.js, React, Leaflet (software citations; versions in webapp/CoralDAC/package.json:
  next 16.3.5, react 19.2.8, leaflet 1.9.4, react-leaflet 5, supercluster 9, exifr 7, jszip 3).

## 6. Writing style applied

Same as REVISION_NOTES.md section 6. Additional plain names: E3x combined = "the combined detector"; det_val30 = "the 30 CoralNet
validation images"; A8 test photos = "the 30 CoralNet test images" (first package 20 + second package 10); Gray = "the final setup" /
"health classifier that sees the colony in colour against a grayscale background"; S100 = "the earlier setup"; b19_review = "the final
training set"; validation review = "reviewed with the classifiers' answers shown"; CoralDAC = name of the web app. The word
"grayscaling" is avoided (AGENT_NOTES 2026-11-09); "background in grayscale" is used.

## 7. Open decisions for Rai (with recommended wording; the draft uses the recommendation)

1. **Detector test history (no-failed-experiments rule vs disclosure).** The draft says the three detectors were tested once, combined
   afterwards and scored on the same 30 images, and that 20 of the images had served as test images of the detector trained on the
   first package. It does not give the single-detector test mean (0.658, removed from summaries by Rai, V2-0225) or the first
   detector's test recall (0.558, target not met). Recommended: keep the draft as is; optionally add in 4.8.1 "On the same images, the
   three detectors scored a mean recall of 0.658 before they were combined" so a reader can see the effect of combining on test data.
2. **First classifier test score.** The draft says the test was "first used, once, for an earlier frozen version of the classifier"
   without its score (0.724 [0.693, 0.751]). Recommended: add the number in one clause ("which scored a macro-F1 of 0.724"), because a
   reader cannot judge a re-used test without the first result. Rai decides.
3. **Selection of the final setup.** The 0.02 rule compared the final setup with the earlier setup (plain patches, trained before batch 8,
   the unclear-patch relabel and the validation review): validation 0.783 vs 0.790; it did NOT compare with the plain-colour models trained with the final data (0.791).
   The draft names only the earlier setup ("the earlier one"), states the rule was not met, that the choice was made after the test was
   seen, and the reason (judges the colony rather than its surroundings; adviser agreed). It does not mention the plain-colour models
   trained alongside it (validation 0.791, re-used test 0.826, higher than the final setup on both). Conflict: "no tried-and-rejected
   options" vs full disclosure of the selection. Recommended minimal addition, if Rai wants it: "A version of the health classifier
   trained on the same patches in their original colours scored about the same (0.791 on validation); the grayscale background was
   preferred for the reason above."
4. **Part B label review.** Rai once asked not to report that the key was revised (V2-0259); the brief for this revision asks for plain
   disclosure. The draft (4.8.1) states that [A] reviewed the Part B labels with the earlier label shown and changed 43 of 636, after
   the first use of the test. Recommended: keep (leaving it out would misreport the second score).
5. **Health training count 6,703 vs 6,578.** `final_stage2_gray.json` says "Report this fact with the result"; Rai closed the
   question ("No leakage have taken place", V2-0311). The draft has one neutral sentence in 5.2.3 ("the cause of this difference was
   not resolved") and a clause in the limitations. Recommended wording if Rai prefers: "...; the researchers enforced that no test
   patch entered the training data." Only Rai can state that; the project files do not prove it either way.
6. **Model-visible validation review.** Disclosed in 4.2.2.6, 5.2.4 and the limitations. Recommended: keep.
7. **Pre-filled boxes of the second package.** Disclosed in 4.2.2.3 and 5.4.1 (Rai chose pre-fill for all 80, V2-0184).
   Recommended: keep.
8. **GPU time of the classifier training session.** The 1.8 h session also trained three plain-colour health models; the draft says
   "about 1.8 hours ..., with up to three runs sharing the GPU" and gives per-run times. Recommended: keep, or give only per-run times.
9. **Web-app demo data.** The demo boxes in `lib/data/demo-archive.json` come from the first frozen detector (5f0dbadf73), and the About
   page still says the Stage 2 models are "not trained yet". The draft only says "detector boxes and simulated classes". Recommended:
   regenerate the demo data with the final pipeline when the backend is connected, then update 5.1.2. The webapp README.md (old
   `{patches: [...]}` contract) disagrees with CHANGES.md v8 / `lib/classify.ts` (`{detections: [...]}`); the draft follows the code.

## 8. Number sources (for the independent check)

| Numbers in the draft | Source file (field) |
|---|---|
| Roboflow 469 / 194 / 275 / 190 copies / 279 / 277 groups / 533 mushroom / 23 large / 11 look-alike / Table [5] / 223 tinted, 159 CoralNet | as first revision (`data/detector/report.json`; REVISION_NOTES.md) |
| CoralNet 1,796; sizes; 2,642; PSNR 41.8 / 40.0; 54-56 tags; Table [6] | as first revision |
| Boxes: val 10/184, train sets 907 / 1,009 (A/B splits), test 20 / 577 / 391, agreement 84.6 / 82.6 / 86.6 | as first revision |
| Second package: val 20 / 477 (A 10/214, B 10/263); train 50 / 1,098 (A 25/470, B 25/628; 3 without coral FB009, FB015, FB018); test 10 / 230 (A only); totals 210 images, 3,014 / 661 / 807 boxes | LOG V2-0189, V2-0190, V2-0191 |
| 896 entries per epoch (223 + 223 + 450) | LOG V2-0194 ("896/746") |
| Detector runs Table [12] (epochs, best epoch, P, R, mAP50, mAP50-95), 2.15 h | `ops/results/runs.csv` rows d4741280c7 / 1c09c8c53f / 8e2a325430; train_seconds sum 7,727.4 s; means computed here (0.671 / 0.653 / 0.689 / 0.376) |
| Combined threshold 0.51432, rule P >= 0.67, IoU 0.50, all 3 agree, max confidence | `ops/configs/final_detector_e3x_combined.json` |
| Table [13] val (0.743 [0.693, 0.788], 0.671 [0.612, 0.719], 0.705, 0.710; 10-image 0.777 [0.664, 0.863] / 0.630 / 0.696 / 0.682; 20-image 0.730 [0.675, 0.778] / 0.689 / 0.709 / 0.724); LOO 0.738 / 0.668 / 0.701 | `ops/results/detector_e3x_combined/ap50_det_val30.json`; `check_det_val30.json` |
| Table [18] single detectors (thr 0.395 / 0.398 / 0.481; R 0.666 / 0.640 / 0.637; P 0.631 / 0.711 / 0.673; F1 0.648 / 0.674 / 0.654; AP50 0.674 / 0.693 / 0.666; means 0.648 / 0.672 / 0.659 / 0.678) | LOG V2-0198 (notebook 08 output `reproduction/untrained_models/08_detector_thresholds/comparison.json`) |
| Table [20] test (all 30: 616.5, 0.739 [0.664, 0.811], 0.684 [0.620, 0.737], 0.710 [0.647, 0.767], 0.733; 20: 386.5, 0.713 [0.627, 0.802], 0.659, 0.685, 0.699; 10: 230, 0.783 [0.626, 0.895], 0.726, 0.753, 0.787); 0.713 / 0.846 = 84% | `ops/results/detector_e3x_combined/ap50_test30.json` |
| Batch 7: 848 patches, 41 images; Batch 8: 2,000 (1,800 PB/DC/DCA 600 each + 200 random), 747 images, >= 100 px, <= 8 per image | LOG V2-0120/0128 (A11), V2-0269 |
| Review counts: batches 4-7 training 15 + 25 + 42 + 28 = 110; Part B 43 of 636; unclear 300 / 134 changed; validation review 474 / 290 / 171 / 13 | LOG V2-0260, V2-0271, V2-0287/0288; `data/stage2-crops/b19_review20261107/summary.json` |
| Final dataset 8,897 rows; excluded 3 + 13 UNSURE, 28 + 9 = 37 small; used 8,844; train 7,599 (1,169 images) / val 1,245 (278 images); 1,447 images, 848 quadrats; Table [8]; health 6,578 / 1,051; 5 shared quadrat numbers | `data/stage2-crops/b19_review20261107/labels_consensus.csv` (counted in this session, scratchpad counts.py / overlap.py) |
| SAM 2.1 base, box prompt, fallback < 5% of box | `final_stage2_gray.json` (sam), `ops/tools/stage2_a20.py` (FALLBACK_FRACTION 0.05) |
| Threshold 0.711 (0.7107463479); validation 0.783 [0.757, 0.809]; earlier setup 0.790 (0.78967); seed thresholds 0.814 / 0.739 / 0.785; seed macro-F1 0.753 / 0.764 / 0.766 (mean 0.761, gain 0.022); OTHERS caught 66.5 / 61.3 / 62.4 / 58.3%; coral thrown 4.9%; accuracy 77.4%; Tables [16], [17] (precision from the confusion columns) | `ops/results/stage2_s100_rgb_gray/comparison.json` (ensembles.Gray, per_seed.Gray, bootstrap.ci95.Gray, ensembles.S100.macro_f1) |
| Table [14] (epochs, best epoch, val score, n_train / n_val, seconds 1,479.8-2,144.0 s) and the 6,703 record | `ops/results/stage2_runs.csv` rows c983eedfc0, d7680fe660, f1b348a803, e6eb92f761, 462b8c4329, a9a21831ee; `final_stage2_gray.json` training |
| Classifier session ~1.8 h (6,453 s); L4 torch 2.14.1 / torchvision 0.29.1 | `ops/results/a20_run_review/elapsed.json`, `runtime.json` |
| Re-used test: 1,025 patches, 188 images, macro-F1 0.806 [0.778, 0.833]; per-class P / R / F1 (Table [21]); coral thrown 5.4%, OTHERS caught 46.9%; accuracy 77.8% (797 / 1,025); Part A 0.779 (390, acc 74.1%, coral thrown 8.6%); Part B 0.824 (635, acc 80.0%, coral thrown 3.1%); T4, FP32 | `ops/results/stage2_three_ensemble_test_hybrid/result.json` (ensembles.Gray, parts.Gray.A/B, bootstrap.ci95.Gray; accuracy = trace / sum of the confusion arrays, computed here without printing them); LOG V2-0310 |
| Part A class counts 185 / 73 / 68 / 47 / 18; kappa table; 19 corrected labels; 173 drawn / 5 empty / 168 | as first revision |
| Integrity: 0 of 30 detector test images in detector training; 0 Part A / Part B images in classifier train or val; 0 of 8,844 patches byte-identical to 2,054 test files; 12 of 20 / 89 of 150 quadrats shared (other month only); 128 / 10 / 10 / 10 shared images | LOG V2-0204, V2-0323; computed here from `ops/results/coralnet_photo_roles.csv` + b19_review labels (overlap.py; photo lists only, no test labels) |
| E2E set 1,199 patches / 268 images; 10 validation images excluded | LOG V2-0318, V2-0320 |
| Web app: 200 per batch, 10 MB, 2 MP / dark < 40 / bright > 220 / blur < 15, 1 km, ~300 m, max not sum, 6 reject reasons, 3 checks, roles, colours | `webapp/CoralDAC/lib/ingest.ts`, `components/upload/upload-flow.tsx` (SNAP_KM = 1), `CHANGES.md` v8-v8.2, `components/review/review-queue.tsx`, `lib/store.tsx`, `lib/stats.ts`, `lib/classes.ts` |
| Pipeline server (`/classify`, `/health`, square crop, EXIF orientation, fingerprints, temp folder); live check GOPR2916: 11 colonies (LC 4, PB 2, DCA 1, OTHERS 4), same 11 boxes as the V2-0326 unit, 3 matched colonies within 5e-5, 208.6 s on the shared laptop CPU; browser upload not exercised | LOG V2-0328; `ops/tools/coraldac_api.py` (not opened in this session; described from the LOG entry) |
| Demo data: 42 images, 6 stations, 36 approved / 6 pending, 850 boxes; none in any test role | `webapp/CoralDAC/lib/data/demo-archive.json` checked against `coralnet_photo_roles.csv` (29 s2_train, 8 s2_val, 4 det_train+s2_train, 1 det_val+s2_val) |

## 9. Independent number check (numbers-checker, 2026-11-10) and corrections applied
About 190 numbers re-derived and matched; 0 numeric mismatches; about 12 not verifiable without test labels or a source file (carried from LOG/first revision: first-package test box counts, Part A class counts, 43 Part B changes, 19 Part A corrections, the 0-identical-files check). Batch 1 "300 images": only 279 images hold patches in the labels file; check the wording.
Corrected in the draft (scope only, no new numbers): (1) pre-filled boxes: 8 of the 10 second-package test images (FB074 and FB078 were boxed by labeller A from empty images, LOG V2-0190/0191); (2) "no test image was ever used for training" -> "no test image was part of the planned training set", and the 8,844-patch check now says it covers the planned training set (the final health classifiers' own records list 6,703 training patches; LOG V2-0295/0296/0311: a later-modified run archive held 370 Batch-9 files byte-identical to test-export files; provenance closed by Rai without the hash check); (3) "every result ... confidence interval" -> "the main results".
Still for Rai (not changed): the re-used test compared three ensembles (earlier setup 0.677, plain colour 0.826, background gray 0.806; validation gap Gray - earlier -0.66 pp vs test +12.85 pp) and the draft reports Gray only; the combined detector's precision-0.67 operating point was chosen after validation and test numbers were seen (final_detector_e3x_combined.json); three Stage 2 test uses in total.
