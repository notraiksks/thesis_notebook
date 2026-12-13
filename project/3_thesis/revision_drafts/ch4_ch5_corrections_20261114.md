# CHAPTERS 4 AND 5
# CORRECTIONS (clean text)
[Only the paragraphs with a change are shown, with the corrections applied.]
### Chapter 4
#### 4.2.2.2 Preprocessing of the CoralNet Images
Each of the 1,796 CoralNet images was cropped to a square. The top 10% and the bottom 22% of the image height were removed, and the centered square of the remaining height was kept, giving 2,642 x 2,642 pixels for most images.
#### 4.2.2.3 Expert Bounding-Box Annotation
The 210 CoralNet images boxed by the researchers were divided by their role in the study. 30 validation images were used to choose the settings of the detector, such as its confidence threshold. 30 test images were kept for the final evaluation of the detector. 150 training images were added to the detector's training data.
#### 4.2.2.6 Cropping Detected Colonies and Expert Annotation
The researchers labeled 8,897 patches, and the biologists validated and acknowledged them.
#### 4.2.2.7 Splitting the Classification Dataset
Patches whose longer side measures less than 100 pixels were left out of training and validation since at that size a colony shows too little detail, and this removed 37 patches. The 16 patches that the researchers marked as unsure were also left out, so the final classification dataset held 8,844 patches.
#### 4.2.2.8 Coral Health Classification
Since the classes are not equally common, the rarer classes were given more weight in the cross-entropy loss, in inverse proportion to their frequency. Table 2 summarizes the training configuration.
#### 4.2.2.11 Carthogenic Heatmap Generation
Images that shared a station and coordinate pair were aggregated by summing their count vectors, which fixed the spatial resolution at station scale. 
#### 4.4 Development Model
Acceptance Test. Each page of the application was accepted once it displayed the output of the pipeline correctly.
#### 4.5 Development Approach
Patch Extraction & Expert Labeling. The detected colonies were cropped into patches and labeled as LC, PB, DC, DCA, or OTHERS.
#### 4.6 Software Development Tools
Table 3, row "PyTorch and torchvision", column Version. 2.14.1, 0.29.1
#### 4.8.1 Data Partitioning Strategy
The classifier test consists of 1,025 patches from 188 CoralNet images.
#### 4.8.2 Verification of YOLOv8 Model
On the images boxed by two researchers, the boxes of each researcher counted for half.
#### 4.8.3 Validation of ResNet50 Classification Model
In the cascade, a coral patch that the filter labels OTHERS counts as a wrong answer, and the OTHERS class itself is not part of the average. Accuracy is the share of all patches, including OTHERS, that received their correct class.
### Chapter 5
#### Heading numbers
5.3 Model Training and Performance Result
5.3.1 Detector Training
5.3.2 Classifier Training
5.4 Data Testing of the Trained Models
5.4.1 Detector Test
5.4.2 Classifier Test
5.4.3 Complete Pipeline on the Validation Images
#### 5.2 Application Output Verification
The deployed web application held all 1,796 survey images and the 41,798 detections that the pipeline made in them, of which 36,284 were classified as coral colonies, and the station totals equaled the sum of the image counts at each of the six stations.
#### 5.3.1 Detector Test (5.4.1 after renumbering)
Figure 15 shows the combined detector on two CoralNet validation images, one where it found most of the colonies boxed by the researchers and one where it missed more colonies and drew several boxes that matched no researcher's box. A box around real coral that the researcher outlined differently, for example as two colonies instead of one, also counts as unmatched.
