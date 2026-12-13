# APPEAL LETTER

November 15, 2026

Thesis Proposal Committee

Department of Computer, Information Sciences and Mathematics

University of San Carlos

Thru: [Name of the Committee Chair], Committee Chair

Dear Panelists,

Greetings! We hope this message finds you well.

We respectfully seek your approval for proposed revisions to the methodology and scope of our thesis entitled "Coral Bleaching Detection and Localization in Reef Systems Using YOLOv8 Object Detection and ResNet50 Convolutional Neural Network."

During the implementation of our proposed methodology, we encountered several limitations that affected the reliability of our results. The YOLOv8 detector, trained as proposed on the XD38M dataset, did not carry over to our CoralNet photo-quadrat images, since XD38M consists of angled diver photographs and web images that differ from top-down quadrat photographs. The proposal also had no way to test the detector on our own reef images, since the CoralNet images come without colony boxes. In addition, the four-class health classifier had no option for detections that are not a coral colony, and the planned random split of patches and color augmentation before detection would have made the results look better than they are.

To address these issues, we revised the methodology and rebuilt the pipeline. The detector was trained on public quadrat photographs similar to ours and on CoralNet images boxed by the researchers. A filter set aside detections that are not gradable hard coral colonies. The Segment Anything Model 2.1 (SAM 2.1) then outlined each remaining colony and converted its background to grayscale before the health classifier assigned it to Living Coral, Partially Bleached, Dead Coral, or Dead Coral with Algae. The data were split by image and by quadrat, the labels were reviewed by marine biologists, and both stages were evaluated on CoralNet images held out from training. With these changes, the revised pipeline performed considerably better on our reef images than the proposed one.

Given these considerations, we propose the following changes:

- Objectives. Include SAM 2.1 in the general objective and in the objective on the health classifier.
- Scope and Limitations. Replace the XD38M-trained detector and the single four-class classifier with a detector trained on quadrat datasets and boxed CoralNet images, followed by a filter, SAM 2.1 with a grayscale background, and the health classifier. Limit the study to hard corals.
- Technical Background. Replace the unused methods with the ones adopted in the revised pipeline.
- Methodology. Update the diagrams, tables, and texts to reflect the revised data preparation, models, and evaluation.

Thank you very much!

Respectfully,

Ladrera, Raiken Lee D., Researcher/Proponent

Tibon, Hestia Meizi L., Researcher/Proponent

Endorsed by:

[Name of the Thesis Adviser], Thesis Adviser

Approved by:

[Name], Chair

[Name], Member

[Name], Member
