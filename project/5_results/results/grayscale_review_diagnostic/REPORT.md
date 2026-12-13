# Matthew-reviewed validation labels: fixed-model diagnostic

Rai authorized the reviewed labels to supersede current labels for subsequent work (A19). This is a post hoc, model-assisted review: original labels were preselected and RGB/grayscale predictions visible. Original keys and scores are retained.

171 class labels changed, 290 reviewed labels confirmed, 13 UNSURE rows excluded from scoring but retained in the data. Training rows are unchanged. Both models are scored on exactly the same eligible rows. No inference, model training or threshold refit occurred.

| Label key / population | Patches | RGB macro-F1 | Background grayscale macro-F1 | Gray minus RGB |
|---|---:|---:|---:|---:|
| Original key, all original validation | 1258 | 0.6992 | 0.7043 | +0.0052 |
| Original key, same retained subset | 1245 | 0.7038 | 0.7091 | +0.0054 |
| Matthew-reviewed key, retained subset | 1245 | 0.7866 | 0.8296 | +0.0431 |

The middle row isolates the small effect of removing the 13 unresolved cases; the change between the middle and last row comes from revised labels only, not new learning. The reviewed-key headline uses 1,245/1,258 patches (98.97%) across 278 photos.

| Class | RGB F1 | Gray F1 | RGB recall | Gray recall |
|---|---:|---:|---:|---:|
| LC | 0.8331 | 0.8763 | 81.19% | 85.40% |
| PB | 0.7238 | 0.7840 | 78.41% | 85.23% |
| DC | 0.8415 | 0.8509 | 85.56% | 87.22% |
| DCA | 0.7478 | 0.8072 | 81.29% | 86.45% |

Paired photo-bootstrap 95% interval for gray minus RGB: [+0.0209, +0.0659] (2,000 resamples). This interval is conditional on the revised labels and fixed original threshold; it does not account for model-visible review or model-error-based selection of the reviewed cases. It is not independent confirmation of a grayscale advantage.

The 0.8296 score is macro-F1, not accuracy or a test result; PB F1 remains 0.7840. Do not describe the label-driven score increase as an improvement from retraining or a new pass on a test. This is one seed; no model adoption occurred.

## Current label files

- data/stage2-crops/b17s100_review20261107/labels_consensus.csv: 5,599 training / 1,245 used validation patches.
- data/stage2-crops/b19_review20261107/labels_consensus.csv: 7,599 training / 1,245 used validation patches.
- ops/configs/current_stage2_labels.json is the current-label pointer. Frozen historical dataset files and final model configs are unchanged.
- data/stage2-crops/validation_review20261107/labels.csv is the canonical diagnostic key for the original 1,258 prediction IDs; it retains the 13 new UNSURE statuses.

Old Colab packages remain pinned to their historical label keys. They must be rebuilt to represent the A19 labels; do not assume an existing zip uses the updated labels.

## Recommendation

Continue with a matched three-seed health comparison using the updated S100 validation key and unchanged S100 training patches, original colour filter, SAM settings and recipes. Because early stopping now uses different validation labels, retrain both seed-0 health arms as well as seeds 1 and 2: six health runs, rather than mixing the old-key seed-0 models with newly stopped seeds. Old seed-0 results remain diagnostic evidence. Reuse existing masks. No such training has been launched.

Calibration: prior gray/RGB health seeds took 642.8 + 485.5 seconds. Three pairs at that rate are 56.4 minutes of training; with predictions/setup/checkpoint IO and changed stopping epochs, estimate about 1.0–1.2 L4 hours. Training is still validation-selected and the labels model-assisted; all such results must carry that description. G7/adoption and G1 remain separate.

## Verification

The producer executes the exact existing project scores() AST without loading GPU modules or test data. A separate checker independently reconstructed predictions from saved softmax arrays and re-derived all three score/confusion tables, reviewed-key paired bootstrap intervals, and every applied CSV row without importing the producer. All match. No label corrections affect a training row; all unreviewed and pre-existing excluded rows match original files exactly.
