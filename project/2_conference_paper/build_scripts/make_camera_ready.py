"""Camera-ready ICCIDS 2027 paper (ID 2165): coral_ieee.tex (as submitted, untouched) -> coral_ieee_camera_ready.tex.
Every change sits in \\rev{...}: blue in the highlighted PDF, plain in the clean PDF. Only facts checked against the records."""
from pathlib import Path

import numpy as np
from PIL import Image

D = Path("writeup/docs/IEEE_Conference_Template")
t = (D / "coral_ieee.tex").read_bytes().decode("utf-8").replace("\r\n", "\n")


def r(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:90])
    t = t.replace(old, new)


# ---------------------------------------------------------------- Fig. 3 legend: "Annotator box, missed" -> "Researcher box, missed"
im = Image.open(D / "fig_detection_examples.jpg").convert("RGB")
a = np.asarray(im).copy()
H, W = a.shape[:2]
y0 = int(H * 0.945)
dark = (a[y0:].min(axis=2) < 140)


def words(x0, x1, gap):
    cols = np.where(dark[:, x0:x1].any(axis=0))[0] + x0
    cut = np.where(np.diff(cols) > gap)[0]
    s = [cols[0], *cols[cut + 1]]
    e = [*cols[cut], cols[-1]]
    return list(zip(s, e))


k = W / 2048
third = words(int(1108 * k), int(1520 * k), int(7 * k))      # Researcher | box, | found
fourth = words(int(1604 * k), int(2010 * k), int(7 * k))     # Annotator | box, | missed
print("legend words:", third, fourth)
assert len(third) == 3 and len(fourth) == 3
part1 = a[y0:, third[0][0]:third[1][1] + 1].copy()
part2 = a[y0:, third[1][1] + 1:third[2][0]].copy()
part3 = a[y0:, fourth[2][0]:fourth[2][1] + 1].copy()
new = np.concatenate([part1, part2, part3], axis=1)
x = fourth[0][0]
assert x + new.shape[1] <= W, (x, new.shape, W)
a[y0:, x:] = 255
a[y0:, x:x + new.shape[1]] = new
Image.fromarray(a).save(D / "fig_detection_examples_cr.jpg", quality=95, subsampling=0)
r("{fig_detection_examples.jpg}", "{fig_detection_examples_cr.jpg}")

# ---------------------------------------------------------------- the switch between the two PDFs
r("\\begin{document}\n", "% \\rev marks every camera-ready change: blue in the highlighted PDF, plain in the clean PDF.\n"
  "\\ifdefined\\HIGHLIGHT\\DeclareRobustCommand{\\rev}[1]{\\leavevmode{\\color{blue}#1}}\\else\\DeclareRobustCommand{\\rev}[1]{#1}\\fi\n\n\\begin{document}\n")

# ---------------------------------------------------------------- institutional emails (Rai, 2026-12-13)
r("ladrera.raiken@gmail.com", "\\rev{23101967@usc.edu.ph}")
r("hestiabird@gmail.com", "\\rev{21102926@usc.edu.ph}")

# ---------------------------------------------------------------- keywords (at most six)
r("coral bleaching, coral health classification, object detection, YOLOv8, ResNet50, Segment Anything Model, photo-quadrat images, reef monitoring",
  "\\rev{coral bleaching, coral health classification, object detection, YOLOv8, ResNet50, photo-quadrat images}")

# ---------------------------------------------------------------- R3.4 the role of CoralDAC
r("\\item An evaluation of both stages on held-out survey images, and CoralDAC, a web application that maps the classified colonies by survey station.",
  "\\item An evaluation of both stages on held-out survey images.\n"
  "\\item \\rev{CoralDAC, a web application that puts the pipeline into use. Its role is to "
  "turn the detected colonies into counts per survey station that reef managers can view on a map.}")

# ---------------------------------------------------------------- captions and table titles (R1.8)
r("\\caption{Overview of the two-stage pipeline.}",
  "\\caption{\\rev{Two-stage pipeline. Three YOLOv8m detectors are combined to localize the colonies, a ResNet50 filter removes the OTHERS "
  "patches, and a ResNet50 health classifier grades each remaining colony for the counts shown in CoralDAC.}}")
r("\\caption{Data Partitions Used in the Study}", "\\caption{\\rev{Number of Images and Patches in Each Data Partition}}")
r("\\caption{Detector Results on the CoralNet Images (\\%)}", "\\caption{\\rev{Detector Results on the 30 Validation and 30 Test Images (\\%)}}")
r("\\caption{The combined detector on two CoralNet validation images.}",
  "\\caption{\\rev{Boxes of the combined detector and of the researchers on two CoralNet validation images, one with most colonies found "
  "(left) and one with more missed colonies (right).}}")
r("\\caption{Confusion matrix of the cascade on the 1,025 test patches.}",
  "\\caption{\\rev{Confusion matrix of the complete cascade on the 1,025 test patches, with the four health classes and OTHERS.}}")
r("\\caption{The complete pipeline on a CoralNet validation image.}",
  "\\caption{\\rev{Output of the complete pipeline on a CoralNet validation image, with each detected colony boxed in the color of its "
  "predicted class.}}")
r("\\caption{Main screens of CoralDAC.}",
  "\\caption{\\rev{CoralDAC web application: (a) map of the six survey stations with the heatmap and (b) image page with the detected "
  "colonies boxed by health class.}}")

# ---------------------------------------------------------------- Materials and Methods: shorter sentences (R1.7) and how the boxes were made
r("Class labels were matched by name, polygon outlines were converted to boxes, boxes covering more than 85\\% of both sides of a picture were "
  "dropped, and the seven growth forms were merged into one class, coral. Duplicate pictures, including flipped and rotated copies, were "
  "grouped, and each group was assigned as a whole to the training, validation, or test split in an 80/10/10 ratio.",
  "\\rev{Class labels were matched by name, and polygon outlines were converted to boxes. Boxes covering more than 85\\% of both sides of a "
  "picture were dropped. The seven growth forms were then merged into one class, coral. Duplicate pictures, including flipped and rotated "
  "copies, were grouped. Each group was assigned as a whole to the training, validation, or test split in an 80/10/10 ratio.}")
r("Each image was assigned to one researcher, except for 10 test images that both researchers boxed independently, and marine biologists of "
  "the University of San Carlos reviewed the dataset.",
  "Each image was assigned to one researcher, except for 10 test images that both researchers boxed independently. \\rev{For 78 of the 210 "
  "images, including 20 validation and 8 test images, the researchers started from the boxes of a detector and corrected them.} Marine "
  "biologists of the University of San Carlos reviewed the dataset.")
r("YOLOv8m, pretrained on COCO, was trained at an input size of 1,280 pixels with AdamW (learning rate 0.001, weight decay 0.0005), a batch "
  "of 8 images with gradients accumulated to 64, up to 100 epochs with early stopping after 20 epochs without improvement, and the default "
  "Ultralytics augmentation with vertical flips.",
  "\\rev{YOLOv8m, pretrained on COCO, was trained at an input size of 1,280 pixels with AdamW (learning rate 0.001, weight decay 0.0005). Each "
  "batch held 8 images, and gradients were accumulated to 64. Training ran for up to 100 epochs and stopped early after 20 epochs without "
  "improvement. The default Ultralytics augmentation was used, with vertical flips added.}")
r("The patches were split by quadrat, with 20\\% of the quadrats of each station assigned to validation, and patches whose longer side "
  "measures less than 100 pixels or that were marked as unsure were left out.",
  "\\rev{The patches were split by quadrat, with 20\\% of the quadrats of each station assigned to validation. Five of the 848 quadrats have "
  "patches in both splits, taken from different images. Patches whose longer side measures less than 100 pixels, or that were marked as "
  "unsure, were left out.}")
r("Both models were trained with a cross-entropy loss weighted by inverse class frequency, AdamW (learning rate 0.0001, weight decay 0.0001), "
  "a batch of 32, flips, 90-degree rotations, small shifts and scaling, and brightness and contrast changes of up to 10\\%.",
  "\\rev{Both models were trained with a cross-entropy loss weighted by inverse class frequency, AdamW (learning rate 0.0001, weight decay "
  "0.0001), and a batch of 32. The augmentation consisted of flips, 90-degree rotations, small shifts and scaling, and brightness and contrast "
  "changes of up to 10\\%.}")
r("Training ran for up to 40 epochs with early stopping after 8 epochs without improvement, with the best epoch chosen by balanced accuracy "
  "for the filter and macro-F1 for the health classifier, and each model was trained with three seeds.",
  "\\rev{Training ran for up to 40 epochs with early stopping after 8 epochs without improvement. The best epoch was chosen by balanced "
  "accuracy for the filter and by macro-F1 for the health classifier. Each model was trained with three seeds.}")
r("To check that the two stages work together, the complete pipeline was also run on the 268 CoralNet validation images that hold labeled "
  "patches, and every detector box that overlapped a labeled patch with an IoU of at least 0.5 was cut like the training patches and "
  "classified.",
  "\\rev{To check that the two stages work together, the complete pipeline was also run on 268 CoralNet validation images that hold labeled "
  "patches. Every detector box that overlapped a labeled patch with an IoU of at least 0.5 was cut like the training patches and classified.}")

# ---------------------------------------------------------------- Results: agreement (R1.2) and missed colonies (R1.5)
r("The test results were close to the validation results, so the detector generalized to new survey images.",
  "The test results were close to the validation results. \\rev{On the 10 test images that both researchers boxed, 82.6\\% and 86.6\\% of one "
  "researcher's boxes were matched by a box of the other, depending on whose boxes served as the reference. Two people "
  "therefore also disagree on some colonies.}")
r("also counts as unmatched.\n",
  "also counts as unmatched.\n\n\\rev{On the 30 validation images, the combined detector found 491 of the 661 reference boxes. Its recall was "
  "69.2\\% for the smallest third of the boxes and 76.8\\% for the other two thirds. It was 72.4\\% for the third with the lowest contrast "
  "(the standard deviation of the lightness inside the box) and 76.8\\% for the third with the highest. Of the 170 missed boxes, 145 "
  "overlapped no detector box with an IoU of 0.25 or more, so most misses were not caused by a slightly misplaced box.}\n")

# ---------------------------------------------------------------- Results: per site (R3.2) and OTHERS (R1.6)
r("higher than that of any single seed (76.1\\% to 77.2\\%).",
  "higher than that of any single seed (76.1\\% to 77.2\\%). \\rev{By site, the validation macro-F1 was 78.7\\% in Harka Piloto (618 patches), "
  "76.2\\% in Coral Garden (299), 71.5\\% in Giant Clam (180), and 70.5\\% in Sapangan (148). The two lowest values come from the two "
  "sites with the fewest patches.}")
r("and the cascade labeled most of the rest as Living Coral or Dead Coral with Algae.",
  "and the cascade labeled most of the rest as Living Coral or Dead Coral with Algae. \\rev{This follows partly from the filter threshold, "
  "which was set to keep 95\\% of the coral patches. On the validation patches, a threshold that keeps 90\\% would catch 80.4\\% of the OTHERS "
  "patches instead of 67.5\\%, but the macro-F1 would drop from 78.4\\% to 76.8\\%. OTHERS is also a small and mixed class, with 896 of the "
  "7,599 training patches.}")
r("and Dead Coral with Algae was the class found least often.",
  "and Dead Coral with Algae was \\rev{the health class found least often, with 67.1\\% of its labeled patches}.")

# ---------------------------------------------------------------- Discussion and limitations (R1.1, R1.3, R1.5, R1.6, R3.2, R3.3)
r("It found about three quarters of the colonies and only 67.1\\% of the dead colonies covered by algae. A colony that the detector misses "
  "never receives a health label, so the pipeline is most likely to undercount Dead Coral with Algae.",
  "It found about three quarters of the colonies \\rev{and only 67.1\\% of the labeled patches of Dead Coral with Algae}. A colony that the "
  "detector misses never receives a health label, so the pipeline is most likely to undercount Dead Coral with Algae. \\rev{More boxed "
  "examples of small and algae-covered colonies are the most direct way to reduce these misses, and more OTHERS examples could help the "
  "filter without giving up coral patches.}")
r("The detector test rests on 30 images from one survey program, so its confidence interval is wide.",
  "The detector test rests on \\rev{only 30 images from one survey program. Its 95\\% confidence interval for recall spans almost 15 percentage "
  "points, and 8 of the images were boxed starting from detector boxes, which may favor the detector. A larger test set boxed without such "
  "boxes is needed for a firmer estimate.}")
r("The complete pipeline was measured on validation images whose patches also set the filter threshold and chose the best epochs, so that "
  "result is somewhat optimistic.",
  "The complete pipeline was measured on validation images whose patches also set the filter threshold and chose the best epochs. \\rev{The "
  "labels of 474 validation patches were also reviewed with the output of a model in view. The validation results are therefore optimistic, "
  "and the complete pipeline still has to be tested on independent images.}")
r("The images cover four sites and two survey months in 2024, so the results may not carry over to other reefs, cameras, or seasons, and the "
  "pipeline counts colonies by their boxes without measuring their area.",
  "The images cover four sites and two survey months in 2024, so the results may not carry over to other reefs, cameras, or seasons. \\rev{All "
  "four sites also contributed training images, so the results per site do not show how the pipeline performs on a new reef. The cascade was "
  "not compared with a single-stage detector that predicts the health class directly. Such a detector needs a health label for every colony "
  "in a whole image, while the labels of this study were given to single patches.} The pipeline \\rev{also} counts colonies by their boxes "
  "without measuring their area.")

# ---------------------------------------------------------------- Section VI (R3.4) and Conclusion
r("a web application that presents coral health on an interactive map of the six survey stations (Fig.~\\ref{fig:app}a).",
  "a web application that presents coral health on an interactive map of the six survey stations (Fig.~\\ref{fig:app}a). \\rev{It shows how the "
  "output of the pipeline can be used in monitoring and does not affect the accuracy reported above.}")
r("Future work should add boxed images from the target reefs, especially of algae-covered dead colonies,",
  "Future work should \\rev{test the complete pipeline on independent images and on reefs outside the training sites, compare it with a "
  "single-stage detector,} add boxed images from the target reefs, especially of \\rev{small and} algae-covered dead colonies,")

# ---------------------------------------------------------------- 10 pipeline validation images are also detector training images
r("Throughout the study, the data were divided by whole images or by whole quadrats, so that no image contributed to both the training and the "
  "evaluation of a model.",
  "\\rev{The data of each stage were divided by whole images or by whole quadrats, so that no image contributed to both the training and the "
  "evaluation of the same stage.}")
r("was cut like the training patches and classified.}",
  "was cut like the training patches and classified. Ten of these images were also training images of the detector, so the result was "
  "computed with and without them.}")
r("so the boxes of the detector did not reduce the quality of the classification.",
  "so the boxes of the detector did not reduce the quality of the classification. \\rev{Without the 10 images on which the detector was "
  "trained, the pipeline found 75.2\\% of the patches with the same macro-F1 of 80.1\\%.}")

# ---------------------------------------------------------------- space for the changes: sentences that repeat another part are cut
r("Most classification errors fell between neighboring health states, and the filter caught only about half of the patches that were not a "
  "gradable hard coral colony, so the cascade gave most of the rest a health class. Compared with earlier studies, the detector reached a "
  "higher precision and recall than the single-class detector of Ouassine et al.\\ \\cite{ouassine2024}, and the cascade reached a higher "
  "accuracy than the three-class model of Vyshnav et al.\\ \\cite{vyshnav2024}. These studies used other images and data splits, so the "
  "comparison places the results among earlier work but does not show that one method is better than the other.",
  "\\rev{The earlier studies \\cite{ouassine2024,vyshnav2024} used other images and data splits, so the comparison places the results among "
  "earlier work but does not show that one method is better than another.}")
r(" Once a colony is found, the cascade labels its health correctly in most cases, and the boxes of the detector did not lower the quality of "
  "the classification, since the complete pipeline reached almost the same macro-F1 as the cascade on the stored patches of the same colonies.",
  " \\rev{Once a colony is found, the cascade labels its health correctly in most cases.}")
r(" Every page displayed correctly in the light and dark themes and on a screen 390 pixels wide.", "")
r(", and Fig.~\\ref{fig:x}", "") if "fig:x" in t else None
r("\\IEEEtriggeratref{21}\n", "")

r("width=0.85\\columnwidth]{fig_confusion", "width=0.74\\columnwidth]{fig_confusion")
assert t.count("height=4.05cm") == 2
t = t.replace("height=4.05cm", "height=3.6cm")
r("The detector is the weaker of the two stages, and the station counts of CoralDAC matched the pipeline output. The pipeline is best used",
  "\\rev{The detector is the weaker of the two stages.} The pipeline is best used")
r(" Uploading an image, assigning it to a station, and deleting it worked as intended, and the application refused an image that was already "
  "part of the survey, so survey images cannot be counted twice.",
  " \\rev{Uploading, assigning, and deleting an image worked as intended, and an image that was already part of the survey was refused.}")

# ================================================================ R2, R3.1 (Rai: proceed with the best direction, 2026-12-13)
# R3.1 how the test labels were made (marine biologists reviewed all the work: Rai, 2026-12-13)
r(" and were labeled without any model output being seen.",
  " and were labeled without any model output being seen. \\rev{For 390 of them, the two researchers labeled every patch separately and then "
  "compared their answers. They had differed on 141 of the 391 patches first labeled this way, and the label of one researcher was kept "
  "after the comparison. The other 635 were divided between the researchers and have one label each. Marine biologists reviewed the labels.}")
r("The images cover four sites and two survey months",
  "\\rev{Most test patches carry the label of one researcher, so labels from several independent annotators are also needed.} The images cover "
  "four sites and two survey months")
# R2 metrics
r("The detector was evaluated with recall, precision, F1-score, and mAP50, and its main measure was recall, since a colony that the detector "
  "misses can never receive a health label. The cascade was evaluated with macro-F1 over the four health classes \\cite{sokolova2009} and with "
  "accuracy over all five classes.",
  "\\rev{Recall is the share of the reference boxes that were found, precision is the share of the detected boxes that were correct, and the "
  "F1-score is their harmonic mean. The mAP50 is the area under the precision-recall curve at an IoU of 0.5, and the stricter mAP50-95 "
  "averages this area over IoU values from 0.5 to 0.95.} The main measure \\rev{of the detector} was recall, since a colony that the detector "
  "misses can never receive a health label. The cascade was evaluated with macro-F1, \\rev{the mean of the F1-scores of} the four health "
  "classes \\cite{sokolova2009}, and with accuracy over all five classes.")
r("to 74.3\\% at about the same precision.",
  "to 74.3\\% at about the same precision. \\rev{The mAP50-95 rose from between 45.1\\% and 46.9\\% to 48.9\\%.}")
# ================================================================ R1.4 (Rai: proceed, 2026-12-13)
# R1.4 the two comparisons
r("\\subsection{Complete Pipeline}",
  "\\subsection{\\rev{Effect of the Tinted Copies and the Grayscale Background}}\n"
  "\\rev{Both treatments were compared on validation data with earlier versions of the models, so the values below differ from the final "
  "results. With YOLOv8s detectors trained only on the Roboflow pictures, adding the tinted copies raised the mean recall of three seeds on 10 "
  "CoralNet images from 38.0\\% to 46.6\\% and the F1-score from 44.7\\% to 49.2\\%, while the precision fell from 56.0\\% to 52.7\\%. For the "
  "cascade, the health classifiers with the grayscale background reached a macro-F1 of 78.3\\% on the 1,245 validation patches, against 79.1\\% "
  "in full color. The 95\\% CI of the difference was [-2.5, 1.0] percentage points, so the grayscale background showed no measurable gain or "
  "loss. It was kept as a design choice that removes the color of the background.}\n\n"
  "\\subsection{Complete Pipeline}")
r("is converted to grayscale, so that the health classifier judges the colony rather than the color of the water or nearby algae.",
  "is converted to grayscale, \\rev{which removes the color of the water and nearby algae around the colony}.")
# space
r(" On the validation images, combining", " On the validation images, combining")
r("Fig.~\\ref{fig:detex} shows the combined detector on two validation images, one where it found most of the boxed colonies and one where it "
  "missed more colonies and drew boxes that matched no reference box. A box around real coral",
  "\\rev{Fig.~\\ref{fig:detex} shows the combined detector on two validation images.} A box around real coral")
r(" Automated point annotation now matches human analysts at the level of whole sites \\cite{gonzalezrivero2020}, but it estimates the cover of "
  "benthic categories and does not locate individual colonies or grade the health of each one.",
  " \\rev{Automated point annotation matches human analysts at the level of whole sites \\cite{gonzalezrivero2020}, but it does not locate or "
  "grade individual colonies.}")
r(" A station page lists its images with their counts, and an image page shows the photograph with each detected colony boxed in the color of its "
  "health class, together with the patch and health class of each colony (Fig.~\\ref{fig:app}b). Signed-in users can upload JPEG and PNG images, "
  "give their location through the GPS data of the photograph, a chosen station, or coordinates, and have them analyzed by the same pipeline on a "
  "GPU model server.",
  " \\rev{An image page shows each detected colony boxed in the color of its health class (Fig.~\\ref{fig:app}b). Signed-in users can upload "
  "images, give their location, and have them analyzed by the same pipeline on a GPU model server.}")

# Fig. 5 (pipeline output on one image) out: the CoralDAC image page shows the same kind of output
i = t.index("\\begin{figure}[!b]\n\\centering\n\\includegraphics[width=0.66\\columnwidth]{fig_pipeline_example")
j = t.index("\\end{figure}\n", i) + len("\\end{figure}\n")
t = t[:i] + t[j:].lstrip("\n")
r(" Fig.~\\ref{fig:pipe} shows its output on a validation image.", "")
# Related Work: one sentence shorter, one reference less; ResNet is now cited where the models are described
r("ImageNet-pretrained ResNets \\cite{he2016} reached high accuracy on coral texture datasets \\cite{gomezrios2019}, and later studies separated "
  "healthy from bleached coral with modified ResNet and multi-local networks \\cite{anwarul2025,wang2024}.",
  "\\rev{Other studies separated healthy from bleached coral with modified ResNet and multi-local networks \\cite{anwarul2025,wang2024}.}")
r("Two ResNet50 models pretrained on ImageNet were trained,", "Two ResNet50 models \\rev{\\cite{he2016}} pretrained on ImageNet were trained,")


def take(key):
    global t
    i = t.index("\\bibitem{" + key + "}")
    e = [x for x in (t.find("\\bibitem{", i + 5), t.find("\\end{thebibliography}", i)) if x > 0]
    block = t[i:min(e)]
    t = t.replace(block, "")
    return block


take("gomezrios2019")
he = take("he2016")
r("\\bibitem{everingham2015}", he + "\\bibitem{everingham2015}")

# ================================================================ held for Rai's decision: R1.3 and R3.3 text taken out again (2026-12-13)
r(" The validation results are therefore optimistic, and the complete pipeline still has to be tested on independent images.}",
  " The validation results are therefore optimistic.}")
r("Future work should \\rev{test the complete pipeline on independent images and on reefs outside the training sites, compare it with a "
  "single-stage detector,} add", "Future work should \\rev{test the pipeline on reefs outside the training sites, compare it with a single-stage "
  "detector,} add")

# ---------------------------------------------------------------- III-C: where the patches come from, no history (Rai, 2026-12-13)
r("The detector was run on the CoralNet images, and each detected box was enlarged",
  "\\rev{Colony patches were collected from detector boxes and from boxes the researchers drew. Each box} was enlarged")

# ================================================================ R1.3 (Rai: proceed, 2026-12-13; result V2-0499)
r("The pipeline took a median of 2.1 seconds per image on an NVIDIA L4 GPU.",
  "The pipeline took a median of 2.1 seconds per image on an NVIDIA L4 GPU.\n\n"
  "\\rev{The complete pipeline was also run on the 188 test images, which are independent of the images used for training and validation. It "
  "found 757 of the 1,025 labeled patches (73.9\\%), including the OTHERS patches, and classified them with a macro-F1 of 81.9\\% (95\\% CI "
  "[79.0\\%, 84.6\\%]). When the colonies that were not found are counted as errors, the pipeline gave the correct health label to 61.7\\% of "
  "the labeled colonies on average across the four health classes. These results are close to those on the validation images. On the 20 test "
  "images in which the researchers boxed every colony, the pipeline found 71.0\\% of the labeled patches and gave the correct health label to "
  "53.8\\% of the colonies on average. Missed colonies, rather than wrong health labels, remain the main limit of the pipeline.}")
r("The complete pipeline was measured on validation images whose patches also set the filter threshold and chose the best epochs.",
  "\\rev{The validation images of the complete pipeline also provided the patches that set the filter threshold and chose the best epochs.}")

# ---------------------------------------------------------------- cuts (proposed to Rai)
r("\\rev{The earlier studies \\cite{ouassine2024,vyshnav2024} used other images and data splits, so the comparison places the results among "
  "earlier work but does not show that one method is better than another.}\n\n", "")
r("while the cascade separated four health classes and the OTHERS class.",
  "while the cascade separated four health classes and the OTHERS class, \\rev{although the two studies used different images}.")
r(" The heatmap shows one quantity at a time, by default the share of detected colonies that are partially bleached, dead, or dead with algae, "
  "either per quadrat or as a station total.",
  " \\rev{By default, the heatmap shows the share of detected colonies that are partially bleached, dead, or dead with algae.}")
r("width=0.74\\columnwidth]{fig_confusion", "width=0.66\\columnwidth]{fig_confusion")
r("height=3.6cm]{fig_coraldac_map", "height=3.3cm]{fig_coraldac_map")
r("height=3.6cm]{fig_coraldac_image", "height=3.3cm]{fig_coraldac_image")

r("On the validation patches, the three filters reached a balanced accuracy between 81.6\\% and 83.2\\%, and the three health classifiers a "
  "macro-F1 between 81.2\\% and 82.1\\%. The final setup reached a macro-F1 of 78.4\\% on the complete cascade,",
  "\\rev{On the validation patches, the complete cascade reached a macro-F1 of 78.4\\%,}")
r("The detector is the weaker stage. It found about three quarters of the colonies \\rev{and only 67.1\\% of the labeled patches of Dead Coral "
  "with Algae}.", "\\rev{The detector is the weaker stage, and it found Dead Coral with Algae least often.}")
r(" (the standard deviation of the lightness inside the box)", " in lightness")
r(" \\rev{Uploading, assigning, and deleting an image worked as intended, and an image that was already part of the survey was refused.}", "")
r(" \\rev{The detector is the weaker of the two stages.}", "")

# Fig. 4 redrawn with larger text, same values (Rai, 2026-12-13; ops/work/make_fig4_cr.py), printed at its own size
r("\\includegraphics[width=0.66\\columnwidth]{fig_confusion.png}", "\\includegraphics{fig_confusion_cr.pdf}")

(D / "coral_ieee_camera_ready.tex").write_bytes(t.encode("utf-8"))
print("written", t.count("\\rev{"), "marked changes")
