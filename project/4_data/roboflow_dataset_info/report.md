# Detector dataset report

Created 2026-10-16T19:38:18 by ops/tools/prepare_detector_data.py

| Item | Value |
|---|---|
| downloads | `[{"dataset": "coral-quadrat-2", "version": 1, "zip_sha256": "fe855ea1f5dc288d34a29727557a8f31e174e6e776b63957c8c25d7411e1e088", "augmentation": {}}, {"dataset": "coral-quadrat-md", "version": 1, "zip_sha256": "9ed98dc66b28a9d623e4ea0ad5ae4341142857a33d88bce284787f38a07eb0ee", "augmentation": {}}]` |
| images_read | `469` |
| images_by_dataset_and_upstream_split | `{"coral-quadrat-2|test": 29, "coral-quadrat-2|train": 136, "coral-quadrat-2|valid": 29, "coral-quadrat-md|test": 55, "coral-quadrat-md|train": 165, "coral-quadrat-md|valid": 55}` |
| dedup | `{"copy_by_stem_cross_dataset": 188, "copy_by_stem_same_dataset": 2, "same_stem_but_dissimilar(review)": 2, "same_stem_cross_dataset_NOT_linked(different picture)": 2, "copy_by_identical_bytes": 188, "copy_by_dhash": 1}` |
| excluded | `{"copy_of_kept_image": 190}` |
| kept_images | `279` |
| kept_by_split | `{"train": 223, "val": 28, "test": 28}` |
| kept_by_split_and_dataset | `{"test|coral-quadrat-2": 1, "test|coral-quadrat-md": 27, "train|coral-quadrat-2": 7, "train|coral-quadrat-md": 216, "val|coral-quadrat-2": 1, "val|coral-quadrat-md": 27}` |
| empty_images_by_split | `{"train": 9, "val": 1, "test": 1}` |
| boxes_by_split | `{"train": {"n_boxes": 2879, "median_w": 0.149, "median_h": 0.154, "share_w_below_1pct": 0.001}, "val": {"n_boxes": 401, "median_w": 0.131, "median_h": 0.126, "share_w_below_1pct": 0.0}, "test": {"n_boxes": 322, "median_w": 0.157, "median_h": 0.152, "share_w_below_1pct": 0.0}}` |
| groups | `{"n": 277, "largest": 2}` |

## Label statistics

| Key | Count |
|---|---|
| coral-quadrat-2|box | 2398 |
| coral-quadrat-2|class|acropora branching | 233 |
| coral-quadrat-2|class|acropora tabulate | 105 |
| coral-quadrat-2|class|encrusting | 693 |
| coral-quadrat-2|class|foliose | 150 |
| coral-quadrat-2|class|massive | 273 |
| coral-quadrat-2|class|mushroom | 219 |
| coral-quadrat-2|class|non acropora branching | 502 |
| coral-quadrat-2|class|submassive | 223 |
| coral-quadrat-2|dropped_class | 219 |
| coral-quadrat-2|dropped_whole_frame | 12 |
| coral-quadrat-md|box | 3954 |
| coral-quadrat-md|class|acropora branching | 342 |
| coral-quadrat-md|class|acropora tabulate | 133 |
| coral-quadrat-md|class|encrusting | 913 |
| coral-quadrat-md|class|foliose | 201 |
| coral-quadrat-md|class|massive | 812 |
| coral-quadrat-md|class|mushroom | 314 |
| coral-quadrat-md|class|non acropora branching | 989 |
| coral-quadrat-md|class|submassive | 250 |
| coral-quadrat-md|dropped_class | 314 |
| coral-quadrat-md|dropped_whole_frame | 11 |

## CoralNet look-alikes (excluded with their group)

- coral-quadrat-2 PC020131_JPG.rf.16f7dd6b8f2c1494eaf70875fa9c4bad.jpg ~ D:\Documents\Thesis\Phase_2\CoralNet-Test-Images\Coral Garden\2024_AUG_CG_S\2024_AUG_CG_S_T3\GOPR4977.JPG (distance 10) - reviewed: different scene, KEPT
- coral-quadrat-2 PC030010_JPG.rf.e90336ed8e0c644c99ddb4d35a89caae.jpg ~ D:\Documents\Thesis\Improvement\Detector-Boxing\images\DB027_GOPR3751.JPG (distance 10) - reviewed: different scene, KEPT
- coral-quadrat-2 PC030044_JPG.rf.d21dfb011d19e88cf6b1ed2b5f2cb00f.jpg ~ D:\Documents\Thesis\Phase_2\CoralNet-Test-Images\Sapangan (Deep Only)\2024_AUG_SAP_D\2024_AUG_S_T1\GOPR4724.JPG (distance 9) - reviewed: different scene, KEPT
- coral-quadrat-2 PC030040_JPG.rf.24c2d1804579b1dcbf335665e209b709.jpg ~ D:\Documents\Thesis\Improvement\Detector-Boxing\images\DB045_GOPR4809.JPG (distance 10) - reviewed: different scene, KEPT
- coral-quadrat-md P3150036_JPG.rf.2f69b1367ab855d506a4e437caa4f000.jpg ~ D:\Documents\Thesis\Phase_2\CoralNet-Test-Images\Coral Garden\2024_AUG_CG_S\2024_AUG_CG_S_T2\GOPR4927.JPG (distance 9) - reviewed: different scene, KEPT
- coral-quadrat-md P3160027_JPG.rf.9e472792a210a2e2b24ccc27ac8060ab.jpg ~ D:\Documents\Thesis\Phase_2\CoralNet-Test-Images\Coral Garden\2024_AUG_CG_S\2024_AUG_CG_S_T1\GOPR4831.JPG (distance 10) - reviewed: different scene, KEPT
- coral-quadrat-md P3150136_JPG.rf.938e8b820101817e9916bad69bac18b7.jpg ~ D:\Documents\Thesis\Improvement\Detector-Boxing\images\DB007_GOPR3493.JPG (distance 9) - reviewed: different scene, KEPT
- coral-quadrat-md PC020131_JPG.rf.d1623868d25d3b13066810c0fdc35333.jpg ~ D:\Documents\Thesis\Phase_2\CoralNet-Test-Images\Coral Garden\2024_AUG_CG_S\2024_AUG_CG_S_T3\GOPR4977.JPG (distance 10) - reviewed: different scene, KEPT
- coral-quadrat-md PC030010_JPG.rf.862cd6d405ad9d3b4f9b51e11ef4e0df.jpg ~ D:\Documents\Thesis\Improvement\Detector-Boxing\images\DB027_GOPR3751.JPG (distance 10) - reviewed: different scene, KEPT
- coral-quadrat-md PC030044_JPG.rf.df37a22880aa6bba39c7b2bbab48d0d3.jpg ~ D:\Documents\Thesis\Phase_2\CoralNet-Test-Images\Sapangan (Deep Only)\2024_AUG_SAP_D\2024_AUG_S_T1\GOPR4724.JPG (distance 9) - reviewed: different scene, KEPT
- coral-quadrat-md PC030040_JPG.rf.834755c5438c377d7195f300670b0bef.jpg ~ D:\Documents\Thesis\Improvement\Detector-Boxing\images\DB045_GOPR4809.JPG (distance 10) - reviewed: different scene, KEPT
