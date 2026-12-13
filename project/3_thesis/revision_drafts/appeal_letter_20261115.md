# APPEAL LETTER

November 15, 2026

Thesis Proposal Committee

Department of Computer, Information Sciences and Mathematics

University of San Carlos

Dear Panelists,

Greetings! We hope this message finds you well.

We respectfully seek your approval for proposed revisions to the methodology and scope of our thesis, Coral Bleaching Detection and Localization in Reef Systems Using YOLOv8 Object Detection and ResNet50 Convolutional Neural Network.

During the implementation of our initial models, we encountered results far below what the proposal anticipated, and the main causes lay in the proposed methods themselves rather than in how they were carried out. The YOLOv8 detector, trained as proposed on photographs that differ from our reef images, found only about 17 of every 100 coral colonies in the CoralNet quadrat photographs, and every later step of the pipeline depends on what the detector finds. After we carried the proposed methodology through to a complete, tested pipeline, we tried to strengthen it within the proposed design. We fine-tuned the detector on a second dataset of quadrat photographs, added a filter model to set aside patches that are not gradable coral, and tested other training settings. None of these brought the results to a usable level. On reef photographs that the models had never seen, the health classifier reached a macro-F1 of 57.3%, and the complete pipeline correctly found and kept only 11% of the coral colonies.

Because of this, we decided to revise the methodology and rebuild the pipeline instead of tuning the proposed one further. The problems came from the choice of training data for the detector, the missing checks on the detector, and the design of the classifier, and counts built on the proposed detector would have made the planned heatmap misleading for reef managers. In the revised pipeline, three YOLOv8m detectors trained on quadrat photographs like ours, including CoralNet photographs boxed by the researchers, were combined into one detector. A cascade of two ResNet50 models then classified each detected colony. The first model set aside every patch that was not a gradable hard coral colony. The Segment Anything Model 2.1 (SAM 2.1) then outlined each remaining colony and its background was converted to grayscale, and the second model classified the colony as Living Coral (LC), Partially Bleached (PB), Dead Coral (DC), or Dead Coral with Algae (DCA). The health labels were made by the researchers on the new detector's crops and reviewed by marine biologists. The detector and filter thresholds were set on validation data, and both stages were tested on CoralNet photographs that were never used for training. The challenges we encountered are specifically:

**The detector was trained on the wrong kind of images.** The proposal trained YOLOv8 only on the XD38M dataset, which consists of photographs taken by free divers at an angle, already resized and stretched to 640 x 640 pixels. Our CoralNet images are top-down photographs of a quadrat frame at 5,184 x 3,888 pixels. The model trained on XD38M scored well on XD38M but poorly on quadrat photographs, with a mAP@0.5 of 19.5%. Fine-tuning it on a quadrat dataset raised that score to 57.4%. On the CoralNet test images, however, it found only 301 of the 1,727 colonies that the researchers had boxed (recall 17.4%), 1,058 of its 1,359 boxes matched no colony (precision 22.1%), and its mAP@0.5 was 6.5%. Its boxes were also larger than the colonies, which shows that it often drew one box around several neighboring colonies.

| Detector | Tested on | Precision | Recall | mAP@0.5 |
|---|---|---|---|---|
| Base model (XD38M only) | XD38M validation set | 75.0% | 67.7% | 73.5% |
| Base model (XD38M only) | Coral quadrat validation set | 37.7% | 22.7% | 19.5% |
| Fine-tuned on a coral quadrat dataset | Coral quadrat validation set | 62.1% | 49.9% | 57.4% |
| Fine-tuned on a coral quadrat dataset | CoralNet test images | 22.1% | 17.4% | 6.5% |

**The proposal had no way to test the detector on our own reef images.** The proposal checked YOLOv8 only on the XD38M test split and planned to report detection scores on the CoralNet images. The CoralNet images, however, come without colony boxes, so those scores could not be computed as planned. The detector therefore had to be chosen without any CoralNet reference, and its weakness only became visible after the researchers boxed test images by hand.

**The four-class classifier had no option for "not a coral colony".** The proposed ResNet50 ended in four health classes (LC, PB, DC, DCA), which assumes that every detected box shows one gradable coral colony. In the final classification dataset, 1,090 of the 8,844 labeled patches (12.3%) were OTHERS, such as sand, rubble, soft coral, measuring tape, several colonies in one box, or coral too blurred to grade. A four-class model would have been forced to give a health class to every one of them, so a separate filter model was added in front of the health classifier.

**The proposed data split and augmentation would have made the scores misleading.** Two choices in the proposal caused this.

- The proposal split the patches 80/20 at random, stratified by class. Crops cut from the same photograph would then have appeared in both the training and the validation set, and the scores would have looked better than they are. The patches were therefore split by quadrat, so that all patches of one quadrat stay in the same set.
- The proposal applied augmentation to the CoralNet images before detection and annotation, including hue, saturation, and color-channel shifts. Bleaching is recognized by color, so these shifts can change the very signal that the classifier has to judge. Augmentation was moved into model training, and hue and saturation were left unchanged.

**The colors around a colony could mislead the health classifier.** The proposed classifier judged each patch as a whole, including the water and the rock around the colony. Green algae on nearby rock and the blue-green water tint carry strong colors, while the health of a colony is judged mainly from its own color. In the revised pipeline, SAM 2.1 outlines each colony inside its detector box and the background is converted to grayscale, so the classifier judges the colony itself while the shape and texture of the surroundings stay visible.

**The resulting counts could not support the planned heatmap and web map.** The heatmap was meant to show how many colonies of each health class were found at each station. The proposed pipeline kept only 11% of the boxed colonies, and many of its boxes covered more than one colony. Counts from that pipeline would have reflected what the detector missed more than the actual health of the reef, and a heatmap built from them would have misled the reef managers it is meant to help.

## Old Models Performance

Tests on CoralNet images held out from training, with the methodology as proposed and the adjustments described above.

| Model | What it does | Precision | Recall | mAP@0.5 |
|---|---|---|---|---|
| YOLOv8s detector (XD38M, fine-tuned on a coral quadrat dataset) | Finds coral colonies in a quadrat photograph | 22.1% | 17.4% | 6.5% |

| Model | What it does | Accuracy | Macro-F1 |
|---|---|---|---|
| ResNet50 filter (added during implementation) | Separates gradable coral colonies from everything else | 72.7% | 72.7% |
| ResNet50 health classifier | Classifies a coral colony as LC, PB, DC, or DCA | 56.3% | 57.3% |
| ResNet50 cascade (filter, then health classifier) | Gives each patch one of five labels (LC, PB, DC, DCA, OTHERS) | 58.7% | 49.3% |

## New Models Performance

Tests of the revised methodology on CoralNet photographs that were never used for training. The detector was tested on 30 photographs boxed by the researchers, and the filter and the health classifier were tested together on 1,025 labeled patches from 188 photographs.

| Model | What it does | Precision | Recall | F1 | AP50 |
|---|---|---|---|---|---|
| YOLOv8m detector, three models combined | Finds coral colonies in a quadrat photograph | 68.4% | 73.9% | 71.0% | 73.3% |

| Model | What it does | Accuracy | Main result |
|---|---|---|---|
| ResNet50 filter (three models averaged over eight views) | Keeps gradable coral colonies and sets aside everything else (OTHERS) | 91.0% | Kept 95.8% of the coral patches and set aside 52.2% of the OTHERS patches |
| ResNet50 cascade (filter, SAM 2.1 with grayscale background, then health classifier) | Gives each patch one of five labels and classifies the coral as LC, PB, DC, or DCA | 80.1% | Macro-F1 of 82.4% (95% CI [80.0%, 84.7%]) over the four health classes, with a macro-precision of 81.2% and a macro-recall of 84.4% |

The complete pipeline was also run on the 268 validation photographs. It found 75.7% of the 1,199 labeled colonies and classified the found colonies with a macro-F1 of 80.1%. When the colonies that were not found are counted as errors, it gave the correct health label to 63.4% of the labeled colonies on average across the four health classes. The detector reached a higher precision and recall than the 59.9% and 48.6% that Ouassine et al. (2024) reported for a single-class coral detector. The cascade reached a higher accuracy than the 77.6% that Vyshnav et al. (2024) reported for three health classes, although both studies used other images.

Given these considerations, we propose the following changes:

**Objectives:** Update the general objective and the third specific objective to include SAM 2.1, which outlines each colony before health classification.

**Scope and Limitations:** Replace the XD38M-trained YOLOv8 detector and the single four-class ResNet50 classifier with:

- A YOLOv8m detector for one class, coral, trained on the Roboflow Coral Quadrat 2 and Coral Quadrat MD datasets, one CoralNet-tinted copy of each of their training pictures, and 150 CoralNet photographs boxed by the researchers, with three trained models combined into one detector.

[Figure as in the current letter]

- A two-step ResNet50 cascade. A filter separates gradable hard coral colonies from everything else, SAM 2.1 outlines each remaining colony and converts its background to grayscale, and the health classifier assigns LC, PB, DC, or DCA. Each step averages three trained models over eight rotated and mirrored versions of every patch.
- CoralNet photographs square-cropped to the central quadrat area and kept in their original colors.

[Figure as in the current letter]

- Hard corals only. Soft corals cannot be classified with the health classes of the study (LC, PB, DC, DCA), so they are never boxed on the CoralNet photographs and any patch showing soft coral is labeled OTHERS. Mushroom corals are excluded.

**Technical Background:** Update to replace the proposed methods with the new ones. Remove the XD38M dataset, the augmentation pipeline applied before detection, and the duplicate-patch removal tool. Add photo-quadrats, transects, and stations, Intersection over Union, the two-stage pipeline, transfer learning, YOLOv8m, SAM 2.1, early stopping, and model ensembles that average several trained models and rotated and mirrored versions of each patch.

**Methodology:** Update diagrams, tables, and texts to reflect the new methods. This covers the new conceptual framework figure and the preparation of the detector data, with label cleaning, duplicate removal, and an 80/10/10 split by duplicate group into 223, 28, and 28 pictures. It also covers the CoralNet-tinted training copies, the 210 CoralNet photographs boxed by the researchers for training (150), validation (30), and testing (30), and the health labeling reviewed by marine biologists. Finally, it covers the split of the 8,844 labeled patches by quadrat into 7,599 training and 1,245 validation patches, the SAM 2.1 grayscale background, the filter threshold set on validation data, the per-station counts behind the heatmap, and the CoralDAC web application.

Thank you very much!
