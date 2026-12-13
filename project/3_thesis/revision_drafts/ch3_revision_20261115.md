# CHAPTER 3
# TECHNICAL BACKGROUND
This chapter defines the technical terms and technologies used in the study. It covers the coral reef survey concepts behind the dataset, the deep learning models and techniques of the two-stage pipeline, and the mapping concepts of the web application.
Coral Bleaching
Coral bleaching is the loss of color in corals that expel the symbiotic algae (zooxanthellae) living in their tissues when they are stressed by changes in temperature, light, or nutrients. Corals can survive a bleaching event, but if the stress continues, they become more susceptible to disease and eventually die (National Ocean Service, 2026).
Underwater Imagery
Underwater imagery consists of photographs or videos taken below the water surface. It provides a visual record of marine organisms and habitats that can be used to evaluate their change over time (Cromwell et al., 2023).
Quadrat and Photo-Quadrat
A quadrat is a square or rectangular sampling unit in which organisms are counted or measured. In a photo-quadrat survey, the area inside each quadrat is photographed, and the images are later analyzed with random or set points, or digitized, to estimate the percentage cover of the benthic community. Photo-quadrats also give a permanent record that can be compared over time (Hill & Wilkinson, 2004). The CoralNet images of this study were photo-quadrats (Blue Alliance, 2024).
Transect
A transect is a straight line across a habitat along which standardized observations and measurements are made (National Park Service, 2021). In the CoralNet survey, the quadrats were photographed along numbered transects at each station (Blue Alliance, 2024).
Station
In this study, a station is a survey site at one depth, such as the shallow or the deep part of Coral Garden, where transects of quadrats were photographed. The CoralNet survey covered six stations, and each station carries one latitude and longitude (Blue Alliance, 2024).
Living Coral (LC)
Living Coral refers to hard coral colonies with live tissue and normal color that show no sign of bleaching, which corresponds to the category of no visible bleaching in colony bleaching assessments (Hill & Wilkinson, 2004).
Partially Bleached (PB)
Partially Bleached corals are live colonies in which only part of the colony, such as its surface, its tips, or patches of tissue, has turned pale or white while the rest keeps its color (Hill & Wilkinson, 2004).
Dead Coral (DC)
Dead Coral describes recently dead coral whose skeleton is still white to dirty white (English et al., 1997).
Dead Coral with Algae (DCA)
Dead Coral with Algae refers to dead coral that is covered by algae but still standing, so that its skeletal structure can still be seen (English et al., 1997).
Data Augmentation
Data augmentation is a technique in machine learning that expands the training dataset by creating modified copies of existing samples. For images, it applies transformations such as rotations, flips, scaling, and changes in brightness, which increases the variety of the data without new images and helps a model generalize to unseen data (Murel & Kavlakoglu, 2024b).
Object Detection
Object detection is a computer vision task that finds the objects in an image, draws a bounding box around each one, and assigns it a class label (Murel & Kavlakoglu, 2024a). Finding where an object lies in an image is called spatial localization, and the result is usually represented by a bounding box (Klingler, 2024). In this study, the detector located hard coral colonies as a single class.
Intersection over Union (IoU)
Intersection over Union measures how much two boxes overlap, as the area of their intersection divided by the area of their union. A predicted box is commonly counted as correct when its IoU with a reference box is at least 0.5 (Everingham et al., 2015).
Two-stage Pipeline
A two-stage pipeline splits a task between two models that run one after the other. In this study, the first stage, a detector, located each coral colony, and the second stage, a cascade of two classifiers, judged each detected colony. This differs from two-stage object detectors such as R-CNN, in which both stages belong to one detector (Murel & Kavlakoglu, 2024a).
Convolutional Neural Network (CNN)
A Convolutional Neural Network (CNN) is a deep learning architecture designed for visual data. Its convolutional layers learn patterns such as edges, textures, and shapes directly from the pixels, which makes CNNs effective for image classification, object detection, and segmentation (GeeksforGeeks, 2025).
Transfer Learning
Transfer learning reuses a model trained on a large dataset as the starting point for a new task, so that fewer labeled images are needed (Géron, 2022). In this study, the detectors started from weights trained on the COCO dataset and the classifiers from weights trained on ImageNet.
YOLOv8
YOLO (You Only Look Once) treats object detection as a single regression problem and predicts the boxes and classes of an image in one pass (Redmon et al., 2016). YOLOv8 is a version of the YOLO family developed by Ultralytics (Jocher et al., 2023). This study used its medium-sized model, YOLOv8m, because it detects objects in one pass and is trained and run through the same library that also runs the segmentation model.
ResNet50
ResNet50 is a 50-layer convolutional neural network of the ResNet family, whose residual (shortcut) connections make much deeper networks easier to train (He et al., 2016). It is widely used for image classification and as a feature extractor (Ibrahim, 2024). This study used two ResNet50 models pretrained on ImageNet, one as the filter and one as the health classifier.
Segment Anything Model 2.1 (SAM 2.1)
The Segment Anything Model 2 (SAM 2) is a promptable segmentation model that outlines an object in an image or a video when it is given a prompt such as a box (Ravi et al., 2024). In this study, SAM 2.1 outlined each detected colony inside its detector box, and the pixels outside the outline were turned gray so that the health classifier judges the colony and not the color of its surroundings.
Deep Learning (DL)
Deep learning is a subset of artificial intelligence that uses neural networks with many layers to learn complex representations directly from data (Case Western Reserve University, 2025). Both stages of the pipeline in this study learned from labeled underwater images instead of hand-written rules.
Computer Vision
Computer vision is a field of artificial intelligence that trains computers to interpret and understand images and videos (SAS, n.d.). Both stages of the pipeline in this study are computer vision tasks.
Image Classification
Image classification assigns a whole image to one of a set of predefined classes (Murel & Kavlakoglu, 2024a). In this study, each detected colony was cut out as a patch and classified, first as CORAL or OTHERS and then into one of the four health classes.
Heatmap
A heatmap shows how a value varies over a map through color intensity. In this study, the heatmap showed one value per monitoring station at a time, by default the share of detected colonies that were partially bleached, dead, or dead with algae.
EXIF Metadata
EXIF (Exchangeable Image File Format) metadata is information that a camera stores inside an image file, such as the date, the camera settings, and, when available, the GPS latitude and longitude. In this study, the web application read the GPS position of an uploaded photograph from its EXIF data.
Early Stopping
Early stopping ends training when the validation score has not improved for a set number of epochs and keeps the best epoch, which limits overfitting (Géron, 2022).
Model Ensemble
A model ensemble combines the predictions of several trained models, which is usually more accurate than any single one of them (Géron, 2022). In this study, the predictions of three training runs and of eight rotated and mirrored versions of each patch were averaged.
### Bibliography corrections for the sources cited in Chapter 3
Add. Ravi, N., Gabeur, V., Hu, Y.-T., Hu, R., Ryali, C., Ma, T., Khedr, H., Rädle, R., Rolland, C., Gustafson, L., Mintun, E., Pan, J., Alwala, K. V., Carion, N., Wu, C.-Y., Girshick, R., Dollár, P., & Feichtenhofer, C. (2024). SAM 2: Segment anything in images and videos. arXiv. https://doi.org/10.48550/arXiv.2408.00714
Add. SAS. (n.d.). Computer vision: What it is and why it matters. https://www.sas.com/en_us/insights/analytics/computer-vision.html
Label the two IBM articles of 2024 as Murel and Kavlakoglu (2024a), What is object detection?, and (2024b), What is data augmentation?
Replace the NOAA (2024) citation of coral bleaching with National Ocean Service (2026), What is coral bleaching?, as in Chapter 1.
Add. Hill, J., & Wilkinson, C. (2004). Methods for ecological monitoring of coral reefs: A resource for managers (Version 1). Australian Institute of Marine Science. https://portals.iucn.org/library/efiles/documents/2004-023.pdf
Remove if no other chapter cites them. Islam (2021), whose link no longer works, Fiveable (2024), whose link returns an error, Save My Exams (2024), International Fund for Animal Welfare (2024), World Association of Marine Stations (2023), which defines a station as a research facility, International Organization for Standardization (2005), which is about navigation services, and Lenawala (2024).
