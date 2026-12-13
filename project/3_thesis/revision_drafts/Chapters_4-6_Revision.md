# CHAPTER 4

## DESIGN AND METHODOLOGY

This chapter presents the methodological framework that the researchers carried out in the study. It describes the data sources, tools, techniques, and procedures used to build and evaluate the two-stage pipeline, from the preparation of the datasets to the final testing of the trained models. Each step was completed in a fixed order, and the rules used to judge the models were set before any testing took place, so that the results could be checked and reproduced.

### 4.1 Concept

The conceptual framework illustrated in Figure 2 shows the flow of the study. A YOLOv8m object detection model localizes visible hard coral colonies within underwater quadrat images, and a cascade of two ResNet50 convolutional neural networks assesses each detected colony. The first ResNet50 model serves as a binary filter that separates gradeable hard coral colonies (CORAL) from other detected regions that are not a single gradeable hard coral colony (OTHERS). The second ResNet50 model then classifies each coral colony into one of four health categories: Living Coral (LC), Partially Bleached (PB), Dead Coral (DC), and Dead Coral with Algae (DCA). This two-stage architecture provides both the location of each colony and an assessment of its health status for coral reef monitoring.

The methodology followed a sequential pipeline: (1) gathering and preparation of the detection datasets, (2) training of the YOLOv8m detector and selection of its confidence threshold on expert-annotated CoralNet validation images, (3) cropping of detected colonies into image patches and blind expert annotation of their health status, (4) training of the ResNet50 filter and health classifier, (5) combination of the trained models into a final ensemble with a fixed filter threshold, and (6) a single evaluation of the detector and of the complete pipeline on held-out test images. Marine biologists took part in both stages, providing the reference bounding boxes for the detector and the health labels for the classifier.

[Figure 2. Conceptual Framework.]

### 4.2 Research Procedure

This section describes the steps that the researchers carried out, including dataset acquisition, data preparation, model training, and evaluation. The procedure covered coral colony detection, region extraction, expert annotation, health classification, and the final testing of the integrated pipeline. Throughout the procedure, the data were divided by whole images or by whole quadrats rather than by individual image patches, so that no image contributed to both the training and the evaluation of a model.

#### 4.2.1 Data Gathering

Three sources of data were used in the study: underwater photo-quadrat images from CoralNet, two public coral detection datasets from Roboflow Universe, and annotations made by marine biologists on the CoralNet images.

**CoralNet Dataset.** A coral reef monitoring collection sourced from CoralNet (2024) served as the main source of reef imagery. This publicly accessible collection, shared by the Blue Alliance organization, provided 1,796 underwater photo-quadrat images gathered from reef sites in Puerto Galera and Calapan, Philippines. The images cover four monitoring sites, namely Coral Garden, Giant Clam, Harka Piloto, and Sapangan, photographed at shallow and deep stations, which together form six site and depth groups. The surveys were conducted in July and August 2024.

Each standardized PVC quadrat frame captured a top-down view of the benthic environment, including live and dead corals, algae, and reef-associated organisms. The images were acquired mostly with GoPro 9 cameras under natural ambient lighting. Most images measure 4,924 × 2,936 pixels, while 46 images measure 3,800 × 2,265 pixels. The accompanying monitoring data included the station, survey date, transect number, quadrat number, and temperature for each image.

[Figure 4. Reef System Samples from CoralNet Dataset.]

The CoralNet images are the images that the pipeline was built to analyze. They supplied the expert-annotated images for the detector, the image patches for the health classifier, and every image used in the final tests.

**Roboflow Coral Quadrat Datasets.** To train the YOLOv8 object detection model, a dataset containing pre-annotated bounding boxes was required. For this purpose, the researchers used two public datasets from Roboflow Universe published by LifeFormAnnotation under the CC BY 4.0 licence: Coral Quadrat 2 (LifeFormAnnotation, 2025) and Coral Quadrat MD (LifeFormAnnotation, 2026). Both datasets contain quadrat photographs in which coral colonies are boxed and labelled by growth form: Acropora branching, Acropora tabulate, encrusting, foliose, massive, non-Acropora branching, submassive, and mushroom. The two datasets were copied into the researchers' Roboflow workspace and exported in YOLOv8 format with automatic orientation only, without resizing and without Roboflow's own augmentation. The detector applies its own augmentation during training, so pre-augmented copies would only have added near-duplicate pictures. Together, the two exports contained 469 images (194 from Coral Quadrat 2 and 275 from Coral Quadrat MD).

[Figure 5. Sample image from the Coral Quadrat datasets showing annotated bounding boxes for coral colonies.]

**Expert Annotations.** Two marine biologists, [FULL NAME A] and [FULL NAME B], provided the expert annotations of the study. First, they drew a bounding box around every hard coral colony on 130 square-cropped CoralNet images using the annotation tool CVAT and returned their boxes in COCO format. Second, they assigned a health label to each image patch cut from the detector's boxes (Section 4.2.2.6). These annotations served as the reference for training, validating, and testing both stages of the pipeline.

#### 4.2.2 Treatment of Data

##### 4.2.2.1 Preparation of the Detector Dataset

The two Roboflow exports were merged into a single, clean dataset for the detector. Class labels were matched by class name rather than by their position in each export, and outlines drawn as polygons were converted to bounding boxes. The mushroom class was removed since it lies outside the scope of the study, and boxes covering more than 85% of both the width and the height of a picture were dropped, since such boxes mark a habitat rather than a single colony. All remaining boxes, covering the seven growth forms, were merged into one class named *coral*.

The same picture can appear in both datasets or as several Roboflow copies. Duplicate pictures were identified by their original file names, by identical file contents, or by a difference hash, which is a 64-bit summary of how a picture looks, and only one copy of each picture was kept. Copies and near-duplicates, including flipped or rotated versions, were then grouped, and each group was assigned as a whole to the training, validation, or test split in an 80/10/10 ratio using a fixed random seed. This prevents two copies of the same picture from ending up in different splits. Finally, every picture was compared with a reference set of CoralNet images, including those reserved for expert annotation and evaluation, so that no CoralNet look-alike could leak into the detector data. Every close match was checked by eye and found to show a different scene.

##### 4.2.2.2 Preprocessing of the CoralNet Images

Each of the 1,796 CoralNet images was cropped to a square. The top 10% of the image height was removed, and the centred square of the remaining height was kept, giving 2,642 × 2,642 pixels for most images. This removes the blurriest edges of the photographs and most of the measuring tape lying near the sides of the frame. The image metadata, such as the camera, the date and time, and the location, was kept with only the image size updated, and each image was saved with the camera's own compression settings so that no quality loss could be seen. Every crop was recorded with its offsets, so any point in a cropped image can be traced back to the original photograph. The cropped images were then organized into folders by site, depth, survey month, and transect, following the survey metadata, while the original file names were kept unchanged.

The CoralNet images were analyzed in their original colours. They carry a strong blue-green water tint, while the Roboflow pictures are nearly neutral in colour but often hazier. Instead of altering the CoralNet images, which the biologists also annotated in their original colours, the researchers closed this colour gap on the training side through data augmentation (Section 4.2.2.4).

##### 4.2.2.3 Expert Bounding-Box Annotation

The 130 CoralNet images boxed by the biologists were divided by their role in the study:

- **Validation (10 images):** used to choose the settings of the detector, such as its confidence threshold.
- **Test (20 images):** used only once, for the final evaluation of the detector and of the complete pipeline. Ten of these images were boxed by both biologists to measure how closely two experts agree.
- **Training (100 images):** added to the detector's training data in two sets of 50 images. The second set was drawn from new quadrats only, with one image per quadrat, spread across the six site and depth groups.

The images were handed to the biologists in separate folders, starting with the test and validation images, and each image was assigned to one biologist, except for the ten shared test images. Before use, every set of boxes was checked: each image appeared exactly once in the export of its assigned biologist, used the single category *coral*, and matched the real image size. Images without any coral colony were kept as examples of "no coral." The boxes of the test images were not opened until the final evaluation.

##### 4.2.2.4 Data Augmentation

Data augmentation was applied to the training data of both stages only; validation and test images were never modified.

For the detector, every Roboflow training picture received one additional copy carrying the water colour of a real CoralNet image (Figure [10]). The picture was converted to the LAB colour space, and its two colour channels (a\*, green to red; b\*, blue to yellow) were shifted to match the average and spread of a randomly drawn CoralNet image, while brightness, shapes, and haze were left unchanged. Since the content of the picture does not move, the bounding boxes remain valid and the label file was copied unchanged. The CoralNet images that lent their colours never included the detector validation or test images, and only their average colour was used. On top of these tinted copies, the YOLOv8 training applied its built-in augmentation, which includes mosaic composition, random shifts in hue, saturation, and brightness, translation, scaling, and horizontal and vertical flips.

[Figure [10]. A Roboflow training picture (left) and its CoralNet-tinted copy (right).]

For the two ResNet50 models, the training patches were randomly flipped, rotated by multiples of 90 degrees, shifted and scaled slightly, and changed in brightness and contrast by up to 10%. Hue and saturation were never changed, since the health of a coral colony is judged largely from its colour.

##### 4.2.2.5 Coral Colony Detection

The YOLOv8 object detection model was trained to localize coral colonies within complex underwater imagery, serving as the foundation of the two-stage pipeline. The final training set combined three parts: the 223 Roboflow training pictures, their 223 CoralNet-tinted copies, and the 100 CoralNet images boxed by the biologists. Each of the 100 CoralNet images was listed three times, so that the detector saw the target imagery three times as often in each training epoch. The Roboflow validation split was used to monitor training.

The researchers used YOLOv8m, the medium-sized YOLOv8 model, starting from weights pretrained on the COCO dataset, through the Ultralytics library. Table [1] summarizes the training configuration. The best epoch of each run, judged by the validation score on the Roboflow validation split, was kept as the final model of that run. To show how much the result depends on chance, the model was trained three times with different random seeds (0, 1, and 2). Training ran on Google Colab with an NVIDIA L4 GPU.

**Table [1].** Training configuration of the YOLOv8m detector.

| Setting | Value |
|---|---|
| Model | YOLOv8m, pretrained on COCO |
| Input size | 1,280 pixels |
| Epochs | up to 100, early stopping after 20 epochs without improvement |
| Optimizer | AdamW, initial learning rate 0.001, weight decay 0.0005 |
| Batch size | 8 images (gradients accumulated to a nominal batch of 64) |
| Warm-up | 3 epochs; mosaic turned off for the last 10 epochs |
| Augmentation | CoralNet-tinted copies; Ultralytics defaults plus vertical flips |
| Seeds | 0, 1, 2 |

The detector gives every box a confidence score between 0 and 1, and a box is kept only if its confidence reaches a threshold. For each seed, the threshold was chosen on the 10 CoralNet validation images as the confidence that gave the best F1 score, which is the balance of recall and precision, against the biologists' boxes. The detector processes the whole image at 1,280 pixels without test-time augmentation. The thresholds were set, and the detector test was later run, on the researchers' laptop processor.

##### 4.2.2.6 Cropping Detected Colonies and Expert Annotation

The trained detector (seed 0, with its validation threshold of 0.447) was run on the CoralNet images to find the coral colonies used for the classification stage. Each detected box was enlarged by 10% on each side, clipped to the image, and saved at the image's own resolution as a JPEG file at quality 95, together with the image's metadata. This image patch is what the ResNet50 models see. For every patch, the biologists were shown a labelling view: a larger area of the image with the detected box drawn in red, under a random identifier, without any model output and without the image name. This kept the annotation blind.

The patches were prepared in six labelling batches. The detector validation and test images were never used.

- **Batch 1:** 300 images (25 for each site, depth, and survey month), with up to four randomly chosen boxes per image.
- **Batches 2 to 6:** 252 new images each (21 for each site, depth, and survey month) and 1,000 patches per batch. Half of the patches were drawn at random to keep the natural mix of classes. To give the rarer classes more examples, the other half was drawn from boxes that interim classifiers, trained on the labels available at the time, predicted as PB, DC, DCA, or OTHERS, with an equal quota per class, topped up at random where a class had too few boxes. Each image supplied at most eight patches, and the biologists never saw these predictions.

Each patch received one code: LC, PB, DC, DCA, OTHERS (not a single gradeable hard coral colony), or UNSURE. In batches 1 and 2, each biologist labelled about half of the patches, and 100 patches per batch were labelled by both to measure their agreement. Where the two biologists disagreed, the label of a reference biologist chosen beforehand was used: [FULL NAME A] for batch 1 and [FULL NAME B] for batch 2. Batches 3 to 6 were labelled by [FULL NAME A] alone; when some earlier patches were labelled again during batch 3, the newer label replaced the earlier one. Patches marked UNSURE were excluded from the dataset.

##### 4.2.2.7 Splitting the Classification Dataset

The patches were split by quadrat. Each quadrat is identified by its station, transect, and quadrat number, and the same numbers were used in both survey months. All patches sharing a quadrat number, from either month, were placed in the same split, so no validation patch shared a quadrat number with a training patch. Using a fixed random seed, 20% of the quadrats of each site and depth group were assigned to validation. From the validation quadrats of batches 3 to 6 that held no patch of batches 1 and 2, half were further set aside. The set-aside patches were never used to train a model or to stop its training; together with the validation patches, they were used only to choose the final setup and its filter threshold (Section 4.2.2.9).

The final classification dataset held 6,049 patches. After the three UNSURE patches were excluded, 6,046 patches remained: 4,779 for training, 910 for validation, and 357 set aside.

##### 4.2.2.8 Coral Health Classification

Two ResNet50 models were trained, both starting from weights pretrained on ImageNet, with the final fully connected layer replaced to match each task:

- **Filter:** separates CORAL patches (LC, PB, DC, and DCA combined) from OTHERS. Its best epoch was chosen by balanced accuracy on the validation patches.
- **Health classifier:** classifies CORAL patches into LC, PB, DC, and DCA. It was trained on the CORAL patches only (4,258 for training and 805 for validation), and its best epoch was chosen by macro-F1 on the validation patches.

Before entering a model, each patch was resized so that its longer side measures 224 pixels and padded to a 224 × 224 square, which keeps the shape of the colony intact. Since the classes are not equally common, the rarer classes were given more weight in the cross-entropy loss, in inverse proportion to their frequency. Table [2] summarizes the training configuration. Each model was trained with three random seeds (0, 1, and 2) on Google Colab with an NVIDIA L4 GPU, with PyTorch's deterministic settings enabled.

**Table [2].** Training configuration of the ResNet50 filter and health classifier.

| Setting | Value |
|---|---|
| Model | ResNet50, pretrained on ImageNet |
| Input size | 224 × 224 pixels (longer side resized, padded to a square) |
| Loss | Cross-entropy, weighted by inverse class frequency |
| Optimizer | AdamW, learning rate 0.0001, weight decay 0.0001 |
| Batch size | 32 patches |
| Epochs | up to 40, early stopping after 8 epochs without improvement |
| Augmentation | flips, 90-degree rotations, small shifts and scaling, brightness and contrast up to 10% |
| Seeds | 0, 1, 2 |

##### 4.2.2.9 Final Setup: Model Ensemble and Filter Threshold

The final classification setup combines all trained models. Every patch is shown to the three filter models and the three health classifiers in eight versions: the four rotations by 90 degrees, each also mirrored. The class probabilities are then averaged over the three seeds and the eight versions, separately for the filter and for the health classifier. The cascade decides as follows: if the averaged probability of OTHERS reaches the filter threshold, the patch is labelled OTHERS; otherwise, it receives the health class with the highest averaged probability.

The filter threshold followed a rule set before testing: the smallest threshold that keeps at least 95% of the coral patches (LC, PB, DC, and DCA) from being labelled OTHERS, measured on all 1,267 validation and set-aside patches. This rule protects real coral colonies from being thrown away by the filter while still catching as many non-coral patches as possible. The resulting threshold was 0.737. The setup was then frozen and was not changed afterwards.

### 4.8 Verification, Validation, and Testing

#### 4.8.1 Data Partitioning Strategy

The data were partitioned at three levels, as summarized in Table [3]. All choices of settings, thresholds, and the final setup were made on validation data only. The test images were never used to train either stage, and each final test was run only once, after the setup had been frozen.

**Table [3].** Data partitions used in the study.

| Data | Training | Validation | Test |
|---|---|---|---|
| Roboflow pictures (split 80/10/10 by duplicate group) | 223 pictures | 28 pictures | 28 pictures |
| CoralNet images boxed by the biologists | 100 images | 10 images | 20 images |
| Classification patches (split by quadrat) | 4,779 patches | 910 patches + 357 set aside | — |
| Final pipeline test | — | — | Part A: 391 colonies on the 20 test images; Part B: 636 patches from 168 new images |

The final pipeline test has two parts. **Part A** consists of the 391 distinct colonies that the biologists boxed and labelled on the 20 CoralNet test images; it tests the detector and the classifier together. Both biologists labelled these colonies, and their disagreements were settled in a consensus meeting in which [FULL NAME B] agreed with the labels of [FULL NAME A]. Before the test was run, [FULL NAME A] corrected 19 of the 391 labels, without seeing any model output. **Part B** consists of 636 patches from 168 CoralNet images that had not supplied any training box or patch to either model (173 images were drawn, and 5 had no detected colony). Up to four random detector boxes were taken per image, cut exactly like the training patches, and labelled blind by [FULL NAME A] among other patches. Part B gives the classifier a larger and more varied set of test patches than the 20 test images alone could provide.

#### 4.8.2 Verification of the YOLOv8 Model

The YOLOv8 model was verified as a single-class detection problem, in which every hard coral colony belongs to the class *coral*. Detections were compared with the biologists' boxes using the Intersection over Union (IoU):

$$\text{IoU} = \frac{\text{Area}(B_p \cap B_g)}{\text{Area}(B_p \cup B_g)}$$

where $B_p$ is a predicted box and $B_g$ is a biologist's box. Each predicted box was matched to at most one biologist's box with an IoU of at least 0.5. A matched box counts as a True Positive (TP), an unmatched predicted box as a False Positive (FP), and a biologist's box with no match as a False Negative (FN). On the images boxed by both biologists, each biologist's boxes counted for half.

Precision for Coral Detection:

$$\text{Precision} = \frac{TP}{TP + FP}$$

Recall for Coral Detection:

$$\text{Recall} = \frac{TP}{TP + FN}$$

F1 Score:

$$F1 = \frac{2 \times \text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}}$$

Average Precision at IoU 0.5 (AP50) is the area under the precision-recall curve as the confidence threshold moves from high to low. Since this is single-class detection, AP50 equals the mean Average Precision at IoU 0.5 (mAP50). On the Roboflow validation and test splits, mAP50 was computed by the Ultralytics library.

The main measure of the detector was its recall on the 20 CoralNet test images, averaged over the three seeds, since a colony that the detector misses can never receive a health label. Before training, a target recall of 0.60 was set with the thesis adviser. Each seed was also reported separately, with its precision, F1, and AP50. To express the uncertainty of each result, 95% confidence intervals were computed by resampling the test images 2,000 times (an image-level bootstrap). Finally, the agreement between the two biologists was measured on the ten images they both boxed, by scoring one biologist's boxes against the other's. This agreement serves as a practical ceiling for the detector, since a model cannot be expected to match the experts more closely than they match each other.

#### 4.8.3 Validation of the ResNet50 Classification Models

The ResNet50 models were trained and validated on the classification dataset described in Section 4.2.2.7. The filter was judged by its balanced accuracy, which is the average of its recall on CORAL and on OTHERS patches, while the health classifier and the complete cascade were judged by the macro-F1 score over the four health classes.

Per-class metrics, for each class $k$:

$$\text{Precision}_k = \frac{TP_k}{TP_k + FP_k} \qquad \text{Recall}_k = \frac{TP_k}{TP_k + FN_k} \qquad F1_k = \frac{2 \times \text{Precision}_k \times \text{Recall}_k}{\text{Precision}_k + \text{Recall}_k}$$

Macro-averaged F1 (unweighted mean across the four health classes):

$$\text{Macro-F1} = \frac{1}{4} \sum_{k \in \{LC,\,PB,\,DC,\,DCA\}} F1_k$$

In the cascade, a coral patch that the filter labels OTHERS counts as a wrong answer, and the OTHERS class itself is not part of the average. The macro-F1 score treats each health category equally regardless of its number of patches, which prevents a bias toward the more frequent classes. Overall accuracy, the share of all patches that received the correct label, is reported for reference. Two further measures describe the filter: the share of coral patches it throws away and the share of OTHERS patches it catches.

Additionally, a confusion matrix was constructed to show where the errors occur:

[Figure 9. Multi-class Confusion Matrix.]

The confusion matrix has five rows and five columns, one for each of LC, PB, DC, DCA, and OTHERS. The rows hold the biologists' labels and the columns hold the model's answers. Diagonal cells represent correct classifications, and off-diagonal cells represent misclassifications, which allows systematic errors between neighbouring health states to be identified.

The agreement between the two biologists was measured with Cohen's kappa ($\kappa$), which corrects the observed agreement $p_o$ for the agreement expected by chance $p_e$:

$$\kappa = \frac{p_o - p_e}{1 - p_e}$$

#### 4.8.4 Integrated Pipeline Testing

The full two-stage pipeline was tested once with the frozen setup on Part A and Part B (Section 4.8.1). In Part A, the detector ran on each of the 20 test images. A detector box that overlapped a biologist's box with an IoU of at least 0.5 was cut exactly like the training patches and classified. Colonies that the detector missed could not be classified; they are excluded from the classification score but counted as errors in the end-to-end recall, which is the share of all labelled test colonies of each class that received the correct label. In Part B, every patch was classified directly.

The main result of the study is the macro-F1 of the final setup on Parts A and B scored together, with a 95% confidence interval from resampling the test images 2,000 times. Before testing, a macro-F1 of 0.60, the reference value given by the thesis adviser, was set as the pass mark. Reported beside it are the scores of Part A and Part B separately, the score of each seed on its own, the end-to-end recall of Part A, and the score on patches whose longer side is at least 224 pixels, the input size of the models.

#### 4.8.5 Reproducibility of the Results

Every training run used a fixed random seed and received an identity computed from its recipe, its training data list, its starting weights, and its seed, so that the same inputs always produce the same run identity. Every run was recorded together with its settings and results. In addition, the researchers prepared a set of process notebooks, one for each step of the methodology. The notebooks repeat the data preparation steps from the original inputs, check the trained models against their recorded fingerprints, recompute the thresholds and scores from the saved model outputs, and compare every result with the original files.

---

# CHAPTER 5

## RESULTS AND ANALYSIS

This chapter presents the results of the processes conducted to achieve the objectives of the study. It reports the verification of the datasets, the training and validation results of the models, a comparison between single models and the final ensemble and between validation and test results, and the results of the single final test of the trained models. It also describes the environment in which the study was conducted.

### 5.1 Assets Verification

#### 5.1.1 Dataset Verification

**Detector dataset.** The two Roboflow exports contained 469 images. Of these, 190 were copies of images already kept, since most Coral Quadrat 2 images were also present in Coral Quadrat MD, which left 279 unique images in 277 duplicate groups. During label cleaning, 533 mushroom boxes and 23 boxes covering almost the whole picture were removed. The look-alike check flagged 11 pictures as close to CoralNet images; all were checked by eye, found to show different scenes, and kept. Table [4] shows the resulting dataset. In addition, 223 tinted copies were made, one for each training picture, with colours taken from 159 different CoralNet images.

**Table [4].** The detector dataset after cleaning, merging, and removal of duplicates.

| | Training | Validation | Test | Total |
|---|---|---|---|---|
| Images | 223 | 28 | 28 | 279 |
| Coral bounding boxes | 2,879 | 401 | 322 | 3,602 |
| Images without a coral colony | 9 | 1 | 1 | 11 |

**CoralNet images.** All 1,796 CoralNet images were square-cropped and organized as described in Section 4.2.2.2. The quality of the crops, measured by the peak signal-to-noise ratio, had a median of 41.8 dB and a minimum of 40.0 dB, a level at which the difference from the original cannot be seen. Between 54 and 56 metadata tags were kept per image, and all 1,796 images were found in the folder that their survey metadata assigns them to. Table [5] shows the images by site and depth.

**Table [5].** CoralNet images by site and depth.

| Site | Depth | Images |
|---|---|---|
| Coral Garden | Shallow | 299 |
| Coral Garden | Deep | 297 |
| Giant Clam | Shallow | 300 |
| Harka Piloto | Shallow | 300 |
| Harka Piloto | Deep | 300 |
| Sapangan | Deep | 300 |
| **Total** | | **1,796** |

**Expert bounding boxes.** Table [6] shows the boxes drawn by the biologists. With the 100 training images listed three times, the final detector training list held 746 image entries per epoch (223 Roboflow pictures, 223 tinted copies, and 300 CoralNet entries).

**Table [6].** Bounding boxes drawn by the biologists on the CoralNet images.

| Set | Images | Coral boxes | Remarks |
|---|---|---|---|
| Validation | 10 | 184 | |
| Training, first set | 50 | 907 | [A]: 467 boxes on 25 images; [B]: 440 boxes on 25 images; 2 images without coral |
| Training, second set | 50 | 1,009 | [A]: 469 boxes on 25 images; [B]: 540 boxes on 25 images; 4 images without coral |
| Test | 20 | 577 (391 distinct colonies) | 10 images boxed by both biologists |

**Classification dataset.** The six labelling batches produced 6,049 patches. After the three UNSURE patches were excluded, 6,046 patches from 1,381 images and 828 quadrats remained. Table [7] shows their distribution by class and split. Living Coral was the most frequent class and Dead Coral with Algae the least frequent health class, which is why class weights were used during training.

**Table [7].** Classification patches by class and split.

| Class | Training | Validation | Set aside | Total |
|---|---|---|---|---|
| Living Coral (LC) | 1,780 | 339 | 129 | 2,248 |
| Partially Bleached (PB) | 1,009 | 191 | 91 | 1,291 |
| Dead Coral (DC) | 870 | 156 | 51 | 1,077 |
| Dead Coral with Algae (DCA) | 599 | 119 | 42 | 760 |
| OTHERS | 521 | 105 | 44 | 670 |
| **Total** | **4,779** | **910** | **357** | **6,046** |

Table [8] shows how closely the two biologists agreed on the patches they both labelled, based on their first, independent labels. Agreement was moderate in batch 1 and substantial in batch 2 (Landis & Koch, 1977). On the 391 test colonies, agreement before the consensus meeting was lower ($\kappa$ = 0.42), which shows that assigning a health state to a colony is not always clear-cut, even for experts.

**Table [8].** Agreement between the two biologists.

| Patches labelled by both | Raw agreement | Cohen's $\kappa$ (all six codes) | Cohen's $\kappa$ (health classes only) |
|---|---|---|---|
| Batch 1 (100 patches) | 66% | 0.51 | 0.54 |
| Batch 2 (100 patches) | 83% | 0.78 | 0.79 |
| Test, Part A (391 colonies) | 64% | 0.42 | 0.45 |

**Test data.** The 391 test colonies of Part A were labelled LC (185), PB (73), DC (68), DCA (47), and OTHERS (18). The 636 patches of Part B were labelled LC (296), PB (110), DC (78), DCA (97), and OTHERS (55).

**Integrity checks.** None of the 20 test images or the 168 Part B images supplied a training box or patch to the detector or the classifier, and none of the detector validation or test images supplied a classification patch. Eleven Part B images had lent only their average colour to the tinted copies of the detector's training pictures. Because the classification patches were grouped by quadrat number, some test images share a quadrat number with training patches taken in the other survey month (12 of the 20 test images, and 80 of the 147 Part B quadrats). The test images themselves were never trained on, and a check of seven quadrats photographed in both months showed different scenes in July and August, so this overlap is likely to have little effect. Sixty images that supplied classification patches were also among the 100 CoralNet images used to train the detector, so the detector's boxes on those images may be slightly better than on unseen images. Finally, the process notebooks rebuilt the datasets, checked the trained models, and recomputed the thresholds and scores; all 65 checks found the results identical to the originals.

### 5.2 Model Training and Performance Result

#### 5.2.1 Training Environment

Table [9] shows the environment in which the study was conducted. All model training ran on Google Colab with an NVIDIA L4 GPU. Data preparation, the detector thresholds, and the detector test ran on the researchers' laptop processor. In the final pipeline test, the detector ran on the Colab processor and the classifier on the L4 GPU.

**Table [9].** Hardware and software environment.

| Item | Training and pipeline test (Google Colab) | Data preparation and detector test (laptop) |
|---|---|---|
| Processor / GPU | NVIDIA L4 GPU | Lenovo ThinkPad T480 ([PROCESSOR MODEL]), CPU only |
| Python | 3.13 | 3.12 |
| PyTorch | 2.11.0 (CUDA 13.0) | 2.14.1 |
| torchvision | 0.26.0 | 0.29.1 |
| Ultralytics | 8.4.173 | 8.4.173 |

The three detector runs took under two hours of GPU time in total, and the six ResNet50 runs took 0.78 hours.

#### 5.2.2 Detector Training Results

Table [10] shows the training results of the three detector runs on the Roboflow validation split. The runs stopped early after 46 to 54 epochs, with their best epochs between 26 and 34. The mean mAP50 on the validation split was 0.677. Figure [11] shows the validation mAP50 after each epoch.

**Table [10].** Training results of the YOLOv8m detector on the Roboflow validation split.

| Seed | Epochs run | Best epoch | Precision | Recall | mAP50 | mAP50-95 |
|---|---|---|---|---|---|---|
| 0 | 54 | 34 | 0.678 | 0.609 | 0.654 | 0.369 |
| 1 | 46 | 26 | 0.646 | 0.673 | 0.691 | 0.374 |
| 2 | 51 | 31 | 0.660 | 0.673 | 0.686 | 0.376 |
| **Mean** | | | **0.661** | **0.652** | **0.677** | **0.373** |

[Figure [11]. Validation mAP50 of the three detector runs after each epoch.]

Table [11] shows the detector on the 10 CoralNet validation images, with the confidence threshold chosen for each seed. On average, the detector found 66.1% of the colonies boxed by the biologists, and 62.7% of its boxes matched a biologist's box. Since the thresholds were chosen on these same images, these scores are somewhat optimistic; the test images provide the independent check (Section 5.4.1).

**Table [11].** Detector results on the 10 CoralNet validation images (184 boxes).

| Seed | Threshold | Recall [95% CI] | Precision | F1 | AP50 |
|---|---|---|---|---|---|
| 0 | 0.447 | 0.658 [0.565, 0.732] | 0.651 | 0.654 | 0.650 |
| 1 | 0.413 | 0.647 [0.534, 0.735] | 0.583 | 0.613 | 0.597 |
| 2 | 0.345 | 0.679 [0.541, 0.776] | 0.648 | 0.663 | 0.705 |
| **Mean** | | **0.661** | **0.627** | **0.644** | **0.651** |

#### 5.2.3 Classifier Training Results

Table [12] shows the training results of the six ResNet50 runs. The filter reached a balanced accuracy between 0.804 and 0.818 on the validation patches, and the health classifier reached a macro-F1 between 0.731 and 0.742. All runs stopped early, after 14 to 25 epochs. As with the detector, these validation scores are optimistic, since the same validation patches chose the best epoch. Figure [12] shows the validation score after each epoch.

**Table [12].** Training results of the ResNet50 models on the validation patches.

| Model | Seed | Training / validation patches | Epochs run | Best epoch | Validation score |
|---|---|---|---|---|---|
| Filter | 0 | 4,779 / 910 | 15 | 7 | balanced accuracy 0.818 |
| Filter | 1 | 4,779 / 910 | 17 | 9 | balanced accuracy 0.805 |
| Filter | 2 | 4,779 / 910 | 25 | 17 | balanced accuracy 0.804 |
| Health classifier | 0 | 4,258 / 805 | 14 | 6 | macro-F1 0.742 |
| Health classifier | 1 | 4,258 / 805 | 16 | 8 | macro-F1 0.737 |
| Health classifier | 2 | 4,258 / 805 | 14 | 6 | macro-F1 0.731 |

[Figure [12]. Validation score of the filter and the health classifier after each epoch.]

#### 5.2.4 The Final Setup on Validation Data

Table [13] shows the complete cascade on the 1,267 validation and set-aside patches, for the final ensemble and for each seed on its own, each with the filter threshold given by the 95% rule (Section 4.2.2.9). The ensemble reached a macro-F1 of 0.734 and caught 61.1% of the OTHERS patches, compared with 0.682 to 0.699 and 43.6% to 49.7% for the single seeds. These scores were measured on the same patches that set the thresholds, so the test results in Section 5.4.2 are the independent check.

**Table [13].** The cascade on the 1,267 validation and set-aside patches.

| Setup | Filter threshold | Macro-F1 | Coral patches thrown away | OTHERS patches caught |
|---|---|---|---|---|
| Final ensemble (3 seeds × 8 versions) | 0.737 | 0.734 | 4.9% | 61.1% |
| Seed 0 alone | 0.824 | 0.691 | 4.9% | 49.7% |
| Seed 1 alone | 0.929 | 0.699 | 4.9% | 48.3% |
| Seed 2 alone | 0.955 | 0.682 | 4.9% | 43.6% |

### 5.3 Comparison

#### 5.3.1 Single Models versus the Final Ensemble

Table [14] compares each seed of the cascade with the final ensemble on the test data. In every part of the test, the ensemble scored higher than each of the single seeds. On Parts A and B together, the ensemble reached a macro-F1 of 0.724, compared with a mean of 0.662 for the single seeds, a gain of 0.062. Averaging three models and eight versions of each patch smooths out the errors of any single model, which was most visible on Part A, where the single seeds ranged from 0.551 to 0.622.

**Table [14].** Macro-F1 on the test data: single seeds and the final ensemble (95% CI).

| Test set | Patches | Seed 0 | Seed 1 | Seed 2 | Mean of seeds | Final ensemble |
|---|---|---|---|---|---|---|
| Part A | 217 | 0.551 | 0.589 | 0.622 | 0.588 [0.496, 0.643] | 0.653 [0.559, 0.706] |
| Part B | 636 | 0.702 | 0.657 | 0.699 | 0.686 [0.658, 0.711] | 0.749 [0.716, 0.780] |
| Parts A + B | 853 | 0.667 | 0.640 | 0.678 | 0.662 [0.634, 0.688] | **0.724 [0.693, 0.751]** |
| Parts A + B, patches ≥ 224 px | 715 | 0.667 | 0.642 | 0.677 | 0.662 [0.632, 0.691] | 0.721 [0.686, 0.754] |

The three detector seeds, on the other hand, gave very similar results. Their test recall ranged only from 0.550 to 0.568 (Table [17]), which shows that the detector's result depends little on the random seed.

#### 5.3.2 Part A versus Part B

The final setup scored a macro-F1 of 0.653 on Part A and 0.749 on Part B, with overall accuracies of 67.7% and 74.4%, respectively. Several differences between the two parts help explain the gap. Part A is smaller (217 classified colonies from only 20 images), so its confidence interval is wider, and some of its classes are rare: only 15 DCA colonies and 2 OTHERS colonies were classified. In addition, the Part A labels belong to the biologists' boxes, while the model sees the detector's matching box, which overlaps the colony by at least half but may not frame it exactly. In Part B, the biologist labelled exactly the patch that the model sees.

Part A also shows how the detector affects the complete pipeline. The detector used in the pipeline (seed 0) found and passed on 217 of the 391 labelled colonies (55.5%), but not equally across classes, as shown in Table [15]. It found 64.9% of the LC colonies but only 31.9% of the DCA colonies, possibly because these blend in with the surrounding substrate, although this rests on only 47 DCA colonies. As a result, the end-to-end recall, which counts the missed colonies as errors, averaged 0.350 [0.284, 0.401] over the four health classes, ranging from 0.465 for LC to 0.213 for DCA.

**Table [15].** Part A: colonies found by the detector and end-to-end recall by class.

| Class | Labelled colonies | Found by the detector | Share found | End-to-end recall |
|---|---|---|---|---|
| LC | 185 | 120 | 64.9% | 0.465 |
| PB | 73 | 44 | 60.3% | 0.397 |
| DC | 68 | 36 | 52.9% | 0.324 |
| DCA | 47 | 15 | 31.9% | 0.213 |
| OTHERS | 18 | 2 | 11.1% | — |
| **Total** | **391** | **217** | **55.5%** | mean 0.350 |

#### 5.3.3 Validation versus Test

Table [16] compares the validation and test results of both stages. The detector's recall fell from 0.661 on the CoralNet validation images to 0.558 on the test images, while its precision stayed about the same (0.627 and 0.631). Part of this drop is expected: the confidence thresholds were chosen on the 10 validation images, which hold only 184 boxes, so the validation recall was optimistic. On the Roboflow data, the mAP50 also fell from 0.677 on the validation split to 0.591 on the test split.

The classifier held up much better. The final ensemble scored a macro-F1 of 0.734 on the validation and set-aside patches and 0.724 on the test, a drop of only 0.010, and 0.749 on the new patches of Part B. The filter threshold also behaved as intended: it threw away 4.9% of the coral patches on the validation data, as set by the 95% rule, and again 4.9% on the test. Its catch of OTHERS patches fell from 61.1% to 50.9%.

**Table [16].** Validation versus test results.

| Measure | Validation | Test |
|---|---|---|
| Detector recall, CoralNet images (mean of 3 seeds) | 0.661 (10 images) | 0.558 (20 images) |
| Detector precision, CoralNet images | 0.627 | 0.631 |
| Detector F1, CoralNet images | 0.644 | 0.593 |
| Detector AP50, CoralNet images | 0.651 | 0.605 |
| Detector mAP50, Roboflow splits | 0.677 | 0.591 |
| Cascade macro-F1, final ensemble | 0.734 (1,267 patches) | 0.724 (853 patches) |
| Cascade macro-F1, single seeds | 0.682 to 0.699 | 0.640 to 0.678 |
| Coral patches thrown away by the filter | 4.9% | 4.9% |
| OTHERS patches caught by the filter | 61.1% | 50.9% |

### 5.4 Data Testing of the Trained Models

#### 5.4.1 Detector Test

The detector was tested once on the 20 CoralNet test images, with each seed using its validation threshold. Table [17] shows the results. Averaged over the three seeds, the detector found 55.8% of the colonies boxed by the biologists (recall 0.558, 95% CI [0.490, 0.614]), and 63.1% of its boxes matched a biologist's box (precision 0.631 [0.551, 0.692]), for an F1 of 0.593 [0.526, 0.642]. The target recall of 0.60 was not met, although the confidence interval includes it.

**Table [17].** Detector results on the 20 CoralNet test images.

| Seed | Threshold | Recall [95% CI] | Precision | F1 | AP50 |
|---|---|---|---|---|---|
| 0 | 0.447 | 0.558 [0.487, 0.614] | 0.647 | 0.599 | 0.616 |
| 1 | 0.413 | 0.550 [0.464, 0.620] | 0.625 | 0.585 | 0.596 |
| 2 | 0.345 | 0.568 [0.506, 0.619] | 0.622 | 0.594 | 0.603 |
| **Mean** | | **0.558 [0.490, 0.614]** | **0.631** | **0.593** | **0.605** |

To put these numbers in perspective, the two biologists were scored against each other on the ten test images they both boxed. One biologist found on average 84.6% of the other's colonies (82.6% and 86.6%, depending on which biologist served as the reference). Even experts therefore do not draw identical boxes, since deciding where one colony ends and another begins is partly a matter of judgment. The detector reached about two thirds of this agreement level. Precision should also be read with care: a box around a real colony that the biologist outlined differently, for example as two colonies instead of one, counts as a false positive.

#### 5.4.2 Complete Pipeline Test

The complete pipeline was tested once with the frozen setup. On Parts A and B together, the final ensemble reached a macro-F1 of **0.724** (95% CI [0.693, 0.751]) over the four health classes, above the pass mark of 0.60. The whole confidence interval lies above the pass mark. On patches whose longer side is at least 224 pixels, the score was nearly the same (0.721 on 715 patches), so the 138 smaller patches did not drive the result. The overall accuracy across all 853 classified patches was 72.7%.

Table [18] shows the results per class. Living Coral and Dead Coral were recognized best, with F1 scores of 0.813 and 0.800. Dead Coral with Algae followed with 0.673, and Partially Bleached had the lowest F1 at 0.610, mainly because of its low precision: many colonies predicted as PB were labelled LC or DC by the biologist.

**Table [18].** Per-class results of the final setup on Parts A and B (853 patches).

| Class | Patches | Precision | Recall | F1 |
|---|---|---|---|---|
| Living Coral (LC) | 416 | 0.839 | 0.788 | 0.813 |
| Partially Bleached (PB) | 154 | 0.553 | 0.682 | 0.610 |
| Dead Coral (DC) | 114 | 0.875 | 0.737 | 0.800 |
| Dead Coral with Algae (DCA) | 112 | 0.685 | 0.661 | 0.673 |
| OTHERS | 57 | 0.426 | 0.509 | — |
| **Macro-F1 (LC, PB, DC, DCA)** | | | | **0.724** |

Table [19] shows the confusion matrix of the final setup. Most errors occur between neighbouring health states: 47 LC colonies were labelled PB and 31 PB colonies were labelled LC; 24 DC colonies were labelled PB; and 24 LC colonies were labelled DCA, while 16 DCA colonies were labelled LC. These are also the pairs on which the two biologists most often disagreed when they labelled the test colonies, above all LC against PB and PB against DC, since the line between a healthy and a slightly pale colony, or between a pale colony and a dead one, is not always sharp. The filter threw away 39 of the 796 coral patches (4.9%) and caught 29 of the 57 OTHERS patches (50.9%).

**Table [19].** Confusion matrix of the final setup on Parts A and B (rows: biologist's label; columns: model's answer).

| Label \ Answer | LC | PB | DC | DCA | OTHERS | Total |
|---|---|---|---|---|---|---|
| LC | **328** | 47 | 1 | 24 | 16 | 416 |
| PB | 31 | **105** | 8 | 3 | 7 | 154 |
| DC | 3 | 24 | **84** | 0 | 3 | 114 |
| DCA | 16 | 8 | 1 | **74** | 13 | 112 |
| OTHERS | 13 | 6 | 2 | 7 | **29** | 57 |
| **Total** | 391 | 190 | 96 | 108 | 68 | 853 |

#### 5.4.3 The Pipeline on a Sample Image

Figure [13] shows the complete pipeline on one CoralNet image that was not part of any test. The detector found 15 colonies, and the cascade labelled 6 of them LC, 4 PB, 4 DC, and 1 DCA. Each box is drawn in the colour of its predicted class, which shows how the pipeline turns a single quadrat image into the location and health status of each colony.

[Figure [13]. The complete pipeline on a CoralNet validation image: each detected colony is drawn in the colour of its predicted health class.]

---

# CHAPTER 6

## CONCLUSION AND RECOMMENDATION

This chapter summarizes the results of the study, places them in context, evaluates the study against its objectives, and gives recommendations for future work.

### 6.1 Summary of Results

The study built and tested a two-stage deep learning pipeline that detects hard coral colonies in underwater quadrat images and classifies the health of each colony. The main results are as follows:

- **Datasets.** The two Roboflow Coral Quadrat datasets were merged into one clean, single-class detector dataset of 279 unique images with 3,602 coral boxes, split 80/10/10 by duplicate group. All 1,796 CoralNet images were square-cropped with their metadata kept. Two marine biologists boxed the hard coral colonies on 130 CoralNet images (184 boxes on the validation images, 1,916 on the training images, and 391 colonies on the test images) and labelled 6,049 image patches for the health classifier.
- **Detector.** The YOLOv8m detector, trained on the Roboflow pictures, their CoralNet-tinted copies, and 100 expert-boxed CoralNet images, reached a mean recall of 0.558 [0.490, 0.614], a precision of 0.631, and an F1 of 0.593 on the 20 test images. The target recall of 0.60 was not met. For comparison, the two biologists found 84.6% of each other's colonies on the same images.
- **Classifier.** The cascade of a ResNet50 filter and a ResNet50 health classifier, combined as an ensemble of three seeds and eight versions of each patch, reached a macro-F1 of 0.724 [0.693, 0.751] on 853 test patches, above the pass mark of 0.60. Living Coral (F1 0.813) and Dead Coral (0.800) were recognized best, and Partially Bleached (0.610) was the hardest class.
- **Complete pipeline.** On the 20 test images, the pipeline found and classified 217 of the 391 colonies labelled by the biologists. Counting the missed colonies as errors, it gave the correct health label to 35.0% of the colonies on average across the four health classes.

### 6.2 Putting the Results into Context

The results show that the two stages of the pipeline do not perform equally. The classification stage worked well: once a colony is found, the ensemble labels its health correctly in most cases, and its test score (0.724) stayed close to its validation score (0.734). The detection stage is the weaker link. The detector finds a little over half of the colonies that a marine biologist would box, and in this test it missed dead colonies covered by algae more often than living ones. Since a missed colony never receives a health label, the detector limits how much of a quadrat the pipeline can assess.

These numbers should be read alongside the agreement between the experts themselves. The two biologists matched each other's boxes on about 85% of the colonies, and their health labels agreed only moderately to substantially ($\kappa$ between 0.42 and 0.78 on their first, independent labels). Coral health is assessed on a continuous scale that the four classes divide into steps, and the model's errors fell mostly on the same borders where the experts also differed, such as between LC and PB or between DC and PB.

In practical terms, the pipeline is best suited as an assistive tool rather than a replacement for expert surveys. It can process quadrat images consistently, mark the colonies it finds with their health status, and point the biologists to images that need closer review, while the experts remain responsible for the final assessment. If the detector's lower rate for dead colonies with algae holds on more data, counts produced by the pipeline would underestimate that class in particular.

### 6.3 Evaluation of the Study

Table [20] evaluates the study against its specific objectives.

**Table [20].** Evaluation of the specific objectives.

| Specific objective | Outcome |
|---|---|
| To collect and preprocess a dataset of underwater coral reef images with annotations for both coral locations and bleaching status | Achieved. A clean single-class detector dataset was built from two public datasets; 1,796 CoralNet images were preprocessed; the biologists provided bounding boxes on 130 images and health labels on 6,049 patches, plus the test labels. |
| To train the object detection model using YOLOv8 for spatial localization of coral structures | Achieved, with a limitation: the detector was trained and tested, but its test recall (0.558) fell short of the target of 0.60. |
| To train and optimize a ResNet50-based classification model for coral health status from the regions detected by YOLOv8 | Achieved. The ResNet50 filter and health classifier, used as an ensemble, passed the test with a macro-F1 of 0.724. |
| To evaluate the system's performance using object detection and classification metrics | Achieved. The detector was evaluated with recall, precision, F1, and AP50, and the classifier with macro-F1, per-class precision, recall, and F1, accuracy, and a confusion matrix, all with 95% confidence intervals. |
| [Objectives 5 and 6: class-count heatmap and interactive web map] | [TO FILL when the web application sections are written] |

**Strengths.** The rules for judging the models were fixed before any testing: the target recall was agreed with the thesis adviser before training, and the pass mark of 0.60 follows the reference value the adviser gave. All choices of settings were made on validation data, and each test was run only once, after the setup was frozen. The Roboflow data were split by duplicate group and the classification patches by quadrat, and no test image was ever used for training. Every model was trained with three seeds, every result was reported with a confidence interval, and every step can be checked with the process notebooks.

**Limitations.** The detector test rests on 20 images, so its results carry wide confidence intervals. Most health labels, including all test labels, come from one biologist: the second biologist labelled only batches 1 and 2 and agreed with the first biologist's Part A labels in a consensus meeting. The CoralNet images cover four sites and two survey months in 2024 only. Some test images share a quadrat number with training patches from the other survey month, although the scenes checked were different. A small number of images supplied both detector training boxes and classification patches, which may make the detector's boxes on those images slightly better than on unseen images. Finally, the pipeline works at bounding-box level, so it counts colonies but does not measure their area.

### 6.4 Recommendations for Future Work

Based on the results and limitations of the study, the researchers recommend the following:

1. **Improve the detector first.** The detector is the main limit of the complete pipeline, especially for dead colonies covered by algae. Future work could add expert-boxed images from the target reefs, give particular attention to DCA and other low-contrast colonies, or try newer detection architectures.
2. **Use more than one expert for the test labels.** Labelling each test colony independently by two or more biologists, and resolving disagreements by an agreed rule, would give a stronger reference and a clearer measure of label uncertainty.
3. **Write clearer guidelines for the borderline classes.** Shared visual guidelines for the borders between LC and PB and between PB and DC could raise the agreement between experts, and with it the quality of the training labels.
4. **Extend the data over time and space.** Images from more sites, depths, and survey months would test how well the pipeline generalizes and would allow the health of the same reef to be followed over time.
5. **Measure colony area.** Moving from bounding boxes to segmentation would allow the pipeline to report coral cover by health class, which is closer to how reef surveys report their results.
6. **Measure processing time.** Recording the time the pipeline needs per image on common hardware would show how practical it is for routine monitoring.
