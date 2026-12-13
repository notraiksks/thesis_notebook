# Notes for `thesis-project_revision.md` (not part of the paper)

Written 2026-11-12. Revision of `writeup/docs/thesis-project.docx` (Rai's version of 2026-11-12 17:01): title page, Abstract,
Chapter 1, Chapter 4, Chapter 5, and Chapter 6 (the document holds no Chapters 2-3). Rules applied (Rai): final workflow only (no experiments, earlier setups,
old scores); no test-history wording, no "tested once / first time" claims; paragraphs in Rai's style; American spelling; Rai's own
sentences kept unless a fact changed. Numbers: `numbers_final.md` (independently checked 2026-11-12) and `REVISION_NOTES_v2.md` section 8
(detector, data; checked 2026-11-10).

## 1. For Rai to decide or confirm

| # | Where | Issue |
|---|---|---|
| 1 | 4.2.1 "Expert Annotations", 1.2.2, 1.4, 4.2.2.3, 4.2.2.6 | Your text says the annotations "were made by the researchers" and reviewed by biologists. The project records name the two biologists as the boxers and labellers (biologist A: boxes, all labels from batch 3 on, test labels; biologist B: boxes, batches 1-2). I kept your paragraph in 4.2.1 as written, and wrote my new sentences in the passive ("were boxed", "were labelled") so they do not state who did it. Please make the attribution match what happened. |
| 2 | 4.2.2.3, 5.4.1, 6.3 | Kept: the second package's boxes started from the detector's boxes (8 of its 10 test images). This explains the higher recall on those images. Your earlier text had dropped it; remove it only if you accept that the reader cannot see why. |
| 3 | 4.2.2.6 | One neutral sentence on review rounds ("The labels were checked again in review rounds, and the 16 patches that remained UNSURE were left out"). No counts, no dates. |
| 4 | Removed (false for the final setup) | "Each stage was tested once", "each final test was run only once", "a single test run", "the honest reporting of a result that missed its target", "simulated placeholders", "not yet integrated". Replaced with neutral statements. Nothing about test history was added. |
| 5 | 4.7.3 Table 6 vs 5.2.1 | The budget lists a Dell Inspiron and an ASUS TUF; the project records show the work ran on a Lenovo ThinkPad T480 laptop plus Google Colab (Pro). Add the T480 / Colab subscription if they belong in the budget; Table [14] needs the T480 processor model. |
| 6 | Title page | Date changed from October 2026 to November 2026. |
| 7 | 4.7.1, 4.7.2, Tables 3-6 | Timelines, roles and budget tables kept unchanged (placeholders in the markdown); renumber after the new Tables [3] and [4]. |
| 8 | 4.4, 4.5 | Future tense changed to past. 4.5 corrected: XD38M was never used (Roboflow + CoralNet), heatmap is one quantity at a time, not four layers. |
| 9 | 4.6 | Tool tables corrected to what was used: PyTorch/torchvision (not TensorFlow), torchvision transforms (not Albumentations), Ultralytics 8.4.173, Next.js 16.3 / React 19.2; FastAPI and Supabase removed (not used; the model server is a small Python server). |
| 10 | 4.2.2.11 heading | "Carthogenic" -> "Cartographic". Heatmap measure renamed "Affected coral (%)" as in the app. |

## 2. Placeholders still open

| Placeholder | Fill from |
|---|---|
| 4.8.4, 4.8.5, 5.1.2 `[PENDING ...]`, 6.3 last row | Web-app checks after the 42-photo run is written into the app (running 2026-11-12) |
| 5.4.4 `[PENDING: Figure [15]]` | One example photo of the app (final pipeline output) |
| 5.1.1 `[VERIFY: images in both detector training and classification patches]` | Count from the photo-role list (not recomputed this session) |
| 5.1.1 `[PENDING: notebook checks]` | After `notebooks/trained_models` is rebuilt for the final setup |
| 5.2.1 `[PROCESSOR MODEL]`, `[NOT RECORDED]` | Laptop model; Colab Python version not in the run records |
| 4.2.2.12 upload sentence | "classified by the pipeline on a model server": true when the local server runs; if the server is hosted online later, no change needed |

## 3. Figures to remake (no numbers in figures)

Figure 3 (conceptual framework: combined detector, SAM gray step), Figure 7 (activity diagram: no approval gate; skip location),
Figure 9 (development approach), Figure 11 (gray examples, `ops/reports/gray_adviser/gray_examples_1.png` style with the final outline cleaning),
Figure [12] (app screens, after the run), Figure [13] (detector training curves, runs d4741280c7 / 1c09c8c53f / 8e2a325430),
Figure [14] (classifier curves: `runs/stage2/{ed0581e850,e19aa5d68b,4cb476b7f9,38bd59ff8c,f4972808ae,1c793f1886}/history.csv`), Figure [15] (sample image).

## 4. Numbers computed in this session (not in `numbers_final.md`)

- Validation, final ensemble on 1,245 patches: per-class precision/recall, confusion matrix (Table [20]), 95% CI [0.754, 0.810] (image bootstrap, 278 images, 2,000 draws, numpy default_rng(0)); from `runs/stage2/<6 runs>/val_outputs.npz` + `data/stage2-crops/validation_review20261107/labels.csv`.
- Single seeds on validation (Table [18]): each with its own 95% threshold (0.797 / 0.801 / 0.758), macro-F1 0.761 / 0.764 / 0.772, OTHERS caught 57.2 / 61.9 / 63.9%. My threshold rule gives 0.6639 for the ensemble vs 0.6626 in the config (tie handling); the macro-F1 is identical (0.7837). Table [18] lists the config threshold for the ensemble.
- Test per-class precision (Table [24]) from the pooled confusion matrix in `ops/results/stage2_test_b20/result.json`: LC 386/447, PB 144/198, DC 117/128, DCA 115/155, OTHERS 59/97. Accuracy Part A 306/390, Part B 515/635.
- Not printed on purpose: test confusion matrix, per-class test patch counts (they would expose the Part B class distribution).
