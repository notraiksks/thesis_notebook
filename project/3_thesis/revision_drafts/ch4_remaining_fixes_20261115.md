# Chapter 4 Remaining Fixes

## Text changes

### 4.1 Concept, first paragraph, fourth sentence

For every colony that passes the filter, the Segment Anything Model 2.1 (SAM 2.1) outlines the colony inside its box, its background is converted to grayscale while the colony keeps its color, and the second ResNet50 model classifies the colony into one of four health categories which are Living Coral (LC), Partially Bleached (PB), Dead Coral (DC), and Dead Coral with Algae (DCA).

### 4.1 Concept, second paragraph, first sentence

The methodology followed a sequential pipeline of seven steps, which were (1) gathering and preparation of the detection datasets, (2) training of three YOLOv8m detectors and their combination into one detector with a confidence threshold chosen on annotated CoralNet validation images, (3) cropping of detected colonies into image patches and labeling of their health status by the researchers without any model output, (4) training of the ResNet50 filter and health classifier, (5) combination of the trained classifiers into a final ensemble with a fixed filter threshold, (6) evaluation of the detector, the classifier, and the complete pipeline, and (7) design of the web application that receives quadrat photos and maps the results.

### 4.2.2.3 Expert Bounding-Box Annotation, first paragraph

The 210 CoralNet images boxed by the researchers were divided by their role in the study. Of these, 30 validation images were used to choose the settings of the detector, such as its confidence threshold. Another 30 test images were kept for the final evaluation of the detector, and the remaining 150 training images were added to the detector's training data.

### 4.2.2.3 Expert Bounding-Box Annotation, second paragraph, last sentence

The test annotations were never used for training, for choosing a threshold, or for any other modeling decision, and the models were scored against them only in the final evaluation.

### 4.2.2.6 Cropping Detected Colonies and Expert Annotation, second paragraph, last sentence

Each image supplied at most eight patches, and each patch received one of the codes LC, PB, DC, DCA, or OTHERS.

### 4.2.2.9 Final Setup, first paragraph, last sentence

The cascade decides that if the averaged probability of OTHERS reaches the filter threshold, the patch is labeled OTHERS, and otherwise it receives the health class with the highest averaged probability.

### 4.3.1.1 Functional Requirements, first sentence

The application is accessible to the public, who can view the station map, the station pages, and the image pages without an account.

### 4.5 Development Approach, line before the list

The development followed these layers in sequence.

### 4.8.1 Data Partitioning Strategy, last paragraph

All patches were cut exactly like the training patches and labeled without any model output being seen. Because these patches came from 188 images, the classifier test covered a larger part of the survey than the 30 detector test images.

### 4.8.2 Verification of YOLOv8 Model, last paragraph

Since this is single-class detection, mAP@0.5 equals the Average Precision for the coral class. The main measure of the detector was its recall on the CoralNet test images since a colony that the detector misses can never receive a health label. Confidence intervals of 95% were computed by resampling the images 2,000 times.

### 4.8.3 Validation of ResNet50 Classification Model, after "Accuracy is the share of all patches, including OTHERS, that received their correct class."

Accuracy of the Cascade:

Accuracy = (Σ TPk / N) × 100, with the sum over k = 1 to 5

Here, N is the number of patches, and the sum runs over the five classes LC, PB, DC, DCA, and OTHERS, so TPk is the number of patches of class k, including OTHERS, that received class k.

[For the equation editor: \text{Accuracy} = \frac{\sum_{k=1}^{5} TP_k}{N} \times 100]

### 4.8.4 heading

4.8.4 Geospatial and Heatmap Verification

### 4.8.4, first sentence

[Keep the two inline equations after "satisfy" as they are in the Doc.]

The researchers checked that the coordinates satisfy [inline equations] and [inline equations], and the database rejects any value outside these ranges.

### 4.8.5 Web Application Workflow, first sentence

The researchers tested the workflow on the deployed application.

## Formatting in the Doc

[These cannot be set from this tab. Apply them in the main tab.]

Apply the heading style used by their neighbors to 4.2.1 Data Gathering, 4.2.2 Treatment of Data, 4.2.2.1 Preparation of the Detector Dataset, 4.3.2 Activity Diagram, and 4.8.2 to 4.8.6, so that they appear in the Table of Contents.

In 4.4, set the image line above the Figure 9 caption to Normal text, since it is styled as Heading 3 and would appear in the Table of Contents as an empty entry.

After the removal of Figure 11, renumber the Chapter 5 figures from 12 to 17 as 11 to 16, in the captions, in the sentences that introduce them, and in the List of Figures.
