# Benchmark Comparison (Chapters 4 to 6)

## Benchmark comparison

### 4.8.6 Integrated Pipeline Testing, end of the first paragraph

The main result of the classification stage is the macro-F1 over the four health classes on these patches, with a 95% confidence interval from resampling the test images 2,000 times. The results of both stages were compared with the closest earlier studies, which are Ouassine et al. (2024) for the single-class coral detector and Vyshnav et al. (2024) for coral health classification with a partially bleached class.

### 5.4.1 Detector Test, after the sentence on Table 10

Table 10 shows that the test results were close to the validation results, so the detector generalized to new CoralNet images. Both values were higher than those reported by Ouassine et al. (2024), whose single-class YOLOv5 coral detector reached a precision of 59.9% and a recall of 48.6%, although the two studies used different images.

### 5.4.2 Classifier Test, after the first sentence

On the 1,025 test patches, the final setup reached an accuracy of 80.1% and a macro-F1 of 82.4% (95% CI [80.0%, 84.7%]) over the four health classes. This accuracy was higher than the top-1 accuracy of 77.6% that Vyshnav et al. (2024) reported on their validation images for a YOLOv8m classification model with three health classes, while the cascade separated four health classes and the OTHERS class.

### 6.2 Putting the Results into Context, new paragraph after the first paragraph

Compared with earlier studies, the detector reached a higher precision and recall than the single-class coral detector of Ouassine et al. (2024), and the cascade reached a higher accuracy than the three-class health model of Vyshnav et al. (2024). These studies used other images and data splits, so the comparison places the results among earlier work but does not show that one method is better than the other.

## Bibliography

[Both studies are already in the bibliography. The current Ouassine et al. (2024) entry has the wrong co-authors, and the corrected entry is in the bibliography update list for later.]
