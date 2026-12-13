# CORAL BLEACHING DETECTION AND LOCALIZATION IN REEF SYSTEMS USING YOLOV8 OBJECT DETECTION AND RESNET50 CONVOLUTIONAL NEURAL NETWORK

A Thesis Project

Presented to the Faculty of the
Department of Computer, Information Sciences, and Mathematics
University of San Carlos

In Partial Fulfillment
of the Requirements for the Degree
BACHELOR OF SCIENCE IN COMPUTER SCIENCE

By

RAIKEN LEE D. LADRERA
HESTIA MEIZI L. TIBON

CHRISTIAN V. MADERAZO, M.Eng.
Thesis Adviser

November 2026

# ABSTRACT

Coral bleaching threatens the biodiversity and ecological stability of reef ecosystems, and effective conservation requires timely detection and spatial localization of affected colonies. Manual surveys and remote sensing are limited in scale, objectivity, and resolution. This study developed and tested a two-stage deep learning pipeline for hard coral colonies in underwater photo-quadrat images. Three YOLOv8m detectors, combined into one detector, localized coral colonies as a single class. A cascade of two ResNet50 models then removed detections that were not a gradable hard coral colony and classified each remaining colony as Living Coral (LC), Partially Bleached (PB), Dead Coral (DC), or Dead Coral with Algae (DCA). Before the health classification, the Segment Anything Model 2.1 outlined each colony and its surroundings were turned to grayscale, so that the classifier judges the colony rather than its background. The detector was trained on two public Roboflow Universe datasets (279 images, 3,602 boxes) and 150 boxed CoralNet photo-quadrats from Puerto Galera and Calapan, Philippines. The classifiers were trained and validated on 8,844 labelled colony patches, and marine biologists reviewed the dataset. On 30 held-out CoralNet test images, the combined detector found 73.9% of the boxed colonies (recall 0.739, 95% CI 0.664–0.811) with a precision of 0.684, above the target recall of 0.60. On 1,025 held-out test patches from 188 images, the classification ensemble, which averaged three seeds and eight views of each patch, reached a macro-F1 of 0.824 (95% CI 0.800–0.847), above the pass mark of 0.60. Partially Bleached was the hardest class (F1 0.760). On 268 validation images, the complete pipeline reached a macro-F1 of 0.801 on the colonies that the detector found. The classified colonies were aggregated into station-level counts and shown in CoralDAC, an interactive web map connected to the trained pipeline. Detection, especially of algae-covered dead colonies, remains the main limit of the pipeline.

Keywords: Coral bleaching detection, YOLOv8, ResNet50, object detection, image classification, deep learning, reef monitoring, marine conservation, geospatial visualization, heatmap

# TABLE OF CONTENTS

# LIST OF FIGURES

# LIST OF TABLES

# CHAPTER 1

## INTRODUCTION

### 1.1 Rationale of the Study

Coral reefs, often described as the "rainforests of the sea," support about 25% of all marine species and provide essential ecosystem services such as coastal protection, fisheries, and tourism (National Oceanic and Atmospheric Administration [NOAA], n.d.). Rising global sea surface temperatures accelerate coral bleaching, a process in which corals lose their symbiotic algae (zooxanthellae), which reduces resilience, increases susceptibility to disease, and in many cases leads to death. Severe bleaching events between 2009 and 2018 caused an estimated 14% global coral mortality (Souter et al., 2020). The increasing frequency and intensity of these events create an urgent need for accurate and timely monitoring to inform conservation strategies (Hamylton, 2017).

Traditional monitoring techniques, such as belt, line, and point intercept transects, remain valuable for ecological assessment but are limited by high labor requirements, diver safety concerns, restricted spatial coverage, and inconsistent data comparability between regions (Rivera-Sosa et al., 2025). Remote sensing and aerial surveys cover larger areas but lack the fine spatial resolution needed for colony-level assessment (Cantin & Spalding, 2018). Underwater imagery captures detailed visuals, but it still relies largely on manual annotation, which is time-consuming, subject to human bias, and difficult to scale for continuous monitoring.

Deep learning (DL) offers a way to automate reef monitoring and overcome these limitations. Convolutional Neural Networks (CNNs) achieve strong results in marine image analysis, yet many existing models are single-stage and focus on either detection or classification. This limits their ability to deliver both precise spatial localization and detailed bleaching severity assessment (Raine et al., 2024). In addition, publicly available coral detection datasets rarely match local survey photographs in camera, water color, and framing, so a detector trained on them has to be checked on the local images where it will be used.

This study addresses these gaps with a two-stage deep learning pipeline. YOLOv8 localizes coral colonies, and a cascade of two ResNet50 models filters out detections that are not hard coral and classifies each colony into one of four health categories. Separating the two tasks allows each stage to be evaluated on its own, so that a weakness in localization can be told apart from a weakness in classification.

### 1.2 Statement of the Problem

Coral bleaching events require both precise detection and spatial localization for effective conservation interventions, yet current monitoring approaches lack the capability to simultaneously identify bleached corals and pinpoint their exact locations within reef systems. Traditional manual surveys are limited in scale and frequency, while most deep-learning efforts focus primarily on classification without providing the spatial precision necessary for targeted management actions.

To address this, the study developed a two-stage framework. YOLOv8 localizes coral colonies, and a cascade of two ResNet50 models removes detections that are not a gradable hard coral colony and classifies each remaining colony as Living Coral (LC), Partially Bleached (PB), Dead Coral (DC), or Dead Coral with Algae (DCA). The classified colonies were aggregated into station-level counts and shown in an interactive web map to support targeted reef management.

#### 1.2.1 General Objective

The general objective of this study was to design and evaluate a dual-stage pipeline that combines YOLOv8 object detection with ResNet50 classifiers for the spatial identification and health assessment of coral colonies in underwater imagery, and to present the aggregated results as a station-level heatmap in an interactive web application.

#### 1.2.2 Specific Objectives

- Collected and preprocessed underwater coral reef images, with annotations of coral colony locations and bleaching status, with the dataset reviewed by marine biologists.

- Trained a YOLOv8 object detection model for the spatial localization of coral colonies in complex reef images.

- Trained and optimized ResNet50-based models to determine the health status of the colonies detected by YOLOv8.

- Evaluated the detector with recall, precision, F1-score, and AP50, and the classification models with macro-F1, per-class precision, recall, and F1-score, and accuracy.

- Aggregated the classified colonies into per-image and per-station counts that drive a station-level heatmap of coral health.

- Developed an interactive web map that overlays the station locations with the heatmap and shows the output of the trained pipeline, and verified it.

### 1.3 Significance of the Study

This study on automated coral bleaching detection and localization holds significance across various sectors:

Government and Policy-Makers. The study provides a documented, repeatable workflow for turning survey photographs into colony-level coral health records. Its fixed health classes (LC, PB, DC, DCA) follow the standard survey categories, which supports consistent reporting and cross-site comparison for marine protection and coastal management planning.

Marine Biodiversity. The study demonstrates how well a detector trained mainly on public quadrat images localizes coral colonies on Philippine reef photographs, and where it fails. It reports a recall of 0.739 on held-out photographs, and it shows that the detector finds dead colonies covered by algae less often than the other classes. Once a colony is found, the classifiers assign its health class with a macro-F1 of 0.824. Reef biologists need this information before they rely on automated colony counts for conservation action.

Fishermen and Marine-Dependent Workers. The study offers a way to turn survey photographs into health records for individual coral colonies. Any benefit to fisheries and coastal livelihoods depends on how reef managers later use this information to prioritize sites that show elevated bleaching or mortality.

For the Field of Computer Science. The study contributes to the "AI for Social Good" movement by applying modern computer vision architectures to an environmental problem. It demonstrates a modular detection-then-classification design, the combination of several trained models into one, the use of a segmentation model to keep a classifier focused on the object, and an evaluation with rules set with the thesis adviser before testing, on test images that were never used for training.

Academic Institutions and Researchers. The study provides a replicable methodology that includes a documented dataset preparation procedure, frozen models with recorded fingerprints, 210 boxed CoralNet photographs, 8,844 labelled colony patches, a measure of agreement between the two annotators, and process notebooks that repeat every step. These resources support future ecological monitoring and machine learning research.

Local Communities and Coastal Economies. The interactive web map presents reef health information at the survey stations of Puerto Galera and Calapan in an accessible format, and it serves as a basis for community awareness and reef stewardship activities.

### 1.4 Scope and Limitations

This study covered the design, development, and evaluation of a two-stage deep learning pipeline for the detection and health classification of hard coral colonies in underwater photo-quadrat images. Stage 1 used three YOLOv8m detectors, combined into one, to detect hard coral colonies as a single class. Stage 2 used two ResNet50 models: a filter that separated gradable hard coral colonies from other detected regions (OTHERS), and a health classifier that assigned each colony to LC, PB, DC, or DCA, with the colony outlined by the Segment Anything Model 2.1 (SAM 2.1) and its background shown in grayscale. Both stages were trained and validated on separate images and tested on held-out images. The classified colonies were aggregated into per-image and per-station counts, which drove a station-level heatmap in an interactive web application connected to the trained pipeline.

For detector training, the Coral Quadrat 2 and Coral Quadrat MD datasets from Roboflow Universe were merged, with duplicate pictures removed and the seven remaining growth forms merged into one class, coral, which left 279 pictures with 3,602 colony boxes. The CoralNet collection of the Blue Alliance supplied 1,796 photo-quadrat images from four sites (Coral Garden, Giant Clam, Harka Piloto, and Sapangan) in Puerto Galera and Calapan, Philippines, surveyed in July and August 2024. Colonies were boxed on 210 of these images, and 8,897 colony patches were labelled for the classifiers, of which 8,844 were used; marine biologists reviewed the dataset (Appendices A to C).

The method worked on static images. Colonies were located by bounding boxes; SAM 2.1 outlines were used only to gray the background for the health classifier, and the area of a colony was not measured. The CoralNet images were cropped to a centered square and analyzed in their original colors.

Several limitations bound the findings. The detector test rests on 30 images from one survey program, so its confidence intervals are wide, and the results may not carry over to other reefs, cameras, or seasons. A colony that the detector misses cannot receive a health label. Most health labels came from one annotator. The images cover four sites and two survey months in 2024. Colonies were not identified to species, mushroom corals were excluded, and the pipeline counts colonies but does not measure their area. Environmental parameters, change over time, real-time use, and field hardware were outside the scope, and the heatmap shows station-level patterns that do not replace detailed site-specific ecological surveys.

# CHAPTER 4

## DESIGN AND METHODOLOGY

This chapter presents the methodological framework that the researchers carried out in the study. It describes the data sources, tools, techniques, and procedures used to build and evaluate the two-stage pipeline, from the preparation of the datasets to the final testing of the trained models.

### 4.1 Concept

The conceptual framework illustrated in Figure 3 shows the flow of the study. A YOLOv8m object detection model localizes visible hard coral colonies within underwater quadrat images, and a cascade of two ResNet50 convolutional neural networks assesses each detected colony. The first ResNet50 model serves as a binary filter that separates gradable hard coral colonies (CORAL) from other detected regions that are not a single gradable hard coral colony (OTHERS). For every colony that passes the filter, the Segment Anything Model 2.1 (SAM 2.1) outlines the colony inside its box, the surroundings of the colony are turned to grayscale while the colony keeps its color, and the second ResNet50 model classifies the colony into one of four health categories: Living Coral (LC), Partially Bleached (PB), Dead Coral (DC), and Dead Coral with Algae (DCA). The colonies of each image are then counted per class, and a web application shows these counts on a map of the monitoring stations. This architecture provides the location of each colony, an assessment of its health status, and a station-level view for coral reef monitoring.

The methodology followed a sequential pipeline. (1) gathering and preparation of the detection datasets, (2) training of three YOLOv8m detectors and their combination into one detector with a confidence threshold chosen on annotated CoralNet validation images, (3) cropping of detected colonies into image patches and blind expert annotation of their health status, (4) training of the ResNet50 filter and health classifier, (5) combination of the trained classifiers into a final ensemble with a fixed filter threshold, (6) evaluation of the detector, the classifier, and the complete pipeline, and (7) design of the web application that receives quadrat photos and maps the results. The reference bounding boxes for the detector and the health labels for the classifier were annotated by hand, and marine biologists reviewed the dataset.

### 4.2 Research Procedure

This section describes the steps that the researchers carried out, including dataset acquisition, data preparation, model training, and evaluation. The procedure covered coral colony detection, region extraction, expert annotation, health classification, and the final testing of the integrated pipeline. Throughout the procedure, the data were divided by whole images or by whole quadrats rather than by individual image patches, so that no image contributed to both the training and the evaluation of a model.

#### 4.2.1 Data Gathering

Three sources of data were used in the study: underwater photo-quadrat images from CoralNet, and two public coral detection datasets from Roboflow Universe.

CoralNet Dataset. A coral reef monitoring collection sourced from CoralNet (2024) served as the main source of reef imagery. This publicly accessible collection, shared by the Blue Alliance organization, provided 1,796 underwater photo-quadrat images gathered from reef sites in Puerto Galera and Calapan, Philippines. The images cover four monitoring sites, namely Coral Garden, Giant Clam, Harka Piloto, and Sapangan, photographed at shallow and deep stations, which together form six site and depth groups. The surveys were conducted in July and August 2024.

Each standardized PVC quadrat frame captured a top-down view of the benthic environment, including live and dead corals, algae, and reef-associated organisms. The images were acquired mostly with GoPro 9 cameras under natural ambient lighting. Most images measure 5,184x3,888 pixels, while 46 images measure 3,800x2,265 pixels. The accompanying monitoring data included the station, survey date, transect number, quadrat number, and temperature for each image.

[IMAGE] Figure 4. Reef System Samples from CoralNet Dataset.

The CoralNet images are the images that the pipeline was built to analyze. They supplied the annotated images for the detector, the image patches for the health classifier, and every image used in the final tests.

Roboflow Coral Quadrat Datasets. To train the YOLOv8 object detection model, a dataset containing pre-annotated bounding boxes was required. For this purpose, the researchers used two public datasets from Roboflow Universe published by LifeFormAnnotation, Coral Quadrat 2 and Coral Quadrat MD (LifeFormAnnotation, 2026). Both datasets contain quadrat photographs in which coral colonies are boxed and labelled by growth form, namely Acropora branching, Acropora tabulate, encrusting, foliose, massive, non-Acropora branching, and submassive. The two datasets were exported in YOLOv8 format with automatic orientation only, without resizing and without Roboflow's own augmentation. The detector applies its own augmentation during training, so pre-augmented copies would only have added near-duplicate pictures. Together, the two exports contained 469 images (194 from Coral Quadrat 2 and 275 from Coral Quadrat MD).

[IMAGE] Figure 5. Sample image from the Coral Quadrat datasets showing annotated bounding boxes for coral colonies.

Expert Annotations. The annotations of the study were made by the researchers. To support the credibility of the dataset, the coral image dataset was then reviewed by marine biologists from the Biology Department of the University of San Carlos and the USC Biological Museum, who acknowledged the review in writing, and the Department Chair approved the review process (Appendix A to C). These annotations served as the reference for training, validating, and testing both stages of the pipeline.

#### 4.2.2 Treatment of Data

##### 4.2.2.1 Preparation of the Detector Dataset

The two Roboflow exports were merged into a single, clean dataset for the detector. Class labels were matched by class name rather than by their position in each export, and outlines drawn as polygons were converted to bounding boxes. The boxes covering more than 85% of both the width and the height of a picture were dropped, since such boxes mark a habitat rather than a single colony. All remaining boxes covering the seven growth forms were merged into one class named coral.

The same picture can appear in both datasets or as several Roboflow copies. Duplicate pictures were identified by their original file names or by identical file contents. Copies including flipped or rotated versions were then grouped, and each group was assigned as a whole to the training, validation, or test split in an 80/10/10 ratio using a fixed random seed. This prevents two copies of the same picture from ending up in different splits. Finally, every picture was compared with a reference set of CoralNet images, including those reserved for annotation and evaluation, so that no CoralNet look-alike could leak into the detector data.

##### 4.2.2.2 Preprocessing of the CoralNet Images

Each of the 1,796 CoralNet images was cropped to a square. The top 10% and the bottom 22% of the image height were removed, and the centered square of the remaining height was kept, giving 2,642x2,642 pixels for most images. This removes the blurriest edges of the photographs and most of the measuring tape lying near the sides of the frame. The image metadata, such as the camera, the date and time, and the location, was kept with only the image size updated, and each image was saved with the camera's own compression settings so that no quality loss could be seen. Every crop was recorded with its offsets so any point in a cropped image can be traced back to the original photograph. The cropped images were then organized into folders by site, depth, survey month, and transect, following the survey metadata, while the original file names were kept unchanged.

The CoralNet images were analyzed in their original colors. They carry a strong blue-green water tint, while the Roboflow pictures are nearly neutral in color but often hazier. Instead of altering the CoralNet images, which were also annotated in their original colors, the researchers closed this color gap on the training side through data augmentation.

##### 4.2.2.3 Expert Bounding-Box Annotation

Hard coral colonies were boxed on 210 CoralNet images, spread across the six site and depth groups and divided by their role in the study. 150 training images are added to the detector's training data, 30 validation images are used to choose the settings of the detector, such as its confidence threshold, and 30 test images are used only for the final evaluation of the detector. For 78 of the images, the boxes of the trained detector were shown as a starting point and were then corrected, removed, or added to by hand.

The images were distributed among the annotators in separate folders beginning with the test and validation images, and each image was assigned to one annotator; ten of the test images were boxed by both. Images without any coral colony were retained as examples of "no coral." The annotations were subsequently reviewed and acknowledged by marine biologists to ensure their accuracy and consistency. The test annotations were never used for training, for choosing a threshold, or for any other modelling decision.

##### 4.2.2.4 Data Augmentation

Data augmentation was applied to the training data of both stages only, and validation and test images were never modified.

For the detector, every Roboflow training picture received one additional copy carrying the water color of a real CoralNet image. The picture was converted to the LAB color space, and its two color channels were shifted to match the average and spread of a randomly drawn CoralNet image while brightness, shapes, and haze were left unchanged. Since the content of the picture does not move, the bounding boxes remain valid and the label file was copied unchanged. On top of these tinted copies, the YOLOv8 training applied its built-in augmentation, which includes mosaic composition, random shifts in hue, saturation, and brightness, translation, scaling, and horizontal and vertical flips.

[IMAGE] Figure 6. A Roboflow training picture (left) and its CoralNet-tinted copy (right).

For the two ResNet50 models, the training patches were randomly flipped, rotated by multiples of 90 degrees, shifted and scaled slightly, and changed in brightness and contrast by up to 10%. Hue and saturation were never changed, since the health of a coral colony is judged largely from its color.

##### 4.2.2.5 Coral Colony Detection

The YOLOv8 object detection model was trained to localize coral colonies within complex underwater imagery, serving as the foundation of the two-stage pipeline. The final training set combined three parts: the 223 Roboflow training pictures, their 223 CoralNet-tinted copies, and the 150 boxed CoralNet training images. Each of the 150 CoralNet images was listed three times so that the detector saw the target imagery three times as often in each training epoch, which gave 896 image entries per epoch. The Roboflow validation split was used to monitor training.

The researchers used YOLOv8m, the medium-sized YOLOv8 model, starting from weights pretrained on the COCO dataset through the Ultralytics library. Table 1 summarizes the training configuration. The best epoch of each run, judged by the validation score on the Roboflow validation split, was kept as the final model of that run. The model was trained three times with different random seeds (0, 1, and 2).

Table 1. Training configuration of the YOLOv8m detector.

| Setting | Value |
|---|---|
| Model | YOLOv8m, pretrained on COCO |
| Input size | 1,280 pixels |
| Epochs | Up to 100, early stopping after 20 epochs without improvement |
| Optimizer | AdamW, initial learning rate 0.001, weight decay 0.0005 |
| Batch size | 8 images (gradients accumulated to a nominal batch of 64) |
| Warm-up | 3 epochs, and the mosaic turned off for the last 10 epochs |
| Augmentation | CoralNet-tinted copies, and Ultralytics defaults plus vertical flips |
| Seeds | 0, 1, 2 |

Instead of relying on a single run, the three trained detectors were combined into one detector. Each detector processes the whole image at 1,280 pixels without test-time augmentation. Their boxes are grouped when they overlap with an Intersection over Union (IoU) of at least 0.5, and a group is kept only if all three detectors found it. The combined box is the average of the three boxes, weighted by their confidence, and its score is the highest confidence among the three. A box is kept if its score reaches a confidence threshold. This threshold was chosen on the 30 CoralNet validation images as the one that gave the highest recall while keeping the precision at 67% or above. The resulting threshold was 51.4%. Requiring all three detectors to agree removes many boxes that only one model finds by chance, which allows a lower threshold and therefore more colonies to be found.

##### 4.2.2.6 Cropping Detected Colonies and Expert Annotation

The trained detector was run on the CoralNet images to find the coral colonies used for the classification stage. Each detected box was enlarged by 10% on each side, clipped to the image, and saved at the image's own resolution, together with the image's metadata. This image patch is what the ResNet50 models see, and the same cutting is applied to the boxes of the final detector when the pipeline runs.

In total, 8,897 patches were labelled in eight batches, and the biologists validated and acknowledged them. Patches were sampled in two ways: most were drawn at random, which keeps the natural mix of classes, and the last batch added 1,800 patches that an earlier classifier had predicted as PB, DC, or DCA (600 each), taken from training quadrats only and labelled blind, together with 200 random patches, so that the rarer health classes are better represented. Each image supplied at most eight patches, and each patch received one code: LC, PB, DC, DCA, OTHERS, or UNSURE. No patch came from a detector test image. The labels were checked again in review rounds, and the 16 patches that remained UNSURE were left out.

##### 4.2.2.7 Splitting the Classification Dataset

The patches were split by quadrat. Each quadrat is identified by its station, transect, and quadrat number, and the same numbers were used in both survey months. Using a fixed random seed, 20% of the quadrats of each site and depth group were assigned to validation, and all patches sharing a quadrat number, from either month, were placed in the same split. The validation patches were used to stop the training of each model, to set the filter threshold, and to choose the final setup.

Patches whose longer side measures less than 100 pixels were left out of training and validation, since at that size a colony shows too little detail, and this removed 37 patches. The final classification dataset held 8,844 patches from 1,447 images and 848 quadrats: 7,599 training patches from 1,169 images and 1,245 validation patches from 278 images.

##### 4.2.2.8 Coral Health Classification

Two ResNet50 models were trained, both starting from weights pretrained on ImageNet, with the final fully connected layer replaced to match each task.

The filter separates CORAL patches (LC, PB, DC, and DCA combined) from OTHERS, and its best epoch was chosen by balanced accuracy on the validation patches. The health classifier then assigns each CORAL patch to LC, PB, DC, or DCA. It was trained on the CORAL patches only (6,703 for training and 1,051 for validation), and its best epoch was chosen by macro-F1 on the validation patches.

The colors around a colony, such as green algae on nearby rock or the blue-green water tint, can mislead a classifier that judges health from color. The health classifier therefore sees each patch with its background in grayscale. For every patch, SAM 2.1 (Ravi et al., 2024), base version, outlined the colony using the detector's box inside the patch as the prompt. The outline was then cleaned: separate pieces smaller than 2% of the box were removed, holes smaller than 1% of the box were filled, and the outline was widened by 2% of the box size so that the edge of the colony stays in color. The pixels inside the outline kept their original color, and every pixel outside it was converted to grayscale, so the shape and texture of the surroundings remain visible and only their color is removed. If the outline covered less than 5% of the box, which means that SAM did not find the colony, the whole patch stayed in color. The same treatment was applied to the training, validation, and test patches and is applied when the pipeline runs.

[IMAGE] Figure 7. Health class patches. Original (top) and background-grayed classifier input (bottom).

Before entering a model, each patch was resized so that its longer side measures 224 pixels and padded to a 224x224 square, which keeps the shape of the colony intact. Since the classes are not equally common, the rarer classes were given more weight in the cross-entropy loss, in inverse proportion to their frequency. Table 2 summarizes the training configuration. Each model was trained with three random seeds (0, 1, and 2).

Table 2. Training configuration of the ResNet50 filter and health classifier.

| Setting | Value |
|---|---|
| Model | ResNet50, pretrained on ImageNet |
| Input | Filter: patch in original colors; health classifier: patch with grayscale background |
| Input size | 224x224 pixels (longer side resized, padded to a square) |
| Loss | Cross-entropy, weighted by inverse class frequency |
| Optimizer | AdamW, learning rate 0.0001, weight decay 0.0001 |
| Batch size | 32 patches |
| Epochs | Up to 40, early stopping after 8 epochs without improvement |
| Augmentation | Flips, 90-degree rotations, small shifts and scaling, brightness and contrast up to 10% |
| Seeds | 0, 1, 2 |

##### 4.2.2.9 Final Setup: Model Ensemble and Filter Threshold

The final classification setup combines all trained models. Every patch is shown to the three filter models and the three health classifiers in eight versions: the four rotations by 90 degrees, each also mirrored. The class probabilities are then averaged over the three seeds and the eight versions separately for the filter and for the health classifier. The cascade decides as follows: if the averaged probability of OTHERS reaches the filter threshold, the patch is labelled OTHERS. Otherwise, it receives the health class with the highest averaged probability.

The filter threshold followed a rule set before testing: the smallest threshold that keeps at least 95% of the coral patches (LC, PB, DC, and DCA) from being labelled OTHERS, measured on the 1,245 validation patches. This rule protects real coral colonies from being thrown away by the filter while still catching as many non-coral patches as possible. The resulting threshold was 66.3%, and the setup was then frozen and was not changed afterwards.

The health classifier sees the colony in its original colors and its surroundings in gray, so that it judges the health of the colony itself rather than the color of the background.

##### 4.2.2.10 Per-Image Class Count Aggregation

After classification, the results were aggregated per image by simple counting, with each quadrat photograph treated as one sampling unit. For every image, the colonies that passed the filter were tallied into four counts: LC_count, PB_count, DC_count, and DCA_count. Patches labelled OTHERS were not counted. Each image kept its identifier and a four-column count vector. This avoided probability averaging and severity indices and kept the counts easy to audit.

##### 4.2.2.11 Cartographic Heatmap Generation

The CoralNet images carry one coordinate per station instead of a position per image, so each image record inherits the latitude and longitude of its station. Coordinates were normalized (comma decimals converted to dots, degree symbols removed) and validated against the ranges -90 to 90 for latitude and -180 to 180 for longitude. Each record kept the image identifier, station, depth, survey date, coordinates, and count vector. Images that shared a station and coordinate pair were aggregated by summing their count vectors, which fixed the spatial resolution at station scale. Because stations have different numbers of photographs, the values shown on the map were expressed per quadrat or as shares of the detected colonies instead of as raw totals, so that stations could be compared. Coral Garden Deep and Coral Garden Shallow share one map point.

The heatmap shows one quantity at a time. By default it shows Affected coral (%), the share of detected colonies that are partially bleached, dead, or dead with algae (PB + DC + DCA), on a fixed 0–100% scale, and the viewer can switch to the number of affected colonies or of LC, PB, DC, or DCA colonies, per quadrat or as a station total. The class mix of each station is shown separately in a donut chart, so the four classes remain visible. This differs from the proposal, which described four overlaid single-color layers driven by raw station totals; one quantity per view was chosen because overlaid layers were hard to read.

##### 4.2.2.12 Web Application Integration

The web application, named CoralDAC, presents the pipeline's output for researchers and conservation practitioners as an interactive station map with per-image and per-station detail. It has seven routes: the station map, the station list, station detail, image detail, upload, my uploads, and an about page. The map shows the heatmap and the station markers. A station page lists the station's images with their counts and class mix, and an image page shows the photograph with each detected colony drawn as a box with its outline and class, together with a per-image summary table.

The application holds 42 CoralNet photographs from the pool of the classification patches as its example archive. A script checked that none of them belongs to the test images or to the detector validation images. Every box, filter decision, and health class shown for these photographs is output of the final pipeline, the combined detector followed by the classification cascade of Section 4.2.2.9. These outputs were not compared with expert labels and are not an evaluation result. A photograph uploaded by a user goes through the same steps: it is cropped to a square in the same way as the CoralNet images, classified by the pipeline on a model server, and then shown on its image page and counted on the map. No curator or reviewer approves an upload: an analyzed photograph counts on the map as soon as it has a location. A photograph without a location is kept in the user's uploads and joins the map once its uploader chooses a station. Only the uploader of a photograph can correct the class of a colony, choose its station, or delete it, which removes it from the counts and the map. In the current version, uploads are stored in the browser from which they were sent.

### 4.3 Analysis and Design

#### 4.3.1 Requirements Analysis

##### 4.3.1.1 Functional Requirements

The application was designed to let users upload coral reef images in JPEG and PNG formats and give a location by reading the EXIF GPS data, by choosing a predefined station, or by entering coordinates manually; the location can also be left out and given later. After upload, the pipeline produces the class counts and a preview of the detected colonies. Each analyzed upload is counted on the map at once, without review by a curator. The uploader can correct the class of a detected colony, choose a station for an upload without a location, or delete the upload, which removes it from the counts and the map; other users cannot change it. Provenance records store the uploader, the time, the source of the location, the model version, and the count vector, so that every number on the map can be traced back to its images.

The map lets users move to a station or a coordinate, choose the quantity shown by the heatmap, and open the images of a station. A marker opens a gallery of the station's images with their counts, and an image page lists the detected colonies with their classes and a summary table.

##### 4.3.1.2 Non-Functional Requirements

Usability requirements included clear legends, informative tooltips, and progressive loading of image collections. Accessibility requirements included a color-blind-safe palette and keyboard-operable controls. The interface was built with light and dark themes and was checked for horizontal overflow at a width of 390 pixels. Cartographic honesty required that transect symbols with schematic offsets be labelled as such and that the stored coordinates stay unchanged.

#### 4.3.2 Activity Diagram

[IMAGE] Figure 8. Activity Diagram.

The designed workflow starts with the upload of an image, followed by the reading of its metadata. If valid GPS coordinates are present, they are adopted. Otherwise, the user picks a monitoring station, enters coordinates, which are normalized and range-checked, or skips the location for now. The pipeline then runs YOLOv8 colony localization and ResNet50 filtering and health classification, and shows the counts and a preview of the detected colonies. The image is saved to the user's uploads and appended to the dataset; an analyzed image with a location is added to the counts of its station, and the heatmap is refreshed. No review step follows: the uploader can later correct a class or delete the image.

### 4.4 Development Model

[IMAGE] Figure 9. eXtreme Programming Development Model. Source: Wikimedia Commons

This study used Extreme Programming (XP) as the development model, as its iterative and feedback-oriented framework aligns with the experimental and incremental process involved in deep learning system development. Its short development cycles and emphasis on continuous integration supported the timely incorporation of refinements and consistent project progress.

Release Plan. Define the project's primary milestones, including launching the first YOLOv8 coral detection model, finalizing the ResNet50 bleaching severity classifier, merging both components into a fully integrated pipeline, and deploying a functional web-based bleaching heatmap. The plan sequences these deliverables alongside adviser evaluations and thesis submission checkpoints.

Iteration Plan. Break development into compact, goal-oriented sprints. Each sprint produces a concrete output allowing feedback and performance insights to guide the next phase.

Acceptance Test. Establish explicit criteria for determining when a feature meets expectations. For example, the detection module may be approved once it reaches the required recall, generates properly cropped coral images, and minimizes false detections. These standards form the basis for validating deliverable completion.

Stand-Up Meeting. Hold brief, recurring updates to track ongoing work, set immediate priorities, and resolve blockers. These check-ins keep the team aligned, promote transparency, and ensure steady progress.

Pair Negotiation. Collaboratively decide on approaches and division of responsibilities before starting new features. This ensures shared understanding and reduces the chance of rework due to misaligned assumptions.

Unit Test. Implement lightweight automated tests for core functions such as coordinate conversion, coral patch extraction, and data aggregation. These tests provide fast validation, reduce the risk of errors, and maintain system reliability.

Code. Write with the objective of fulfilling requirements while keeping implementations simple. Commit changes regularly, and use continuous integration tools to confirm build stability after each update.

### 4.5 Development Approach

[IMAGE] Figure 10. Development Approach.

This study followed a bottom-up development approach, beginning with the smallest functional components. This method minimizes errors, improves system stability, and facilitates early detection of design issues.

The development proceeded in sequential layers:

- Foundations and Utilities. The process begins with establishing core resources such as data schemas, coordinate conversion functions, input/output handlers, and basic visualization utilities. These foundational components provide standardized structures and helper functions for all subsequent stages.

- Data Preparation and Augmentation. The Roboflow and CoralNet datasets are cleaned, validated, and split into training, validation, and testing sets. Data augmentation techniques are applied to the training sets to improve model robustness and simulate real-world underwater imaging conditions.

- Object Detection Module (YOLOv8). YOLOv8 is trained on the Roboflow pictures, their CoralNet-tinted copies, and the boxed CoralNet training images for coral colony localization. Three trained detectors are combined into one detector whose threshold is chosen on the CoralNet validation images.

- Patch Extraction and Expert Labeling. Detected bounding boxes are cropped into coral patches and labelled into four health categories, Living Coral (LC), Partially Bleached (PB), Dead Coral (DC), and Dead Coral with Algae (DCA), or as OTHERS.

- Classification Module (ResNet50). A ResNet50 filter and a ResNet50 health classifier are trained on the annotated coral patches, the health classifier on patches whose background is grayed with the SAM 2.1 outline of the colony. Both use pretrained ImageNet weights, and their probabilities are averaged over three seeds and eight views of each patch.

- Image-Level Aggregation. Patch-level classifications from the ResNet50 output are tallied per quadrat image, treating each image as an independent sampling unit. For every image, the number of patches in each health category (Living Coral, Partially Bleached, Dead Coral, and Dead Coral with Algae) is counted to produce a four-column count vector.

- Heatmap Generation and Visualization. The aggregated count data, paired with validated geographic coordinates, is transformed into an interactive web-based heatmap that shows one chosen quantity at a time, with the class mix of each station shown in a donut chart.

- Web Application Integration. The final system is an interactive web application, enabling users to explore site-level bleaching patterns through mapped stations and the heatmap, and to upload new images for classification.

The integrated system architecture ensures efficient data flow from image acquisition to spatial visualization while maintaining data accuracy and cartographic integrity. Uploads count without a curator, and only their uploader can correct or delete them, while station-level aggregation addresses coordinate limitations in the CoralNet dataset. Values per quadrat and shares of colonies keep stations comparable, and the quantity selector enables flexible analysis of coral health distributions. Overall, the platform provides a monitoring tool that transforms field data into conservation insights through standardized workflows and transparent visualization.

### 4.6 Software Development Tools

The tools for the machine-learning pipeline are listed in Table 3, and Table 4 lists the tools used for the web application. The training environment is described in Section 5.2.1.

Table 3. Software Development Tools for the Two-stage Pipeline.

| Software/Framework | Version | Use |
|---|---|---|
| Python | 3.12 | Primary programming language |
| PyTorch and torchvision | 2.14.1 and 0.29.1 | Deep learning framework for training and running the ResNet50 models, and image augmentation |
| Ultralytics | 8.4.173 | YOLOv8 training and inference, and SAM 2.1 inference |
| YOLOv8m | — | Object detection architecture for coral localization |
| ResNet50 | — | Convolutional neural network architecture for the filter and the health classifier |
| SAM 2.1 (base) | — | Segmentation model that outlines each colony for the grayscale background |
| OpenCV | 5.0 | Image processing and outline cleaning |
| NumPy and pandas | 2.5 and 3.0 | Numerical computation and data tables |
| Pillow | 12.3 | Image reading, cropping, and saving |
| Matplotlib | 3.11 | Figures of results and performance metrics |
| Jupyter notebooks | — | Process notebooks that repeat each step of the methodology |
| Google Colab | — | GPU environment for model training and testing |

Table 4. Software Development Tools for the Web Application.

| Software/Framework | Version | Use |
|---|---|---|
| Next.js (React) | 16.3 (React 19.2) | Frontend application |
| TypeScript | 5 | Programming language of the application |
| Tailwind CSS and shadcn/ui | 4 and — | Styling and user interface components |
| Leaflet and React Leaflet | 1.9.4 and 5 | Interactive web map |
| WebGL fragment shader | Custom | Heatmap rendering and optional motion |
| Esri basemaps | — | Base maps (light, dark, and satellite) |
| Python model server | — | Receives a photo and returns the colonies found by the pipeline |
| Vercel | — | Hosting of the web application |
| Git and GitHub | — | Source control and collaboration |
| Visual Studio Code | Latest | Development environment |

### 4.7 Project Management

A comprehensive project management plan was developed to ensure the efficient execution of the research on Bleaching Detection in Coral Reefs Using Convolutional Neural Network. This section outlines the planning and coordination of research activities, including the project timeline, team roles and responsibilities, and budget management to ensure timely progress, achievement of objectives, and effective resource utilization.

#### 4.7.1 Schedule and Timeline

The study follows a structured timeline outlining the major research phases, from project planning and ideation to the review of related literature, theoretical framework development, and methodology design.

Table 5. Activity Timeline for the Summer of Academic Year 2024 - 2025

| Task Title | June 2025 | July 2025 |
|---|---|---|
|  | W3 | W4 | W1 | W2 | W3 | W4 |
| Project Planning and Ideation |
| Topic Selection |  |  |  |  |  |  |
| 1.0 Chapter 2 Review of Related Literature |  |  |  |  |  |  |
| 1.1 Chapter 3 Technical Background |  |  |  |  |  |  |
| 1.2 Bibliography |  |  |  |  |  |  |
| 2.0 Research Objectives/Statement of the Problem |  |  |  |  |  |  |
| 3.0 Chapter 4 Design and Methodology |
| 3.1 Conceptual Framework |  |  |  |  |  |  |
| 3.2 Analysis and Design |  |  |  |  |  |  |
| 3.3 Development Model |  |  |  |  |  |  |
| 3.4 Development Approaches |  |  |  |  |  |  |
| 3.5 Software Development Tools |  |  |  |  |  |  |
| 3.6 Project Management |  |  |  |  |  |  |
| 3.6.1 Schedule and Timeline |  |  |  |  |  |  |
| 3.6.2 Roles and Responsibilities |  |  |  |  |  |  |
| 3.6.3 Budget Cost and Management |  |  |  |  |  |  |
| 4.0 Appendices |
| 4.1 Transmittal Letter |  |  |  |  |  |  |
| 4.2 Curriculum Vitae |  |  |  |  |  |  |
| 5.0 Chapter 1 Introduction |
| 5.1 Rationale of the Study |  |  |  |  |  |  |
| 5.2 Significance of the Study |  |  |  |  |  |  |
| 5.3 Scope and Limitation |  |  |  |  |  |  |
| 5.4 Abstract |  |  |  |  |  |  |
| 6.0 Thesis Proposal Document (Chapter 1-4 with References, Appendices, & CV) DRAFT |  |  |  |  |  |  |
| 7.0 Agreement Form |  |  |  |  |  |  |
| 8.0 Submission of the 3 copies of Thesis Proposal Document & Sworn and Recommendation Letter |  |  |  |  |  |  |
| Weekly Consultation Sheet |  |  |  |  |  |  |

Table 6. Activity Timeline for the First Semester of Academic Year 2026 - 2027

| Task Title | Aug 2026 | Sept 2026 | Oct 2026 | Nov 2026 | Dec 2026 |
|---|---|---|---|---|---|
| 13.0 Implementation Phase | W1 | W2 | W3 | W4 | W1 | W2 | W3 | W4 | W1 | W2 | W3 | W4 | W1 | W2 | W3 | W4 | W1 | W2 | W3 | W4 |
| 9.0 Implementation Phase |  |
| 9.1 Dataset Preparation and Preprocessing |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 9.2 YOLOv8 Initial Training and Coral Detection |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 9.3 Coral Patch Extraction and Expert Annotation |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 9.4 ResNet50 Initial Training and Integration |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 10.0 Chapter 5 Results and Discussion |  |
| 10.1 Evaluation of YOLOv8 and ResNet50 Results |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 10.2 Spatial and Health Annotation Visualizations |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 10.3 Analysis of Results and Research Objectives |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 11.0 Chapter 6 Conclusion and Recommendation |  |
| 11.1 Summary of Findings |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 11.2 Contributions and Limitations |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 11.3 Future Work Recommendations |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 12.0 Submission and Revision presentation |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 13.0 Conference/Journal |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |

#### 4.7.2 Responsibilities

To ensure the successful implementation of Bleaching Detection in Coral Reefs Using Convolutional Neural Network, responsibilities were strategically divided among team members. The table below presents the allocation of tasks and individual contributions.

Table 7. Roles and Responsibilities.

| Member | Roles | Responsibilities |
|---|---|---|
| Ladrera, Raiken Lee D. | Researcher and Developer | Investigated related works and existing coral datasets |
|  |  | Conducted in-depth study of deep learning models (YOLOv8 and ResNet50) for object detection and image classification |
|  |  | Drafted the background, resource justification, and project management sections (tools, timeline, budget) |
|  |  | Defined the data preprocessing techniques and augmentation strategies |
|  |  | Reviewed, edited, and finalized documentation for coherence, clarity, and technical accuracy |
|  |  | Created the conceptual flow, figures, and tables (e.g., framework, timelines, dataset illustrations) |
| Tibon, Hestia Meizi L. | Researcher and Developer | Investigated related works and existing coral datasets |
|  |  | Performed literature review on coral reef bleaching and monitoring techniques |
|  |  | Drafted the background, resource justification, and project management sections (tools, timeline, budget) |
|  |  | Coordinated with external experts and reviewed ecological labeling strategies |
|  |  | Reviewed, edited, and finalized documentation for coherence, clarity, and technical accuracy |
|  |  | Created the conceptual flow, figures, and tables (e.g., framework, timelines, dataset illustrations) |

#### 4.7.3 Budget and Cost Management

This study was conducted with minimal financial expenditure through the use of personally owned laptops, free and open-source software, and publicly available datasets for model training and evaluation. No external hardware or commercial software licenses were purchased specifically for this research. Nonetheless, some necessary and incidental costs were incurred to support the development and completion of the project. These include access to stable internet, document printing, and other miscellaneous research-related expenses. A summary of relevant costs is provided below.

Table 8. Budget and Cost Management

| Item/s | Cost |
|---|---|
| Dell Inspiron 15 3510 | ₱25,000.00 (personal device) |
| ASUS TUF Gaming A15 | ₱55,000.00 (personal device) |
| Miscellaneous Fees(internet, printing, etc.) | ₱12,500.00 |
| Total | ₱92,500.00 |

### 4.8 Verification, Validation, and Testing

#### 4.8.1 Data Partitioning Strategy

The data were partitioned at three levels, as summarized in Table 9. All choices of settings, thresholds, and the final setup were made on validation data only, and the test images were never used to train either stage.

Table 9. Data partitions used in the study.

| Data | Training | Validation | Test |
|---|---|---|---|
| Roboflow pictures (split 80/10/10 by duplicate group) | 223 pictures | 28 pictures | 28 pictures |
| Boxed CoralNet images | 150 images | 30 images | 30 images |
| Classification patches (split by quadrat) | 7,599 patches | 1,245 patches | — |
| Classifier test | — | — | Part A: 391 colonies on 20 test images; Part B: 636 patches from 168 further images |

The detector test consists of the 30 CoralNet test images of Section 4.2.2.3, on which the combined detector was scored.

The classifier test has two parts. Part A consists of the 391 distinct colonies that were boxed and labelled on the 20 CoralNet test images of the first package. Both annotators labelled these colonies, and their disagreements were settled in a consensus meeting. Before the test, the labels were checked and 19 of the 391 were corrected, without any model output being seen. Part B consists of 636 patches from 168 CoralNet images that had not supplied any training box or patch to either model (173 images were drawn, and 5 had no detected colony). Up to four random detector boxes were taken per image, cut exactly like the training patches, and labelled blind. Part B gives the classifier a larger and more varied set of test patches than the 20 test images alone could provide.

#### 4.8.2 Verification of the YOLOv8 Model

The YOLOv8 model was evaluated as a single-class detection problem, in which every hard coral colony belongs to the target class coral. Detections were compared with the annotators' bounding boxes using Intersection over Union (IoU), with a threshold of 0.5 to determine True Positives (TP), False Positives (FP), and False Negatives (FN).

Intersection over Union (IoU):

[EQUATION: IoU = Area(Bp ∩ Bg) / Area(Bp ∪ Bg)]

Each predicted box was matched to at most one annotator's box. A detection is classified as TP when IoU ≥ 0.5, FP when it has no match, and FN when no detection overlaps with a ground truth coral colony. On the images boxed by both annotators, each annotator's boxes counted for half.

Precision for Coral Detection:

[EQUATION: Precision = TP / (TP + FP)]

Recall for Coral Detection:

[EQUATION: Recall = TP / (TP + FN)]

Mean Average Precision at IoU 0.5:

[EQUATION: AP50 = area under the precision-recall curve at IoU 0.5]

Since this is single-class detection, mAP@0.5 equals the Average Precision for the coral class. The main measure of the detector was its recall on the CoralNet test images, since a colony that the detector misses can never receive a health label; before training, a target recall of 0.60 was set with the thesis adviser. Since the threshold of the combined detector was chosen on the 30 validation images, its validation recall was also measured with each image left out in turn: the threshold was chosen on the other 29 images and applied to the one left out. Confidence intervals of 95% were computed by resampling the images 2,000 times. Finally, the agreement between the two annotators was measured on the ten test images they both boxed, by scoring one annotator's boxes against the other's.

#### 4.8.3 Validation of the ResNet50 Classification Model

The ResNet50 models were trained and validated on the classification dataset. The filter was judged by its balanced accuracy, which is the average of its recall on CORAL and on OTHERS patches, while the health classifier and the complete cascade were judged by the macro-F1 score over the four health classes.

Overall Classification Accuracy (sample-weighted):

[EQUATION: Accuracy = Σk TPk / N]

where C represents 4 classes (LC, PB, DC, DCA), and TPk denotes true positives for class k.

Per-Class Metrics:

[EQUATION: Precisionk = TPk / (TPk + FPk); Recallk = TPk / (TPk + FNk); F1-Scorek = 2 × Precisionk × Recallk / (Precisionk + Recallk)]

Macro-Averaged Metrics (unweighted mean across classes):

[EQUATION: Macro-Precision, Macro-Recall, Macro-F1 = (1/4) Σk F1k]

In the cascade, a coral patch that the filter labels OTHERS counts as a wrong answer, and the OTHERS class itself is not part of the average. Overall accuracy reflects performance weighted by sample frequency, while macro-averaged metrics provide class-balanced assessment by treating each coral health category equally regardless of sample size. Both metrics are reported to ensure comprehensive evaluation across potentially imbalanced health categories. Two further measures describe the filter: the share of coral patches it throws away and the share of OTHERS patches it catches. Confidence intervals for the classifier were computed by resampling the images 2,000 times, so that all patches of an image stay together.

Additionally, a comprehensive confusion matrix is constructed to evaluate model accuracy systematically:

[IMAGE] Figure 11. Multi-class Confusion Matrix.

The confusion matrix has five rows and five columns, one for each of LC, PB, DC, DCA, and OTHERS. The rows hold the annotators' labels and the columns hold the model's answers. Diagonal cells represent correct classifications, and off-diagonal cells represent misclassifications, which allows systematic errors between neighboring health states to be identified.

#### 4.8.4 Geospatial Processing Verification and Heatmap Verification

Geospatial processing was verified first, to confirm that spatial attribution was accurate and that station-level aggregation worked correctly before the heatmap was generated. Coordinates were validated by range checking, so that latitude and longitude satisfied −90 ≤ latitude ≤ 90 and −180 ≤ longitude ≤ 180. Malformed entries were corrected by converting comma decimals to dots and removing degree symbols.

Station-level aggregation was verified by vector summation. For each image i, the count vector was c_i = [LC_i, PB_i, DC_i, DCA_i], and for each unique station, latitude, and longitude, the station total was T_station = Σ c_i, summed over the images i in I_station. The stored station totals were verified by checking component-wise equality with this sum.

A spot check confirmed that the coordinates written to the image records matched those used for rendering. Transect symbols were drawn with schematic offsets for legibility only. The check confirmed that the stored coordinates were unchanged and that every drawn offset stayed within r ≤ 20 m. The offsets were labelled as non-geodetic, so they did not affect the aggregation.

The heatmap was then verified by comparing the values displayed at the stations with the stored values, and they matched without any transformation. The quantity selector was tested by switching between Affected coral (%) and the number of colonies of each class per quadrat or per station. The selector changed only what was displayed, and the stored values stayed the same. The class colors were fixed for each health category and shown in the station's donut chart, so the four classes stayed visible and consistent. [PENDING: repeat these checks on the example archive with the pipeline output and confirm here.]

#### 4.8.5 Web Application Workflow

The workflow was checked by exercising the upload and my-uploads flow in the browser, by uploading a photograph without a location, choosing its station afterwards, and deleting it, by confirming that every route rendered without horizontal overflow at a width of 390 pixels, and by confirming that the map, station, and image pages displayed correctly. The functions that depend on the trained models were checked by sending photos to the model server and comparing the colonies shown in the application with the output of the pipeline run directly on the same photos, and by recording the time from upload to result. [PENDING: results of these checks.]

#### 4.8.6 Integrated Pipeline Testing

The complete pipeline was evaluated in two ways.

Classifier on the test patches. The final setup classified the test patches of Part A and Part B (Section 4.8.1). In Part A, the patches were cut from the annotators' own boxes, so this part measures the classifier and not the detector. Patches whose longer side is under 100 pixels were left out, as in training (one in each part), which left 390 Part A patches and 635 Part B patches. The main result of the classification stage is the macro-F1 of Parts A and B scored together, with a 95% confidence interval from resampling the test images 2,000 times. Before testing, a macro-F1 of 0.60, the reference value given by the thesis adviser, was set as the pass mark. Reported beside it are the scores of Part A and Part B separately and the per-class precision, recall, and F1.

Complete pipeline on the validation images. To measure the detector and the classifier working together, the complete pipeline was run on the classification validation images: the combined detector found the colonies in each image, and every detector box that overlapped a labelled box with an IoU of at least 0.5 was cut exactly like the training patches, outlined by SAM 2.1, and classified. Ten validation images that also belong to the detector test were left out, which left 1,199 labelled patches on 268 images. Labelled colonies that the detector did not find could not be classified; they are counted as errors in the end-to-end recall, which is the share of all labelled colonies of each class that received the correct label. Since the labelled boxes on these images come from the detector that cut the training patches (Section 4.2.2.6), the share of labelled patches found again measures agreement between the two detectors, not recall against independent expert boxes.

#### 4.8.7 Reproducibility of the Results

Every training run used a fixed random seed and received an identity computed from its recipe, its training data list, its starting weights, and its seed, so that the same inputs always produce the same run identity. Every run was recorded together with its settings and results, and every trained model file was recorded with its fingerprint. In addition, the researchers prepared a set of process notebooks, one for each step of the methodology. The notebooks repeat the data preparation steps from the original inputs, check the trained models against their recorded fingerprints, recompute the thresholds and scores from the saved model outputs, and compare every result with the original files. A second set of notebooks retrains the detectors and the classifiers from their pretrained starting weights and compares the new models with the originals on validation data.

# CHAPTER 5

## RESULTS AND ANALYSIS

This chapter presents the results of the various processes conducted to achieve the objectives established by the researchers at the beginning of the study. It also discusses the methodologies employed and the environments in which the study was conducted to obtain these results.

### 5.1 Assets Verification

#### 5.1.1 Dataset Verification

Detector dataset. The two Roboflow exports contained 469 images. Of these, 190 were copies of images already kept, since most Coral Quadrat 2 images were also present in Coral Quadrat MD, which left 279 unique images in 277 duplicate groups. During label cleaning, 533 mushroom boxes and 23 boxes covering almost the whole picture were removed. The look-alike check flagged 11 pictures as close to CoralNet images; all were checked by eye, found to show different scenes, and kept. Table 10 shows the resulting dataset. In addition, 223 tinted copies were made, one for each training picture, with colors taken from 159 different CoralNet images.

Table 10. The detector dataset after cleaning, merging, and removal of duplicates.

|  | Training | Validation | Test | Total |
|---|---|---|---|---|
| Images | 223 | 28 | 28 | 279 |
| Coral bounding boxes | 2,879 | 401 | 322 | 3,602 |
| Images without a coral colony | 9 | 1 | 1 | 11 |

CoralNet images. All 1,796 CoralNet images were square-cropped and organized as described in Section 4.2.2.2. The quality of the crops, measured by the peak signal-to-noise ratio, had a median of 41.8 dB and a minimum of 40.0 dB, a level at which the difference from the original cannot be seen. Between 54 and 56 metadata tags were kept per image, and all 1,796 images were found in the folder that their survey metadata assigns them to. Table 11 shows the images by site and depth.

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

Expert bounding boxes. Table 12 shows the boxes drawn on the CoralNet images. With the 150 training images listed three times, the final detector training list held 896 image entries per epoch (223 Roboflow pictures, 223 tinted copies, and 450 CoralNet entries).

Table 12. Bounding boxes drawn on the CoralNet images.

| Set | Images | Coral boxes | Remarks |
|---|---|---|---|
| Validation, first package | 10 | 184 |  |
| Validation, second package | 20 | 477 | [A]: 214 boxes on 10 images; [B]: 263 boxes on 10 images |
| Training, first package | 100 | 1,916 | [A]: 936 boxes on 50 images; [B]: 980 boxes on 50 images; 6 images without coral |
| Training, second package | 50 | 1,098 | [A]: 470 boxes on 25 images; [B]: 628 boxes on 25 images; 3 images without coral |
| Test, first package | 20 | 577 (391 distinct colonies) | 10 images boxed by both annotators |
| Test, second package | 10 | 230 | [A] |
| Total | 210 | 4,482 |  |

Classification dataset. The eight labelling batches produced 8,897 patches. After the 16 UNSURE patches and the 37 patches smaller than 100 pixels were left out, 8,844 patches from 1,447 images and 848 quadrats remained. Table 13 shows their distribution by class and split. Living Coral was the most frequent class and Dead Coral with Algae the least frequent health class, which is why class weights were used during training.

Table 13. Classification patches by class and split.

| Class | Training | Validation | Total |
|---|---|---|---|
| Living Coral (LC) | 2,324 | 452 | 2,776 |
| Partially Bleached (PB) | 1,735 | 264 | 1,999 |
| Dead Coral (DC) | 1,603 | 180 | 1,783 |
| Dead Coral with Algae (DCA) | 1,041 | 155 | 1,196 |
| OTHERS | 896 | 194 | 1,090 |
| Total | 7,599 | 1,245 | 8,844 |

Table 14 shows how closely the two annotators agreed on the patches they both labelled, based on their first, independent labels. Agreement was moderate in batch 1 and substantial in batch 2 (Landis & Koch, 1977). On the 391 test colonies, agreement before the consensus meeting was lower (κ = 0.42), which shows that assigning a health state to a colony is not always clear-cut, even for experts.

Table 14. Agreement between the two annotators.

| Patches labelled by both | Raw agreement | Cohen's κ (all six codes) | Cohen's κ (health classes only) |
|---|---|---|---|
| Batch 1 (100 patches) | 66% | 0.51 | 0.54 |
| Batch 2 (100 patches) | 83% | 0.78 | 0.79 |
| Test, Part A (391 colonies) | 64% | 0.42 | 0.45 |

Test data. The 391 test colonies of Part A were labelled LC (185), PB (73), DC (68), DCA (47), and OTHERS (18). Part B holds 636 patches. After one patch smaller than 100 pixels was left out in each part, 390 Part A patches and 635 Part B patches from 188 images were scored.

Integrity checks. None of the 30 detector test images was part of the detector's training data. None of the 20 Part A images or the 168 Part B images supplied a training or validation patch to the classifiers, and a comparison of the image contents found none of the 8,844 classification patches identical to any of the 2,054 test patch files. Because the classification patches were grouped by quadrat number, some test images share a quadrat number with training patches taken in the other survey month (12 of the 20 Part A images, and 89 of the 150 Part B quadrats). The test images themselves were never trained on, and a check of seven quadrats photographed in both months showed different scenes in July and August, so this overlap is likely to have little effect. [VERIFY: number of images that supplied classification patches and were also among the 150 CoralNet images used to train the detector.] Finally, the process notebooks rebuilt the datasets, checked the trained models, and recomputed the thresholds and scores. [PENDING: number of checks and their result, after the notebooks are re-run for the final setup.]

#### 5.1.2 Website Output Verification

[PENDING: results of the checks of Sections 4.8.4 and 4.8.5 on the final application: routes checked by screenshot in the light, dark, and satellite views; upload and my-uploads flow; horizontal overflow at 390 pixels; TypeScript compiler, ESLint, and production build; agreement of the colonies shown with the pipeline run directly on the same photos; time from upload to result.] Table 15 shows the routes of the application.

Table 15. Routes of the web application.

| Route | Purpose |
|---|---|
| Station map | Heatmap and station markers, with a selector for the quantity displayed |
| Station list | List of the six site and depth groups with their corresponding values |
| Station detail | Images, counts, and class distribution of a selected station |
| Image detail | Photograph with the detected colonies drawn as boxes with their outlines and classes, and a per-image summary table |
| Upload | Image upload with location retrieved from EXIF, station selection, manually entered coordinates, or no location yet |
| My uploads | The user's uploads with their results and map status; the uploader corrects a class, chooses a station, or deletes an upload |
| About | Description of the data, models, and application limitations |

[IMAGE] Figure 12. Main screens of the web application: map with heatmap, image detail, upload, and my uploads.

### 5.2 Model Training and Performance Result

#### 5.2.1 Training Environment

Table 16 shows the environment in which the study was conducted. The detectors were trained on Google Colab with an NVIDIA L4 GPU, and the classifiers on Google Colab with an NVIDIA T4 GPU. The classifier test and the complete-pipeline run on the validation images ran on Google Colab with an NVIDIA L4 GPU, in full 32-bit precision. Data preparation, the detector threshold, and the detector test ran on the researchers' laptop processor.

Table 16. Hardware and software environment.

| Item | Detector training | Classifier training | Classifier test and pipeline run | Data preparation and detector test |
|---|---|---|---|---|
| Machine | Google Colab, NVIDIA L4 | Google Colab, NVIDIA T4 | Google Colab, NVIDIA L4 | Laptop, CPU only [PROCESSOR MODEL] |
| Python | 3.13 | [NOT RECORDED] | [NOT RECORDED] | 3.12 |
| PyTorch | 2.11.0 (CUDA 13.0) | 2.14.1 (CUDA 13.0) | 2.14.1 (CUDA 13.0) | 2.14.1 |
| torchvision | — | 0.29.1 | 0.29.1 | 0.29.1 |
| Ultralytics | 8.4.173 | 8.4.173 | 8.4.173 | 8.4.173 |

The three detector runs took 2.15 hours of GPU time in total. The six classifier runs took 2.70 hours in total, between 20 and 35 minutes each.

#### 5.2.2 Detector Training Results

Table 17 shows the training results of the three detector runs on the Roboflow validation split. The runs stopped early after 45 to 51 epochs, with their best epochs between 25 and 31. The mean mAP50 on the validation split was 0.689. Figure 13 shows the validation mAP50 after each epoch.

Table 17. Training results of the YOLOv8m detectors on the Roboflow validation split.

| Seed | Epochs run | Best epoch | Precision | Recall | mAP50 | mAP50-95 |
|---|---|---|---|---|---|---|
| 0 | 51 | 31 | 0.662 | 0.666 | 0.697 | 0.375 |
| 1 | 45 | 25 | 0.709 | 0.663 | 0.711 | 0.389 |
| 2 | 50 | 30 | 0.642 | 0.628 | 0.658 | 0.364 |
| Mean |  |  | 0.671 | 0.653 | 0.689 | 0.376 |

[IMAGE] Figure 13. Validation mAP50 of the three detector runs after each epoch.

Table 18 shows the combined detector on the 30 CoralNet validation images, with its threshold of 0.514. It found 74.3% of the boxed colonies, and 67.1% of its boxes matched an annotator's box. With the threshold chosen without the image being scored (leave-one-image-out), the recall was 0.738 and the precision 0.668. Since the threshold was chosen on these images, the test images provide the independent check (Section 5.4.1).

Table 18. The combined detector on the 30 CoralNet validation images (661 boxes).

| Images | Recall [95% CI] | Precision [95% CI] | F1 | AP50 |
|---|---|---|---|---|
| All 30 | 0.743 [0.693, 0.788] | 0.671 [0.612, 0.719] | 0.705 | 0.710 |
| All 30, leave-one-image-out | 0.738 | 0.668 | 0.701 | — |
| First package (10 images, 184 boxes) | 0.777 [0.664, 0.863] | 0.630 | 0.696 | 0.682 |
| Second package (20 images, 477 boxes) | 0.730 [0.675, 0.778] | 0.689 | 0.709 | 0.724 |

#### 5.2.3 Classifier Training Results

Table 19 shows the training results of the six ResNet50 runs. The filter reached a balanced accuracy between 0.816 and 0.832 on the validation patches, and the health classifier reached a macro-F1 between 0.812 and 0.821 on the CORAL validation patches. All runs stopped early, after 15 to 23 epochs. These validation scores are optimistic, since the same validation patches chose the best epoch. Figure 14 shows the validation score after each epoch.

Table 19. Training results of the ResNet50 models on the validation patches.

| Model | Seed | Training / validation patches | Epochs run | Best epoch | Validation score |
|---|---|---|---|---|---|
| Filter | 0 | 7,599 / 1,245 | 18 | 10 | balanced accuracy 0.824 |
| Filter | 1 | 7,599 / 1,245 | 22 | 14 | balanced accuracy 0.816 |
| Filter | 2 | 7,599 / 1,245 | 23 | 15 | balanced accuracy 0.832 |
| Health classifier | 0 | 6,703 / 1,051 | 15 | 7 | macro-F1 0.821 |
| Health classifier | 1 | 6,703 / 1,051 | 16 | 8 | macro-F1 0.812 |
| Health classifier | 2 | 6,703 / 1,051 | 18 | 10 | macro-F1 0.820 |

[IMAGE] Figure 14. Validation score of the filter and the health classifier after each epoch.

#### 5.2.4 The Final Setup on Validation Data

Table 20 shows the complete cascade on the 1,245 validation patches, for the final ensemble and for each seed on its own, each with the filter threshold given by the 95% rule (Section 4.2.2.9). The ensemble reached a macro-F1 of 0.784 [0.754, 0.810] and caught 67.5% of the OTHERS patches, compared with 0.761 to 0.772 and 57.2% to 63.9% for the single seeds. Its overall accuracy was 77.6%. These scores were measured on the same patches that stopped the training and set the thresholds, so they are optimistic; the test results in Section 5.4.2 are the independent check.

Table 20. The cascade on the 1,245 validation patches.

| Setup | Filter threshold | Macro-F1 | Coral patches thrown away | OTHERS patches caught |
|---|---|---|---|---|
| Final ensemble (3 seeds × 8 versions) | 0.663 | 0.784 | 5.0% | 67.5% |
| Seed 0 alone | 0.797 | 0.761 | 4.9% | 57.2% |
| Seed 1 alone | 0.801 | 0.764 | 4.9% | 61.9% |
| Seed 2 alone | 0.758 | 0.772 | 4.9% | 63.9% |

Table 21 shows the results of the final ensemble per class on the validation patches, and Table 22 its confusion matrix.

Table 21. Per-class results of the final setup on the 1,245 validation patches.

| Class | Patches | Precision | Recall | F1 |
|---|---|---|---|---|
| Living Coral (LC) | 452 | 0.813 | 0.854 | 0.833 |
| Partially Bleached (PB) | 264 | 0.708 | 0.697 | 0.702 |
| Dead Coral (DC) | 180 | 0.835 | 0.789 | 0.811 |
| Dead Coral with Algae (DCA) | 155 | 0.783 | 0.794 | 0.789 |
| OTHERS | 194 | 0.716 | 0.675 | — |
| Macro-F1 (LC, PB, DC, DCA) |  |  |  | 0.784 |

Table 22. Confusion matrix of the final setup on the validation patches (rows: annotator's label; columns: model's answer).

| Label \ Answer | LC | PB | DC | DCA | OTHERS | Total |
|---|---|---|---|---|---|---|
| LC | 386 | 32 | 3 | 14 | 17 | 452 |
| PB | 47 | 184 | 16 | 4 | 13 | 264 |
| DC | 3 | 29 | 142 | 1 | 5 | 180 |
| DCA | 8 | 5 | 2 | 123 | 17 | 155 |
| OTHERS | 31 | 10 | 7 | 15 | 131 | 194 |
| Total | 475 | 260 | 170 | 157 | 183 | 1,245 |

### 5.3 Comparison

#### 5.3.1 Single Models versus the Final Ensembles

Both stages gained from combining several models. Table 23 compares each detector on its own, with its own threshold chosen by the same rule, with the combined detector on the 30 validation images. The combined detector found 74.3% of the colonies, against 63.7% to 66.6% for the single detectors, at about the same precision.

Table 23. Single detectors and the combined detector on the 30 CoralNet validation images.

| Detector | Threshold | Recall | Precision | F1 | AP50 |
|---|---|---|---|---|---|
| Seed 0 | 0.395 | 0.666 | 0.631 | 0.648 | 0.674 |
| Seed 1 | 0.398 | 0.640 | 0.711 | 0.674 | 0.693 |
| Seed 2 | 0.481 | 0.637 | 0.673 | 0.654 | 0.666 |
| Mean of the three |  | 0.648 | 0.672 | 0.659 | 0.678 |
| Combined detector | 0.514 | 0.743 | 0.671 | 0.705 | 0.710 |

For the classifier, the ensemble reached a macro-F1 of 0.784 on the validation patches, compared with a mean of 0.766 for the single seeds (Table 20), a gain of 0.018. Averaging three models and eight versions of each patch smooths out the errors of any single model, and the ensemble also caught more OTHERS patches than any single seed while throwing away the same share of coral.

#### 5.3.2 Part A versus Part B

On the test patches, the final setup scored a macro-F1 of 0.818 on Part A and 0.828 on Part B, with overall accuracies of 78.5% and 81.1%, respectively. The two parts gave nearly the same result although their patches were made differently: the Part A patches were cut from the annotators' boxes, which frame the colony as the expert sees it and can differ from the detector's boxes on which the classifier was trained, while in Part B the annotator labelled exactly the patch that the model sees. Part A is smaller (390 patches from 20 images), so its result is less certain, and some of its classes are rare: only 47 DCA and 18 OTHERS colonies were labelled. The filter threw away 5.6% of the coral patches in Part A and 3.1% in Part B.

#### 5.3.3 Validation versus Test

Table 24 compares the validation and test results of both stages. The detector's recall on the 30 test images (0.739) was almost the same as on the 30 validation images (0.743, or 0.738 with each image left out), and its precision was slightly higher (0.684 against 0.671). The classifier scored a macro-F1 of 0.824 on the test patches, higher than its 0.784 on the validation patches. The filter threshold behaved as intended: it threw away 5.0% of the coral patches on the validation data, as set by the 95% rule, and 4.2% on the test. Its catch of OTHERS patches fell from 67.5% to 52.2%, so more non-coral patches reached the health classifier on the test data.

Table 24. Validation versus test results.

| Measure | Validation | Test |
|---|---|---|
| Detector recall, CoralNet images | 0.743 (0.738 leave-one-image-out; 30 images) | 0.739 (30 images) |
| Detector precision, CoralNet images | 0.671 | 0.684 |
| Detector F1, CoralNet images | 0.705 | 0.710 |
| Detector AP50, CoralNet images | 0.710 | 0.733 |
| Cascade macro-F1, final ensemble | 0.784 (1,245 patches) | 0.824 (1,025 patches) |
| Overall accuracy of the cascade | 77.6% | 80.1% |
| Coral patches thrown away by the filter | 5.0% | 4.2% |
| OTHERS patches caught by the filter | 67.5% | 52.2% |

### 5.4 Data Testing of the Trained Models

#### 5.4.1 Detector Test

The combined detector was tested on the 30 CoralNet test images with its validation threshold of 0.514. Table 25 shows the results. The detector found 73.9% of the colonies boxed by the annotators (recall 0.739, 95% CI [0.664, 0.811]), and 68.4% of its boxes matched an annotator's box (precision 0.684 [0.620, 0.737]), for an F1 of 0.710 [0.647, 0.767] and an AP50 of 0.733. The target recall of 0.60 was met, and the whole confidence interval lies above it.

Table 25. The combined detector on the 30 CoralNet test images.

| Images | Reference boxes | Recall [95% CI] | Precision | F1 | AP50 |
|---|---|---|---|---|---|
| All 30 | 616.5 | 0.739 [0.664, 0.811] | 0.684 | 0.710 | 0.733 |
| First package (20 images) | 386.5 | 0.713 [0.627, 0.802] | 0.659 | 0.685 | 0.699 |
| Second package (10 images) | 230 | 0.783 [0.626, 0.895] | 0.726 | 0.753 | 0.787 |

The reference boxes of the ten images boxed by both annotators count for half each, which gives the fractional totals. The recall was higher on the second package, whose boxes were made starting from the detector's own boxes (Section 4.2.2.3), so the first package gives the stricter estimate (0.713).

To put these numbers in perspective, the two annotators were scored against each other on the ten test images they both boxed. One annotator found on average 84.6% of the other's colonies (82.6% and 86.6%, depending on which annotator served as the reference). Even experts therefore do not draw identical boxes, since deciding where one colony ends and another begins is partly a matter of judgment. On the same first-package images, the detector reached 84% of this agreement level (0.713 against 0.846). Precision should also be read with care: a box around a real colony that the annotator outlined differently, for example as two colonies instead of one, counts as a false positive.

#### 5.4.2 Classifier Test

The final setup was tested on the 1,025 test patches of Parts A and B, from 188 images. It reached a macro-F1 of 0.824 (95% CI [0.800, 0.847]) over the four health classes, above the pass mark of 0.60, and the whole confidence interval lies above the pass mark. The overall accuracy across all 1,025 patches was 80.1%. SAM 2.1 failed to outline the colony in only one of the 1,025 patches, which was then classified in its original colors.

Table 26 shows the results per class. Dead Coral and Living Coral were recognized best, with F1 scores of 0.867 and 0.846. Dead Coral with Algae followed with 0.824, with the highest recall of all classes (0.927) but a lower precision, and Partially Bleached had the lowest F1 at 0.760. Most errors occurred between neighboring health states, above all between LC and PB, which are also the classes on which the two annotators most often disagreed, since the line between a healthy and a slightly pale colony is not always sharp. Many of the remaining errors involved OTHERS: the filter caught 52.2% of the OTHERS patches, and the rest received a health class, most often LC or DCA.

Table 26. Per-class results of the final setup on the test patches (Parts A and B, 1,025 patches).

| Class | Precision | Recall | F1 |
|---|---|---|---|
| Living Coral (LC) | 0.864 | 0.830 | 0.846 |
| Partially Bleached (PB) | 0.727 | 0.796 | 0.760 |
| Dead Coral (DC) | 0.914 | 0.824 | 0.867 |
| Dead Coral with Algae (DCA) | 0.742 | 0.927 | 0.824 |
| OTHERS | 0.608 | 0.522 | — |
| Macro-F1 (LC, PB, DC, DCA) |  |  | 0.824 |

#### 5.4.3 The Complete Pipeline on the Validation Images

Table 27 shows the complete pipeline on the 268 validation images. The combined detector found again 908 of the 1,199 labelled colonies (75.7%). On these colonies, the pipeline reached a macro-F1 of 0.801 [0.770, 0.829], the same as the classifier on the stored patches of the same colonies (0.802), so the final detector's boxes did not reduce the quality of the classification. Counting the colonies that were not found as errors, the pipeline gave the correct health label to 63.4% [59.9%, 66.7%] of the labelled colonies on average across the four health classes. Dead colonies with algae were found least often among the health classes (67.1%), so their end-to-end recall was the lowest together with that of PB. The pipeline took a median of 2.1 seconds per image on an NVIDIA L4 GPU.

Table 27. The complete pipeline on the 268 validation images (1,199 labelled colonies).

| Class | Found again by the detector | F1 on the colonies found | End-to-end recall |
|---|---|---|---|
| Living Coral (LC) | 83.2% | 0.839 | 0.707 |
| Partially Bleached (PB) | 80.2% | 0.699 | 0.544 |
| Dead Coral (DC) | 86.8% | 0.866 | 0.741 |
| Dead Coral with Algae (DCA) | 67.1% | 0.798 | 0.544 |
| OTHERS | 48.4% | — | — |
| All / macro | 75.7% | 0.801 | mean 0.634 |

#### 5.4.4 The Pipeline on a Sample Image

[PENDING: Figure 15 and its description, made from one of the example photographs of the web application (output of the final pipeline): the number of colonies found and their classes.]

[IMAGE] Figure 15. The complete pipeline on a CoralNet validation image: each detected colony is drawn in the color of its predicted health class.

# CHAPTER 6

## CONCLUSION AND RECOMMENDATION

This chapter summarizes the results of the study, places them in context, evaluates the study against its objectives, and gives recommendations for future work.

### 6.1 Summary of Results

The study built and tested a two-stage deep learning pipeline that detects hard coral colonies in underwater quadrat images and classifies the health of each colony. The main results are as follows:

- Datasets. The two Roboflow Coral Quadrat datasets were merged into one clean, single-class detector dataset of 279 unique images with 3,602 coral boxes, split 80/10/10 by duplicate group. All 1,796 CoralNet images were square-cropped with their metadata kept. Hard coral colonies were boxed on 210 CoralNet images (661 boxes on the 30 validation images, 3,014 on the 150 training images, and 807 on the 30 test images), and 8,897 image patches were labelled for the classifiers, of which 8,844 were used. Marine biologists reviewed the dataset (Appendix A and Appendix B).

- Detector. Three YOLOv8m detectors, trained on the Roboflow pictures, their CoralNet-tinted copies, and 150 boxed CoralNet images, were combined into one detector. On the 30 test images, it reached a recall of 0.739 [0.664, 0.811], a precision of 0.684, and an F1 of 0.710, above the target recall of 0.60. For comparison, the two annotators found 84.6% of each other's colonies.

- Classifier. The cascade of a ResNet50 filter and a ResNet50 health classifier that sees the colony against a grayscale background, combined as an ensemble of three seeds and eight versions of each patch, reached a macro-F1 of 0.824 [0.800, 0.847] on 1,025 test patches, above the pass mark of 0.60. Dead Coral (F1 0.867) and Living Coral (0.846) were recognized best, and Partially Bleached (0.760) was the hardest class.

- Complete pipeline. On the 268 validation images, the pipeline found again 75.7% of the labelled colonies and classified them with a macro-F1 of 0.801. Counting the missed colonies as errors, it gave the correct health label to 63.4% of the colonies on average across the four health classes.

- Web application. The classified colonies were aggregated into per-image and per-station counts and presented in CoralDAC, an interactive web application with a station map, a heatmap, and per-image detail pages. Its example photographs show the output of the final pipeline, and uploaded photographs are classified by the same pipeline on a model server.

### 6.2 Putting the Results into Context

The results show that both stages reached their targets, but they do not limit the pipeline equally. The classification stage worked well: once a colony is found, the ensemble labels its health correctly in most cases, on the test patches as on the validation patches. The detection stage remains the weaker link. The combined detector finds about three quarters of the colonies that an annotator would box, and it finds dead colonies covered by algae less often than the other classes. Since a missed colony never receives a health label, the detector limits how much of a quadrat the pipeline can assess.

These numbers should be read alongside the agreement between the experts themselves. The two annotators matched each other's boxes on about 85% of the colonies, and their health labels agreed only moderately to substantially (κ between 0.42 and 0.78 on their first, independent labels). Coral health is assessed on a continuous scale that the four classes divide into steps, and the model's errors fell mostly on the same borders where the experts also differed, such as between LC and PB.

In practical terms, the pipeline is best suited as an assistive tool rather than a replacement for expert surveys. It can process quadrat images consistently, mark the colonies it finds with their health status, and point reviewers to images that need closer review, while the experts remain responsible for the final assessment. Because the detector finds dead colonies with algae less often, counts produced by the pipeline would underestimate that class in particular.

### 6.3 Evaluation of the Study

Table 28 evaluates the study against its specific objectives.

Table 28. Evaluation of the specific objectives.

| Specific objective | Outcome |
|---|---|
| To collect and preprocess a dataset of underwater coral reef images with annotations for both coral locations and bleaching status | Achieved. A clean single-class detector dataset was built from two public datasets; 1,796 CoralNet images were preprocessed; bounding boxes were drawn on 210 images and health labels on 8,897 patches, plus the test labels. |
| To train the object detection model using YOLOv8 for spatial localization of coral structures | Achieved. Three YOLOv8m detectors were trained and combined into one, which reached a test recall of 0.739, above the target of 0.60. |
| To train and optimize a ResNet50-based classification model for coral health status from the regions detected by YOLOv8 | Achieved. The ResNet50 filter and health classifier, used as an ensemble, passed the test with a macro-F1 of 0.824. |
| To evaluate the system's performance using object detection and classification metrics | Achieved. The detector was evaluated with recall, precision, F1, and AP50, and the classifier with macro-F1, per-class precision, recall, and F1, accuracy, and a confusion matrix, all with 95% confidence intervals for the main results. |
| To aggregate the classified colonies into per-image and per-station counts that drive a station-level heatmap | Achieved. Colonies are counted per image and per station, and the counts drive the heatmap of the web application. |
| To develop an interactive web map that overlays the station locations with the heatmap | Achieved. CoralDAC shows the stations, the heatmap, and the output of the trained pipeline. [PENDING: confirm after the checks of Section 5.1.2.] |

Strengths. The rules for judging the models were fixed before testing: the target recall was agreed with the thesis adviser before training, and the pass mark of 0.60 follows the reference value the adviser gave. All choices of settings were made on validation data, and no test image was used for training. The Roboflow data were split by duplicate group and the classification patches by quadrat. Every model was trained with three seeds, the main results were reported with confidence intervals, and every step can be checked with the process notebooks.

Limitations. The detector evaluation rests on only 30 images, which limits the reliability and generalizability of the results, and the boxes of 8 of these images were made starting from the detector's own boxes. Most health labels, including all test labels, were provided by one annotator, while the second annotator covered only Batches 1 and 2, with the Part A labels settled in a consensus meeting. The validation patches set the thresholds and chose the best epochs, so the validation scores are optimistic. The CoralNet dataset also covered only four sites and two survey months in 2024, limiting its temporal and spatial coverage. Additionally, some test images shared quadrat numbers with training patches from another survey month, although the actual scenes were different. Some images were used both for detector training and for classification patches, which may have made the detector's boxes on those images slightly better. The pipeline uses bounding boxes to count colonies and does not measure their actual area.

### 6.4 Recommendations for Future Work

Based on the results and limitations of the study, the researchers recommend the following:

1. Improve the detector first. The detector is the main limitation of the complete pipeline, especially for dead colonies covered by algae. Future work could add expert-annotated images from the target reefs, give particular attention to DCA and other low-contrast colonies, or explore newer detection architectures.

2. Improve the filter. The filter caught about half of the non-coral patches on the test data, and the others received a health class. More OTHERS examples in training, or a separate decision for patches that hold more than one colony, could reduce these errors.

3. Expand coral classification by colony category. Future studies are encouraged to classify detected coral colonies into more specific categories, particularly Acropora and non-Acropora, and further identify their respective coral types. This would provide more detailed information on coral composition and support more comprehensive reef assessments.

4. Use more than one expert for the test labels. Label each test colony independently by two or more annotators, ideally including marine biologists, and resolve disagreements through an agreed procedure to establish a more reliable reference.

5. Develop clearer guidelines for borderline classes. Shared visual guidelines for distinguishing LC from PB and PB from DC could improve agreement among experts and the quality of training labels.

6. Extend the data over time and space. Images from more sites, depths, and survey months would help evaluate the pipeline's generalizability and monitor changes in reef health over time, ideally with a new test set drawn from them.

7. Measure colony area. The SAM 2.1 outlines that the pipeline already computes could be used to report coral cover by health class, aligning more closely with established reef survey methods, once their accuracy is checked against expert outlines.

8. Deploy the web application. Adding sign-in for uploads, a shared database, and an online model server would allow reef managers to upload survey images and see the results on the map.
