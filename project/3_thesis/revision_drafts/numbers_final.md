# Numbers for Chapters 4-6 (final setup) with sources -- not part of the paper

Written 2026-11-12 for the revision of Chapters 4-6 (Rai's request). Final setup: detector `ops/configs/final_detector_e3x_combined.json`,
Stage 2 `ops/configs/final_stage2_gray_b20.json` (same models as the tested config `reproduction/untrained_models/13_stage2_final_setup/final_stage2_gray_new.json`).
Rule for the paper: final workflow only; no test-history wording; Part B class counts and test confusion matrices are not printed.
Detector numbers are unchanged from `REVISION_NOTES_v2.md` section 8 (already checked 2026-11-10).

| # | Number | Value | Source (field) |
|---|---|---|---|
| 1 | Classification patches used / excluded | 8,844 used of 8,897; 37 small (< 100 px), 16 UNSURE (13 + 3) | `data/stage2-crops/b20/labels_consensus.csv` (status) |
| 2 | Training patches (filter / health) | 7,599 / 6,703 | same file (split=train); `runs/stage2/*/run.json` n_train |
| 3 | Training by class | LC 2,324, PB 1,735, DC 1,603, DCA 1,041, OTHERS 896 | same file |
| 4 | Validation patches (filter / health) | 1,245 / 1,051 | same file (split=val); run.json n_val |
| 5 | Validation by class | LC 452, PB 264, DC 180, DCA 155, OTHERS 194 | same file |
| 6 | Outline cleaning | pieces < 2% of the box dropped, holes < 1% filled, outline widened by 2% of the box, no centre point; fallback to the original patch when the mask is < 5% of the box | `final_stage2_gray_b20.json` sam.outline, sam.fallback |
| 7 | Filter runs (seed 0/1/2) | epochs 18 / 22 / 23, best 10 / 14 / 15, val balanced accuracy 0.824 / 0.816 / 0.832, 1,621.8 / 1,984.5 / 2,073.8 s | `runs/stage2/{ed0581e850,e19aa5d68b,4cb476b7f9}/run.json` |
| 8 | Health runs (seed 0/1/2) | epochs 15 / 16 / 18, best 7 / 8 / 10, val macro-F1 0.821 / 0.812 / 0.820, 1,192.4 / 1,274.1 / 1,569.9 s | `runs/stage2/{38bd59ff8c,f4972808ae,1c793f1886}/run.json` |
| 9 | Training GPU | Colab T4 (cuda:0) | run.json device; LOG V2-0349 |
| 10 | Filter threshold | 0.6626 (66.3%); rule: smallest threshold keeping >= 95% of coral on the 1,245 validation patches | `final_stage2_gray_b20.json` filter_threshold_p_others, filter_threshold_rule |
| 11 | Validation macro-F1, stored patches | 0.7837 (1,245 patches) | `final_stage2_gray_b20.json` validation.stored_patches_macro_f1; `reproduction/untrained_models/13_stage2_final_setup/comparison.json` |
| 11b | Validation per class, stored patches | F1 LC 0.833, PB 0.702, DC 0.811, DCA 0.789; OTHERS caught 67.5% (131 of 194); coral thrown out 4.95% (52 of 1,051, so 95.05% kept); accuracy 77.6% (5 classes) | recomputed by numbers-checker 2026-11-12 from `runs/stage2/<6 runs>/val_outputs.npz` + `data/stage2-crops/validation_review20261107/labels.csv` (status used) and the config cascade |
| 12 | Complete pipeline on validation photos | 268 photos, 1,199 labelled boxes, 908 matched (75.7%); matched macro-F1 0.8005 [0.7698, 0.8286]; F1 LC 0.839, PB 0.699, DC 0.866, DCA 0.798; coral thrown out 4.3%, OTHERS caught 65.2%; mean health recall end to end 0.634 [0.599, 0.667]; SAM fallback 0%; median 2.08 s per photo on an L4 GPU | `ops/results/e2e_gray_val/l4_new/result.json` (coverage_all, NEW_matched, NEW_macro_f1_ci95, NEW_end_to_end_mean_health_recall(_ci95), mask_fallback_share, timing) |
| 13 | Coverage per class (validation) | LC 83.2%, PB 80.2%, DC 86.8%, DCA 67.1%, OTHERS 48.4% | same file, coverage_per_label |
| 14 | Stage 2 test | 1,025 patches, 188 photos; macro-F1 0.8244 [0.8001, 0.8471]; F1 LC 0.846, PB 0.760, DC 0.867, DCA 0.824; recall LC 0.830, PB 0.796, DC 0.824, DCA 0.927, OTHERS caught 52.2%; coral thrown out 4.17%; accuracy 821 / 1,025 = 80.1% | `ops/results/stage2_test_b20/result.json` (pooled; accuracy = trace of pooled.confusion / n) |
| 15 | Test by part | Part A 0.8175 (390 patches), Part B 0.8280 (635); coral thrown out A 5.6%, B 3.1% | same file, parts.A / parts.B |
| 16 | Test SAM fallback | 0.1% (1 of 1,025) | same file, mask_fallback_share |
| 17 | Test inference | L4 GPU, torch 2.14.1+cu130, 225 s | same file, inference |
| 18 | Training images vs test images | 0 test images in the training data of the final setup | LOG V2-0352 |
| 19 | Web app example archive | 42 photos, 6 stations; final-pipeline output (pending: run of 2026-11-12) | `webapp/CoralDAC/lib/data/demo-archive.json`; `ops/results/coraldac_demo/` |

## Independent check (numbers-checker, 2026-11-12)
Rows 1-17 MATCH (0 mismatches); row 18 is a LOG claim (V2-0352 hash check), not re-derived. Wording points: the 0.7837 uses the same
1,245 patches that fixed the threshold and chose the best epochs, so call it the validation score, not an estimate of new data; report the
complete-pipeline 0.8005 (matched boxes, 75.7%) together with the end-to-end mean health recall 0.634; Part B n = 635 (CLAUDE.md says 636).
