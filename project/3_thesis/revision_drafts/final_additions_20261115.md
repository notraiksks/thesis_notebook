# Final Additions (Chapters 2, 4, 5 and 6)

[This tab replaces the tabs Benchmark Comparison and Vyshnav Corrections and the two items given in the chat (the 4.8.6 paragraph and the detector F1 equation). Use only this tab for these changes.]

## Chapter 2

### YOLO in Coral Reef Monitoring, second paragraph, last three sentences

Vyshnav et al. (2024) used the YOLOv8m classification model to sort whole images as healthy, partially bleached or completely bleached and reached a top-1 accuracy of 77.6% on its validation images. Their study included an intermediate, partially bleached category, and its lower accuracy than the two-class studies suggests that intermediate health states are harder to separate. Patel et al. (2024) used one detector for both the location and the health class of each coral, while Vyshnav et al. (2024) classified whole images without locating the colonies. None of the three studies reported how its model performed on survey images from another source.

### Synthesis, first paragraph

The YOLO studies that graded health either predicted the location and the health of each coral with one model or classified whole images, and none of them tested its model on survey images from another source.

## Chapter 4

### 4.8.2 Verification of YOLOv8 Model, between the Recall equation and the Mean Average Precision equation

F1-Score for Coral Detection:

F1 = (2 × Precision × Recall) / (Precision + Recall)

[For the equation editor: F1 = \frac{2 \times Precision \times Recall}{Precision + Recall}. No x 100, since precision and recall are already percentages.]

### 4.8.6 Integrated Pipeline Testing, whole section

The two stages were tested on separate test sets with the final setup. The detector was evaluated on the 30 CoralNet test images, and the filter and the health classifier were evaluated together on the 1,025 test patches from 188 images. The main result of the classification stage is the macro-F1 over the four health classes on these patches, with a 95% confidence interval from resampling the test images 2,000 times. The results of both stages were compared with the closest earlier studies, which are Ouassine et al. (2024) for the single-class coral detector and Vyshnav et al. (2024) for coral health classification with a partially bleached class.

To check that the two stages work together, the complete pipeline was also run on the validation images. The detector ran on each image, and every detector box that overlapped a labeled validation patch with an IoU of at least 0.5 was cut exactly like the training patches and classified. Colonies that the detector missed could not be classified, so they were counted as errors in the end-to-end recall, which is the share of all labeled colonies of each class that received the correct label.

## Chapter 5

### 5.4.1 Detector Test, after the sentence on Table 10

Table 10 shows that the test results were close to the validation results, so the detector generalized to new CoralNet images. Both values were higher than those reported by Ouassine et al. (2024), whose single-class YOLOv5 coral detector reached a precision of 59.9% and a recall of 48.6%, although the two studies used different images.

### 5.4.2 Classifier Test, after the first sentence

On the 1,025 test patches, the final setup reached an accuracy of 80.1% and a macro-F1 of 82.4% (95% CI [80.0%, 84.7%]) over the four health classes. This accuracy was higher than the top-1 accuracy of 77.6% that Vyshnav et al. (2024) reported on their validation images for a YOLOv8m classification model with three health classes, while the cascade separated four health classes and the OTHERS class.

## Chapter 6

### 6.2 Putting the Results into Context, new paragraph after the first paragraph

Compared with earlier studies, the detector reached a higher precision and recall than the single-class coral detector of Ouassine et al. (2024), and the cascade reached a higher accuracy than the three-class health model of Vyshnav et al. (2024). These studies used other images and data splits, so the comparison places the results among earlier work but does not show that one method is better than the other.
