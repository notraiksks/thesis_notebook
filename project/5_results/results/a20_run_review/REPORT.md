# Saved A20 outputs: scores verified, run provenance unresolved — V2-0296

CORRECTION (V2-0296): Rai explains that the leakage exercise was uploaded after training ended and identifies original ZIP39b44a6f...78386f /manifest F65E74CB...9232EA. Current Drive manifest matches that original. The modified archive inspected earlier demonstrably contained370 test-image replacements, but its presence after training does not alone establish use in the intended training run. Saved out_a20/IDENTITY.json still names53a7b3db...8423f62 and its input manifests/health train count match the altered inputs, so output provenance remains unresolved. The scores below are independently verified for these saved outputs; attribution to Rai's intended clean run or confirmed training leakage is withheld pending identification of the correct outputs. Historical audit observations below concern the snapshot inspected, not proof of upload chronology.

[EVIDENCE] Nine saved model outputs completed and all completion-file hashes were verified. The modified archive inspected earlier differs from the approved clean A20 bundle; its attribution to Rai's intended training run is unresolved after the upload-timing clarification. No test scoring was performed during this review.

| Validation F1 | RGB | Background gray |
|---|---:|---:|
| LC | 83.97% | 82.92% |
| PB | 71.62% | 72.86% |
| DC | 82.78% | 81.46% |
| DCA | 77.96% | 76.01% |
| OTHERS | 68.80% | 68.80% |
| Macro-F1 (four health classes) | 79.08% | 78.31% |

| Validation recall | RGB | Background gray |
|---|---:|---:|
| LC | 85.18% | 80.53% |
| PB | 71.21% | 77.27% |
| DC | 82.78% | 80.56% |
| DCA | 78.71% | 78.71% |
| OTHERS | 66.49% | 66.49% |

| Seed | RGB macro-F1 | Gray macro-F1 |
|---|---:|---:|
| 0 | 75.92% | 75.33% |
| 1 | 77.30% | 76.35% |
| 2 | 75.09% | 76.59% |

Individual-seed rgb mean 76.10%, sample SD 1.12 percentage points; this is distinct from the ensemble score.

Individual-seed gray mean 76.09%, sample SD 0.67 percentage points; this is distinct from the ensemble score.

Gray minus RGB: -0.769 percentage points; paired photo-bootstrap 95% CI [-2.536, 1.016] points (2,000 draws). Gray does not meet +2 point eligibility. Validation labels are model-assisted; these intervals do not account for label review or tuning.

Validation remains the approved 1,245 patches/278 photos with identical crop IDs, photo IDs and labels. Same shared RGB filter and rule-selected threshold are used in both branches. Confusion matrices, per-seed scores and raw D8 probabilities are preserved alongside this report.

## Differences in the previously inspected archive

Actual run ZIP SHA256: 53a7b3db5f59569316fa81b0512c1d30fbb3463b868f07da63e25a6368423f62

Approved ZIP SHA256: 39b44a6f4e5e958b9ddc7cff2848b1df6c12f11feeef451fdcdec1bb5c78386f

In that inspected archive,370 Batch9 JPEGs were replaced by byte-identical test-export patches: 208 PartA and162 PartB. Their original Batch9 filenames, declared source-photo IDs and split=train were retained;366 labels changed. Both input CSVs and package hashes changed; no source-code file hash changed. This describes archive contents, not when it was uploaded or which training session used it.

All370 replaced JPEG members were independently hashed against the test-export hash registry. Their hashes also occur in the saved RGB/gray input manifests, whose identity references the modified ZIP. Saved run records report train counts7599 for filters and6703 for health (clean proposal6578); validation1245/health1051. These records are internally consistent with altered inputs, but their relationship to the intended clean run and later uploaded exercise remains unresolved.

If these saved input records describe the training inputs actually used, those models would not yield an independent result on the original test set. Do not attribute that condition to Rai's intended clean run until output provenance is resolved. The saved validation scores do not quantify leakage benefit without a matched control. No adoption or test scoring is authorized by this review. Original approved local training delivery and source test data were not modified.

## Execution

NVIDIA L4; torch2.14.1+cu130, torchvision0.29.1+cu130, Pillow11.3.0, numpy2.4.6. Three concurrent jobs. Orchestration elapsed 1.7926 L4 hours (1h47m33s), excluding notebook SETUP and any prior runtime. This is elapsed runtime, not a sum of overlapping model durations. Actual Compute Units and successful runtime release cannot be established from Drive files alone.

The periodic progress.json stopped at8 completed; FINAL_COMPLETE.json and nine independently verified COMPLETE records establish9/9. This is a stale last heartbeat, not an unfinished model.

Independent verification reimplemented confusion/F1/recall, seed and ensemble averaging, fixed-rule filter threshold, paired photo bootstrap from raw saved probabilities without importing training/evaluation code. All reported metrics and intervals match. File integrity includes every completed model weights/history/run/predictions hash and the whole run ZIP. See independent_numbers.json, file_integrity.json and input_drift.json.
