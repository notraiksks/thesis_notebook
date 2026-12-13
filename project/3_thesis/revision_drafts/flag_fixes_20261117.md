# Decided Fixes, Second Set (2026-11-17)

Each item shows the current text and the revised text. These are the changes the researchers decided on 2026-11-17, after the first fixes tab. The image sizes in 4.2.1 and 4.2.2.2 stay as they are.

## Chapter 1, 1.2.1 General Objective

Current text. The general objective of this study was to design and evaluate a dual-stage pipeline that combines YOLOv8 object detection, SAM 2.1 segmentation, and ResNet50 classifiers for the spatial identification and health assessment of coral colonies in underwater imagery, and to present the aggregated results as a station-level heatmap in an interactive web application.

Revised text. The general objective of this study was to design and evaluate a two-stage pipeline that combines YOLOv8 object detection, SAM 2.1 segmentation, and ResNet50 classifiers for the spatial identification and health assessment of coral colonies in underwater imagery, and to present the aggregated results as a station-level heatmap in an interactive web application.

## Chapter 1, 1.2.2 Specific Objectives

The detector measure is called mAP50 throughout the paper.

Current text. Evaluated the detector with recall, precision, F1-score, and AP50, and the classification models with macro-F1, per-class precision, recall, and F1-score, and accuracy.

Revised text. Evaluated the detector with recall, precision, F1-score, and mAP50, and the classification models with macro-F1, per-class precision, recall, and F1-score, and accuracy.

## Chapter 4, Table 1 Training Configuration of the YOLOv8m Detector

Current text. Warm-up | 3 epochs, and the mosaic turned off for the last 10 epochs

Revised text. Warm-up | 3 epochs

## Chapter 4, 4.2.2.6 Cropping Detected Colonies and Expert Annotation, first paragraph

Current text. This image patch is what the ResNet50 models see, and the same cutting is applied to the boxes of the final detector when the pipeline runs.

Revised text. This image patch is what the ResNet50 models see, and the pipeline cuts the boxes of the combined detector in the same way.

## Chapter 4, 4.3.1.1 Functional Requirements

Current text. Each analyzed upload is counted on the map, and only the uploader can correct the class of a colony, change the station, or delete the upload.

Revised text. Each analyzed upload that has a station is counted on the map, and only the uploader can correct the class of a colony, change the station, or delete the upload.

## Chapter 4, 4.8.1 Data Partitioning Strategy, paragraph after Table 9

Current text. The detector test consists of 30 CoralNet test images boxed by the researchers on which the combined detector was evaluated.

Revised text. The 28 Roboflow test images were kept aside, since the detector was evaluated on CoralNet images. The detector test consists of 30 CoralNet test images boxed by the researchers on which the combined detector was evaluated.

## Chapter 4, 4.8.2 Verification of YOLOv8 Model

Current text. Mean Average Precision at IoU 0.5:

Revised text. Mean Average Precision at IoU 0.5 (mAP50):

Current text. Since this is single-class detection, mAP@0.5 equals the Average Precision for the coral class.

Revised text. Since this is single-class detection, mAP50 equals the Average Precision for the coral class.

If the equation image shows mAP@0.5, it should show mAP50.

## Chapter 5, 5.4.1 Detector Test

Current text. On the 30 CoralNet test images, the combined detector found 73.9% of the colonies boxed by the researchers (95% CI [66.4%, 81.1%]), with a precision of 68.4%, an F1 of 71.0%, and an AP50 of 73.3%.

Revised text. On the 30 CoralNet test images, the combined detector found 73.9% of the colonies boxed by the researchers (95% CI [66.4%, 81.1%]), with a precision of 68.4%, an F1 of 71.0%, and an mAP50 of 73.3%.

Table 10, last column header. Current text. AP50. Revised text. mAP50.

## Chapter 5, 5.4.2 Classifier Test

The filter result promised in 4.8.3 is added before the sentence on the OTHERS class.

Current text. The OTHERS class was the weakest part of the cascade, since the filter caught only 52.2% of the OTHERS patches and the cascade labeled most of the rest as Living Coral or Dead Coral with Algae.

Revised text. The filter threw away only 4.2% of the coral patches as OTHERS. The OTHERS class was the weakest part of the cascade, since the filter caught only 52.2% of the OTHERS patches and the cascade labeled most of the rest as Living Coral or Dead Coral with Algae.

## Chapter 5, 5.4.3 Complete Pipeline on the Validation Images

The 1,199 labeled patches include the OTHERS patches, so they are not all colonies.

Current text. On the 268 validation images, the complete pipeline found 908 of the 1,199 labeled colonies (75.7%) and classified them with a macro-F1 of 80.1% (95% CI [77.0%, 82.9%]), the same as the classifier on the stored patches of these colonies.

Revised text. On the 268 validation images, the complete pipeline found 908 of the 1,199 labeled patches (75.7%), including the OTHERS patches, and classified them with a macro-F1 of 80.1% (95% CI [77.0%, 82.9%]), almost the same as the 80.2% of the classifier on the stored patches.

## Chapter 6, 6.1 Summary of Findings

Current text. Complete pipeline. On the 268 validation images, the complete pipeline found 75.7% of the labeled colonies and classified them with a macro-F1 of 80.1%.

Revised text. Complete pipeline. On the 268 validation images, the complete pipeline found 75.7% of the labeled patches, including the OTHERS patches, and classified them with a macro-F1 of 80.1%.

## Chapter 6, Table of Objectives

Current text. Evaluated the detector with recall, precision, F1-score, and AP50, and the classification models with macro-F1, per-class precision, recall, and F1-score, and accuracy.

Revised text. Evaluated the detector with recall, precision, F1-score, and mAP50, and the classification models with macro-F1, per-class precision, recall, and F1-score, and accuracy.
