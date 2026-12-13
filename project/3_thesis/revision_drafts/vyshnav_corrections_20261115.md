# Vyshnav et al. (2024) Corrections

[Source: the full paper of Vyshnav et al. (2024) in writeup/docs/RRL. The model is the YOLOv8m classification model, which sorts whole images into classes and does not locate colonies. The paper reports a top-1 accuracy of 77.6% (the abstract rounds it to 78%), and its data were split into 6,709 training and 420 validation images.]

## Chapter 2

### YOLO in Coral Reef Monitoring, second paragraph, last three sentences

Vyshnav et al. (2024) used the YOLOv8m classification model to sort whole images as healthy, partially bleached or completely bleached and reached a top-1 accuracy of 77.6% on its validation images. Their study included an intermediate, partially bleached category, and its lower accuracy than the two-class studies suggests that intermediate health states are harder to separate. Patel et al. (2024) used one detector for both the location and the health class of each coral, while Vyshnav et al. (2024) classified whole images without locating the colonies. None of the three studies reported how its model performed on survey images from another source.

### Synthesis, first paragraph

The YOLO studies that graded health either predicted the location and the health of each coral with one model or classified whole images, and none of them tested its model on survey images from another source.

## Benchmark Comparison tab

### 5.4.2 Classifier Test, the added sentence

This accuracy was higher than the top-1 accuracy of 77.6% that Vyshnav et al. (2024) reported on their validation images for a YOLOv8m classification model with three health classes, while the cascade separated four health classes and the OTHERS class.
