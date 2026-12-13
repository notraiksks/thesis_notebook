# CHAPTER 2

## REVIEW OF RELATED LITERATURE

This chapter presents a review of the literature and studies that inform and support the development of this research. It begins with the ecology of coral reefs and coral bleaching, including the state of reefs in the Philippines, and then describes how reef health is monitored and why the manual analysis of reef photographs remains a bottleneck. It then reviews how deep learning has been applied to coral images, focusing on the two tasks this study combines: object detection with the You Only Look Once (YOLO) family of models and image classification with the ResNet50 Convolutional Neural Network (CNN). The chapter also covers the colour and domain differences between underwater datasets, the use of two-stage "detect, then classify" pipelines in ecological monitoring, and the evaluation practices needed to report the performance of such a pipeline honestly. Together, these studies provide the context and justification for a coral bleaching detection and localization pipeline that uses YOLOv8 object detection and the ResNet50 CNN architecture.

### Coral Reef Ecology and Coral Bleaching

Coral reefs are among the most biologically diverse ecosystems on the planet, often referred to as the "rainforests of the sea." These ecosystems are primarily constructed by coral polyps, tiny marine animals that secrete calcium carbonate to form the hard, protective skeletons characteristic of reefs. Coral polyps exhibit a wide range of morphologies (from large, reef-building colonies to delicate sea fans and even solitary forms). To date, thousands of coral species have been identified, thriving in a variety of oceanic environments. While many are found in warm, shallow tropical waters, others inhabit the cold, dark depths of the sea (National Oceanic and Atmospheric Administration [NOAA], n.d.).

Coral bleaching is a stress-induced event in which corals lose their vibrant colors due to the expulsion of zooxanthellae (symbiotic photosynthetic algae that live within coral tissues). A coral holobiont (the combined unit of the coral polyp, zooxanthellae, and associated microorganisms such as bacteria, archaea, fungi, and viruses) relies heavily on this relationship for energy production. When environmental stressors such as elevated sea temperatures occur, the coral expels these algae, revealing its white calcium carbonate skeleton beneath the tissue, hence the term "bleaching." Bleaching can also follow other stressors, such as sedimentation and changes in salinity (Rivera-Sosa et al., 2025). Without their main energy source, corals become highly vulnerable to disease and may eventually die unless favorable conditions return and the symbionts are restored (Coral Reef Alliance, n.d.).

[Figure 1. Coral Health Categories Used in This Study: Living Coral (LC), Partially Bleached (PB), Dead Coral (DC), and Dead Coral with Algae (DCA).]

Coral reefs not only support marine biodiversity but also serve as natural breakwaters that reduce coastal hazard risks. According to Ferrario et al. (2014), even narrow reef flats play a significant role in wave attenuation, especially when accounting for depth profiles during tidal fluctuations and storm surges. This coastal protection function adds to the ecological and economic importance of preserving reef health.

These ecosystems face increasing threats from climate-induced stressors. Hughes et al. (2017) showed that mass coral bleaching events have become both more frequent and more severe in recent decades due to global warming. The Global Coral Reef Monitoring Network estimated that about 14% of the world's coral was lost between 2009 and 2018 (Souter et al., 2020). The trend continued with the fourth global bleaching event, which NOAA and the International Coral Reef Initiative confirmed on April 15, 2024 (Reimer et al., 2024). By the time the event likely ended in 2025, about 84% of the world's reef area had experienced heat stress at bleaching levels, and mass bleaching had been recorded in at least 83 countries and territories (NOAA, 2026). These figures describe the extent of heat stress, not the final coral mortality, which is still being assessed.

**Philippine Coral Reefs.** The Philippines lies within the Coral Triangle, and Carpenter and Springer (2005) identified the central Philippines as the "center of the center" of marine shore fish biodiversity. The reef sites of this study, in Puerto Galera and Calapan, Oriental Mindoro, lie along the Verde Island Passage in this central region. Despite this richness, Philippine reefs are in poor condition. A nationwide assessment found an average hard coral cover of only 22%, with more than 90% of the surveyed stations rated poor or fair (Licuanan et al., 2017), and a follow-up study reported a hard coral cover of 22.8%, with no reef station in the "excellent" category (Licuanan et al., 2019). These findings show that Philippine reefs need regular, site-level monitoring, which in turn requires methods that can process survey images faster than manual analysis allows.

### Coral Reef Monitoring Methods

Monitoring coral reefs has traditionally relied on a combination of direct and remote observation techniques to assess reef health and detect bleaching events. Among the most commonly used are diver surveys and underwater photography, in which trained divers visually assess coral conditions and document their observations with photographic equipment. These images are later used for manual classification of coral health, species composition, and bleaching severity (NOAA, n.d.).

As outlined in the Survey Manual for Tropical Marine Resources (English et al., 1997), these methods rely heavily on in-situ observations and standardized visual assessments. Techniques such as Line Intercept Transects (LIT), Belt Transects, and Quadrat Sampling are used to quantify coral cover, species diversity, and reef condition. In these approaches, divers or snorkelers systematically record benthic categories along set transects. The manual's life-form categories include Dead Coral (DC) and Dead Coral with Algae (DCA), which, together with living coral and bleached coral, allow reef condition to be compared across sites and years (English et al., 1997). While these methods provide high-resolution, site-specific ecological data, they require significant human effort, are constrained by diver safety and environmental conditions, and have limited spatial coverage.

Rivera-Sosa et al. (2025) reviewed six decades of coral bleaching monitoring, covering 77,370 bleaching observations recorded between 1963 and 2022 and 29 monitoring methods. Belt, line, and point transects made up most of the observations with a stated method, while photo-quadrats accounted for only 1.84% of the records, even though 16.93% of the practitioners they surveyed reported using them. The authors described photo-quadrats as an emerging yet underrepresented method. They also noted that colony-level measures of bleaching are more detailed than point-level or site-level cover estimates, and that satellite data lack the resolution needed to assess coral health at a local scale. Bleaching severity is commonly reported on a scale based on the share of bleached coral, from none (below 1%) through low, medium, and high to extreme (above 90%) (Rivera-Sosa et al., 2025). At the colony level, Siebeck et al. (2006) developed a colour reference card, later known as the CoralWatch Coral Health Chart, with which observers grade the colour of individual colonies to track bleaching. A partially bleached colony falls between the healthy and the fully bleached ends of these scales, which makes it the most difficult state to judge consistently.

Contini et al. (2025) emphasized the importance of underwater imagery in coral reef monitoring, noting that such images provide a significantly higher level of detail compared to aerial imagery. This fine-grained resolution enables the identification of distinct coral morphotypes and specific biological classes, such as algae, which are often difficult to distinguish from above.

**Photo-Quadrat Surveys.** Quadrat surveys are a widely used and time-tested method for sampling the abundance, distribution, and diversity of benthic organisms within a defined area, typically using a square or rectangular frame placed on the seafloor. In a photo-quadrat survey, the frame is photographed from above at fixed points along a transect, and the photographs are analyzed later instead of underwater. This produces a permanent, repeatable record of the reef that can be re-examined by other experts or by automated methods. The CoralNet images used in this study are photo-quadrats of this kind, which makes them a suitable source of both training data and ground truth for an image-based detection and classification pipeline.

[Figure 2. A diagram visualizing different types of monitoring data. Source: Raine et al., 2024.]

**The Manual Annotation Bottleneck.** Many monitoring programs still analyze their reef photographs by hand, with experts identifying what lies under a set of points or within each frame. While this practice has built the global bleaching records that make large-scale analyses possible (Sully et al., 2019), it is slow and depends on the availability of trained experts. Beijbom et al. (2015) reported that experts needed about one minute to annotate 10 points on a single image, so that analyzing the images of one survey took many hours of expert time. They also showed that experts do not always agree with one another. When six experts annotated the same reef images, agreement between different experts, measured with Cohen's kappa (a measure of agreement that corrects for agreement by chance), was 84.0% for the broad category of coral but only 58.6% for coral genera. Even the same expert re-annotating the same images agreed with their own earlier labels 89.7% of the time for coral and 79.4% for coral genera. Similarly, Ninio et al. (2003) found that observers identified hard coral life forms less consistently (74%) than broad benthic groups or coral families (about 90%). These studies show that the finer the categories, the more experts disagree, which is relevant to this study because the four health categories require judgments on colour and tissue condition that are finer than the coral versus non-coral distinction. The disagreement among experts therefore sets a practical ceiling on how closely any automated method can be expected to match a single expert's labels.

### Deep Learning Techniques for Coral Image Analysis and Monitoring

The integration of artificial intelligence (AI) into marine sciences has progressively transformed monitoring practices, enabling large-scale, automated analysis of ecological data. Traditional approaches such as diver-based surveys, manual image annotation, and in-situ visual census, while effective for detailed observations, have long been constrained by high resource demands and limited spatial-temporal reach.

**Broadening to Marine Monitoring.** Goodwin et al. (2022) reviewed the use of deep learning (DL) in marine ecology, covering applications such as fish detection, plankton classification, marine mammal identification, and benthic habitat analysis, and highlighted its scalability compared to manual methods. Mahmood et al. (2017) reviewed early applications of DL to coral classification and noted that CNNs had achieved state-of-the-art results in image classification and object detection, making them suitable for coral image analysis. In a broader review of ecosystem science, Perry et al. (2022) described the deep learning methods most relevant to ecologists and the problems they have been applied to, noting both their predictive strength and the need for interpretable models. Since then, most image-based tools for reef monitoring have been built on CNNs, which learn visual patterns directly from labeled examples instead of relying on hand-crafted features.

**Automated Annotation of Reef Images.** CoralNet, the online platform from which this study's images were obtained, was developed to automate the point annotation of benthic survey images (Beijbom et al., 2015). Williams et al. (2019) evaluated CoralNet's automated annotation in a large monitoring program across Hawaiʻi and American Samoa and found that its estimates of coral cover at each site closely matched those of human analysts (Pearson's correlation above 0.97). In 310 of 325 comparisons, the automated estimates led to the same conclusions about change over time as the human estimates did. They also found that grouping the labels into fewer, broader classes reduced the difference between automated and human estimates. In a similar evaluation, González-Rivero et al. (2020) reported that a CNN reached 97% agreement with experts in estimating reef cover, while being at least 200 times faster and costing about 1% as much as manual analysis.

These results, however, apply to cover estimates averaged over many points and images. When single points were compared, Beijbom et al. (2015) found that automated annotation agreed with experts much less (a Cohen's kappa of 63.5% for coral) than the experts agreed with one another. In addition, point annotation estimates how much of the reef is covered by each category; it does not locate individual colonies or assess the health of each one. This gap between cover estimation and colony-level assessment is what motivates the use of object detection and colony-level classification in this study.

### YOLOv8 and the Role of Object Detection in Coral Localization

You Only Look Once (YOLO) represents a shift in object detection, employing a single-stage architecture that predicts bounding boxes and class probabilities in a single forward pass through the network (Redmon et al., 2016). Since its introduction, the YOLO family has gone through many versions that improved accuracy while keeping detection fast (Ali & Zhang, 2024). YOLOv8, released by Ultralytics (Jocher et al., 2023), uses an anchor-free detection head (it predicts the centre and size of each object directly instead of adjusting a fixed set of preset boxes) and a decoupled head that handles object location and class prediction in separate branches (Terven et al., 2023). It is available in five sizes, from nano (n) to extra-large (x), which allows a trade-off between speed and accuracy. On the COCO benchmark, the largest YOLOv8 model reached 53.9% Average Precision, compared with 50.7% for the largest YOLOv5 model (Terven et al., 2023). The model's ability to localize objects through bounding box predictions makes it suitable for tasks where the position and extent of each object matter, such as identifying individual coral colonies within a quadrat.

**YOLO in Coral Reef Monitoring.** The application of YOLO models to coral reefs is still recent. Ouassine et al. (2024) trained a YOLOv5 model to detect coral colonies in reef images from Réunion Island and the Scattered Islands, using 400 images, expanded to 580 by augmentation, in which every colony was boxed under a single class, "coral." Their work is the closest precedent for the single-class coral detector of this study. The same group later combined YOLOv8 detection with DeepSORT tracking to follow and count coral colonies in video transects from New Caledonia (Ouassine et al., 2025). Other studies have used YOLO for coral species recognition: Alshahrani et al. (2024) reported 97.8% accuracy with YOLOv8 in classifying five coral species, although their task concerned species identity rather than coral health.

Several studies have also applied YOLO directly to coral health. Patel et al. (2024) applied YOLOv8 for bleaching detection, achieving 94% accuracy for healthy coral identification and 79% for bleached coral detection across approximately 1,500 images per class, yet their approach remained limited to binary classification without bleaching severity assessment. Bautista-Hernández et al. (2022) used a YOLO model to identify coral disease and bleaching, reaching 94.12% accuracy in detecting Stony Coral Tissue Loss Disease (SCTLD) with a dataset of 1,555 images. Vyshnav et al. (2024) implemented YOLOv8 for coral health assessment, achieving 78% accuracy in classifying corals into three categories: healthy, partially bleached, and completely bleached. This study is notable because it included an intermediate, partially bleached category, and its lower accuracy compared with the binary studies suggests that separating intermediate health states is a harder task. In these studies, a single detector predicted both the location and the health class of each coral.

Despite these advances, existing coral detection studies were trained and evaluated on images from the same source. None of the studies reviewed tested a coral detector trained on one collection of images against expert-drawn boxes on a different collection, as this study does with the CoralNet images. In practice, a detector trained on public datasets has to work on survey photographs taken with different cameras, at different sites, and under different water conditions. While YOLOv8 can localize coral colonies, the assessment of their health requires a separate classification step, and the difference between the training images and the survey images requires attention to how underwater conditions change the appearance of corals. These two issues are discussed in the following sections.

### Underwater Image Colour and Domain Shift

Underwater photographs differ from photographs taken in air because water absorbs and scatters light. Akkaynak and Treibitz (2018) showed that the loss of colour underwater depends on both the wavelength of light and the distance to the object, so that red light fades first and distant objects appear increasingly blue or green. Methods that remove this effect, such as Sea-thru, require the distance to every point in the image, which is usually measured with special equipment (Akkaynak & Treibitz, 2019). Standard photo-quadrat images, including those in CoralNet, do not include such distance information.

A common alternative is to enhance the images before detection. However, studies on underwater object detection suggest that enhancement does not always help. Chen et al. (2020) found that restoring the colours of underwater images did not improve detection accuracy when the detector was trained and tested on images of the same kind, although it reduced the difference between the training images and real underwater scenes. In their review of underwater object detection, Xu et al. (2023) noted that enhancement itself can create a new difference between the images a detector was trained on and the images it receives. This kind of difference between datasets is known as domain shift (a change in the appearance or distribution of images between the data used for training and the data a model is applied to).

Domain shift is a known problem in ecological image analysis. Schneider et al. (2020) reported that a species classifier for camera-trap images reached 95.6% accuracy at camera locations included in training, but only 68.7% at new locations. Beery et al. (2018) likewise found that recognition models generalized poorly to locations not seen during training. These findings suggest that a coral detector trained only on public datasets would lose accuracy on CoralNet images, which carry a strong blue-green tint. Instead of altering the survey images, this study adapts the training data: training pictures are given copies tinted to resemble the CoralNet images, and a small set of CoralNet images boxed by marine biologists is added to the training data. No study was found that tested tinted training copies specifically for coral detection, so the value of this approach is measured on the study's own validation images.

### ResNet50 Architecture in Image-Based Coral Health Classification

ResNet50 is a 50-layer deep residual network. Its skip connections let the input of a block pass directly to its output, which keeps the training signal from fading as it moves back through many layers and makes it possible to train much deeper networks (He et al., 2016). ResNet models pretrained on the ImageNet dataset are widely used as a starting point for new image classification tasks. Kornblith et al. (2019) showed that models with higher accuracy on ImageNet generally also perform better after being fine-tuned on other datasets (a correlation of 0.96 across 16 networks and 12 datasets), which supports the use of ImageNet-pretrained networks such as ResNet50 when only a limited number of labeled images is available.

The effectiveness of ResNet architectures in coral-specific applications has been examined in several comparative studies. Gómez-Ríos et al. (2019) evaluated several CNNs on the EILAT and RSMAS coral texture datasets using ImageNet-pretrained weights. ResNet-50 reached 97.85% and 97.67% accuracy, almost the same as the much deeper ResNet-152 (97.85% and 97.95%), and higher than DenseNet-121 (91.03% and 89.73%). Mahmood et al. (2020) showed that features extracted from ImageNet-pretrained residual networks (ResFeats) achieved strong classification results on several underwater image datasets, including coral datasets. Menaga et al. (2025) compared MobileNetV2, VGG16, and ResNet for classifying healthy and bleached corals and found ResNet to perform best, although only slightly ahead of VGG16.

**Coral Health and Bleaching Classification.** Most published bleaching classifiers separate only two states, healthy and bleached, and are trained on photographs collected from the web. Wang et al. (2024) proposed ML-Net, which reached 86.35% accuracy in healthy versus bleached classification, 4.36 percentage points higher than a standard ResNet. Anwarul and Tanwar (2025) achieved 87.64% accuracy and an F1-score of 87.37% with a modified ResNet50 on the same binary task. Wang et al. (2024) also noted that classification networks can overlook the colour and texture variations that indicate different stages of bleaching, and that single coral datasets cannot fully reflect the complexity of coral reef ecosystems. A closer match to field monitoring is the work of Shao et al. (2024), who labeled more than 20,000 field images by coral condition (healthy, compromised, dead, and rubble) and found that an ensemble of several networks performed best. These results are not directly comparable to a four-class task: a binary classifier on selected web photographs faces an easier problem than a classifier that must separate partially bleached, dead, and algae-covered colonies cut from survey images.

Coral health data are also imbalanced, since some health states occur far more often than others. Buda et al. (2018) showed that class imbalance lowers the performance of CNNs. In their experiments, oversampling the rare classes was the most effective remedy; weighting the loss by class frequency, which this study uses, is a related approach that gives errors on rare classes more weight during training instead of repeating their images.

These studies show that ResNet50 is a reasonable choice for coral image classification, but also that existing work focuses mostly on binary classification without spatial context. In this search, no study was found that classified individually detected coral colonies from field photo-quadrats into Living Coral, Partially Bleached, Dead Coral, and Dead Coral with Algae. This gap calls for combining a detector, which provides the location of each colony, with a classifier that assesses the health of each detected colony.

### Combining Object Detection and Classification

A two-stage pipeline divides the task between two models: an object detection model first finds the objects of interest, and a classification model then examines each detected region. The detector only needs to answer whether and where an object is present, while the classifier focuses on a cropped image of a single object, where fine details are easier to see. Each stage can also be trained on different data, which matters when the boxes and the labels come from different sources.

**Detect-Then-Classify Pipelines in Ecology.** This approach is well established in camera-trap studies, where large numbers of wildlife images must be reviewed. Beery et al. (2019) proposed a pipeline in which a general animal detector, trained on images from many regions, finds the animals in each image, and a smaller classifier trained for a specific region identifies the species of each detection. Norouzzadeh et al. (2021) found that classifying the cropped detections worked better than classifying full images, and their system reached state-of-the-art accuracy with about 14,100 labeled images, over 99.5% fewer labels than earlier work. In a large comparison, Gadot et al. (2024) reported that adding a detection stage before classification improved the macro-averaged F1-score by about 25% on a large dataset with many rare species. In marine research, Knausgård et al. (2022) used a YOLO detector to find fish in underwater video and a separate CNN to classify the species of each detected fish, with transfer learning applied to both stages. Outside ecology, Jung and Rhee (2022) applied the same structure in manufacturing, using YOLOv5 to locate heat staking points and a ResNet to classify each point as defective or non-defective.

These pipelines often add a step that removes detections that are not of interest before the final classification. Camera-trap classifiers commonly include an "empty" class for images without animals (Willi et al., 2019), and detection results are reviewed at a chosen confidence threshold that balances the number of missed animals against the number of false detections (Fennell et al., 2022). In this study, a similar role is played by the first ResNet50 model, which separates gradeable hard coral colonies (CORAL) from other detected regions (OTHERS) before the health classifier assigns one of the four health categories.

It should be noted that no study was found that directly compared a single detector predicting all coral health classes with a coral detector followed by a separate health classifier. The two-stage design of this study is therefore supported by the success of the approach in related fields and by the practical advantage of training each stage on the data best suited to it, rather than by a direct comparison in coral research.

**Ensembles and Multiple Views.** The reliability of a model's predictions can be improved by combining several models or several views of the same image. Lakshminarayanan et al. (2017) showed that an ensemble of networks trained independently from different random starting points gives more accurate and better-calibrated predictions than a single network. For images that have no natural "up" direction, such as top-down photographs, predictions can also be averaged over rotated and mirrored copies of each image. Dieleman et al. (2015) used rotated views to classify galaxy images, and Moshkov et al. (2020) showed that averaging predictions over rotated and flipped copies improved the analysis of microscopy images. Shanmugam et al. (2021), however, found that simply averaging over augmented views can sometimes turn correct predictions into wrong ones, so the benefit of such views should be checked on validation data before they are adopted. For object detection, the boxes predicted by several models can likewise be merged, for example with Weighted Boxes Fusion, which combines overlapping boxes from different models instead of keeping only the most confident one (Solovyev et al., 2021).

### Common Practices in Dataset Partitioning and Evaluation

In supervised deep learning, dividing the data into separate training, validation, and testing subsets is a fundamental practice to ensure that model performance is both optimized and objectively evaluated. The training set is used for parameter learning, the validation set supports the choice of settings and the detection of overfitting, and the test set provides an unbiased measure of how well the model generalizes to unseen data (Kuhn & Johnson, 2013; Géron, 2022). Hastie et al. (2009) recommended keeping the test set "in a vault" until the end of the analysis, since a test set that is used repeatedly to choose between models will underestimate the true error. In object detection research, ratios such as 80/10/10 are commonly used to keep most of the data for training while retaining separate validation and test sets (Everingham et al., 2015).

**Data Leakage.** A random split is not enough when the data contain related samples. Data leakage occurs when information from the evaluation data reaches the model during training, making the reported results better than the model's real performance (Kaufman et al., 2012). Kapoor and Narayanan (2023) found leakage in published studies across 17 scientific fields, affecting 294 papers, and listed duplicates shared between training and test sets, as well as samples that are not independent of one another, among its common causes. In computer vision, Barz and Denzler (2020) found that 3.3% of the test images of the CIFAR-10 dataset and 10% of those of CIFAR-100 had near-duplicates in the training set. In ecology, Roberts et al. (2017) recommended splitting data by blocks, such as sites or groups of related samples, so that the evaluation reflects how a model performs on new data. These practices support dividing the data by duplicate groups and by whole images, so that copies of one picture, or patches from one image, never appear in both training and evaluation.

**Evaluation Metrics.** Object detectors are commonly evaluated by matching predicted boxes to reference boxes using the Intersection over Union (IoU), the overlap between two boxes divided by their combined area. A prediction counts as correct when its IoU with a reference box is at least 0.5, and the Average Precision (AP) summarizes precision across all recall levels (Everingham et al., 2010). Padilla et al. (2021) showed that different software tools compute these metrics in slightly different ways, which makes it important to state exactly how they were calculated. For multi-class classification, the macro-averaged F1-score gives each class the same weight regardless of its size, which makes it more informative than accuracy when the classes are imbalanced (Sokolova & Lapalme, 2009).

**Agreement Among Experts.** When expert labels serve as ground truth, the agreement between experts should also be measured. Cohen's kappa corrects the observed agreement between two raters for the agreement expected by chance (Cohen, 1960). Landis and Koch (1977) proposed bands for interpreting kappa values, from slight to almost perfect agreement, while McHugh (2012) argued for stricter interpretations in fields where labels guide important decisions. Labels in benchmark test sets are not free of errors either: Northcutt et al. (2021) estimated that at least 3.3% of the labels in ten widely used test sets were wrong, enough to change which model appeared best.

**Reporting Uncertainty.** Results measured on a limited number of test images carry uncertainty that should be reported. The bootstrap estimates this uncertainty by repeatedly resampling the test data and recomputing the metric (Efron & Tibshirani, 1993). When the data are grouped, such as several coral colonies within one image, the resampling should be done by whole groups to keep related observations together (Field & Welsh, 2007). Bouthillier et al. (2021) also showed that results can change with the random seed used in training, so a single training run may give a misleading impression of a model's performance. Finally, deciding the evaluation rules before looking at the test results separates the testing of a method from its exploration (Nosek et al., 2018). These practices provided the methodological basis for the partitioning, evaluation, and reporting strategies adopted in both stages of this study.

### Summary of Related Coral Studies

Table 1 summarizes the coral studies reviewed in this chapter and their relation to this study.

**Table 1.** *Summary of Related Coral Studies*

| Study | Task | Method | Data | Relation to this study |
|---|---|---|---|---|
| Beijbom et al. (2015) | Point annotation of benthic images | Automated classifier compared with six experts | Reef survey images, 17 categories | Shows expert disagreement on finer categories |
| Williams et al. (2019) | Coral cover estimation | CoralNet automated annotation | Survey images from Hawaiʻi and American Samoa | Automation matches experts on cover, not on single colonies |
| Gómez-Ríos et al. (2019) | Coral texture classification | ResNet-50, ResNet-152, DenseNet, Inception (ImageNet-pretrained) | EILAT and RSMAS patches | Supports ResNet50 for coral patches |
| Ouassine et al. (2024) | Coral colony detection | YOLOv5, single class "coral" | 400 reef images (580 with augmentation) | Closest precedent for a single-class coral detector |
| Ouassine et al. (2025) | Coral detection and tracking | YOLOv8 with DeepSORT | Video transects, New Caledonia | YOLOv8 used for coral colonies |
| Alshahrani et al. (2024) | Coral species classification | YOLOv8 | Five coral species | YOLO on coral images; species, not health |
| Bautista-Hernández et al. (2022) | Coral disease and bleaching identification | YOLO | 1,555 images | Single detector for location and health |
| Patel et al. (2024) | Bleaching detection | YOLOv8 | About 1,500 images per class | Binary (healthy vs. bleached) |
| Vyshnav et al. (2024) | Coral health assessment | YOLOv8 | Underwater coral images | Three classes incl. partially bleached; single detector |
| Wang et al. (2024) | Healthy vs. bleached classification | ML-Net (compared with ResNet) | Coral photographs | Binary health classification only |
| Anwarul and Tanwar (2025) | Healthy vs. bleached classification | Modified ResNet50 | Coral photographs | Binary; no localization |
| Shao et al. (2024) | Coral condition classification | Ensemble of CNNs and transformers | Over 20,000 field images | Multi-class condition labels from field images |
| This study | Colony detection and four-class health assessment | YOLOv8m, then ResNet50 filter and health classifier | CoralNet photo-quadrats, Philippines | Combines localization with LC, PB, DC, and DCA assessment |

The reviewed literature shows that automated tools can match experts in estimating reef cover, that YOLO models can detect coral colonies, and that ResNet models classify coral images well. It also shows three gaps that this study addresses. First, existing coral detectors have not been tested on survey images from a different source against expert-drawn boxes. Second, most coral health classifiers distinguish only healthy from bleached corals, on photographs without spatial context. Third, no study was found that combined colony detection with a four-class health assessment of Living Coral, Partially Bleached, Dead Coral, and Dead Coral with Algae on field photo-quadrats from Philippine reefs. The two-stage pipeline of this study, which uses YOLOv8 to localize each colony and ResNet50 to assess its health, is designed to address these gaps.

---

## BIBLIOGRAPHY (Chapter 2 sources)

### Journal/Article

Akkaynak, D., & Treibitz, T. (2018). A revised underwater image formation model. In *Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition* (pp. 6723–6732). https://doi.org/10.1109/CVPR.2018.00703

Akkaynak, D., & Treibitz, T. (2019). Sea-thru: A method for removing water from underwater images. In *Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition* (pp. 1682–1691). https://doi.org/10.1109/CVPR.2019.00178

Ali, M. L., & Zhang, Z. (2024). The YOLO framework: A comprehensive review of evolution, applications, and benchmarks in object detection. *Computers, 13*(12), 336. https://doi.org/10.3390/computers13120336

Alshahrani, A., Ali, H., Saif, E., Alsayed, M., & Alshareef, F. (2024). Classification of coral reef species using computer vision and deep learning techniques. *Engineering, Technology & Applied Science Research, 14*(5), 16478–16485. https://doi.org/10.48084/etasr.8044

Anwarul, S., & Tanwar, R. (2025). CoralClassify: Advancing coral health monitoring using deep learning. *Procedia Computer Science, 259*, 88–97. https://doi.org/10.1016/j.procs.2025.03.310

Barz, B., & Denzler, J. (2020). Do we train on test data? Purging CIFAR of near-duplicates. *Journal of Imaging, 6*(6), 41. https://doi.org/10.3390/jimaging6060041

Beery, S., Morris, D., & Yang, S. (2019). *Efficient pipeline for camera trap image review* [Preprint]. arXiv. https://doi.org/10.48550/arXiv.1907.06772

Beery, S., Van Horn, G., & Perona, P. (2018). Recognition in terra incognita. In *Computer Vision – ECCV 2018* (Lecture Notes in Computer Science, Vol. 11220, pp. 472–489). Springer. https://doi.org/10.1007/978-3-030-01270-0_28

Beijbom, O., Edmunds, P. J., Roelfsema, C., Smith, J., Kline, D. I., Neal, B. P., Dunlap, M. J., Moriarty, V., Fan, T.-Y., Tan, C.-J., Chan, S., Treibitz, T., Gamst, A., Mitchell, B. G., & Kriegman, D. (2015). Towards automated annotation of benthic survey images: Variability of human experts and operational modes of automation. *PLOS ONE, 10*(7), e0130312. https://doi.org/10.1371/journal.pone.0130312

Bouthillier, X., Delaunay, P., Bronzi, M., Trofimov, A., Nichyporuk, B., Szeto, J., Mohammadi Sepahvand, N., Raff, E., Madan, K., Voleti, V., Ebrahimi Kahou, S., Michalski, V., Arbel, T., Pal, C., Varoquaux, G., & Vincent, P. (2021). Accounting for variance in machine learning benchmarks. *Proceedings of Machine Learning and Systems, 3*, 747–769.

Bautista-Hernández, G. A., Jimenez-Nixon, D. A., & Reyes-Duke, A. M. (2022, October). Coral reef disease and bleaching identification through computational vision algorithm. In *2022 IEEE Central America and Panama Student Conference (CONESCAPAN)* (pp. 1–6). IEEE. https://doi.org/10.1109/CONESCAPAN56456.2022.9959584

Buda, M., Maki, A., & Mazurowski, M. A. (2018). A systematic study of the class imbalance problem in convolutional neural networks. *Neural Networks, 106*, 249–259. https://doi.org/10.1016/j.neunet.2018.07.011

Carpenter, K. E., & Springer, V. G. (2005). The center of the center of marine shore fish biodiversity: The Philippine Islands. *Environmental Biology of Fishes, 72*(4), 467–480. https://doi.org/10.1007/s10641-004-3154-4

Chen, X., Lu, Y., Wu, Z., Yu, J., & Wen, L. (2020). *Reveal of domain effect: How visual restoration contributes to object detection in aquatic scenes* [Preprint]. arXiv. https://doi.org/10.48550/arXiv.2003.01913

Cohen, J. (1960). A coefficient of agreement for nominal scales. *Educational and Psychological Measurement, 20*(1), 37–46. https://doi.org/10.1177/001316446002000104

Contini, M., Illien, V., Barde, J., Poulain, S., Bernard, S., Joly, A., & Bonhommeau, S. (2025). From underwater to drone: A novel multi-scale knowledge distillation approach for coral reef monitoring. *Ecological Informatics, 89*, 103149. https://doi.org/10.1016/j.ecoinf.2025.103149

Dieleman, S., Willett, K. W., & Dambre, J. (2015). Rotation-invariant convolutional neural networks for galaxy morphology prediction. *Monthly Notices of the Royal Astronomical Society, 450*(2), 1441–1459. https://doi.org/10.1093/mnras/stv632

Efron, B., & Tibshirani, R. J. (1993). *An introduction to the bootstrap*. Chapman & Hall/CRC. https://doi.org/10.1201/9780429246593

English, S., Wilkinson, C., & Baker, V. (Eds.). (1997). *Survey manual for tropical marine resources* (2nd ed.). Australian Institute of Marine Science. https://www.aims.gov.au/sites/default/files/Survey%20Manual-sm01.pdf

Everingham, M., Van Gool, L., Williams, C. K. I., Winn, J., & Zisserman, A. (2010). The PASCAL Visual Object Classes (VOC) challenge. *International Journal of Computer Vision, 88*(2), 303–338. https://doi.org/10.1007/s11263-009-0275-4

Everingham, M., Eslami, S. M. A., Van Gool, L., Williams, C. K. I., Winn, J., & Zisserman, A. (2015). The Pascal Visual Object Classes challenge: A retrospective. *International Journal of Computer Vision, 111*(1), 98–136. https://doi.org/10.1007/s11263-014-0733-5

Fennell, M., Beirne, C., & Burton, A. C. (2022). Use of object detection in camera trap image identification: Assessing a method to rapidly and accurately classify human and animal detections for research and application in recreation ecology. *Global Ecology and Conservation, 35*, e02104. https://doi.org/10.1016/j.gecco.2022.e02104

Ferrario, F., Beck, M. W., Storlazzi, C. D., Micheli, F., Shepard, C. C., & Airoldi, L. (2014). The effectiveness of coral reefs for coastal hazard risk reduction and adaptation. *Nature Communications, 5*, 3794. https://doi.org/10.1038/ncomms4794

Field, C. A., & Welsh, A. H. (2007). Bootstrapping clustered data. *Journal of the Royal Statistical Society: Series B (Statistical Methodology), 69*(3), 369–390. https://doi.org/10.1111/j.1467-9868.2007.00593.x

Gadot, T., Istrate, Ș., Kim, H., Morris, D., Beery, S., Birch, T., & Ahumada, J. (2024). To crop or not to crop: Comparing whole-image and cropped classification on a large dataset of camera trap images. *IET Computer Vision, 18*(8), 1193–1208. https://doi.org/10.1049/cvi2.12318

Géron, A. (2022). *Hands-on machine learning with Scikit-Learn, Keras, and TensorFlow* (3rd ed.). O'Reilly Media.

Gómez-Ríos, A., Tabik, S., Luengo, J., Shihavuddin, A. S. M., Krawczyk, B., & Herrera, F. (2019). Towards highly accurate coral texture images classification using deep convolutional neural networks and data augmentation. *Expert Systems with Applications, 118*, 315–328. https://doi.org/10.1016/j.eswa.2018.10.010

González-Rivero, M., Beijbom, O., Rodriguez-Ramirez, A., Bryant, D. E. P., Ganase, A., Gonzalez-Marrero, Y., Herrera-Reveles, A., Kennedy, E. V., Kim, C. J. S., Lopez-Marcano, S., Markey, K., Neal, B. P., Osborne, K., Reyes-Nivia, C., Sampayo, E. M., Stolberg, K., Taylor, A., Vercelloni, J., Wyatt, M., & Hoegh-Guldberg, O. (2020). Monitoring of coral reefs using artificial intelligence: A feasible and cost-effective approach. *Remote Sensing, 12*(3), 489. https://doi.org/10.3390/rs12030489

Goodwin, M., Halvorsen, K. T., Jiao, L., Knausgård, K. M., Martin, A. H., Moyano, M., Oomen, R. A., Rasmussen, J. H., Sørdalen, T. K., & Thorbjørnsen, S. H. (2022). Unlocking the potential of deep learning for marine ecology: Overview, applications, and outlook. *ICES Journal of Marine Science, 79*(2), 319–336. https://doi.org/10.1093/icesjms/fsab255

Hastie, T., Tibshirani, R., & Friedman, J. (2009). *The elements of statistical learning: Data mining, inference, and prediction* (2nd ed.). Springer. https://doi.org/10.1007/978-0-387-84858-7

He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep residual learning for image recognition. In *Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition* (pp. 770–778). https://doi.org/10.1109/CVPR.2016.90

Hughes, T. P., Kerry, J. T., Álvarez-Noriega, M., et al. (2017). Global warming and recurrent mass bleaching of corals. *Nature, 543*(7645), 373–377. https://doi.org/10.1038/nature21707

Jung, H., & Rhee, J. (2022). Application of YOLO and ResNet in heat staking process inspection. *Sustainability, 14*(23), 15892. https://doi.org/10.3390/su142315892

Kapoor, S., & Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based science. *Patterns, 4*(9), 100804. https://doi.org/10.1016/j.patter.2023.100804

Kaufman, S., Rosset, S., Perlich, C., & Stitelman, O. (2012). Leakage in data mining: Formulation, detection, and avoidance. *ACM Transactions on Knowledge Discovery from Data, 6*(4), Article 15. https://doi.org/10.1145/2382577.2382579

Knausgård, K. M., Wiklund, A., Sørdalen, T. K., Halvorsen, K. T., Kleiven, A. R., Jiao, L., & Goodwin, M. (2022). Temperate fish detection and classification: A deep learning based approach. *Applied Intelligence, 52*(6), 6988–7001. https://doi.org/10.1007/s10489-020-02154-9

Kornblith, S., Shlens, J., & Le, Q. V. (2019). Do better ImageNet models transfer better? In *Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition* (pp. 2661–2671).

Kuhn, M., & Johnson, K. (2013). *Applied predictive modeling*. Springer. https://doi.org/10.1007/978-1-4614-6849-3

Lakshminarayanan, B., Pritzel, A., & Blundell, C. (2017). Simple and scalable predictive uncertainty estimation using deep ensembles. In *Advances in Neural Information Processing Systems 30* (pp. 6402–6413).

Landis, J. R., & Koch, G. G. (1977). The measurement of observer agreement for categorical data. *Biometrics, 33*(1), 159–174. https://doi.org/10.2307/2529310

Licuanan, W. Y., Robles, R., Dygico, M., Songco, A., & van Woesik, R. (2017). Initial findings of the nationwide assessment of Philippine coral reefs. *Philippine Journal of Science, 146*(2), 177–185.

Licuanan, W. Y., Robles, R., & Reyes, M. (2019). Status and recent trends in coral reefs of the Philippines. *Marine Pollution Bulletin, 142*, 544–550. https://doi.org/10.1016/j.marpolbul.2019.04.013

Mahmood, A., Bennamoun, M., An, S., Sohel, F., & Boussaid, F. (2020). ResFeats: Residual network based features for underwater image classification. *Image and Vision Computing, 93*, 103811. https://doi.org/10.1016/j.imavis.2019.09.002

Mahmood, A., Bennamoun, M., An, S., Sohel, F., Boussaid, F., Hovey, R., Kendrick, G., & Fisher, R. B. (2017). Deep learning for coral classification. In *Handbook of neural computation* (pp. 383–401). Academic Press. https://doi.org/10.1016/B978-0-12-811318-9.00021-1

McHugh, M. L. (2012). Interrater reliability: The kappa statistic. *Biochemia Medica, 22*(3), 276–282. https://doi.org/10.11613/BM.2012.031

Menaga, D., Deborah, S. L., & Makizhna, M. (2025, May). Deep learning models for coral reef health classification: MobileNetV2, VGG16 and ResNet. In *International Conference on Sustainability Innovation in Computing and Engineering (ICSICE 2024)* (pp. 1241–1251). Atlantis Press. https://doi.org/10.2991/978-94-6463-718-2_103

Moshkov, N., Mathe, B., Kertesz-Farkas, A., Hollandi, R., & Horvath, P. (2020). Test-time augmentation for deep learning-based cell segmentation on microscopy images. *Scientific Reports, 10*, 5068. https://doi.org/10.1038/s41598-020-61808-3

Ninio, R., Delean, S., Osborne, K., & Sweatman, H. (2003). Estimating cover of benthic organisms from underwater video images: Variability associated with multiple observers. *Marine Ecology Progress Series, 265*, 107–116. https://doi.org/10.3354/meps265107

Norouzzadeh, M. S., Morris, D., Beery, S., Joshi, N., Jojic, N., & Clune, J. (2021). A deep active learning system for species identification and counting in camera trap images. *Methods in Ecology and Evolution, 12*(1), 150–161. https://doi.org/10.1111/2041-210X.13504

Northcutt, C. G., Athalye, A., & Mueller, J. (2021). Pervasive label errors in test sets destabilize machine learning benchmarks. In *Proceedings of the Neural Information Processing Systems Track on Datasets and Benchmarks 1*. https://doi.org/10.48550/arXiv.2103.14749

Nosek, B. A., Ebersole, C. R., DeHaven, A. C., & Mellor, D. T. (2018). The preregistration revolution. *Proceedings of the National Academy of Sciences, 115*(11), 2600–2606. https://doi.org/10.1073/pnas.1708274114

Ouassine, Y., Zahir, J., Conruyt, N., Kayal, M., Martin, P. A., Chenin, E., Bigot, L., & Vignes Lebbe, R. (2024). Automatic coral detection with YOLO: A deep learning approach for efficient and accurate coral reef monitoring. In *Artificial Intelligence. ECAI 2023 International Workshops* (Communications in Computer and Information Science, pp. 170–177). Springer. https://doi.org/10.1007/978-3-031-50485-3_16

Ouassine, Y., Zahir, J., et al. (2025). Deep learning for automated coral reef monitoring: A novel system based on YOLOv8 detection and DeepSORT tracking. *Ecological Informatics, 89*, 103170.

Padilla, R., Passos, W. L., Dias, T. L. B., Netto, S. L., & da Silva, E. A. B. (2021). A comparative analysis of object detection metrics with a companion open-source toolkit. *Electronics, 10*(3), 279. https://doi.org/10.3390/electronics10030279

Patel, J., Shah, E., Chauhan, R., & Makwana, P. (2024). Automated detection of coral bleaching using YOLOv8: A deep learning approach for reef health monitoring. *An Online Peer Reviewed / Refereed Journal, 2*(12). https://theacademic.in/wp-content/uploads/2025/01/83.pdf

Perry, G. L. W., Seidl, R., Bellvé, A. M., & Rammer, W. (2022). An outlook for deep learning in ecosystem science. *Ecosystems, 25*(8), 1700–1718. https://doi.org/10.1007/s10021-022-00789-y

Raine, S., Maire, F., Suenderhauf, N., & Fischer, T. (2024). *Reducing label dependency for underwater scene understanding: A survey of datasets, techniques and applications* [Preprint]. arXiv. https://doi.org/10.48550/arXiv.2411.11287

Redmon, J., Divvala, S., Girshick, R., & Farhadi, A. (2016). You only look once: Unified, real-time object detection. In *Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition* (pp. 779–788). https://doi.org/10.1109/CVPR.2016.91

Reimer, J. D., Peixoto, R. S., Davies, S. W., Traylor-Knowles, N., Short, M. L., Cabral-Tena, R. A., Burt, J. A., Pessoa, I., Banaszak, A. T., Winters, R. S., Moore, T., Schoepf, V., Kaullysing, D., Calderon-Aguilera, L. E., Wörheide, G., Harding, S., Munbodhe, V., Mayfield, A., Ainsworth, T., Vardi, T., Eakin, C. M., Pratchett, M. S., & Voolstra, C. R. (2024). The fourth global coral bleaching event: Where do we go from here? *Coral Reefs, 43*(4), 1121–1125. https://doi.org/10.1007/s00338-024-02504-w

Rivera-Sosa, A., Muñiz-Castillo, A. I., Charo, B., Asner, G. P., Roelfsema, C. M., Donner, S. D., Bambic, B. D., Bonelli, A. G., Pomeroy, M., Manzello, D., Martin, P., & Fox, H. E. (2025). Six decades of global coral bleaching monitoring: A review of methods and call for enhanced standardization and coordination. *Frontiers in Marine Science, 12*, 1547870. https://doi.org/10.3389/fmars.2025.1547870

Roberts, D. R., Bahn, V., Ciuti, S., Boyce, M. S., Elith, J., Guillera-Arroita, G., Hauenstein, S., Lahoz-Monfort, J. J., Schröder, B., Thuiller, W., Warton, D. I., Wintle, B. A., Hartig, F., & Dormann, C. F. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography, 40*(8), 913–929. https://doi.org/10.1111/ecog.02881

Schneider, S., Greenberg, S., Taylor, G. W., & Kremer, S. C. (2020). Three critical factors affecting automated image species recognition performance for camera traps. *Ecology and Evolution, 10*(7), 3503–3517. https://doi.org/10.1002/ece3.6147

Shanmugam, D., Blalock, D., Balakrishnan, G., & Guttag, J. (2021). Better aggregation in test-time augmentation. In *Proceedings of the IEEE/CVF International Conference on Computer Vision* (pp. 1214–1223).

Shao, X., et al. (2024). *Deep learning for multi-label classification of coral conditions in the Indo-Pacific via underwater photogrammetry* [Preprint]. arXiv. https://doi.org/10.48550/arXiv.2403.05930

Siebeck, U. E., Marshall, N. J., Klüter, A., & Hoegh-Guldberg, O. (2006). Monitoring coral bleaching using a colour reference card. *Coral Reefs, 25*(3), 453–460. https://doi.org/10.1007/s00338-006-0123-8

Sokolova, M., & Lapalme, G. (2009). A systematic analysis of performance measures for classification tasks. *Information Processing & Management, 45*(4), 427–437. https://doi.org/10.1016/j.ipm.2009.03.002

Solovyev, R., Wang, W., & Gabruseva, T. (2021). Weighted boxes fusion: Ensembling boxes from different object detection models. *Image and Vision Computing, 107*, 104117. https://doi.org/10.1016/j.imavis.2021.104117

Souter, D., Planes, S., Wicquart, J., Logan, M., Obura, D., & Staub, F. (2020). *Status of coral reefs of the world: 2020*. Global Coral Reef Monitoring Network. https://doi.org/10.59387/WOTJ9184

Sully, S., Burkepile, D. E., Donovan, M. K., Hodgson, G., & van Woesik, R. (2019). A global analysis of coral bleaching over the past two decades. *Nature Communications, 10*, 1264. https://doi.org/10.1038/s41467-019-09238-2

Terven, J., Córdova-Esparza, D.-M., & Romero-González, J.-A. (2023). A comprehensive review of YOLO architectures in computer vision: From YOLOv1 to YOLOv8 and YOLO-NAS. *Machine Learning and Knowledge Extraction, 5*(4), 1680–1716. https://doi.org/10.3390/make5040083

Vyshnav, K., Sooryanarayanan, R., & Madhav, T. V. (2024, April). Analysis of underwater coral reef health using neural networks. In *OCEANS 2024 – Singapore* (pp. 1–6). IEEE. https://doi.org/10.1109/OCEANS51537.2024.10682334

Wang, S., Chen, N. L., Song, Y. D., Wang, T. T., Wen, J., Guo, T. Q., et al. (2024). ML-Net: A multi-local perception network for healthy and bleached coral image classification. *Journal of Marine Science and Engineering, 12*(8), 1266. https://doi.org/10.3390/jmse12081266

Williams, I. D., Couch, C. S., Beijbom, O., Oliver, T. A., Vargas-Ángel, B., Schumacher, B. D., & Brainard, R. E. (2019). Leveraging automated image analysis tools to transform our capacity to assess status and trends of coral reefs. *Frontiers in Marine Science, 6*, 222. https://doi.org/10.3389/fmars.2019.00222

Willi, M., Pitman, R. T., Cardoso, A. W., Locke, C., Swanson, A., Boyer, A., Veldthuis, M., & Fortson, L. (2019). Identifying animal species in camera trap images using deep learning and citizen science. *Methods in Ecology and Evolution, 10*(1), 80–91. https://doi.org/10.1111/2041-210X.13099

Xu, S., Zhang, M., Song, W., Mei, H., He, Q., & Liotta, A. (2023). A systematic review and analysis of deep learning-based underwater object detection. *Neurocomputing, 527*, 204–232. https://doi.org/10.1016/j.neucom.2023.01.056

### Web Article

Coral Reef Alliance. (n.d.). *Remote sensing tools for coral bleaching monitoring*. Retrieved June 24, 2025, from https://coral.org/en/coral-bleaching/remote-sensing-tools/

Jocher, G., Chaurasia, A., & Qiu, J. (2023). *Ultralytics YOLOv8* (Version 8.0.0) [Computer software]. https://github.com/ultralytics/ultralytics

National Oceanic and Atmospheric Administration (NOAA). (n.d.). *Coral reef ecosystems*. Retrieved from https://www.noaa.gov/education/resource-collections/marine-life/coral-reef-ecosystems

National Oceanic and Atmospheric Administration (NOAA). (2026, June 2). *World's fourth mass coral bleaching event likely ended in 2025*. NOAA National Environmental Satellite, Data, and Information Service. https://www.nesdis.noaa.gov/news/worlds-fourth-mass-coral-bleaching-event-likely-ended-2025
