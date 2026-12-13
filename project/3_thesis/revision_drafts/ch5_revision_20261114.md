# CHAPTER 5

# RESULT AND ANALYSIS

This chapter presents the results of the processes carried out to meet the objectives of the study, from the verification of the datasets and the web application to the training, validation, and testing of the models.

### 5.1 Assets Verification

#### 5.1.1 Dataset Verification

**Detector dataset.** The two Roboflow exports contained 469 images. Of these, 190 were copies of images already kept, since most Coral Quadrat 2 images were also present in Coral Quadrat MD, which left 279 unique images. During label cleaning, 533 mushroom boxes and 23 boxes covering almost the whole picture were removed. The look-alike check flagged 11 pictures as close to CoralNet images, and all of them were checked by eye, found to show different scenes, and kept. Table 10 shows the resulting dataset. In addition, 223 tinted copies were made, one for each training picture, with colors taken from 159 different CoralNet images.

Table 10. The detector dataset after cleaning, merging, and removal of duplicates.

|  | Training | Validation | Test | Total |
|---|---|---|---|---|
| Images | 223 | 28 | 28 | 279 |
| Coral bounding boxes | 2,879 | 401 | 322 | 3,602 |
| Images without a coral colony | 9 | 1 | 1 | 11 |

**CoralNet images.** All 1,796 CoralNet images were square-cropped and organized as described in Section 4.2.2.2. The quality of the crops, measured by the peak signal-to-noise ratio, had a median of 41.8 dB and a minimum of 40.0 dB, a level at which the difference from the original cannot be seen. All 1,796 images were found in the folder that their survey metadata assigns them to. Table 11 shows the images by site and depth.

Table 11. CoralNet images by site and depth.

| Site | Depth | Images |
|---|---|---|
| Coral Garden | Shallow | 299 |
| Coral Garden | Deep | 297 |
| Giant Clam | Shallow | 300 |
| Harka Piloto | Shallow | 300 |
| Harka Piloto | Deep | 300 |
| Sapangan | Deep | 300 |
| Total |  | 1,796 |

**Expert bounding boxes.** Table 12 shows the boxes drawn by the annotators on 210 CoralNet images. With the 150 training images listed three times, the final detector training list held 896 image entries per epoch, made up of 223 Roboflow pictures, 223 tinted copies, and 450 CoralNet entries.

Table 12. Bounding boxes drawn by the annotators on the CoralNet images.

| Set | Images | Coral boxes |
|---|---|---|
| Training | 150 | 3,014 |
| Validation | 30 | 661 |
| Test | 30 | 807 |
| Total | 210 | 4,482 |

Ten of the test images were boxed by both annotators, and both sets of boxes are counted in Table 12.

**Classification dataset.** The eight labeling batches produced 8,897 patches. After the 16 UNSURE patches and the 37 patches smaller than 100 pixels were left out, 8,844 patches from 1,447 images remained for training and validation. The test set holds 1,025 patches from 188 further images, which the annotators labeled without seeing any model output. Table 13 shows the patches by class and split, and Figure 12 shows examples of each class. Living Coral was the most frequent class and Dead Coral with Algae the least frequent health class, which is why class weights were used during training.

Table 13. Classification patches by class and split.

| Class | Training | Validation | Test | Total |
|---|---|---|---|---|
| Living Coral (LC) | 2,324 | 452 | 465 | 3,241 |
| Partially Bleached (PB) | 1,735 | 264 | 181 | 2,180 |
| Dead Coral (DC) | 1,603 | 180 | 142 | 1,925 |
| Dead Coral with Algae (DCA) | 1,041 | 155 | 124 | 1,320 |
| OTHERS | 896 | 194 | 113 | 1,203 |
| Total | 7,599 | 1,245 | 1,025 | 9,869 |

Figure 12. Example training patches of each class.
[Insert writeup/figures/ch5/fig_patches_by_class.png]

Table 14 shows how closely the two annotators agreed on the patches they both labeled, based on their first, independent labels. Agreement was moderate in batch 1 and substantial in batch 2 (Landis & Koch, 1977). On the 391 test colonies that both annotators labeled, agreement before their consensus meeting was lower (κ = 0.42), which shows that assigning a health state to a colony is not always clear-cut, even for experts.

Table 14. Agreement between the two annotators.

| Patches labeled by both | Raw agreement | Cohen's κ (all six codes) | Cohen's κ (health classes only) |
|---|---|---|---|
| Batch 1 (100 patches) | 66% | 0.51 | 0.54 |
| Batch 2 (100 patches) | 83% | 0.78 | 0.79 |
| Test colonies (391 colonies) | 64% | 0.42 | 0.45 |

**Integrity checks.** None of the 30 detector test images was part of the detector's training data. None of the 188 classifier test images supplied a training or validation patch, and a comparison of the image contents found none of the 8,844 classification patches identical to any test patch. Because the classification patches were grouped by quadrat number, some test images share a quadrat number with training patches taken in the other survey month. A check of seven quadrats photographed in both months showed different scenes in July and August, so this overlap is likely to have little effect. Finally, the process notebooks rebuilt the datasets, checked the trained models, and recomputed the thresholds and scores.

#### 5.1.2 Application Output Verification

Table 15 shows the checks made on the deployed web application and their results, and Figure 13 shows its main screens.

Table 15. Verification of the web application.

| Check | Result |
|---|---|
| Survey images in the database | All 1,796, with 297 to 300 images per station as in the survey records |
| Detections in the database | 41,798 (36,284 CORAL and 5,514 OTHERS), each with an outline and a box within its photograph |
| Station totals | Equal to the sum of the image counts at all six stations |
| Photographs through the image service | All 8 randomly chosen photographs loaded |
| Output compared with a direct pipeline run | The same 13 colonies with the same boxes and classes |
| Upload workflow | Upload, station assignment, and deletion worked, and the application refused an image that is already part of the CoralNet survey |
| Display | Every route displayed correctly in the light and dark themes and at a screen width of 390 pixels |
| Code checks | No errors from the TypeScript compiler and ESLint, and the production build succeeded |

Figure 13. Main screens of the web application: (a) station map with the heatmap, (b) station page, and (c) image page.
[Insert the current map, station, and image screens from Appendix D]

### 5.2 Model Training and Performance Result

#### 5.2.1 Training Environment

Table 16 shows the environment in which the study was conducted. The detectors were trained on Google Colab with an NVIDIA L4 GPU, and the classifiers on Google Colab with an NVIDIA T4 GPU. The classifier test and the complete-pipeline run on the validation images ran on Google Colab with an NVIDIA L4 GPU in full 32-bit precision. Data preparation, the detector threshold, and the detector test ran on the researchers' laptop processor. The three detector runs took 2.15 hours of GPU time in total, and the six classifier runs took 2.70 hours, between 20 and 35 minutes each.

Table 16. Hardware and software environment.

| Item | Detector training | Classifier training | Classifier test and pipeline run | Data preparation and detector test |
|---|---|---|---|---|
| Machine | Google Colab, NVIDIA L4 | Google Colab, NVIDIA T4 | Google Colab, NVIDIA L4 | Laptop, CPU only |
| Python | 3.13 | Not recorded | Not recorded | 3.12 |
| PyTorch (CUDA) | 2.11.0 (13.0) | 2.14.1 (13.0) | 2.14.1 (13.0) | 2.14.1 |
| torchvision | N/A | 0.29.1 | 0.29.1 | 0.29.1 |
| Ultralytics | 8.4.173 | 8.4.173 | 8.4.173 | 8.4.173 |

#### 5.2.2 Detector Training Results

Table 17 shows the training results of the three detector runs on the Roboflow validation split. The runs stopped early after 45 to 51 epochs, with their best epochs between 25 and 31, and reached a mean mAP50 of 68.9%. Figure 14 shows the box loss and the validation mAP50 after each epoch. The validation loss was lowest between epochs 18 and 22 and rose afterwards while the training loss kept falling, and each run stopped after its validation score had not improved for 20 epochs.

Table 17. Training results of the YOLOv8m detectors on the Roboflow validation split.

| Seed | Epochs run | Best epoch | Precision | Recall | mAP50 | mAP50-95 |
|---|---|---|---|---|---|---|
| 0 | 51 | 31 | 66.2% | 66.6% | 69.7% | 37.5% |
| 1 | 45 | 25 | 70.9% | 66.3% | 71.1% | 38.9% |
| 2 | 50 | 30 | 64.2% | 62.8% | 65.8% | 36.4% |
| Mean |  |  | 67.1% | 65.3% | 68.9% | 37.6% |

Figure 14. Training of the three detector runs: (a) training and validation box loss, and (b) validation mAP50, with the best epoch marked.
[Insert writeup/figures/ch5/fig_detector_training.png]

Table 18 shows each detector on its own and the combined detector on the 30 CoralNet validation images. The combined detector found 74.3% of the boxed colonies (95% CI [69.3%, 78.8%]), against 63.7% to 66.6% for the single detectors, at about the same precision of 67.1% (95% CI [61.2%, 71.9%]). With the threshold chosen without the scored image (leave-one-image-out), its recall was 73.8% and its precision 66.8%. Figure 15 shows how the precision of the combined detector changes with its recall and where the chosen threshold lies.

Table 18. Single detectors and the combined detector on the 30 CoralNet validation images.

| Detector | Threshold | Recall | Precision | F1 | AP50 |
|---|---|---|---|---|---|
| Seed 0 | 0.395 | 66.6% | 63.1% | 64.8% | 67.4% |
| Seed 1 | 0.398 | 64.0% | 71.1% | 67.4% | 69.3% |
| Seed 2 | 0.481 | 63.7% | 67.3% | 65.4% | 66.6% |
| Combined detector | 0.514 | 74.3% | 67.1% | 70.5% | 71.0% |

Figure 15. Precision and recall of the combined detector on the 30 CoralNet validation images at every threshold, with the chosen threshold marked.
[Insert writeup/figures/ch5/fig_detector_pr_val.png]

#### 5.2.3 Classifier Training Results

Table 19 shows the training results of the six ResNet50 runs. The filter reached a balanced accuracy between 81.6% and 83.2% on the validation patches, and the health classifier reached a macro-F1 between 81.2% and 82.1% on the coral validation patches. All runs stopped early, after 15 to 23 epochs. Figure 16 shows the training loss and the validation score after each epoch. These validation scores are optimistic, since the same validation patches chose the best epoch.

Table 19. Training results of the ResNet50 models on the validation patches.

| Model | Seed | Training / validation patches | Epochs run | Best epoch | Validation score |
|---|---|---|---|---|---|
| Filter | 0 | 7,599 / 1,245 | 18 | 10 | Balanced accuracy 82.4% |
| Filter | 1 | 7,599 / 1,245 | 22 | 14 | Balanced accuracy 81.6% |
| Filter | 2 | 7,599 / 1,245 | 23 | 15 | Balanced accuracy 83.2% |
| Health classifier | 0 | 6,703 / 1,051 | 15 | 7 | Macro-F1 82.1% |
| Health classifier | 1 | 6,703 / 1,051 | 16 | 8 | Macro-F1 81.2% |
| Health classifier | 2 | 6,703 / 1,051 | 18 | 10 | Macro-F1 82.0% |

Figure 16. Training of the ResNet50 models: (a) training loss, (b) balanced accuracy of the filter, and (c) macro-F1 of the health classifier on the validation patches, with the best epoch marked.
[Insert writeup/figures/ch5/fig_classifier_training.png]

#### 5.2.4 The Final Setup on Validation Data

Table 20 shows the complete cascade on the 1,245 validation patches, with the final ensemble of three seeds and eight versions of each patch beside each seed on its own. Each setup used its own filter threshold, chosen by the rule that keeps 95% of the coral patches. The ensemble reached a macro-F1 of 78.4% and an accuracy of 77.6%, against a mean macro-F1 of 76.6% for the single seeds, and it caught more OTHERS patches while throwing away the same share of coral. Averaging several models and versions of each patch smooths out the errors of any single model.

Table 20. The cascade on the 1,245 validation patches.

| Setup | Filter threshold | Macro-F1 | Coral patches thrown away | OTHERS patches caught |
|---|---|---|---|---|
| Final ensemble (3 seeds × 8 versions) | 0.663 | 78.4% | 5.0% | 67.5% |
| Seed 0 alone | 0.797 | 76.1% | 4.9% | 57.2% |
| Seed 1 alone | 0.801 | 76.4% | 4.9% | 61.9% |
| Seed 2 alone | 0.758 | 77.2% | 4.9% | 63.9% |

### 5.3 Data Testing of the Trained Models

#### 5.3.1 Detector Test

The combined detector was tested on the 30 CoralNet test images with its validation threshold of 0.514. It found 73.9% of the colonies boxed by the annotators (95% CI [66.4%, 81.1%]), and 68.4% of its boxes matched an annotator's box (95% CI [62.0%, 73.7%]), for an F1 of 71.0% and an AP50 of 73.3%. The target recall of 60% was met, and the whole confidence interval lies above it.

To put these numbers in perspective, the two annotators were scored against each other on the ten test images they both boxed. One annotator found on average 84.6% of the other's colonies (82.6% or 86.6%, depending on which annotator served as the reference). Even experts therefore do not draw identical boxes, since deciding where one colony ends and another begins is partly a matter of judgment. Precision should also be read with care, because a box around a real colony that the annotator outlined differently, for example as two colonies instead of one, counts as a false positive.

#### 5.3.2 Classifier Test

The final setup was tested on the 1,025 test patches from 188 images. It reached a macro-F1 of 82.4% (95% CI [80.0%, 84.7%]) over the four health classes, above the pass mark of 60%, and an overall accuracy of 80.1%. SAM 2.1 failed to outline the colony in only one of the 1,025 patches, which was then classified in its original colors. Table 21 shows the results per class, and Figure 17 shows the confusion matrix.

Table 21. Per-class results of the final setup on the 1,025 test patches.

| Class | Patches | Precision | Recall | F1 |
|---|---|---|---|---|
| Living Coral (LC) | 465 | 86.4% | 83.0% | 84.6% |
| Partially Bleached (PB) | 181 | 72.7% | 79.6% | 76.0% |
| Dead Coral (DC) | 142 | 91.4% | 82.4% | 86.7% |
| Dead Coral with Algae (DCA) | 124 | 74.2% | 92.7% | 82.4% |
| OTHERS | 113 | 60.8% | 52.2% | N/A |
| Macro-F1 (LC, PB, DC, DCA) |  |  |  | 82.4% |

Figure 17. Confusion matrix of the final setup on the 1,025 test patches. Each cell shows the number of patches and its share of the row.
[Insert writeup/figures/ch5/fig_confusion_test.png]

Dead Coral and Living Coral were recognized best, with F1 scores of 86.7% and 84.6%. Dead Coral with Algae had the highest recall (92.7%) but a lower precision, and Partially Bleached had the lowest F1 at 76.0%. Most errors between health classes occurred between neighboring states. The model labeled 14.4% of the PB patches as LC and 12.7% of the DC patches as PB, and LC and PB are also the classes on which the two annotators most often disagreed, since the line between a healthy and a slightly pale colony is not always sharp. Many of the remaining errors involved OTHERS. The filter caught 52.2% of the OTHERS patches, and most of the rest were labeled LC (24.8%) or DCA (17.7%). In the other direction, the filter sent 6.0% of the LC patches to OTHERS.

#### 5.3.3 Validation versus Test

Table 22 compares the validation and test results of the final setup. The detector reached almost the same recall on the test images as on the validation images, with a slightly higher precision. The macro-F1 and the accuracy of the cascade were higher on the test patches than on the validation patches, and the filter threw away 4.2% of the coral test patches, close to the 5% expected from its threshold. The filter caught fewer OTHERS patches on the test set (52.2%) than on the validation set (67.5%), which makes OTHERS the weakest part of the cascade.

Table 22. Validation versus test results of the final setup.

| Measure | Validation | Test |
|---|---|---|
| Detector recall | 74.3% (30 images) | 73.9% (30 images) |
| Detector precision | 67.1% | 68.4% |
| Detector F1 | 70.5% | 71.0% |
| Detector AP50 | 71.0% | 73.3% |
| Cascade macro-F1 | 78.4% (1,245 patches) | 82.4% (1,025 patches) |
| Cascade accuracy | 77.6% | 80.1% |
| Coral patches thrown away by the filter | 5.0% | 4.2% |
| OTHERS patches caught by the filter | 67.5% | 52.2% |

#### 5.3.4 The Complete Pipeline on the Validation Images

Table 23 shows the complete pipeline on the 268 validation images. The combined detector found again 908 of the 1,199 labeled colonies (75.7%). On these colonies, the pipeline reached a macro-F1 of 80.1% (95% CI [77.0%, 82.9%]), the same as the classifier on the stored patches of the same colonies (80.2%), so the boxes of the final detector did not reduce the quality of the classification. Counting the colonies that were not found as errors, the pipeline gave the correct health label to 63.4% (95% CI [59.9%, 66.7%]) of the labeled colonies on average across the four health classes. Dead Coral with Algae was found least often among the health classes (67.1%), so its end-to-end recall was the lowest together with that of PB. The pipeline took a median of 2.1 seconds per image on an NVIDIA L4 GPU.

Table 23. The complete pipeline on the 268 validation images (1,199 labeled colonies).

| Class | Found again by the detector | F1 on the colonies found | End-to-end recall |
|---|---|---|---|
| Living Coral (LC) | 83.2% | 83.9% | 70.7% |
| Partially Bleached (PB) | 80.2% | 69.9% | 54.4% |
| Dead Coral (DC) | 86.8% | 86.6% | 74.1% |
| Dead Coral with Algae (DCA) | 67.1% | 79.8% | 54.4% |
| OTHERS | 48.4% | N/A | N/A |
| All classes | 75.7% | Macro-F1 80.1% | Mean 63.4% |

Figure 18 shows the detector on two validation images, one where it worked well and one where it found most colonies but also drew several boxes that matched no annotator's box. Figure 19 shows the complete pipeline on a validation image.

Figure 18. The combined detector on two CoralNet validation images. Green boxes matched an annotator's box, red boxes matched none, white boxes are the annotator's boxes that the detector found, and yellow boxes are the annotator's boxes that it missed.
[Insert writeup/figures/ch5/fig_detection_examples_val.png]

Figure 19. The complete pipeline on a CoralNet validation image. Each detected colony is drawn in the color of its predicted health class.
[Keep the existing Figure 14 image]

---

## Notes for Rai (not part of the paper)

1. Tables removed: old Table 15 (routes, outdated and belongs in Chapter 4 and Appendix D), Table 21 (validation per class, repeated by the test table), Table 22 (validation confusion matrix, replaced by the test confusion figure), Table 23 (merged into the new Table 18), and Table 25 (one row, its numbers are in the text and Table 22). Section 5.3 Comparison was folded into 5.2.4 and 5.3.3. From 18 tables to 14, plus 8 figures.
2. Cohen's κ stays a decimal, because it is a coefficient, not a percentage. Thresholds stay decimals for the same reason.
3. Accuracy counts all five classes, OTHERS included (80.1% = 821 of 1,025 patches). The 4.8.3 accuracy equation must therefore sum over the five classes, not over C = 4 (see the tab).
4. "Found again by the detector" (Table 23) is the share of labeled validation colonies whose box the final detector reproduces at IoU 0.5 or more. It is not the same as detector recall against the annotators' boxes.
5. Python for the Colab classifier runs was not recorded in the run files, so Table 16 says "Not recorded".
