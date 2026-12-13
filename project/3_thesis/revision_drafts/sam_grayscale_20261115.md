# SAM 2.1 and Grayscale Revisions (Chapters 1 and 2)

## Chapter 1

### 1.1 Rationale of the Study, last paragraph

This study addressed this gap for the reefs of Puerto Galera and Calapan, Philippines, whose survey images the Blue Alliance shared on CoralNet (Blue Alliance, 2024). It developed a two-stage deep learning pipeline. YOLOv8 localized coral colonies, and a cascade of two ResNet50 models filtered out detections that were not hard coral and classified each colony as Living Coral (LC), Partially Bleached (PB), Dead Coral (DC), or Dead Coral with Algae (DCA). Before the health classification, the Segment Anything Model 2.1 (SAM 2.1) outlined each colony and its background was converted to grayscale, so that the classifier judged the colony and not the color of the water or of nearby algae (Ravi et al., 2024). Separating the two tasks allowed each stage to be evaluated on its own, so that a weakness in localization could be told apart from a weakness in classification.

### 1.2.1 General Objective

The general objective of this study was to design and evaluate a dual-stage pipeline that combines YOLOv8 object detection, SAM 2.1 segmentation, and ResNet50 classifiers for the spatial identification and health assessment of coral colonies in underwater imagery, and to present the aggregated results as a station-level heatmap in an interactive web application.

### 1.2.2 Specific Objectives, objective 3

Trained and optimized ResNet50-based models to determine the health status of the colonies detected by YOLOv8, with SAM 2.1 outlining each colony and its background converted to grayscale before health classification.

### 1.4 Scope and Limitations, first paragraph, third sentence

A filter separated gradable hard coral colonies from other detected regions (OTHERS), and a health classifier assigned each colony to LC, PB, DC, or DCA after SAM 2.1 outlined the colony and its background was converted to grayscale.

### 1.4 Scope and Limitations, third paragraph, third sentence

SAM 2.1 outlines were used only to convert the background to grayscale for the health classifier, and the area of a colony was not measured.

## Chapter 2

### Chapter introduction, third sentence

It then reviews deep learning studies on coral images, from the detection of coral colonies with YOLO models to the classification of coral health with ResNet models, the effect of differences in color and image source on these models, and the influence of image backgrounds on classifiers.

### ResNet50 Architecture in Image-Based Coral Bleaching Classification, new last paragraph

**Background Context and Segmentation.** Classifiers can learn to rely on the background of an image instead of the object itself. Ribeiro et al. (2016) showed this with a classifier trained to separate wolves from huskies, which predicted "wolf" whenever snow appeared in the background, regardless of the animal. Xiao et al. (2020) found that ImageNet models reached a non-trivial accuracy from the background alone and misclassified up to 87.5% of images with adversarially chosen backgrounds, even when they classified the foreground correctly. In coral images, the color of a colony is a visible sign of its health, and tools such as the Coral Health Chart grade colonies by color (Siebeck et al., 2006). The water and the algae around a colony, however, also carry strong colors. Segmentation models can separate a colony from these surroundings. Zheng et al. (2024) trained CoralSCOP, a segmentation model for coral reef images, on 41,297 images with 330,144 masks, and it segmented corals in images not seen during training. These studies suggest that converting the background to grayscale while the colony keeps its color can help a health classifier judge the colony itself.

### Synthesis, first paragraph, fifth sentence

Most health classifiers worked on whole images with two classes and judged the coral together with its background. The YOLO studies that graded health predicted the location and the health of each coral with one model trained on small or augmented sets, without a test on survey images from another source.

### Synthesis, second paragraph, after the third sentence

A cascade of two ResNet50 models then removed detections that were not gradable hard coral and classified each colony as LC, PB, DC or DCA, following the standard survey categories. Before the health classification, the Segment Anything Model 2.1 (SAM 2.1) outlined each colony and its background was converted to grayscale, so that the classifier judged the colony itself.

## "Grayscale" in the other chapters

[These sentences use the earlier wording and are changed only to the term grayscale.]

### Abstract

Before the health classification, the Segment Anything Model 2.1 outlined each colony and its background was converted to grayscale.

### Chapter 3, Segment Anything Model 2.1 (SAM 2.1)

In this study, SAM 2.1 outlined each detected colony inside its detector box, and the pixels outside the outline were converted to grayscale so that the health classifier judges the colony and not the color of its surroundings.

### Chapter 4, Figure 7 caption

Figure 7. Health class patches. Original (top) and grayscale-background classifier input (bottom).

### Chapter 4, 4.2.2.9, last paragraph

The filter sees each patch in its original colors, while the health classifier sees the colony in its original colors and its surroundings in grayscale, so that it judges the health of the colony itself rather than the color of the background.

### Chapter 4, 4.5 Development Approach, Classification Module

The ResNet50 filter and health classifier were trained, with the health classifier using patches whose background was converted to grayscale.

## Bibliography additions

Ribeiro, M. T., Singh, S., & Guestrin, C. (2016). "Why should I trust you?" Explaining the predictions of any classifier. In Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining (pp. 1135-1144). https://doi.org/10.1145/2939672.2939778

Xiao, K., Engstrom, L., Ilyas, A., & Madry, A. (2020). Noise or signal: The role of image backgrounds in object recognition (arXiv:2006.09994). arXiv. https://doi.org/10.48550/arXiv.2006.09994

Zheng, Z., Liang, H., Hua, B.-S., Wong, Y. H., Ang, P., Chui, A. P. Y., & Yeung, S.-K. (2024). CoralSCOP: Segment any coral image on this planet. In Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (pp. 28170-28180). https://doi.org/10.1109/CVPR52733.2024.02661

[Ravi et al. (2024) and Siebeck et al. (2006) are already in the bibliography list.]
