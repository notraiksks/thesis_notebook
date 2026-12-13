# CHAPTER 4

## DESIGN AND METHODOLOGY

This chapter presents the methodological framework that the researchers carried out in the study. It describes the data sources, tools, techniques, and procedures used to build and evaluate the two-stage pipeline, from the preparation of the datasets to the testing of the trained models, and the design of the web application that presents the results. Each step was completed in a fixed order, and the rules used to judge the models were set before testing took place, so that the results could be checked and reproduced.

### 4.1 Concept

The conceptual framework illustrated in Figure 2 shows the flow of the study. Three YOLOv8m object detection models, combined into one detector, localize visible hard coral colonies within underwater quadrat images, and a cascade of two ResNet50 convolutional neural networks assesses each detected colony. The first ResNet50 model serves as a binary filter that separates gradeable hard coral colonies (CORAL) from other detected regions that are not a single gradeable hard coral colony (OTHERS). For every colony that passes the filter, the Segment Anything Model 2.1 (SAM 2.1) outlines the colony inside its box, the surroundings of the colony are turned to grayscale while the colony keeps its colour, and the second ResNet50 model classifies the colony into one of four health categories: Living Coral (LC), Partially Bleached (PB), Dead Coral (DC), and Dead Coral with Algae (DCA). The colonies of each image are then counted per class, and a web application shows these counts on a map of the monitoring stations. This architecture provides the location of each colony, an assessment of its health status, and a station-level view for coral reef monitoring.

The methodology followed a sequential pipeline: (1) gathering and preparation of the detection datasets, (2) training of three YOLOv8m detectors and their combination into one detector with a confidence threshold chosen on expert-annotated CoralNet validation images, (3) cropping of detected colonies into image patches and blind expert annotation of their health status, (4) training of the ResNet50 filter and health classifier, (5) combination of the trained classifiers into a final ensemble with a fixed filter threshold, (6) evaluation of the detector, the classifier, and the complete pipeline, and (7) design of the web application that receives quadrat photos and maps the results. Marine biologists took part in both stages, providing the reference bounding boxes for the detector and the health labels for the classifier.

[Figure 2. Conceptual Framework.]

### 4.2 Research Procedure

This section describes the steps that the researchers carried out, including dataset acquisition, data preparation, model training, and evaluation. The procedure covered coral colony detection, region extraction, expert annotation, health classification, and the testing of the integrated pipeline. Throughout the procedure, the data were divided by whole images or by whole quadrats rather than by individual image patches, so that no image contributed to both the training and the evaluation of a model.

#### 4.2.1 Data Gathering

Three sources of data were used in the study: underwater photo-quadrat images from CoralNet, two public coral detection datasets from Roboflow Universe, and annotations made by marine biologists on the CoralNet images.

**CoralNet Dataset.** A coral reef monitoring collection sourced from CoralNet (2024) served as the main source of reef imagery. This publicly accessible collection, shared by the Blue Alliance organization, provided 1,796 underwater photo-quadrat images gathered from reef sites in Puerto Galera and Calapan, Philippines. The images cover four monitoring sites, namely Coral Garden, Giant Clam, Harka Piloto, and Sapangan, photographed at shallow and deep stations, which together form six site and depth groups. The surveys were conducted in July and August 2024.

Each standardized PVC quadrat frame captured a top-down view of the benthic environment, including live and dead corals, algae, and reef-associated organisms. The images were acquired mostly with GoPro 9 cameras under natural ambient lighting. Most images measure 4,924 × 2,936 pixels, while 46 images measure 3,800 × 2,265 pixels. The accompanying monitoring data included the station, survey date, transect number, quadrat number, and temperature for each image.

[Figure 4. Reef System Samples from CoralNet Dataset.]

The CoralNet images are the images that the pipeline was built to analyze. They supplied the expert-annotated images for the detector, the image patches for the health classifier, and every image used in the tests.

**Roboflow Coral Quadrat Datasets.** To train the YOLOv8 object detection model, a dataset containing pre-annotated bounding boxes was required. For this purpose, the researchers used two public datasets from Roboflow Universe published by LifeFormAnnotation under the CC BY 4.0 licence: Coral Quadrat 2 (LifeFormAnnotation, 2025) and Coral Quadrat MD (LifeFormAnnotation, 2026). Both datasets contain quadrat photographs in which coral colonies are boxed and labelled by growth form: Acropora branching, Acropora tabulate, encrusting, foliose, massive, non-Acropora branching, submassive, and mushroom. The two datasets were copied into the researchers' Roboflow workspace and exported in YOLOv8 format with automatic orientation only, without resizing and without Roboflow's own augmentation. The detector applies its own augmentation during training, so pre-augmented copies would only have added near-duplicate pictures. Together, the two exports contained 469 images (194 from Coral Quadrat 2 and 275 from Coral Quadrat MD).

[Figure 5. Sample image from the Coral Quadrat datasets showing annotated bounding boxes for coral colonies.]

**Expert Annotations.** Two marine biologists, [FULL NAME A] and [FULL NAME B], provided the expert annotations of the study. First, they drew a bounding box around every hard coral colony on 210 square-cropped CoralNet images using the annotation tool CVAT and returned their boxes in COCO format. Second, they assigned a health label to each image patch cut from the detector's boxes (Section 4.2.2.6). These annotations served as the reference for training, validating, and testing both stages of the pipeline.

#### 4.2.2 Treatment of Data

##### 4.2.2.1 Preparation of the Detector Dataset

The two Roboflow exports were merged into a single, clean dataset for the detector. Class labels were matched by class name rather than by their position in each export, and outlines drawn as polygons were converted to bounding boxes. The mushroom class was removed since it lies outside the scope of the study, and boxes covering more than 85% of both the width and the height of a picture were dropped, since such boxes mark a habitat rather than a single colony. All remaining boxes, covering the seven growth forms, were merged into one class named *coral*.

The same picture can appear in both datasets or as several Roboflow copies. Duplicate pictures were identified by their original file names, by identical file contents, or by a difference hash, which is a 64-bit summary of how a picture looks, and only one copy of each picture was kept. Copies and near-duplicates, including flipped or rotated versions, were then grouped, and each group was assigned as a whole to the training, validation, or test split in an 80/10/10 ratio using a fixed random seed. This prevents two copies of the same picture from ending up in different splits. Finally, every picture was compared with a reference set of CoralNet images, including those reserved for expert annotation and evaluation, so that no CoralNet look-alike could leak into the detector data. Every close match was checked by eye and found to show a different scene.

##### 4.2.2.2 Preprocessing of the CoralNet Images

Each of the 1,796 CoralNet images was cropped to a square. The top 10% of the image height was removed, and the centred square of the remaining height was kept, giving 2,642 × 2,642 pixels for most images. This removes the blurriest edges of the photographs and most of the measuring tape lying near the sides of the frame. The image metadata, such as the camera, the date and time, and the location, was kept with only the image size updated, and each image was saved with the camera's own compression settings so that no quality loss could be seen. Every crop was recorded with its offsets, so any point in a cropped image can be traced back to the original photograph. The cropped images were then organized into folders by site, depth, survey month, and transect, following the survey metadata, while the original file names were kept unchanged.

The CoralNet images were analyzed in their original colours. They carry a strong blue-green water tint, while the Roboflow pictures are nearly neutral in colour but often hazier. Instead of altering the CoralNet images, which the biologists also annotated in their original colours, the researchers closed this colour gap on the training side through data augmentation (Section 4.2.2.4).

##### 4.2.2.3 Expert Bounding-Box Annotation

The 210 CoralNet images boxed by the biologists were prepared in two packages of 130 and 80 images and divided by their role in the study:

- **Validation (30 images):** used to choose the settings of the detector, such as how the three detectors are combined and the confidence threshold.
- **Test (30 images):** used only for the evaluation of the detector. Twenty test images belong to the first package; ten of these were boxed by both biologists to measure how closely two experts agree. The other ten test images belong to the second package and were boxed by [FULL NAME A].
- **Training (150 images):** added to the detector's training data in three sets of 50 images. The second and third sets were drawn from new quadrats only, with one image per quadrat, spread across the six site and depth groups.

The images of the second package were drawn from quadrats that had not been boxed before and that held no image of the classifier's test set. Its training images came from quadrats used to train the classifier, and its validation and test images from quadrats used to validate the classifier. For this package, the biologists mostly did not start from empty images: each image, except two of the ten test images that [FULL NAME A] boxed from empty images, was loaded into CVAT with the boxes found by the detector trained on the first package, and the biologists corrected, removed, and added boxes. The images were handed to the biologists in separate folders, and each image was assigned to one biologist, except for the ten shared test images. Before use, every set of boxes was checked: each image appeared exactly once in the export of its assigned biologist, used the single category *coral*, and matched the real image size. Images without any coral colony were kept as examples of "no coral." The boxes of the test images were not opened until the detector test.

##### 4.2.2.4 Data Augmentation

Data augmentation was applied to the training data of both stages only; validation and test images were never modified.

For the detector, every Roboflow training picture received one additional copy carrying the water colour of a real CoralNet image (Figure [10]). The picture was converted to the LAB colour space, and its two colour channels (a\*, green to red; b\*, blue to yellow) were shifted to match the average and spread of a randomly drawn CoralNet image, while brightness, shapes, and haze were left unchanged. Since the content of the picture does not move, the bounding boxes remain valid and the label file was copied unchanged. The CoralNet images that lent their colours never included the detector validation or test images, and only their average colour was used. On top of these tinted copies, the YOLOv8 training applied its built-in augmentation, which includes mosaic composition, random shifts in hue, saturation, and brightness, translation, scaling, and horizontal and vertical flips.

[Figure [10]. A Roboflow training picture (left) and its CoralNet-tinted copy (right).]

For the two ResNet50 models, the training patches were randomly flipped, rotated by multiples of 90 degrees, shifted and scaled slightly, and changed in brightness and contrast by up to 10%. Hue and saturation were never changed, since the health of a coral colony is judged largely from its colour.

##### 4.2.2.5 Coral Colony Detection

The YOLOv8 object detection model was trained to localize coral colonies within complex underwater imagery, serving as the foundation of the two-stage pipeline. The final training set combined three parts: the 223 Roboflow training pictures, their 223 CoralNet-tinted copies, and the 150 CoralNet images boxed by the biologists. Each of the 150 CoralNet images was listed three times, so that the detector saw the target imagery three times as often in each training epoch. The Roboflow validation split was used to monitor training.

The researchers used YOLOv8m, the medium-sized YOLOv8 model, starting from weights pretrained on the COCO dataset, through the Ultralytics library. Table [1] summarizes the training configuration. The best epoch of each run, judged by the validation score on the Roboflow validation split, was kept as the final model of that run. The model was trained three times with different random seeds (0, 1, and 2). Training ran on Google Colab with an NVIDIA L4 GPU.

**Table [1].** Training configuration of the YOLOv8m detectors.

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

**Combining the three detectors.** Instead of relying on a single run, the three trained detectors were combined into one detector. Each detector processes the whole image at 1,280 pixels without test-time augmentation. Their boxes are grouped when they overlap with an Intersection over Union (IoU, Section 4.8.2) of at least 0.5, and a group is kept only if all three detectors found it. The combined box is the average of the three boxes, weighted by their confidence, and its score is the highest confidence among the three. A box is kept if its score reaches a confidence threshold. This threshold was chosen on the 30 CoralNet validation images as the one that gave the highest recall while keeping the precision at 0.67 or above, measured against the biologists' boxes. The resulting threshold was 0.514. Requiring all three detectors to agree removes many boxes that only one model finds by chance, which allows a lower threshold and therefore more colonies to be found. The combined detector ran on the researchers' laptop processor.

##### 4.2.2.6 Cropping Detected Colonies and Expert Annotation

The image patches for the classification stage were cut from the boxes of a single detector, trained on the Roboflow pictures, their tinted copies, and the first 100 boxed CoralNet images (seed 0, with a validation threshold of 0.447), since the labelling started before the final combined detector was ready. Each detected box was enlarged by 10% on each side, clipped to the image, and saved at the image's own resolution as a JPEG file at quality 95, together with the image's metadata. This image patch is what the ResNet50 models see, and the same cutting is applied to the boxes of the final detector when the pipeline runs. For every patch, the biologists were shown a labelling view: a larger area of the image with the detected box drawn in red, under a random identifier, without any model output and without the image name. This kept the annotation blind.

The patches were prepared in eight labelling batches. The validation and test images of the first boxing package supplied no patch to batches 1 to 6, and no detector test image ever supplied a training patch.

- **Batch 1:** 300 images (25 for each site, depth, and survey month), with up to four randomly chosen boxes per image.
- **Batches 2 to 6:** 252 new images each (21 for each site, depth, and survey month) and 1,000 patches per batch. Half of the patches were drawn at random to keep the natural mix of classes. To give the rarer classes more examples, the other half was drawn from boxes that interim classifiers, trained on the labels available at the time, predicted as PB, DC, DCA, or OTHERS, with an equal quota per class, topped up at random where a class had too few boxes. Each image supplied at most eight patches, and the biologists never saw these predictions.
- **Batch 7:** every detected box on 41 further images that had not yet supplied any patch (848 patches), used for training only.
- **Batch 8:** 2,000 new patches from 747 images of the training quadrats, used for training only: 1,800 drawn from boxes that the interim classifiers predicted as PB, DC, or DCA (600 per class) and 200 drawn at random, with at most eight new patches per image and a longer side of at least 100 pixels.

Each patch received one code: LC, PB, DC, DCA, OTHERS (not a single gradeable hard coral colony), or UNSURE. In batches 1 and 2, each biologist labelled about half of the patches, and 100 patches per batch were labelled by both to measure their agreement. Where the two biologists disagreed, the label of [FULL NAME A] was used. Batches 3 to 8 were labelled by [FULL NAME A] alone; when some earlier patches were labelled again during batch 3, the newer label replaced the earlier one. Patches marked UNSURE were excluded from the dataset.

Three further rounds of checking improved the labels. First, [FULL NAME A] reviewed every patch of batches 4 to 7, this time with the earlier label shown, and changed the labels that he or she found wrong (110 training patches). Second, 300 training patches whose label the interim classifiers found least likely were labelled again in a separate task, and the new label replaced the old one (134 labels changed). Third, [FULL NAME A] reviewed the 474 validation patches on which the interim classifiers disagreed with the label. In this review, the classifiers' answers were shown next to the patch: 290 labels were confirmed, 171 were changed, and 13 were marked UNSURE and excluded. Because the classifiers' answers were visible, these validation labels are model-assisted and are not fully independent of the models (Section 6.3).

##### 4.2.2.7 Splitting the Classification Dataset

The patches were split by quadrat. Each quadrat is identified by its station, transect, and quadrat number, and the same numbers were used in both survey months. Using a fixed random seed, 20% of the quadrats of each site and depth group were assigned to validation, and all patches of batches 1 to 6 sharing a quadrat number, from either month, were placed in the same split. The patches of batches 7 and 8 were used for training only; batch 8 was drawn from training quadrats, while five quadrat numbers of batch 7 also hold validation patches from the other survey month. The validation patches were used to stop the training of each model, to set the filter threshold, and to choose the final setup (Section 4.2.2.9).

Patches whose longer side measures less than 100 pixels were left out of training and validation, since at that size a colony shows too little detail; this removed 37 patches. The final classification dataset held 8,897 patches. After the UNSURE patches and the small patches were excluded, 8,844 patches from 1,447 images remained: 7,599 for training and 1,245 for validation.

##### 4.2.2.8 Coral Health Classification

Two ResNet50 models were trained, both starting from weights pretrained on ImageNet, with the final fully connected layer replaced to match each task:

- **Filter:** separates CORAL patches (LC, PB, DC, and DCA combined) from OTHERS. It sees the patch in its original colours. Its best epoch was chosen by balanced accuracy on the validation patches.
- **Health classifier:** classifies CORAL patches into LC, PB, DC, and DCA. It was trained on the CORAL patches only (6,578 for training and 1,051 for validation), and its best epoch was chosen by macro-F1 on the validation patches.

**Grayscale background.** The colours around a colony, such as green algae on nearby rock or the blue-green water tint, can mislead a classifier that judges health from colour. The health classifier therefore sees each patch with its background in grayscale (Figure [14]). For every patch, SAM 2.1 (Ravi et al., 2024), base version, outlined the colony using the detector's box inside the patch as the prompt. The pixels inside the outline kept their original colour, and every pixel outside it was converted to grayscale, so the shape and texture of the surroundings remain visible and only their colour is removed. If the outline covered less than 5% of the box, which means that SAM did not find the colony, the whole patch stayed in colour. The same treatment was applied to the training, validation, and test patches and is applied when the pipeline runs; the augmentation of Section 4.2.2.4 was applied after it.

[Figure [14]. Validation patches of the four health classes: original patch (top) and the same patch with its background in grayscale, as seen by the health classifier (bottom).]

Before entering a model, each patch was resized so that its longer side measures 224 pixels and padded to a 224 × 224 square, which keeps the shape of the colony intact. Since the classes are not equally common, the rarer classes were given more weight in the cross-entropy loss, in inverse proportion to their frequency. Table [2] summarizes the training configuration. Each model was trained with three random seeds (0, 1, and 2) on Google Colab with an NVIDIA L4 GPU, in full 32-bit precision and with PyTorch's deterministic settings enabled.

**Table [2].** Training configuration of the ResNet50 filter and health classifier.

| Setting | Value |
|---|---|
| Model | ResNet50, pretrained on ImageNet |
| Input | filter: patch in original colours; health classifier: patch with grayscale background |
| Input size | 224 × 224 pixels (longer side resized, padded to a square) |
| Loss | Cross-entropy, weighted by inverse class frequency |
| Optimizer | AdamW, learning rate 0.0001, weight decay 0.0001 |
| Batch size | 32 patches |
| Epochs | up to 40, early stopping after 8 epochs without improvement |
| Augmentation | flips, 90-degree rotations, small shifts and scaling, brightness and contrast up to 10% |
| Seeds | 0, 1, 2 |

##### 4.2.2.9 Final Setup: Model Ensemble and Filter Threshold

The final classification setup combines all trained models. Every patch is shown to the three filter models and the three health classifiers in eight versions: the four rotations by 90 degrees, each also mirrored. The class probabilities are then averaged over the three seeds and the eight versions, separately for the filter and for the health classifier. The cascade decides as follows: if the averaged probability of OTHERS reaches the filter threshold, the patch is labelled OTHERS; otherwise, it receives the health class with the highest averaged probability.

The filter threshold followed a rule set before testing: the smallest threshold that keeps at least 95% of the coral patches (LC, PB, DC, and DCA) from being labelled OTHERS, measured on the 1,245 validation patches. This rule protects real coral colonies from being thrown away by the filter while still catching as many non-coral patches as possible. The resulting threshold was 0.711. The setup was then frozen and was not changed afterwards.

The health classifier sees the colony in its original colours and its surroundings in gray, so that it judges the health of the colony itself rather than the colour of the background. The thesis adviser agreed to this setup.

### 4.3 Web Application

The web application, named CoralDAC, is the part of the system that people use: it receives quadrat photos from the field, shows the colonies found by the pipeline, lets an expert check the results, and maps the counts of each health class across the monitoring stations. This section describes its requirements, design, and workflow.

#### 4.3.1 Requirements

The requirements followed the workflow of a monitoring team, in which field staff upload photos, a reviewer checks them, and other users view the results. Table [3] lists the functional requirements.

**Table [3].** Functional requirements of the web application.

| No. | Requirement |
|---|---|
| 1 | Accept single JPG or PNG photos, or a ZIP file of photos, up to 200 photos per batch and 10 MB per photo, and reject other files with a message. |
| 2 | Read the camera, date, time, and GPS position from each photo's metadata, and warn about photos that are low in resolution (below 2 megapixels), very dark, overexposed, or blurry. |
| 3 | Assign each photo to a monitoring station by the station chosen by the user, by the photo's GPS position, or by coordinates typed in; a position is assigned to the nearest station within 1 km. |
| 4 | Send each photo to the pipeline and show every detected colony with its box and its class. |
| 5 | Keep new photos as "pending" until a reviewer approves them, or rejects them with a reason. |
| 6 | Let the reviewer correct the class of a colony before approving the photo. |
| 7 | Count the colonies of each health class per photo, counting only colonies that passed the filter, and add up the counts of the approved photos per station. |
| 8 | Show the stations on an interactive map with a heatmap of one chosen quantity at a time. |
| 9 | Export the counts per photo and the colonies of a photo as CSV files. |
| 10 | Separate what users may do by role: viewers can only look, contributors can also upload, and reviewers can also approve and reject. |

#### 4.3.2 Design

The application was built with the Next.js framework (version 16) and React 19, styled with Tailwind CSS and the shadcn/ui components, and uses Leaflet for the map. Each screen has its own address: the map (home page), the list of stations and the page of each station, the page of each photo, the upload screen, the user's own uploads, the review queue, and an explanation page. The four health classes are drawn in colours that remain distinguishable for colour-blind users (Okabe & Ito, 2008): LC green, PB orange, DC vermilion, and DCA purple, with OTHERS in gray.

The application talks to the pipeline through one request: it sends the photo to an endpoint named `/classify` and receives, for every detected colony, its box, the detector's confidence, the filter's answer (CORAL or OTHERS) with its probability, and, for CORAL colonies, the health class with its probability. Behind this endpoint, a small server written in Python runs the final pipeline exactly as in the evaluation: it applies the photo's orientation from its metadata, crops a non-square photo to a square in the same way as the CoralNet images (Section 4.2.2.2), runs the combined detector and the classification cascade, maps the boxes back to the uploaded photo, and returns them with the time taken. The server checks the fingerprints of all model files when it starts and keeps uploaded photos only in a temporary folder. [WEB APP PENDING: the machine the server will run on for the thesis demonstration, and whether the request stays synchronous.] When the server cannot be reached, the application shows simulated classes and says so on every affected screen, never silently.

The counting follows the definitions below. For a photo $i$, the count vector holds the number of colonies of each health class:

$$\mathbf{c}_i = (n_{LC},\; n_{PB},\; n_{DC},\; n_{DCA})$$

where only colonies that passed the filter are counted and a reviewer's correction takes the place of the model's class. For a station $s$ with $N_s$ approved photos, the station total and the count per quadrat are

$$\mathbf{T}_s = \sum_{i \in s} \mathbf{c}_i \qquad\qquad \mathbf{q}_s = \frac{\mathbf{T}_s}{N_s}$$

The count per quadrat makes stations with different numbers of photos comparable. The default heatmap shows the share of colonies that are not living coral, $(n_{PB} + n_{DC} + n_{DCA}) / (n_{LC} + n_{PB} + n_{DC} + n_{DCA})$, on a fixed scale from 0 to 100%; the user can instead show the count of one class, per quadrat or as a station total. Each station is drawn with a footprint of about 300 m, and where footprints overlap the map shows the higher value rather than their sum, so a group of stations with few affected colonies does not appear worse than it is.

[Figure [15]. Main screens of the web application: map with heatmap, upload, photo details, and review queue. WEB APP PENDING: screenshots with the final pipeline connected.]

#### 4.3.3 Workflow

The workflow of the application has four steps.

1. **Upload.** A contributor selects photos or a ZIP file. The application checks each file, reads its metadata, and runs the quality checks of Table [3] in the browser.
2. **Location.** The contributor chooses how the photos are placed: at a chosen station, at their own GPS positions, or at typed coordinates. A photo whose position lies within 1 km of exactly one station is assigned to it; otherwise a reviewer assigns the station.
3. **Check results.** Each photo is sent to the pipeline, and the contributor sees the detected colonies and their classes. The photos are then saved as pending.
4. **Review and map.** A reviewer opens the review queue, inspects each pending photo with a short checklist (the photo is sharp and well lit, the location is plausible, the boxes and classes look reasonable), corrects classes where needed, and approves or rejects the photo with one of six reasons. Only approved photos enter the station totals and the map.

In the current version, uploads and review decisions are stored in the user's browser. [WEB APP PENDING: server-side storage of photos, results, and review decisions, if it is added with the backend.]

### 4.8 Verification, Validation, and Testing

#### 4.8.1 Data Partitioning Strategy

The data were partitioned at three levels, as summarized in Table [4]. All choices of settings and thresholds were made on validation data. The test images were never used to train either stage.

**Table [4].** Data partitions used in the study.

| Data | Training | Validation | Test |
|---|---|---|---|
| Roboflow pictures (split 80/10/10 by duplicate group) | 223 pictures | 28 pictures | 28 pictures |
| CoralNet images boxed by the biologists | 150 images | 30 images | 30 images |
| Classification patches (split by quadrat) | 7,599 patches | 1,245 patches | — |
| Classifier test | — | — | Part A: 391 colonies on 20 test images; Part B: 636 patches from 168 further images |

The detector test consists of the 30 CoralNet test images of Section 4.2.2.3. The combined detector was scored on these 30 images.

The classifier test has two parts. **Part A** consists of the 391 distinct colonies that the biologists boxed and labelled on the 20 CoralNet test images of the first package. Both biologists labelled these colonies, and their disagreements were settled in a consensus meeting in which [FULL NAME B] agreed with the labels of [FULL NAME A]. Before testing, [FULL NAME A] corrected 19 of the 391 labels, without seeing any model output. **Part B** consists of 636 patches from 168 CoralNet images that had not supplied any training box or patch to either model (173 images were drawn, and 5 had no detected colony). Up to four random detector boxes were taken per image, cut exactly like the training patches, and labelled blind by [FULL NAME A] among other patches. Part B gives the classifier a larger and more varied set of test patches than the 20 test images alone could provide.

[FULL NAME A] reviewed the Part B labels together with the patches of batch 7; the Part A labels were not changed. The final setup was scored with the reviewed labels.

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

Average Precision at IoU 0.5 (AP50) is the area under the precision-recall curve as the confidence threshold moves from high to low. Since this is single-class detection, AP50 equals the mean Average Precision at IoU 0.5 (mAP50). On the Roboflow validation split, mAP50 was computed by the Ultralytics library.

The main measure of the detector was its recall on the CoralNet test images, since a colony that the detector misses can never receive a health label. Before training, a target recall of 0.60 was set with the thesis adviser. Precision, F1, and AP50 were reported beside it. Since the threshold of the combined detector was chosen on the 30 validation images, its validation recall was also measured with each image left out in turn: the threshold was chosen on the other 29 images and applied to the one left out (leave-one-image-out), which gives a fairer validation estimate. To express the uncertainty of each result, 95% confidence intervals were computed by resampling the images 2,000 times (an image-level bootstrap). Finally, the agreement between the two biologists was measured on the ten test images they both boxed, by scoring one biologist's boxes against the other's. This agreement serves as a practical ceiling for the detector, since a model cannot be expected to match the experts more closely than they match each other.

#### 4.8.3 Validation of the ResNet50 Classification Models

The ResNet50 models were trained and validated on the classification dataset described in Section 4.2.2.7. The filter was judged by its balanced accuracy, which is the average of its recall on CORAL and on OTHERS patches, while the health classifier and the complete cascade were judged by the macro-F1 score over the four health classes.

Per-class metrics, for each class $k$:

$$\text{Precision}_k = \frac{TP_k}{TP_k + FP_k} \qquad \text{Recall}_k = \frac{TP_k}{TP_k + FN_k} \qquad F1_k = \frac{2 \times \text{Precision}_k \times \text{Recall}_k}{\text{Precision}_k + \text{Recall}_k}$$

Macro-averaged F1 (unweighted mean across the four health classes):

$$\text{Macro-F1} = \frac{1}{4} \sum_{k \in \{LC,\,PB,\,DC,\,DCA\}} F1_k$$

In the cascade, a coral patch that the filter labels OTHERS counts as a wrong answer, and the OTHERS class itself is not part of the average. The macro-F1 score treats each health category equally regardless of its number of patches, which prevents a bias toward the more frequent classes. Overall accuracy, the share of all patches that received the correct label, is reported for reference. Two further measures describe the filter: the share of coral patches it throws away and the share of OTHERS patches it catches. Confidence intervals for the classifier were computed by resampling the images 2,000 times, so that all patches of an image stay together.

Additionally, a confusion matrix was constructed to show where the errors occur:

[Figure 9. Multi-class Confusion Matrix.]

The confusion matrix has five rows and five columns, one for each of LC, PB, DC, DCA, and OTHERS. The rows hold the biologists' labels and the columns hold the model's answers. Diagonal cells represent correct classifications, and off-diagonal cells represent misclassifications, which allows systematic errors between neighbouring health states to be identified.

The agreement between the two biologists was measured with Cohen's kappa ($\kappa$), which corrects the observed agreement $p_o$ for the agreement expected by chance $p_e$:

$$\kappa = \frac{p_o - p_e}{1 - p_e}$$

#### 4.8.4 Integrated Pipeline Testing

The complete pipeline was evaluated in two ways.

**Classifier on the test patches.** The final setup classified the stored test patches of Part A and Part B (Section 4.8.1). In Part A, the patches were cut from the biologists' own boxes, so this part measures the classifier and not the detector. Patches whose longer side is under 100 pixels were left out, as in training (one in each part). The main result of the classification stage is the macro-F1 of Parts A and B scored together, with a 95% confidence interval from resampling the test images 2,000 times. Before testing, a macro-F1 of 0.60, the reference value given by the thesis adviser, was set as the pass mark. Reported beside it are the scores of Part A and Part B separately and the per-class precision, recall, and F1.

**Complete pipeline on the validation images.** To measure the detector and the classifier working together, the complete pipeline was run on the classification validation images: the combined detector found the colonies in each image, every detector box that overlapped a labelled box with an IoU of at least 0.5 (one-to-one) was cut exactly like the training patches, outlined by SAM 2.1, and classified. Ten validation images that also belong to the detector test were left out, which left 1,199 labelled patches on 268 images. Labelled colonies that the detector did not find could not be classified; they are counted as errors in the end-to-end recall, which is the share of all labelled colonies of each class that received the correct label. The same patches were also classified from their stored versions, so that the effect of the final detector's boxes can be separated from that of the classifier. The time needed per image was recorded on the researchers' laptop processor. Since the labelled boxes on these images come from the detector that cut the training patches (Section 4.2.2.6), the share of labelled patches found again measures agreement between the two detectors, not recall against independent expert boxes.

#### 4.8.5 Verification of the Web Application

The web application was verified against its requirements (Table [3]). Each requirement was checked by carrying out the corresponding action in the running application: uploading valid and invalid files, uploading photos with and without GPS metadata, assigning stations, approving and rejecting photos as a reviewer, changing roles, and comparing the counts shown on the map and in the exported CSV files with counts made by hand from the detections of a photo. [WEB APP PENDING: the checks with the final pipeline connected through `/classify`: agreement of the boxes and classes shown in the application with the output of the pipeline run directly on the same photos, and the time from upload to result.]

#### 4.8.6 Reproducibility of the Results

Every training run used a fixed random seed and received an identity computed from its recipe, its training data list, its starting weights, and its seed, so that the same inputs always produce the same run identity. Every run was recorded together with its settings and results, and every trained model file was recorded with its fingerprint. In addition, the researchers prepared a set of process notebooks, one for each step of the methodology. The notebooks repeat the data preparation steps from the original inputs, check the trained models against their recorded fingerprints, recompute the thresholds and scores from the saved model outputs, and compare every result with the original files. A second set of notebooks retrains the detectors and the classifiers from their pretrained starting weights and compares the new models with the originals on validation data.

---

# CHAPTER 5

## RESULTS AND ANALYSIS

This chapter presents the results of the processes conducted to achieve the objectives of the study. It reports the verification of the datasets and of the web application, the training and validation results of the models, comparisons between single models and the final ensembles and between validation and test results, and the results of testing the trained models and the complete pipeline. It also describes the environment in which the study was conducted.

### 5.1 Assets Verification

#### 5.1.1 Dataset Verification

**Detector dataset.** The two Roboflow exports contained 469 images. Of these, 190 were copies of images already kept, since most Coral Quadrat 2 images were also present in Coral Quadrat MD, which left 279 unique images in 277 duplicate groups. During label cleaning, 533 mushroom boxes and 23 boxes covering almost the whole picture were removed. The look-alike check flagged 11 pictures as close to CoralNet images; all were checked by eye, found to show different scenes, and kept. Table [5] shows the resulting dataset. In addition, 223 tinted copies were made, one for each training picture, with colours taken from 159 different CoralNet images.

**Table [5].** The detector dataset after cleaning, merging, and removal of duplicates.

| | Training | Validation | Test | Total |
|---|---|---|---|---|
| Images | 223 | 28 | 28 | 279 |
| Coral bounding boxes | 2,879 | 401 | 322 | 3,602 |
| Images without a coral colony | 9 | 1 | 1 | 11 |

**CoralNet images.** All 1,796 CoralNet images were square-cropped and organized as described in Section 4.2.2.2. The quality of the crops, measured by the peak signal-to-noise ratio, had a median of 41.8 dB and a minimum of 40.0 dB, a level at which the difference from the original cannot be seen. Between 54 and 56 metadata tags were kept per image, and all 1,796 images were found in the folder that their survey metadata assigns them to. Table [6] shows the images by site and depth.

**Table [6].** CoralNet images by site and depth.

| Site | Depth | Images |
|---|---|---|
| Coral Garden | Shallow | 299 |
| Coral Garden | Deep | 297 |
| Giant Clam | Shallow | 300 |
| Harka Piloto | Shallow | 300 |
| Harka Piloto | Deep | 300 |
| Sapangan | Deep | 300 |
| **Total** | | **1,796** |

**Expert bounding boxes.** Table [7] shows the boxes drawn by the biologists. With the 150 training images listed three times, the final detector training list held 896 image entries per epoch (223 Roboflow pictures, 223 tinted copies, and 450 CoralNet entries).

**Table [7].** Bounding boxes drawn by the biologists on the CoralNet images.

| Set | Images | Coral boxes | Remarks |
|---|---|---|---|
| Validation, first package | 10 | 184 | |
| Validation, second package | 20 | 477 | [A]: 214 boxes on 10 images; [B]: 263 boxes on 10 images |
| Training, first set | 50 | 907 | [A]: 467 boxes on 25 images; [B]: 440 boxes on 25 images; 2 images without coral |
| Training, second set | 50 | 1,009 | [A]: 469 boxes on 25 images; [B]: 540 boxes on 25 images; 4 images without coral |
| Training, third set | 50 | 1,098 | [A]: 470 boxes on 25 images; [B]: 628 boxes on 25 images; 3 images without coral |
| Test, first package | 20 | 577 (391 distinct colonies) | 10 images boxed by both biologists |
| Test, second package | 10 | 230 | [A] only |

**Classification dataset.** The eight labelling batches and the reviews produced 8,897 patches. After the excluded patches were removed (16 UNSURE patches and 37 patches smaller than 100 pixels), 8,844 patches from 1,447 images and 848 quadrats remained: 7,599 training patches from 1,169 images and 1,245 validation patches from 278 images. No image supplied patches to both splits. Table [8] shows their distribution by class. Living Coral was the most frequent class and Dead Coral with Algae the least frequent, which is why class weights were used during training.

**Table [8].** Classification patches by class and split.

| Class | Training | Validation | Total |
|---|---|---|---|
| Living Coral (LC) | 2,549 | 452 | 3,001 |
| Partially Bleached (PB) | 1,610 | 264 | 1,874 |
| Dead Coral (DC) | 1,503 | 180 | 1,683 |
| Dead Coral with Algae (DCA) | 916 | 155 | 1,071 |
| OTHERS | 1,021 | 194 | 1,215 |
| **Total** | **7,599** | **1,245** | **8,844** |

Table [9] shows how closely the two biologists agreed on the patches they both labelled, based on their first, independent labels. Agreement was moderate in batch 1 and substantial in batch 2 (Landis & Koch, 1977). On the 391 test colonies, agreement before the consensus meeting was lower ($\kappa$ = 0.42), which shows that assigning a health state to a colony is not always clear-cut, even for experts.

**Table [9].** Agreement between the two biologists.

| Patches labelled by both | Raw agreement | Cohen's $\kappa$ (all six codes) | Cohen's $\kappa$ (health classes only) |
|---|---|---|---|
| Batch 1 (100 patches) | 66% | 0.51 | 0.54 |
| Batch 2 (100 patches) | 83% | 0.78 | 0.79 |
| Test, Part A (391 colonies) | 64% | 0.42 | 0.45 |

**Test data.** The 391 test colonies of Part A were labelled LC (185), PB (73), DC (68), DCA (47), and OTHERS (18). Part B holds 636 patches; after one patch smaller than 100 pixels was left out in each part, 390 Part A patches and 635 Part B patches from 188 images were scored.

**Integrity checks.** None of the 30 detector test images appeared in the detector's training data, and none of the 20 test images of Part A or the 168 Part B images supplied a training or validation patch to the classifier. None of the 8,844 training and validation patches of the final training set is identical to any of the 2,054 test image files; this check covers the planned training set, while the saved training records of the final health classifiers list a different number of training patches (Section 5.2.3). Because the classification patches were grouped by quadrat number, some test images share a quadrat number with training patches taken in the other survey month (12 of the 20 Part A images, and 89 of the 150 quadrats of the Part B images); no test image shares a quadrat number and survey month with a training patch. A check of seven quadrats photographed in both months showed different scenes in July and August, so this overlap is likely to have little effect. The two stages also share some images by design: 128 of the 150 detector training images supplied classifier training patches and ten others supplied classifier validation patches, ten detector validation images supplied classifier training patches (batch 7), and the ten detector test images of the second package are classifier validation images. These ten images were left out of the complete-pipeline run on the validation images. Finally, the process notebooks rebuilt the datasets, checked the trained models, and recomputed the thresholds and scores. [VERIFY BEFORE SUBMISSION: number of checks and result of the latest notebook run for the final setup.]

#### 5.1.2 Website Output Verification

Table [10] shows the verification of the web application against its requirements. The map and the station pages were filled with demonstration data: 42 CoralNet images from the training and validation sets (none from any test set) at six monitoring stations, 36 of them approved and 6 pending, with 850 detector boxes and simulated classes. The pipeline server was checked on one validation image (not a test image): it returned 11 colonies (4 LC, 2 PB, 1 DCA, and 4 OTHERS), the same 11 boxes as the direct run of the pipeline on that image, and for the three colonies classified in both runs the probabilities differed by less than 0.0001. On the researchers' laptop processor, which was shared with another computation at the time, this took 208.6 seconds. The remaining checks are still open.

**Table [10].** Verification of the web application.

| No. | Requirement | Check | Result |
|---|---|---|---|
| 1 | File upload and validation | Upload JPG, PNG, ZIP, oversize, empty, and non-image files | [WEB APP PENDING] |
| 2 | Metadata and quality warnings | Upload photos with and without GPS; dark, blurry, and small photos | [WEB APP PENDING] |
| 3 | Station assignment | Photos within and beyond 1 km of a station; typed coordinates | [WEB APP PENDING] |
| 4 | Pipeline results shown | Server output equals the pipeline's direct output on the same photo; application shows these boxes and classes | Server: passed on 1 validation image (same 11 boxes; 3 compared colonies within 0.0001). Application display: [WEB APP PENDING: upload through the browser] |
| 5 | Pending until reviewed | New uploads absent from the map until approved | [WEB APP PENDING] |
| 6 | Reviewer corrections | Changed class used in the counts | [WEB APP PENDING] |
| 7 | Counting | Counts per photo and per station equal hand counts | [WEB APP PENDING] |
| 8 | Map and heatmap | Heat values equal the station summaries | [WEB APP PENDING] |
| 9 | CSV export | Exported counts equal the counts shown | [WEB APP PENDING] |
| 10 | Roles | Viewer cannot upload; contributor cannot review | [WEB APP PENDING] |
| — | Time from upload to result | Seconds per photo with the final pipeline | 208.6 s on 1 image, laptop processor shared with another job; [WEB APP PENDING: timing on the demonstration machine] |

[Figure [16]. A photo in the web application with its detected colonies drawn in the colours of their classes. WEB APP PENDING: screenshot with the final pipeline connected.]

### 5.2 Model Training and Performance Result

#### 5.2.1 Training Environment

Table [11] shows the environment in which the study was conducted. All model training ran on Google Colab with an NVIDIA L4 GPU. The scoring of the classifier on the test patches ran on Google Colab with an NVIDIA T4 GPU, in full 32-bit precision. Data preparation, the detector thresholds, the detector test, and the complete-pipeline run on the validation images ran on the researchers' laptop processor.

**Table [11].** Hardware and software environment.

| Item | Detector training (Google Colab) | Classifier training (Google Colab) | Classifier test scoring (Google Colab) | Data preparation, detector test, pipeline run (laptop) |
|---|---|---|---|---|
| Processor / GPU | NVIDIA L4 | NVIDIA L4 | NVIDIA T4 | Lenovo ThinkPad T480 ([PROCESSOR MODEL]), CPU only |
| Python | 3.13 | [NOT RECORDED] | [NOT RECORDED] | 3.12 |
| PyTorch | 2.11.0 (CUDA 13.0) | 2.14.1 (CUDA 13.0) | 2.14.1 (CUDA 13.0) | 2.14.1 |
| torchvision | — | 0.29.1 | 0.29.1 | 0.29.1 |
| Ultralytics | 8.4.173 | — | — | 8.4.173 |

The three detector runs took 2.15 hours of GPU time in total. The classifier training session took about 1.8 hours on the L4, with up to three runs sharing the GPU at a time; each of the six runs of the final setup took between 25 and 36 minutes.

#### 5.2.2 Detector Training Results

Table [12] shows the training results of the three detector runs on the Roboflow validation split. The runs stopped early after 45 to 51 epochs, with their best epochs between 25 and 31. The mean mAP50 on the validation split was 0.689. Figure [11] shows the validation mAP50 after each epoch.

**Table [12].** Training results of the YOLOv8m detectors on the Roboflow validation split.

| Seed | Epochs run | Best epoch | Precision | Recall | mAP50 | mAP50-95 |
|---|---|---|---|---|---|---|
| 0 | 51 | 31 | 0.662 | 0.666 | 0.697 | 0.375 |
| 1 | 45 | 25 | 0.709 | 0.663 | 0.711 | 0.389 |
| 2 | 50 | 30 | 0.642 | 0.628 | 0.658 | 0.364 |
| **Mean** | | | **0.671** | **0.653** | **0.689** | **0.376** |

[Figure [11]. Validation mAP50 of the three detector runs after each epoch.]

Table [13] shows the combined detector on the 30 CoralNet validation images, with its threshold of 0.514. It found 74.3% of the colonies boxed by the biologists, and 67.1% of its boxes matched a biologist's box. With the threshold chosen without the image being scored (leave-one-image-out), the recall was 0.738 and the precision 0.668. Since the threshold was chosen on these images, the test images provide the independent check (Section 5.4.1).

**Table [13].** The combined detector on the 30 CoralNet validation images (661 boxes).

| Images | Recall [95% CI] | Precision [95% CI] | F1 | AP50 |
|---|---|---|---|---|
| All 30 | 0.743 [0.693, 0.788] | 0.671 [0.612, 0.719] | 0.705 | 0.710 |
| All 30, leave-one-image-out | 0.738 | 0.668 | 0.701 | — |
| First package (10 images, 184 boxes) | 0.777 [0.664, 0.863] | 0.630 | 0.696 | 0.682 |
| Second package (20 images, 477 boxes) | 0.730 [0.675, 0.778] | 0.689 | 0.709 | 0.724 |

#### 5.2.3 Classifier Training Results

Table [14] shows the training results of the six ResNet50 runs. The filter reached a balanced accuracy between 0.817 and 0.827 on the validation patches, and the health classifier reached a macro-F1 between 0.808 and 0.815 on the CORAL validation patches. All runs stopped early, after 11 to 18 epochs. As with the detector, these validation scores are optimistic, since the same validation patches chose the best epoch. Figure [12] shows the validation score after each epoch.

**Table [14].** Training results of the ResNet50 models on the validation patches.

| Model | Seed | Training / validation patches | Epochs run | Best epoch | Validation score |
|---|---|---|---|---|---|
| Filter | 0 | 7,599 / 1,245 | 16 | 8 | balanced accuracy 0.827 |
| Filter | 1 | 7,599 / 1,245 | 11 | 3 | balanced accuracy 0.826 |
| Filter | 2 | 7,599 / 1,245 | 13 | 5 | balanced accuracy 0.817 |
| Health classifier | 0 | 6,578 / 1,051 | 18 | 10 | macro-F1 0.809 |
| Health classifier | 1 | 6,578 / 1,051 | 16 | 8 | macro-F1 0.808 |
| Health classifier | 2 | 6,578 / 1,051 | 15 | 7 | macro-F1 0.815 |

The training records of the three health classifiers list 6,703 training patches, compared with the 6,578 CORAL training patches of the final training set (Table [8]); the cause of this difference was not resolved.

[Figure [12]. Validation score of the filter and the health classifier after each epoch.]

#### 5.2.4 The Final Setup on Validation Data

Table [15] shows the complete cascade on the 1,245 validation patches, for the final ensemble and for each seed on its own, each with the filter threshold given by the 95% rule (Section 4.2.2.9). The ensemble reached a macro-F1 of 0.783 [0.757, 0.809] and caught 66.5% of the OTHERS patches, compared with 0.753 to 0.766 and 58.3% to 62.4% for the single seeds. Its overall accuracy was 77.4%. These scores were measured on the same patches that stopped the training and set the thresholds, and part of these labels was reviewed with the models' answers visible (Section 4.2.2.6), so they are optimistic; the test results in Section 5.4.2 are the further check.

**Table [15].** The cascade on the 1,245 validation patches.

| Setup | Filter threshold | Macro-F1 | Coral patches thrown away | OTHERS patches caught |
|---|---|---|---|---|
| Final ensemble (3 seeds × 8 versions) | 0.711 | 0.783 | 4.9% | 66.5% |
| Seed 0 alone | 0.814 | 0.753 | 4.9% | 61.3% |
| Seed 1 alone | 0.739 | 0.764 | 4.9% | 62.4% |
| Seed 2 alone | 0.785 | 0.766 | 4.9% | 58.3% |

Table [16] shows the results of the final ensemble per class on the validation patches, and Table [17] its confusion matrix.

**Table [16].** Per-class results of the final setup on the 1,245 validation patches.

| Class | Patches | Precision | Recall | F1 |
|---|---|---|---|---|
| Living Coral (LC) | 452 | 0.854 | 0.805 | 0.829 |
| Partially Bleached (PB) | 264 | 0.689 | 0.773 | 0.729 |
| Dead Coral (DC) | 180 | 0.824 | 0.806 | 0.815 |
| Dead Coral with Algae (DCA) | 155 | 0.735 | 0.787 | 0.760 |
| OTHERS | 194 | 0.713 | 0.665 | — |
| **Macro-F1 (LC, PB, DC, DCA)** | | | | **0.783** |

**Table [17].** Confusion matrix of the final setup on the validation patches (rows: biologist's label; columns: model's answer).

| Label \ Answer | LC | PB | DC | DCA | OTHERS | Total |
|---|---|---|---|---|---|---|
| LC | **364** | 42 | 4 | 23 | 19 | 452 |
| PB | 31 | **204** | 17 | 2 | 10 | 264 |
| DC | 2 | 26 | **145** | 0 | 7 | 180 |
| DCA | 6 | 9 | 2 | **122** | 16 | 155 |
| OTHERS | 23 | 15 | 8 | 19 | **129** | 194 |
| **Total** | 426 | 296 | 176 | 166 | 181 | 1,245 |

### 5.3 Comparison

#### 5.3.1 Single Models versus the Final Ensembles

Table [18] compares each of the three detectors on its own, each with its own best-F1 threshold on the validation images, with the combined detector. The combined detector found clearly more colonies (recall 0.743 against 0.637 to 0.666) at a precision in the same range (0.671 against 0.631 to 0.711). Requiring all three detectors to agree removes boxes that a single model finds by chance, so the combined detector can keep boxes of lower confidence without losing precision.

**Table [18].** Single detectors and the combined detector on the 30 CoralNet validation images.

| Detector | Threshold | Recall | Precision | F1 | AP50 |
|---|---|---|---|---|---|
| Seed 0 alone | 0.395 | 0.666 | 0.631 | 0.648 | 0.674 |
| Seed 1 alone | 0.398 | 0.640 | 0.711 | 0.674 | 0.693 |
| Seed 2 alone | 0.481 | 0.637 | 0.673 | 0.654 | 0.666 |
| Mean of the single detectors | | 0.648 | 0.672 | 0.659 | 0.678 |
| **Combined detector** | **0.514** | **0.743** | **0.671** | **0.705** | **0.710** |

For the classifier, Table [15] shows the same pattern. On the validation patches, the ensemble reached a macro-F1 of 0.783, compared with a mean of 0.761 for the single seeds, a gain of 0.022, and it caught 4 to 8 percentage points more OTHERS patches at the same share of coral thrown away. Averaging three models and eight versions of each patch smooths out the errors of any single model.

#### 5.3.2 Part A versus Part B

On the test patches, the final setup scored a macro-F1 of 0.779 on Part A and 0.824 on Part B, with overall accuracies of 74.1% and 80.0%, respectively. Part A is smaller (390 patches from 20 images), so its result is less certain, and some of its classes are rare: only 47 DCA and 18 OTHERS colonies were labelled. Part A also differs in how its patches were made: they were cut from the biologists' boxes, which frame the colony as the expert sees it and can differ from the detector's boxes on which the classifier was trained, while in Part B the biologist labelled exactly the patch that the model sees. The filter threw away 8.6% of the coral patches in Part A and 3.1% in Part B.

#### 5.3.3 Validation versus Test

Table [19] compares the validation and test results of both stages. The combined detector kept its level on the test images: its recall was 0.738 on the validation images (leave-one-image-out) and 0.739 on the test images, with precision 0.668 and 0.684.

The classifier scored higher on the test patches (macro-F1 0.806) than on the validation patches (0.783). The difference lies within the uncertainty of the two measurements and should not be read as a gain. The filter threw away about the same share of coral patches on both (4.9% and 5.4%), as intended by the 95% rule, but caught fewer OTHERS patches on the test (46.9% against 66.5%).

**Table [19].** Validation versus test results.

| Measure | Validation | Test |
|---|---|---|
| Detector recall, CoralNet images (combined detector) | 0.738 (30 images, leave-one-image-out) | 0.739 (30 images) |
| Detector precision, CoralNet images | 0.668 | 0.684 |
| Detector F1, CoralNet images | 0.701 | 0.710 |
| Detector AP50, CoralNet images | 0.710 | 0.733 |
| Detector mAP50, Roboflow validation split (mean of 3 runs) | 0.689 | — |
| Cascade macro-F1, final ensemble | 0.783 (1,245 patches) | 0.806 (1,025 patches) |
| Cascade overall accuracy | 77.4% | 77.8% |
| Coral patches thrown away by the filter | 4.9% | 5.4% |
| OTHERS patches caught by the filter | 66.5% | 46.9% |

### 5.4 Data Testing of the Trained Models

#### 5.4.1 Detector Test

Table [20] shows the combined detector on the 30 CoralNet test images. It found 73.9% of the colonies boxed by the biologists (recall 0.739, 95% CI [0.664, 0.811]), and 68.4% of its boxes matched a biologist's box (precision 0.684 [0.620, 0.737]), for an F1 of 0.710 [0.647, 0.767] and an AP50 of 0.733. The target recall of 0.60 was met, and the whole confidence interval lies above it. On the ten images of the second package, the biologists had started from boxes proposed by a detector, which may favour a detector that finds similar boxes.

**Table [20].** The combined detector on the 30 CoralNet test images.

| Images | Reference boxes | Recall [95% CI] | Precision [95% CI] | F1 | AP50 |
|---|---|---|---|---|---|
| All 30 | 616.5 | **0.739 [0.664, 0.811]** | 0.684 [0.620, 0.737] | 0.710 | 0.733 |
| First package (20 images) | 386.5 | 0.713 [0.627, 0.802] | 0.659 | 0.685 | 0.699 |
| Second package (10 images) | 230 | 0.783 [0.626, 0.895] | 0.726 | 0.753 | 0.787 |

The reference boxes of the first package count as 386.5 because the boxes of the ten images boxed by both biologists count for half each. To put these numbers in perspective, the two biologists were scored against each other on the ten test images they both boxed. One biologist found on average 84.6% of the other's colonies (82.6% and 86.6%, depending on which biologist served as the reference). Even experts therefore do not draw identical boxes, since deciding where one colony ends and another begins is partly a matter of judgment. On the 20 images of the first package, the detector reached about 84% of this agreement level (0.713 against 0.846). Precision should also be read with care: a box around a real colony that the biologist outlined differently, for example as two colonies instead of one, counts as a false positive.

#### 5.4.2 Classifier Test

The final setup classified the 1,025 stored test patches of Parts A and B. Over the four health classes, it reached a macro-F1 of **0.806** (95% CI [0.778, 0.833]), above the pass mark of 0.60, with an overall accuracy of 77.8%.

Table [21] shows the results per class. Dead Coral and Living Coral were recognized best, with F1 scores of 0.875 and 0.837. Dead Coral with Algae followed with 0.776, and Partially Bleached had the lowest F1 at 0.736, mainly because of its lower precision: many colonies predicted as PB were labelled as another class by the biologist. The filter threw away 5.4% of the coral patches and caught 46.9% of the OTHERS patches; the low share caught means that about half of the non-coral regions received a health label.

**Table [21].** Per-class results of the final setup on the test patches (Parts A and B, 1,025 patches).

| Class | Precision | Recall | F1 |
|---|---|---|---|
| Living Coral (LC) | 0.891 | 0.789 | 0.837 |
| Partially Bleached (PB) | 0.665 | 0.823 | 0.736 |
| Dead Coral (DC) | 0.915 | 0.838 | 0.875 |
| Dead Coral with Algae (DCA) | 0.694 | 0.879 | 0.776 |
| OTHERS | 0.520 | 0.469 | — |
| **Macro-F1 (LC, PB, DC, DCA)** | | | **0.806 [0.778, 0.833]** |

On the validation patches (Table [17]), most errors occurred between neighbouring health states: 42 LC colonies were labelled PB and 31 PB colonies were labelled LC; 26 DC colonies were labelled PB; and 23 LC colonies were labelled DCA. These are also the pairs on which the two biologists most often disagreed, above all LC against PB and PB against DC, since the line between a healthy and a slightly pale colony, or between a pale colony and a dead one, is not always sharp.

#### 5.4.3 The Complete Pipeline on the Validation Images

Table [22] shows the complete pipeline, from the combined detector to the final classification, on the 268 validation images (Section 4.8.4).

[E2E PENDING: paragraph with the results below; fill from ops/results/e2e_gray_val/result.json once the run of 2026-11-10 is scored.]

**Table [22].** The complete pipeline on the validation images (1,199 labelled patches on 268 images).

| Measure | Value |
|---|---|
| Labelled patches found again by the combined detector (IoU ≥ 0.5) | [E2E PENDING: coverage_all] |
| Macro-F1 on the found patches, final detector's boxes [95% CI] | [E2E PENDING: NEW macro-F1 with CI] |
| Macro-F1 on the same patches, stored patches | [E2E PENDING: OLD macro-F1] |
| Difference, final detector's boxes minus stored patches [95% CI] | [E2E PENDING: NEW minus OLD with CI] |
| Mean end-to-end recall over the four health classes | [E2E PENDING: NEW_end_to_end_mean_health_recall] |
| Time per image, laptop processor (median) | [E2E PENDING: median seconds per photo; see note in REVISION_NOTES_v2] |

**Table [23].** The complete pipeline on the validation images by class.

| Class | Labelled patches | Found by the detector | Share found | End-to-end recall |
|---|---|---|---|---|
| LC | [E2E PENDING] | [E2E PENDING] | [E2E PENDING] | [E2E PENDING] |
| PB | [E2E PENDING] | [E2E PENDING] | [E2E PENDING] | [E2E PENDING] |
| DC | [E2E PENDING] | [E2E PENDING] | [E2E PENDING] | [E2E PENDING] |
| DCA | [E2E PENDING] | [E2E PENDING] | [E2E PENDING] | [E2E PENDING] |
| OTHERS | [E2E PENDING] | [E2E PENDING] | [E2E PENDING] | — |
| **Total** | **1,199** | [E2E PENDING] | [E2E PENDING] | [E2E PENDING: mean] |

Since the labelled boxes on these images come from the detector that cut the training patches, the share found measures how often the final detector reproduces those boxes, not its recall against independent expert boxes (Section 5.4.1 gives the latter). These scores were measured on validation images, on which the classifier was tuned, so they are optimistic.

#### 5.4.4 The Pipeline on a Sample Image

Figure [13] shows the complete pipeline on one CoralNet validation image. [E2E PENDING: number of colonies found and the number labelled LC, PB, DC, and DCA, from the final pipeline on the chosen image.] Each box is drawn in the colour of its predicted class, which shows how the pipeline turns a single quadrat image into the location and health status of each colony.

[Figure [13]. The complete pipeline on a CoralNet validation image: each detected colony is drawn in the colour of its predicted health class.]

---

# CHAPTER 6

## CONCLUSION AND RECOMMENDATION

This chapter summarizes the results of the study, places them in context, evaluates the study against its objectives, and gives recommendations for future work.

### 6.1 Summary of Results

The study built and tested a two-stage deep learning pipeline that detects hard coral colonies in underwater quadrat images and classifies the health of each colony, together with a web application that maps the results. The main results are as follows:

- **Datasets.** The two Roboflow Coral Quadrat datasets were merged into one clean, single-class detector dataset of 279 unique images with 3,602 coral boxes, split 80/10/10 by duplicate group. All 1,796 CoralNet images were square-cropped with their metadata kept. Two marine biologists boxed the hard coral colonies on 210 CoralNet images (3,014 boxes on the training images, 661 on the validation images, and 807 on the test images) and labelled the image patches for the health classifier, of which 8,844 were used for training and validation.
- **Detector.** Three YOLOv8m detectors, trained on the Roboflow pictures, their CoralNet-tinted copies, and 150 expert-boxed CoralNet images, were combined into one detector that keeps a colony only when all three find it. On the 30 test images, the combined detector reached a recall of 0.739 [0.664, 0.811], a precision of 0.684, and an F1 of 0.710, above the target recall of 0.60. For comparison, the two biologists found 84.6% of each other's colonies on the images they both boxed.
- **Classifier.** The cascade of a ResNet50 filter and a ResNet50 health classifier that sees the colony in colour against a grayscale background, combined as an ensemble of three seeds and eight versions of each patch, reached a macro-F1 of 0.783 [0.757, 0.809] on 1,245 validation patches and 0.806 [0.778, 0.833] on 1,025 test patches, above the pass mark of 0.60. Dead Coral (F1 0.875) and Living Coral (0.837) were recognized best, and Partially Bleached (0.736) was the hardest class.
- **Complete pipeline.** [E2E PENDING: on the 268 validation images, the pipeline found X% of the labelled colonies again and gave the correct health label to Y% on average across the four health classes, at Z seconds per image on a laptop processor.]
- **Web application.** The CoralDAC web application implements the upload, location, review, counting, and mapping workflow. [WEB APP PENDING: result of the verification with the final pipeline connected.]

### 6.2 Putting the Results into Context

The results show that both stages work, but with different limits. The combined detector finds about three quarters of the colonies that a marine biologist would box, which is close to, but still below, the agreement between the two biologists themselves. Since a missed colony never receives a health label, the detector still limits how much of a quadrat the pipeline can assess. [E2E PENDING: one sentence on which classes the detector misses most often on the validation images.] The classification stage labels the health of most colonies correctly once they are found; its validation and test scores (0.783 and 0.806) both lie well above the pass mark.

These numbers should be read alongside the agreement between the experts themselves. The two biologists matched each other's boxes on about 85% of the colonies, and their health labels agreed only moderately to substantially ($\kappa$ between 0.42 and 0.78 on their first, independent labels). Coral health is assessed on a continuous scale that the four classes divide into steps, and the model's errors fell mostly on the same borders where the experts also differed, such as between LC and PB or between DC and PB.

In practical terms, the pipeline is best suited as an assistive tool rather than a replacement for expert surveys. It can process quadrat images consistently, mark the colonies it finds with their health status, and point the biologists to images that need closer review, while the experts remain responsible for the final assessment. The web application supports this use: no result enters the station map until a reviewer has approved it, and the reviewer can correct each colony's class. The filter lets about half of the non-coral regions through to the health classifier, so counts produced without review would include some regions that are not coral colonies.

### 6.3 Evaluation of the Study

Table [24] evaluates the study against its specific objectives.

**Table [24].** Evaluation of the specific objectives.

| Specific objective | Outcome |
|---|---|
| To collect and preprocess a dataset of underwater coral reef images with annotations for both coral locations and bleaching status | Achieved. A clean single-class detector dataset was built from two public datasets; 1,796 CoralNet images were preprocessed; the biologists provided bounding boxes on 210 images and health labels on 8,844 training and validation patches, plus the test labels. |
| To train the object detection model using YOLOv8 for spatial localization of coral structures | Achieved. Three YOLOv8m detectors were trained and combined into one detector, which reached a test recall of 0.739, above the target of 0.60. |
| To train and optimize a ResNet50-based classification model for coral health status from the regions detected by YOLOv8 | Achieved. The ResNet50 filter and health classifier, used as an ensemble, reached a macro-F1 of 0.783 on the validation patches and 0.806 on the test patches. |
| To evaluate the system's performance using object detection and classification metrics | Achieved. The detector was evaluated with recall, precision, F1, and AP50, and the classifier with macro-F1, per-class precision, recall, and F1, accuracy, and a confusion matrix, with 95% confidence intervals; the complete pipeline was evaluated on the validation images. [E2E PENDING] |
| [Objective 5, wording from Section 1.2.2: class-count heatmap] | [WEB APP PENDING: Achieved / partly achieved. The application counts the colonies of each class per photo and per station and shows them as a heatmap (Section 4.3.2); verification in Table [10].] |
| [Objective 6, wording from Section 1.2.2: interactive web map] | [WEB APP PENDING: Achieved / partly achieved. The interactive map shows the stations, photo clusters, and the heatmap, and opens the details of each photo (Section 4.3); verification in Table [10].] |

**Strengths.** The rules for judging the models were fixed before testing: the target recall was agreed with the thesis adviser before training, the pass mark of 0.60 follows the reference value the adviser gave, and the filter threshold followed a rule set in advance. The Roboflow data were split by duplicate group and the classification patches by quadrat, and no test image was part of the planned training set. Every model was trained with three seeds, the main results were reported with confidence intervals, and every step can be checked with the process notebooks.

**Limitations.** Part of the validation labels was reviewed with the models' answers visible, which may make the validation scores and the filter threshold favour the models. The ten test images of the second package were boxed starting from a detector's boxes and by one biologist only. Most health labels, including all test labels and all labels after batch 2, come from one biologist: the second biologist labelled only batches 1 and 2 and agreed with the first biologist's Part A labels in a consensus meeting. The training records of the health classifiers list more training patches than the final training set holds (Section 5.2.3). The CoralNet images cover four sites and two survey months in 2024 only. Some test images share a quadrat number with training patches from the other survey month, although the scenes checked were different. Several images supplied both detector training boxes and classification patches. The classification patches were cut from the boxes of a single YOLOv8 model, not of the combined detector. Finally, the pipeline works at bounding-box level, so it counts colonies but does not measure their area.

### 6.4 Recommendations for Future Work

Based on the results and limitations of the study, the researchers recommend the following:

1. **Test on new, untouched images.** A fresh set of quadrat images, boxed and labelled independently by the biologists and used only once, would give a further independent measure of the final detector and classifier.
2. **Use more than one expert for the test labels.** Labelling each test colony independently by two or more biologists, without any model output, and resolving disagreements by an agreed rule, would give a stronger reference and a clearer measure of label uncertainty.
3. **Write clearer guidelines for the borderline classes.** Shared visual guidelines for the borders between LC and PB and between PB and DC could raise the agreement between experts, and with it the quality of the training labels.
4. **Improve the detection of low-contrast colonies and the filter.** The detector still misses about a quarter of the colonies, and the filter lets about half of the non-coral regions through. More expert-boxed images from the target reefs, attention to dead colonies covered by algae and other low-contrast colonies, and more OTHERS examples for the filter would address both.
5. **Extend the data over time and space.** Images from more sites, depths, and survey months would test how well the pipeline generalizes and would allow the health of the same reef to be followed over time.
6. **Measure colony area.** The pipeline already outlines each colony with SAM 2.1 for the health classifier; checking these outlines against expert outlines would allow the pipeline to report coral cover by health class, which is closer to how reef surveys report their results.
7. **Deploy the web application for field use.** Storing photos and review decisions on a server, recording GPS positions per photo rather than per station, and measuring the processing time on the server would make the application ready for routine monitoring. [WEB APP PENDING: adjust once the backend is in place.]
