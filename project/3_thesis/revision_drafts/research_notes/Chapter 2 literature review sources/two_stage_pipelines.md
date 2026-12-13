# Two-stage "detect then classify" pipelines, reject classes, ensembles and rotation/flip TTA

Research date: 2026-11-06. Verification level is given per item: VERIFIED = checked on a DOI, publisher, proceedings or arXiv page (or an authoritative index such as DBLP or ADS) in this session; PARTIAL = citation confirmed but numbers come from search snippets or secondary pages; UNVERIFIED = not confirmed in this session, do not cite until checked. Two publisher pages (MDPI, Wiley/IET) returned HTTP 403 to the fetch tool, so several numbers below come from search-engine extracts of those pages and are marked PARTIAL.

## (1) Why detect-then-classify works, and when it beats whole-image classification or a single multi-class detector

### Takeaway
The strongest direct evidence comes from camera-trap work. Classifying detector crops rather than whole images gives a large gain, about +25% macro-F1 in Gadot et al. 2024 (PARTIAL), and generalises better to new locations because the crop removes most background pixels (Beery et al. 2019; Norouzzadeh et al. 2021). I found no ecological paper that runs a controlled head-to-head of "one multi-class detector" against "one-class detector + crop classifier" on the same data. The thesis should say so plainly rather than claim the cascade is proven superior.

### Cited Findings
- Beery, Morris & Yang (2019), "Efficient Pipeline for Camera Trap Image Review", arXiv:1907.06772, a workshop paper from the Data Mining and AI for Conservation Workshop at KDD 2019 (a PREPRINT/workshop paper, not peer-reviewed in a journal). The paper says species classifiers perform poorly in new regions because of background changes and unseen species, and it proposes "a pipeline that takes advantage of a pre-trained general animal detector" plus a smaller labelled set to train a classifier for the new region. This is the MegaDetector paper. VERIFIED — [arXiv](https://arxiv.org/abs/1907.06772)
- Norouzzadeh et al. (2021), "A deep active learning system for species identification and counting in camera trap images", *Methods in Ecology and Evolution* 12(1):150–161, DOI 10.1111/2041-210X.13504 (online 20 Nov 2020). The pipeline uses object detection and transfer learning to reduce overfitting to camera locations, and the classifiers run on cropped regions around the animals. It matched state-of-the-art accuracy on 3.2 million images with about 14,100 manual labels (more than 99.5% less labelling). VERIFIED (citation); numbers PARTIAL — [Caltech record](https://authors.library.caltech.edu/106086); [arXiv 1910.09716](https://arxiv.org/abs/1910.09716v1)
- The same paper ran full-image classification as a baseline and reports that crops "produce significantly better results" than full images, probably because cropping removes background pixels. PARTIAL — [arXiv PDF](https://arxiv.org/pdf/1910.09716)
- Gadot et al. (2024), "To crop or not to crop: Comparing whole-image and cropped classification on a large dataset of camera trap images", *IET Computer Vision* 18(8), DOI 10.1049/cvi2.12318. Adding a detection stage to an image-classification pipeline gives about a 25% macro-average F1 improvement on a large, long-tailed dataset, and this held on public datasets. This is the most direct "crop vs whole image" comparison found. PARTIAL (the publisher page returned 403; the figure comes from the abstract via search) — [Wiley/IET](https://ietresearch.onlinelibrary.wiley.com/doi/full/10.1049/cvi2.12318); [ACM DL record](https://dl.acm.org/doi/10.1049/cvi2.12318)
- A known caveat: crops can be mislabelled when MegaDetector finds a second, background animal in an image labelled with one species. This matters when image-level labels are pushed down to crops. PARTIAL — [arXiv 2410.12769](https://arxiv.org/pdf/2410.12769)
- A hybrid design: one study classifies detector crops when MegaDetector finds an animal and adds a full-image classifier for images MegaDetector calls empty, which substantially improves classification of the images it would otherwise miss. PARTIAL — [arXiv 2410.12769](https://arxiv.org/html/2410.12769v1) (PREPRINT)

### Inferences
- The thesis can claim two mechanisms with evidence. (a) Cropping removes background and context, which cuts location- and background-driven errors (Beery 2019; Norouzzadeh 2021). (b) A crop-level classifier sees the object at higher effective resolution, which helps fine-grained distinctions (Gadot 2024; Norouzzadeh 2021). Both carry over to coral health grading, where the cues are colony-level colour and texture.
- A practical reason fitting this thesis: the detector can be trained on the large public box datasets (one class `coral`), while health labels exist only per colony, from the biologists. A cascade separates what each label source can supervise. This is the same logic as Beery 2019 (a general detector, then a small region-specific classifier labelled per crop). This is an inference; no source states it for coral.
- The cascade's known cost is error propagation: a colony the detector misses cannot be classified. This is the counterpart of the caveats above. [ASSUMPTION; standard reasoning, no specific source retrieved]

### Gaps
- No controlled ecological comparison of "multi-class detector" vs "single-class detector + crop classifier" on the same data was found in this session.
- The Gadot et al. author list, page numbers and licence could not be read (403). Check them on the Wiley page before citing.

## (2) Ecological and environmental examples of detect-then-classify

### Takeaway
Good citable analogues exist for camera traps (MegaDetector-based pipelines) and underwater fish (Knausgård et al., YOLO detector, then an SE-ResNet-style classifier on each fish). One coral-specific YOLOv8 then ResNet50 health paper appears in PubMed, but its details could not be verified in this session.

### Cited Findings
- **Fish (best marine analogue).** Knausgård et al., "Temperate fish detection and classification: a deep learning based approach", *Applied Intelligence* 52, 6988–7001 (published 2021, volume dated 2022); arXiv:2005.07518. A two-step method on unfiltered images: (1) YOLO finds each fish regardless of species or sex; (2) a CNN with Squeeze-and-Excitation blocks classifies each detected fish. Both stages used transfer learning (detector from ImageNet, classifier pre-trained on Fish4Knowledge) and were fine-tuned on temperate species. Reported results: 99.27% classification accuracy on Fish4Knowledge; 83.68% (with augmentation) and 87.74% (without) on temperate species; detector mAP 86.96% (arXiv version); real time on a 25 FPS Full HD stream. PARTIAL (from the preprint and repository abstracts; the published version may differ) — [arXiv PDF](https://arxiv.org/pdf/2005.07518); [UiA repository](https://uia.brage.unit.no/uia-xmlui/handle/11250/2991805)
  - Note for the thesis: the temperate result was LOWER with augmentation (83.68%) than without (87.74%). Augmentation is not always helpful on small datasets.
- **Camera traps, MegaDetector as the first stage.** Fennell, Beirne & Burton (2022), "Use of object detection in camera trap image identification: assessing a method to rapidly and accurately classify human and animal detections for research and application in recreation ecology", *Global Ecology and Conservation* 35, e02104, DOI 10.1016/j.gecco.2022.e02104 (open access, DOAJ-listed). At a 0.90 confidence threshold, MegaDetector reached 99% precision / 95% recall for humans and 82% precision / 92% recall for animals, with roughly a 500% speed-up over manual classification. PARTIAL (from the abstract via search) — [DOAJ](https://doaj.org/article/0ace75670ca4470c9a9be18572c2b496); [bioRxiv preprint](https://www.biorxiv.org/content/10.1101/2022.01.14.476404.full.pdf)
- Leorna & Brinkman (2022), "Human vs. machine: Detecting wildlife in camera trap images", *Ecological Informatics* 72, 101876. Authors: Scott Leorna, Todd J. Brinkman. The venue is *Ecological Informatics*, NOT *Remote Sensing in Ecology and Conservation* as in the original brief. Its numbers were not retrieved; one citing paper says it reports accuracy at separating blank images from animal images. Citation VERIFIED via DBLP; content UNVERIFIED — [DBLP](https://dblp.uni-trier.de/pid/285/7982.html); [citing paper (Yarnell et al.)](https://irep.ntu.ac.uk/id/eprint/55257/1/2571598_Yarnell.pdf)
- Willi et al. (2019), "Identifying animal species in camera trap images using deep learning and citizen science", *Methods in Ecology and Evolution* 10:80–91, DOI 10.1111/2041-210X.13099. This is WHOLE-IMAGE classification, not a detector cascade. Use it only as background or as an "empty" class example (see section 3). Empty-image accuracy was 91.2–98.0% and species accuracy 88.7–92.7% across four Zooniverse datasets. PARTIAL — [record](https://zendy.io/title/10.1111/2041-210x.13099); [Methods blog](https://methodsblog.com/2019/02/28/citizen-science-deep-learning/)
- **Coral health (closest to this thesis, NOT VERIFIED).** A PubMed record (PMID 42269499), apparently titled "An integrated deep learning framework for automated coral health assessment using a custom-annotated database", reports a YOLOv8 then ResNet50 pipeline: YOLOv8 mAP@50 0.986, recall 0.938 (better than YOLOv4), and ResNet50 test accuracy 92.51%, F1 0.93 (better than VGG16, VGG19, EfficientNet). The PubMed page would not load (cookie wall), and an exact-title search found nothing. UNVERIFIED: do not cite until the journal, DOI and the crop hand-off are confirmed — [PubMed](https://pubmed.ncbi.nlm.nih.gov/42269499/)
- Coral-YOLO (*Sensors* 2025, DOI 10.3390/s25237284) is a SINGLE-stage detector with four health states (Healthy, Sub-healthy/partial bleaching, Bleached, Dead) plus forecasting (82.7% accuracy predicting future health). It is a useful contrast: the same task done with one multi-class detector. PARTIAL — [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12694129/); [DOI](https://doi.org/10.3390/s25237284). MDPI venue: check peer-review quality.

### Inferences
- Knausgård et al. is the closest structural match to this thesis: a single "object" detector (fish, any species), then a ResNet-family classifier on each detection, with transfer learning and a small target dataset. It is the best replacement for the off-topic examples.
- Coral-YOLO (single-stage, health classes in the detector) and the PubMed YOLOv8 → ResNet50 paper (two-stage) together show both designs in the coral literature. If the PubMed paper is verified, it is the most direct precedent.

### Gaps
- Plankton, seagrass, sea-urchin and benthic detect-then-classify examples were not searched (tool budget). Leads to follow up [ASSUMPTION, not checked]: plankton imaging pipelines (e.g., IFCB or UVP segmentation, then a CNN on each region of interest), and CoralNet's point-patch classification (Chen et al., "A New Deep Learning Engine for CoralNet", ICCV 2021 Workshops, which showed up in search: [CVF](https://openaccess.thecvf.com/content/ICCV2021W/OceanVision/papers/Chen_A_New_Deep_Learning_Engine_for_CoralNet_ICCVW_2021_paper.pdf)). CoralNet classifies patches around annotated points, so it is a "localise then classify a patch" analogue, not a detector cascade.
- Schneider et al. (camera-trap detection) was not verified in this session.

## (2b) Other domains (generality): verifying the existing citations

### Cited Findings
- **Jung & Rhee (2022), "Application of YOLO and ResNet in Heat Staking Process Inspection", *Sustainability* 14(23):15892, DOI 10.3390/su142315892 — EXISTS.** Authors Hail Jung and Jeongjin Rhee (Seoul National University of Science and Technology). YOLOv5 detects each heat-staking point on car door-trim images, and ResNet classifies each detected point as defective or not (Fig. 4 shows the combined YOLOv5 + ResNet network). This is a true detect-then-classify cascade. VERIFIED (citation, via the DOI redirect to MDPI and an institutional record); metrics not retrieved (MDPI 403) — [MDPI](https://mdpi.com/2071-1050/14/23/15892); [SeoulTech Pure](https://pure.seoultech.ac.kr/en/publications/application-of-yolo-and-resnet-in-heat-staking-process-inspection/); [RePEc](https://ideas.repec.org/a/gam/jsusta/v14y2022i23p15892-d987694.html). MDPI venue (the earlier chapter text called it Ferreira; it is NOT by Ferreira).
- **Elazab, Gab-Allah & Elmogy (2024), "A multi-class brain tumor grading system based on histopathological images using a hybrid YOLO and RESNET networks", *Scientific Reports* 14:4584, DOI 10.1038/s41598-024-54864-6 — EXISTS.** It uses YOLOv5 (not YOLOv8) with a ResNet50 backbone for localisation and features, and an XGBoost grader. So it is NOT a clean "YOLO crops → separate ResNet classifier" cascade. Describe it accurately or drop it. PARTIAL — [Nature PDF](https://www.nature.com/articles/s41598-024-54864-6.pdf); [DOAJ](https://doaj.org/article/aa951fea49804ce79344f8f8c30a3fb9)
- **Ferreira et al. 2024 (*Neural Computing and Applications*) and Ferreira et al. 2025 (*Evolving Systems*): NOT FOUND.** Two searches found no such papers (a Tony Ferreira at INESC TEC works on casting-part inspection, not these). UNVERIFIED: do not cite unless Rai supplies a DOI.

### Inferences
- Keep Jung & Rhee 2022 as the one "generality" example of an exact YOLO → ResNet cascade, flagged as an MDPI venue. Elazab 2024 is a weaker fit. The face-mask example was not checked.

## (3) Reject / "other" classes and cascades that filter detector false positives

### Takeaway
Camera-trap pipelines use a filtering stage as standard: an "empty" class or detector confidence threshold removes frames without animals before species classification (Willi 2019; Fennell 2022; Beery 2019). Precision and recall at a chosen threshold are reported as the operating point, which supports choosing the CORAL vs OTHERS threshold on validation. No retrieved source uses a classifier explicitly as a second-stage false-positive rejector for a detector in marine work.

### Cited Findings
- Willi et al. 2019 trained CNNs to separate species, humans/vehicles AND empty images, an explicit "nothing of interest" class (empty accuracy 91.2–98.0%). PARTIAL — [record](https://zendy.io/title/10.1111/2041-210x.13099)
- Fennell et al. 2022 use MegaDetector as a filter with a confidence threshold (0.90) and report precision/recall at that threshold. This is the threshold-as-operating-point practice. PARTIAL — [DOAJ](https://doaj.org/article/0ace75670ca4470c9a9be18572c2b496)
- Leorna & Brinkman 2022 is cited by later work for its blank-vs-animal accuracy (no numbers retrieved). PARTIAL — [citing paper](https://irep.ntu.ac.uk/id/eprint/55257/1/2571598_Yarnell.pdf)
- Dieleman et al. 2015 suggest the galaxy model can filter large image sets and route hard cases to experts. This is a related "triage/reject" argument. PARTIAL — [ADS](https://ui.adsabs.harvard.edu/abs/2015MNRAS.450.1441D/abstract)

### Inferences
- The thesis' OTHERS class is a learned reject class for detector outputs that are not one gradeable colony. The closest analogue is the camera-trap "empty/blank" class, applied at crop level rather than image level. This is an inference; frame it as an analogy.

### Gaps
- Open-set recognition / reject-option reviews (e.g., Geng et al. 2021 TPAMI "Recent advances in open set recognition: a survey"; Chow 1970 reject option) were NOT verified in this session. Mark them UNVERIFIED if used.
- No marine paper found that trains an explicit "not-a-target" classifier on detector false positives.

## (4) Ensembles of independently trained networks and rotation/flip test-time augmentation

### Takeaway
Averaging several independently trained networks is a well-established, simple way to improve accuracy and calibration (Lakshminarayanan et al. 2017). Rotation/flip TTA is justified when the imagery has no preferred orientation: galaxies (Dieleman et al. 2015) and microscopy (Moshkov et al. 2020) are the standard citations, and both match top-down quadrat photos. Shanmugam et al. 2021 give a needed caveat: plain averaging over augmentations can turn some correct predictions into wrong ones.

### Cited Findings
- Lakshminarayanan, Pritzel & Blundell (2017), "Simple and Scalable Predictive Uncertainty Estimation using Deep Ensembles", NIPS 2017 (NeurIPS) 30, pp. 6402–6413; arXiv:1612.01474. The method is a non-Bayesian ensemble of independently trained networks (random initialisation; optional proper scoring rule and adversarial training) that is simple, parallelisable, needs little tuning, and gives uncertainty estimates as good as or better than approximate Bayesian NNs. It was tested under dataset shift and on ImageNet. VERIFIED — [NeurIPS proceedings](https://proceedings.neurips.cc/paper/2017/hash/9ef2ed4b7fd2c810847ffa5fa85bce38-Abstract.html); [arXiv](https://ar5iv.arxiv.org/html/1612.01474)
- Dieleman, Willett & Dambre (2015), "Rotation-invariant convolutional neural networks for galaxy morphology prediction", *MNRAS* 450(2):1441–1459, DOI 10.1093/mnras/stv632; arXiv:1503.07077. The model builds translational and rotational symmetry into the CNN for Galaxy Zoo images (Kaggle Galaxy Challenge) and reproduces volunteer consensus with > 99% accuracy for most questions on high-agreement images. VERIFIED (citation, via ADS and arXiv); the 99% figure is PARTIAL — [ADS](https://ui.adsabs.harvard.edu/abs/2015MNRAS.450.1441D/abstract); [arXiv](https://arxiv.org/pdf/1503.07077). The claim that it won the Kaggle challenge (1st of 326) is from a secondary site: UNVERIFIED.
- Moshkov, Mathe, Kertesz-Farkas, Hollandi & Horvath (2020), "Test-time augmentation for deep learning-based cell segmentation on microscopy images", *Scientific Reports* 10:5068, DOI 10.1038/s41598-020-61808-3 (PMC7081314). TTA with simple rotations/flips and suitable merging improved U-Net and Mask R-CNN segmentation (e.g., DSB score 0.633 → 0.644). An Author Correction (DOI 10.1038/s41598-021-81801-8) fixed Fig. 4 and some supplementary tables. Cite both. PARTIAL — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC7081314); [Correction](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7854706/)
- Shanmugam, Blalock, Balakrishnan & Guttag (2021), "Better Aggregation in Test-Time Augmentation", ICCV 2021, pp. 1214–1223; arXiv:2011.11156. Simple averaging over augmentations is often suboptimal: TTA can turn many correct predictions into wrong ones even when overall accuracy rises. A learned aggregation does better. VERIFIED (CVF open access) — [CVF](https://openaccess.thecvf.com/content/ICCV2021/html/Shanmugam_Better_Aggregation_in_Test-Time_Augmentation_ICCV_2021_paper.html); [arXiv](https://arxiv.org/abs/2011.11156)

### Inferences
- The thesis's 8 views (4 rotations × mirror = the dihedral group D4) match the Dieleman/Moshkov rationale: top-down quadrat imagery, like galaxies and microscopy, has no canonical "up". Cite Shanmugam 2021 as the reason TTA and its averaging were checked on validation and not assumed to help.
- The 3-seed ensemble follows Lakshminarayanan et al. 2017 (independently initialised members, averaged probabilities). The thesis does not use their adversarial-training component, so say "following the ensembling part of".

### Gaps
- Dietterich (2000), "Ensemble methods in machine learning", Multiple Classifier Systems (LNCS 1857), pp. 1–15, was NOT checked in this session. UNVERIFIED (expected DOI 10.1007/3-540-45014-9_1; confirm on Springer).
- No paper found that tests rotation TTA specifically on benthic/coral quadrat patches. Not searched beyond the general sources above.

## Openly licensed pipeline figures (for reuse)

### Cited Findings
- Beery et al. 2019 (MegaDetector, arXiv:1907.06772) is under the arXiv non-exclusive distribution licence, NOT CC BY. Its figures cannot be reused without permission. VERIFIED — [arXiv](https://arxiv.org/abs/1907.06772)
- Jung & Rhee 2022 (MDPI *Sustainability*) Fig. 4 shows the YOLOv5 + ResNet network. MDPI articles are normally CC BY 4.0, but the licence on this article was not read (403). VALIDATE before reuse — [MDPI](https://mdpi.com/2071-1050/14/23/15892)
- Fennell et al. 2022 (*Global Ecology and Conservation*, open access, DOAJ) and Gadot et al. 2024 (*IET Computer Vision*, Wiley open access) are open access, but the exact licence and figure numbers were not read. VALIDATE — [DOAJ](https://doaj.org/article/0ace75670ca4470c9a9be18572c2b496); [Wiley](https://ietresearch.onlinelibrary.wiley.com/doi/full/10.1049/cvi2.12318)

### Gaps
- No figure with a confirmed CC BY licence and figure number was found in this session. The likeliest candidates are the Gadot 2024 pipeline figure and Jung & Rhee Fig. 4. Rai's own minimal Lucidchart diagram avoids the licence question entirely.
