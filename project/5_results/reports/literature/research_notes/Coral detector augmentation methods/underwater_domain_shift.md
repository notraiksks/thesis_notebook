# Underwater domain shift: colour augmentation, style transfer, domain randomization and domain adaptation for detection (large out-of-domain labelled set + small in-domain labelled set)

Scope note: web research only, 2026-11-02. Numbers below were read from the primary paper pages (arXiv / ar5iv / journal HTML) unless marked [snippet-level], meaning they come only from search-engine snippets or summaries and were not checked against the paper's full text. No study found matches the exact setting (single-class coral detector, YOLOv8, ~220 out-of-domain + ~150 in-domain labelled photos). Every effect size here comes from a proxy setting, so read them as direction-of-effect evidence, not as predictions for this project.

## 1. Physics-based underwater image-formation augmentation (attenuation/backscatter, water types, WaterGAN/UWCNN-style synthesis, colour-cast/white-balance jitter): effect on detection robustness and cross-domain mAP

### Takeaway
The clearest underwater evidence is Water Quality Transfer (WQT). It restyles labelled images into several water types: mAP on the original domain rose by only +2.1, but mAP on an unseen synthetic water type rose by +14.2. Physics-based synthesis papers (WaterGAN, UWCNN, AquaFuse, PADS) mostly report enhancement results or "robustness" claims without clean detection ablations. The one recent YOLO paper with a physics-informed augmentation ablation is confounded and internally inconsistent.

### Cited Findings
- **WQT + DG-YOLO** (Liu, Song, Ding; arXiv 2004.06333, PKU-hosted PDF labelled ICIP 2020). WQT uses WCT2 photorealistic style transfer to restyle URPC2019 (3,765 train / 942 val samples, 5 classes) into 8 water-quality styles. Types 1-7 are used for training; type 8 is held out (val only). Detector: YOLOv3. — [arXiv 2004.06333](https://ar5iv.labs.arxiv.org/html/2004.06333); [PKU PDF](https://robotics.pkusz.edu.cn/static/papers/ICIP-songpinhao.pdf)
  - Original val (val_ori), YOLOv3 baseline 56.45 → WQT-only 58.56 mAP (+2.11). With rotation+flip: 62.53 → 63.83 with WQT added. — [ar5iv 2004.06333](https://ar5iv.labs.arxiv.org/html/2004.06333)
  - Unseen water type 8: baseline 16.37 → WQT-only 30.55 (+14.18) → WQT+DG-YOLO (domain-invariant module + IRM penalty) 33.77. DG-YOLO's original-val mAP dropped to 54.81 (−1.6 vs baseline). The authors state WQT alone "is not enough for domain generalization." — [ar5iv 2004.06333](https://ar5iv.labs.arxiv.org/html/2004.06333)
  - Averaged over the synthetic type 1-7 val sets (computed by the fetch tool from the per-type values, not reported by the paper): baseline ~18.9 → Full_WQT ~54.4 mAP. — [ar5iv 2004.06333](https://ar5iv.labs.arxiv.org/html/2004.06333)
  - Caveat: the "unseen" test domains were made by the same WCT2 transfer, so the +14 is an optimistic, synthetic-to-synthetic measure. — [ar5iv 2004.06333](https://ar5iv.labs.arxiv.org/html/2004.06333)
- **Physics-informed augmentation with YOLOv12** (arXiv 2506.23505, 2025). Transforms: HSV shifts meant to mimic spectral absorption, turbidity and depth darkening (blue-green cast, red loss), random erasing as occlusion, a constrained horizontal flip, and a depth-variant PSF blur. Backscatter is not explicitly modelled, and most parameter values are not given. — [arXiv 2506.23505](https://arxiv.org/html/2506.23505v1)
  - Cumulative ablation on Brackish (14,518 images), mAP@0.5: none 89.3 → +flip 91.7 → +blur 93.2 → +HSV 95.1 (+1.9) → +erasing 98.3. — [arXiv 2506.23505](https://arxiv.org/html/2506.23505v1)
  - Weak evidence: one dataset, sequential (order-dependent) ablation, no seeds or variance, no architecture-only control. The text contradicts the table (erasing gain given as 1.1 vs 3.2 in the table; FPS 142 vs 610). — [arXiv 2506.23505](https://arxiv.org/html/2506.23505v1)
- **Synthetic (rendered) benthic images with simulated water absorption/scattering** (Doig, Pizarro & Williams, Frontiers in Marine Science 2025). Infinigen/Blender renders with Volume Absorption and Volume Scattering shaders, AUV lighting, lens distortion, sensor noise and motion blur. Detector: Faster R-CNN R50-FPN; 2,406 synthetic training images; urchin detection. — [Frontiers 2025](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2025.1581778/full)
  - Synthetic-only training, AP50 on real UDD: weak augmentation 16.0 vs strong augmentation + EMA 53.0. On real IMOS AUV: 55.3 vs 83.0. Strong augmentation was the single largest lever. — [Frontiers 2025](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2025.1581778/full)
  - The authors suggest that on UDD the synthetic data "acts like a colour-space augmentation", which may explain its benefit on turbid yellow-green imagery. — [Frontiers 2025](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2025.1581778/full)
- **AquaFuse** (arXiv 2411.01119): physics-based augmentation that transfers waterbody properties (from the revised underwater image-formation model) from one image to another while keeping object geometry. Motivated by scarce annotated underwater data. Detection effect sizes were not retrieved in this session. — [arXiv 2411.01119](https://www.arxiv.org/pdf/2411.01119)
- **PADS** (physics-aware diffusion synthesis; Xiao, Zhou & Dong, JMSE): ControlNet latent diffusion plus a Jaffe-McGlamery / Akkaynak image-formation model. It claims "substantially stronger robustness under severe degradation" on the MOUD dataset [snippet-level; no numbers retrieved; the DOI 10.3390/jmse14161503 points to a 2026 volume although the snippet said 2025]. — [citedrive record](https://www.citedrive.com/en/discovery/physics-aware-diffusion-synthesis-for-robust-underwater-object-detection/)
- **WaterGAN** (Li, Skinner, Eustice, Johnson-Roberson; RA-L): makes synthetic underwater images from in-air RGB-D plus a sample of real underwater images. Its purpose is to train a colour-correction network, not a detector. — [arXiv 1702.07392](https://arxiv.org/html/1702.07392)
- **UWCNN** (Anwar/Li/Porikli): synthesises 10 underwater image databases from imaging models and optical properties keyed to Jerlov water types, then trains one enhancement model per type. — [arXiv 1807.03528](https://ar5iv.arxiv.org/html/1807.03528); Jerlov-type synthesis is described in [underwater filtering survey, arXiv 2012.12258](https://arxiv.org/pdf/2012.12258)
- **Physics-model synthetic training data plus adversarial DA, for enhancement**: RGB-D in-air images are turned into underwater-like training images with the formation model. — [arXiv 2002.09315](https://ar5iv.labs.arxiv.org/html/2002.09315)

### Inferences
- The project's "one CoralNet-like tint per Roboflow photo" is a single-style version of WQT. In WQT, gains on the held-out style came from training on several styles (types 1-7). That supports generating several physically plausible variants per image (varying attenuation, backscatter veiling light, blur, turbidity, white balance) instead of one fixed tint. [inference from WQT design; not tested for coral]
- For the 150 in-domain CoralNet photos, physics-style variants (depth/turbidity/backscatter/blur changes around the CoralNet look) are the closest evidence-backed way to "make each copy different". The expected size of the gain on real in-domain data is small (WQT original-val +2.1 mAP). The big gains in the literature are on synthetic unseen domains. [inference]
- Ultralytics' online HSV jitter (hsv_h 0.015, hsv_s 0.7, hsv_v 0.4) already covers global saturation and brightness variation. A physics-based augmentation adds what HSV jitter cannot: wavelength-dependent (per-channel) attenuation, additive backscatter (haze toward a veiling colour) and depth-dependent blur. [inference from transform definitions]

### Gaps
- No study found that trains a detector on WaterGAN- or UWCNN-synthesised images and reports detection mAP against a baseline.
- No retrieved paper isolates "random white-balance / colour-cast jitter" as a single ablation for underwater detection on real target data.
- The construction details of S-UODAC2020 (see Q2) could not be read: the DMCL PDF exceeded the fetch size limit and its ar5iv conversion failed.

## 2. Image-to-image style transfer (CycleGAN, CUT, AdaIN/WCT, photorealistic transfer, FDA, histogram matching) to translate out-of-domain labelled images into the target style: reported gains, especially underwater

### Takeaway
Translating source images into the target style is a standard, effective ingredient. The strongest gains come from many target-like styles plus feature-level mixing or invariance, not from one fixed style. Underwater results are almost all on URPC-derived synthetic water-type benchmarks: WQT +14 mAP on the unseen type; DMCL 61.4 vs 48.9 DeepAll on S-UODAC2020. Natural-image results: CycleGAN domain diversification (Diversify & Match) gave +3 to 11 mAP over prior state of the art. Fourier amplitude swapping (FDA family) is used in several recent teacher-student detectors.

### Cited Findings
- **S-UODAC2020 benchmark** (introduced by DMCL, Chen et al., arXiv 2104.02230; an earlier title was "...by Image Stylization and Domain Mixup"). 7 water-quality domains; 4 classes (echinus, starfish, holothurian, scallop); 4,745 training images from 6 domains; 797 test images from the unseen type7. — [arXiv 2104.02230](https://arxiv.org/abs/2104.02230v6); [arXiv 2401.05401](https://arxiv.org/html/2401.05401v1); [deepai record (earlier title)](https://deepai.org/publication/achieving-domain-generalization-in-underwater-object-detection-by-image-stylization-and-domain-mixup)
- **S-UODAC2020 results, unseen type7, mAP50** (Table I of arXiv 2401.05401; Faster R-CNN R50 unless noted; 12 epochs). DeepAll 48.86; DG-YOLO (DarkNet53) 39.24; Mixup 40.92; CCSA 47.90; MMD-AAE 49.73; CIDDG 50.55; JiGen 51.73; RoIAttn 52.59; DANN+ELS 52.61; CrossGrad 53.83; DANN 53.87; DMCL (domain mixup + contrastive) 61.36; DSP (proposed label assignment) 61.88. — [arXiv 2401.05401](https://arxiv.org/html/2401.05401v1)
  - Read: feature-level domain mixup + contrastive learning on stylised domains gave +12.5 mAP over pooled training. Image-level Mixup alone was 7.9 mAP below DeepAll. — [arXiv 2401.05401](https://arxiv.org/html/2401.05401v1)
- **WQT (WCT2 photorealistic style transfer)**, underwater: +2.11 mAP on original val and +14.18 on the unseen water type (details in Q1). — [ar5iv 2004.06333](https://ar5iv.labs.arxiv.org/html/2004.06333)
- **Diversify & Match** (Kim et al., CVPR 2019). Domain Diversification uses CycleGAN-style translation with deliberately varied constraints to create several shifted copies of the labelled source, followed by multi-domain adversarial feature learning. Faster R-CNN. Reports +3% to 11% mAP over prior state of the art (VOC→Clipart/Watercolor/Comic, etc.). Code: TKKim93/DivMatch. — [arXiv 1905.05396](https://arxiv.org/abs/1905.05396v1); [GitHub DivMatch](https://github.com/TKKim93/DivMatch)
- **SSDA-YOLO** (Zhou, Jiang, Lu; CVIU 2023). YOLOv5 v5.0 + Mean Teacher distillation + scene style transfer (CycleGAN for VOC→Clipart; CUT for Clipart→VOC, Normal↔Foggy) + cross-domain consistency loss. Reports "considerable improvements" on VOC→Clipart and Cityscapes→Foggy. — [arXiv 2211.02213](https://arxiv.org/abs/2211.02213v2); [GitHub hnuzhy/SSDA-YOLO](https://github.com/hnuzhy/SSDA-YOLO)
- **Fourier / frequency-based translation for detection**
  - FDA (Yang & Soatto, CVPR 2020) swaps the low-frequency amplitude spectrum of a source image with a target image's. It needs no training (originally for segmentation). — [arXiv 2004.05498](https://arxiv.org/abs/2004.05498)
  - FIT (frequency-based image translation + hierarchical adversarial alignment, Faster R-CNN). — [arXiv 2303.03698](https://arxiv.org/pdf/2303.03698)
  - FAUMT (Fourier amplitude-mixing + unbiased mean teacher): 47.5 / 58.9 / 46.1 mAP on Clipart1k / Watercolor2k / Comic2k [snippet-level]. — [DOAJ record](https://doaj.org/article/69cc600e7a07402fb07d35f75b26677e)
  - CCTF (consistent and contrastive teacher with low-frequency spectrum swap): best 48.6 mAP on its benchmark [snippet-level]. — [MDPI Electronics 13(16):3292](https://mdpi.com/2079-9292/13/16/3292)
  - RDA (Fourier adversarial attacking) adds >2.5 mAP to SWDA/CRDA on Cityscapes→Foggy [snippet-level]. — [arXiv 2106.02874](https://arxiv.org/pdf/2106.02874)
- **Critique of style transfer as a domain model for marine imagery**: a recent paper argues that synthetic style transfer captures only low-level appearance, and proposes defining domains from measurable properties [snippet-level; the paper's PDF returned 404]. — [search result: melaniewille.github.io "Why Domain Matters"](https://melaniewille.github.io/why-domain-matters/static/images/WhyDomainMatters.pdf)

### Inferences
- The project's tinted copies (a global colour cast) are closer to histogram matching or FDA (low-frequency, global colour statistics) than to CycleGAN or CUT (which can also change local texture and haze). The literature favours (a) several target-like styles per source image and (b) stylisation paired with a feature-alignment or consistency term. A plain YOLOv8 pipeline can do (a) offline; (b) needs code outside Ultralytics' trainer. [inference]
- CycleGAN/CUT translation of 223 Roboflow images toward CoralNet style is feasible (unpaired; needs only unlabelled CoralNet photos). GAN translation can hallucinate or erase small structures and change colours inside boxes, which matters because coral colour carries the health signal downstream (see Q6). For the detector that risk is lower, since the label is "coral" regardless of colour. [inference; no coral-specific GAN-translation detection study found]

### Gaps
- No published underwater detection study found that compares CycleGAN vs CUT vs FDA vs histogram matching head to head on real (not synthetic) target domains.
- SSDA-YOLO's numeric tables and style-transfer-only ablation were not retrieved (arXiv abstract and GitHub README only).
- No coral- or benthic-quadrat-specific study of source→target style transfer for detection was found.

## 3. Domain randomization (strong random colour/texture/blur/noise) vs targeted style transfer

### Takeaway
No controlled head-to-head on underwater detection was found. Sim-to-real detection studies find randomization and GAN refinement complementary ("neither sufficient alone"). Underwater evidence favours diverse styles over one target style. Strong augmentation alone is a large lever when training on out-of-domain data: 16.0 → 53.0 AP50 for synthetic→real benthic.

### Cited Findings
- Tobin et al. 2017: object localisation trained only on simulated images with randomised rendering transferred to real images without real pre-training. The paper notes that domain adaptation needs much unlabelled real data, while randomisation can waste model capacity. — [arXiv 1703.06907](https://arxiv.org/pdf/1703.06907); [mirror](https://axi.lims.ac.uk/paper/1703.06907)
- Nogues et al. 2018 (Mask R-CNN, industrial parts, synthetic-only training): best results came from combining CycleGAN-refined synthetic images (CycleGAN trained on a small unlabelled real set) with highly randomised data. Neither method was sufficient alone; reported >0.95 mAP. — [arXiv 1805.11778](https://ar5iv.labs.arxiv.org/html/1805.11778)
- Fraunhofer 2022 (bin-picking entanglement detection): domain randomization + CycleGAN gave up to 71.74% performance gain over direct sim-to-real transfer [snippet-level]. — [Fraunhofer publica](https://publica.fraunhofer.de/handle/publica/499222)
- Zhu et al. 2025 (comprehensive domain-randomization study for detection): material properties, rendering method, post-processing and distractors mattered most. CycleGAN was not benchmarked [snippet-level]. — [arXiv 2506.07539](https://arxiv.org/abs/2506.07539v1)
- RetinaGAN 2020: domain randomization still needs manual, task-specific choices of visual parameters. Proposes an object-detection-aware GAN instead of vanilla CycleGAN. — [arXiv 2011.03148](https://arxiv.org/pdf/2011.03148)
- Benthic underwater: strong augmentation + EMA vs weak augmentation, synthetic-only training: 16.0 → 53.0 AP50 (UDD) and 55.3 → 83.0 (IMOS AUV). — [Frontiers 2025](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2025.1581778/full)
- Marine benthic classification (Tan, Langenkämper & Nattkemper, Sensors 2022): standard geometric and photometric augmentations behave differently on marine collections than on Cityscapes-type data. Some augmentations reduce performance; their marine-specific policies beat AutoAugment. Authors recommend domain knowledge to guide augmentation choice for small marine datasets. Exact numbers not verified. — [PMC9322900](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9322900/); [Bielefeld record](https://pub.uni-bielefeld.de/record/2964556)
- Coral classification under cross-source shift (ReefNet, 76 CoralNet sources): removing colour jitter changed cross-source macro recall from 50.49 to 49.91 (−0.58); no augmentation gave 48.13. Training used RandAugment, colour jitter, flip, Mixup, CutMix and random erasing. — [arXiv 2510.16822](https://arxiv.org/html/2510.16822v2)

### Inferences
- In the one coral-specific number found (ReefNet classification), generic colour jitter did little for cross-source generalisation (~0.6 points). Generic randomization likely cannot by itself close a strong, systematic colour gap like Roboflow→CoralNet. That is consistent with the project's choice of a targeted tint. [inference]
- Combining both approaches (targeted CoralNet-like styles with randomised severity, plus moderate generic jitter) matches the sim-to-real pattern of complementary methods. [inference]

### Gaps
- No controlled comparison of domain randomization vs targeted style transfer on underwater or coral detection with the same detector and data.
- No study found on the optimal hue-jitter range for underwater detection.

## 4. Unsupervised / semi-supervised domain adaptive detection (DA-Faster, Adaptive Teacher, CMT, DA-YOLO, SSDA-YOLO, ConfMix) and underwater cross-domain benchmarks: effect sizes and implementability around Ultralytics YOLOv8

### Takeaway
Teacher-student / pseudo-label methods with unlabelled target images give the largest documented gains. ConfMix (YOLOv5): +6.8 to +13.7 mAP over source-only. Mean Teacher on benthic synthetic→real: +22 AP50 on UDD over strong-augmentation synthetic-only. Adaptive Teacher and CMT reach about 50-52 mAP on Cityscapes→Foggy. All the YOLO variants found are YOLOv5-based research forks (SSDA-YOLO on v5.0, ConfMix, SF-YOLO). No official Ultralytics YOLOv8 DA implementation was found, so porting is real engineering work.

### Cited Findings
- **ConfMix** (Mattolin et al., WACV 2023; YOLOv5; mixes confident target-image regions into source images), mAP:
  - Sim10K→Cityscapes: source-only 49.5 → ConfMix 56.3 (oracle 70.3).
  - KITTI→Cityscapes: 39.9 → 52.2 (oracle 70.3).
  - Cityscapes→Foggy: 27.1 → 40.8 (oracle 42.3).
  - Without COCO pretraining, Sim10K→CS: 33.9 → 46.2 (oracle 64.1).
  — [WACV 2023](https://openaccess.thecvf.com/content/WACV2023/html/Mattolin_ConfMix_Unsupervised_Domain_Adaptation_for_Object_Detection_via_Confidence-Based_Mixing_WACV_2023_paper.html); [arXiv 2210.11539](https://arxiv.org/pdf/2210.11539); [supplement](https://openaccess.thecvf.com/content/WACV2023/supplemental/Mattolin_ConfMix_Unsupervised_Domain_WACV_2023_supplemental.pdf)
- **Adaptive Teacher** (Li et al., CVPR 2022; Faster R-CNN, Detectron2): 50.9 mAP Foggy Cityscapes, 49.3 Clipart1k. A reproduction in the CAT paper got 49.3 on Foggy. — [arXiv 2111.13216](https://arxiv.org/abs/2111.13216); [CAT arXiv 2403.19278](https://arxiv.org/pdf/2403.19278)
- **Contrastive Mean Teacher (CMT)** (CVPR 2023): 51.9 mAP Foggy Cityscapes, +2.1 over the previous best (49.8). Another table lists CMT at 50.3, so the value depends on protocol. — [arXiv 2305.03034](https://arxiv.org/pdf/2305.03034v1.pdf); [CAT arXiv 2403.19278](https://arxiv.org/pdf/2403.19278)
- **SSDA-YOLO** (CVIU 2023): YOLOv5 v5.0 + Mean Teacher + CycleGAN/CUT style transfer + consistency loss. The repo warns that weights from other YOLOv5 versions may not match. — [GitHub](https://github.com/hnuzhy/SSDA-YOLO); [arXiv 2211.02213](https://arxiv.org/abs/2211.02213v2)
- **SF-YOLO** (source-free, teacher-student, YOLOv5; ECCV-W 2024): code at vs-cv/sf-yolo. — [arXiv 2409.16538](https://arxiv.org/html/2409.16538v1); [mlanthology](https://mlanthology.org/eccvw/2024/varailhon2024eccvw-sourcefree)
- **SSCD-YOLO**: semi-supervised cross-domain YOLOv8 for low-light pedestrians (infrared→visible). Code availability not confirmed [snippet-level]. — [search listing via arXiv 2409.16538 results](https://arxiv.org/html/2409.16538v1)
- **Benthic, underwater** (Doig et al. 2025; Faster R-CNN; synthetic source + unlabelled real target), AP50:
  - UDD: synthetic strong-aug 53.0 → ALDI++ 68.5 → Mean Teacher 75.0 (oracle 86.9).
  - IMOS AUV: 83.0 → 80.8 (ALDI++, a drop) → 84.3 (Mean Teacher) (oracle 92.3).
  - Real unlabelled training sets: 1,707 (UDD) and 1,462 (IMOS) images.
  — [Frontiers 2025](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2025.1581778/full)
- **Underwater DG benchmark S-UODAC2020**: DANN 53.87 (R50) / 56.18 (R101); DMCL 61.36; DSP 61.88; DeepAll 48.86; DG-YOLO 39.24 (details in Q2). — [arXiv 2401.05401](https://arxiv.org/html/2401.05401v1)
- **DA-YOLO** (one-stage domain adaptive YOLO, 2021) and CLDA-YOLO (2025, contrastive) exist as separate YOLO DA methods [snippet-level; numbers not retrieved]. — [deepai SSDA-YOLO page listing related work](https://www.deepai.org/publication/ssda-yolo-semi-supervised-domain-adaptive-yolo-for-cross-domain-object-detection)

### Inferences
- The project's main failure mode is that ~80% of missed colonies are detected with low confidence. Pseudo-label / Mean Teacher self-training on unlabelled CoralNet photos targets exactly this: it raises target-domain confidence on correct-but-uncertain boxes. It is the best-evidenced DA family. [inference; requires unlabelled CoralNet images that are disjoint from val/test photos]
- A low-engineering approximation that stays inside Ultralytics is offline pseudo-labelling: run the frozen detector on unlabelled CoralNet photos, keep high-confidence boxes, add them as extra training images, retrain. This is the core of Mean Teacher without the online EMA teacher. Evidence for this exact offline variant on YOLOv8 was not found. The IMOS result (ALDI++ < baseline) shows that DA can also hurt. [inference]
- Adversarial DA (DA-Faster/DANN-style gradient reversal) on YOLOv8 needs custom heads and losses in the Ultralytics trainer. The supporting evidence is on Faster R-CNN or YOLOv5 forks. [inference]

### Gaps
- No underwater real-to-real cross-domain benchmark with YOLOv8 + DA was found (URPC cross-domain numbers were not retrieved).
- No numbers retrieved for SSDA-YOLO, DA-YOLO or SSCD-YOLO tables.
- How well these methods work with only ~150 labelled + some unlabelled target images (instead of thousands) is not reported in the papers found.

## 5. Underwater image enhancement as pre-processing (CLAHE, Sea-thru, FUnIE-GAN, etc.) for detection: helps or hurts?

### Takeaway
The largest controlled study, Wang et al. (133 retrained detectors, 18 enhancement methods), found that raw images beat every enhancement method for all 7 detectors on URPC2020. CLAHE, white balance and ULAP stayed within roughly 0.4-1 AP of raw. Smaller YOLO studies report CLAHE or FUnIE-CLAHE gains of several points, but that evidence is weaker (single runs, small or atypical datasets, snippet-level). This supports the project's rejection of input colour normalisation.

### Cited Findings
- **Wang et al., "Is Underwater Image Enhancement All Object Detectors Need?"** (arXiv 2311.18814; a search summary says IEEE JOE 2024, venue not verified on the page).
  - Setup: 18 enhancement methods (7 traditional, 6 CNN, 5 GAN) × 7 detectors (Faster R-CNN, Cascade R-CNN, SSD, RetinaNet, FCOS, ATSS, TOOD) = 126 models, + 7 raw = 133. Main dataset URPC2020 (5,543 images; 4,434 train / 1,019 test; 4 classes). RUOD (14,000 images) results are in an appendix that was not read.
  — [arXiv abs](https://arxiv.org/abs/2311.18814); [ar5iv full text](https://ar5iv.labs.arxiv.org/html/2311.18814)
  - Raw gave the highest AP for all 7 detectors. Faster R-CNN: raw 43.5 vs best enhanced (ULAP) 43.1, HE 41.1, UGAN 39.0. Cascade R-CNN: 44.3 vs 44.1 / 41.9 / 39.8. TOOD: 45.4 vs 44.8 / 42.5 / 40.8. SSD: 35.2 vs UColor 35.1, UGAN 30.1. — [ar5iv 2311.18814](https://ar5iv.labs.arxiv.org/html/2311.18814)
  - The gap did not close with stronger backbones (reported to widen), and a 2× schedule overfit. — [ar5iv 2311.18814](https://ar5iv.labs.arxiv.org/html/2311.18814)
  - Image-quality metrics did not predict detection. Raw images had the lowest UIQM (1.644) and UCIQE (0.406) but the highest AP. HE had the highest UIQM yet AP 41.1. — [ar5iv 2311.18814](https://ar5iv.labs.arxiv.org/html/2311.18814)
  - TIDE error analysis: enhancement can make the seabed resemble targets and raise background errors. ULAP reduced misses but increased other errors. Authors' conclusion: "underwater image enhancement suppresses the performance of object detection." — [ar5iv 2311.18814](https://ar5iv.labs.arxiv.org/html/2311.18814)
- **Contrary, weaker evidence for CLAHE-type preprocessing with YOLO** [all snippet-level]:
  - FUnIE-CLAHE + YOLOv5s on TrashICRA19: +8.6% mAP over unenhanced and +6% over plain CLAHE. The authors also note quality metrics do not track detection. — [ISCIIA-ITCA 2024 PDF](https://isciia-itca.bit.edu.cn/docs/2024-11/888e0de29fb348d493cc10e143fd3ee1.pdf)
  - YOLOv11 fish detection on Raspberry Pi 5: CLAHE mAP@0.5 0.84 vs gamma + white balance 0.82, both above baseline. — [journal.ipb.ac.id](https://journal.ipb.ac.id/jtpk/article/download/66223/34246)
  - Bachelor thesis (Groningen): UCM and combined pipelines gave higher mAP/F1 than original images but were too slow for real time. — [RUG thesis](https://fse.studenttheses.ub.rug.nl/31948)
  - IITF 2025: contradictory results for CLAHE with YOLO; CLAHE helps most in low-contrast scenes with opaque objects. — [IITF 2025 paper](https://www.iitf.lbtu.lv/conference/proceedings2025/Papers\TF071.pdf)
  - Master's thesis (Tamkang): CLAHE + improved YOLOv5s reached 90.1% mAP@0.5, with no raw-vs-CLAHE-only isolation found. — [TKU ETDS record](https://etds.lib.tku.edu.tw/ETDS/Home/Detail/U0002-1806202412493700)

### Inferences
- The best-controlled evidence (Wang et al.: retraining on enhanced data, 7 detectors, ~5.5k images) says enhancement does not help and usually hurts when the detector is retrained on the enhanced domain. The project's rejection of colour normalisation at inference is consistent with that. Small-study gains are plausibly dataset-specific or confounded by architecture changes. [inference]
- For this project, enhancement-like transforms are better used as training-time augmentation (randomly applied) than as a deterministic inference preprocessing step. No coral-specific test of this distinction was found. [inference]

### Gaps
- No study found that evaluates Sea-thru (or other depth-aware restoration) as detection preprocessing on coral or benthic imagery.
- The RUOD appendix results of Wang et al. were not read, so it is unverified whether raw also beats enhancement on RUOD.

## 6. Risks: colour augmentation harming colour-dependent downstream tasks, hue jitter changing coral health appearance, label-preserving assumptions

### Takeaway
Coral health is read mainly from brightness and saturation, not hue (CoralWatch chart). Brightness and saturation jitter therefore change exactly the health cue. That is label-preserving for a one-class "coral" detector, but not for the Stage 2 health classifier. General-vision evidence shows default colour jitter degrades colour-discriminative features (Planckian Jitter) and that hue jitter is often avoided because it changes object appearance.

### Cited Findings
- CoralWatch Coral Health Chart: colour brightness (6-step scale), not hue, indicates bleaching state. The 4 hues (B, C, D, E) are only a matching aid; brightness and saturation correlate with symbiont density and chlorophyll. — [CoralWatch FAQ](https://coralwatch.org/faqs/); [Coral Health Chart](https://coralwatch.org/product/coral-health-chart/); [About CoralWatch](https://coralwatch.org/about/)
- The chart's colours were not comparable for "healthy" Persian Gulf corals, which led to a regional Hawaiian variant (Koʻa Card). Healthy colour ranges vary by region and pigmentation. — [Bahr et al. 2020 Koʻa Card PDF](https://coralwatch.org/wp-content/uploads/2023/11/2020_Bahr-etal-The-Hawaiian-Koʻa-Card-coral-health-and-bleaching-assessment-tool.pdf)
- Planckian Jitter (Zini et al., arXiv 2202.07993): default colour jitter "degrades colour features". A physics-based illuminant (Planckian) jitter preserves colour discriminability, giving +15% (Flowers-102) and +11% (CUB-200) when combined with default jitter, in self-supervised linear-probe experiments. Default jitter does better on colour-insensitive data (CIFAR-100). — [arXiv 2202.07993](https://arxiv.org/abs/2202.07993v3)
- Hue jitter is avoided in many recognition pipelines because it changes object appearance (e.g., polar bear vs brown bear); an accuracy drop with hue jitter was reported on CIFAR-10 [single-paper observation, thin evidence]. — [ar5iv 2403.09506](https://ar5iv.labs.arxiv.org/html/2403.09506)
- Marine benthic data: some standard augmentations reduce performance, and the choice should be guided by domain knowledge. — [PMC9322900](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9322900/)
- GAN-based enhancement (UGAN) gave the worst detection AP and the highest background and missed-GT errors in Wang et al. Generative colour changes can create target-like background. — [ar5iv 2311.18814](https://ar5iv.labs.arxiv.org/html/2311.18814)
- Coral domain shift is large even for classification: ReefNet within-source vs cross-source macro recall 84.06 → 42.94 (BioCLIP-FT, ~41-point drop). The authors attribute it mainly to colour casts, water clarity, depth and camera settings. — [arXiv 2510.16822](https://arxiv.org/html/2510.16822v2)

### Inferences
- For the detector (one class "coral"), brightness/saturation/colour-cast augmentation is label-preserving. Pushing healthy colonies toward paler or browner looks may even help recall on bleached or algae-covered colonies, which is needed downstream. [inference]
- Large hue rotations are physically implausible underwater: the cast comes from wavelength-dependent attenuation, which is a per-channel scaling plus veiling light, not a hue-wheel rotation. They can also make colonies resemble algae or substrate. Ultralytics' small default hsv_h 0.015 is consistent with this; per-channel attenuation is the physically grounded alternative. [inference, consistent with Planckian Jitter's illuminant argument]
- For Stage 2, colour augmentation is not label-preserving: brightness/saturation jitter alters the bleaching cue (CoralWatch). Copies of in-domain photos made for the detector must not be reused as Stage 2 training crops, or Stage 2 must use crops cut from the original colours. [inference]
- Generative style transfer (CycleGAN/CUT/diffusion) may change colours inside boxes. Using such images for detector training is acceptable under the single-class label; using them for health-label training is not. [inference]

### Gaps
- No study found that measures how colour augmentation or style transfer on detector training data affects a downstream colour-based coral health classifier.
- No quantitative study found on hue-shift magnitudes at which coral health appearance changes category.

## 7. Combining a larger out-of-domain labelled set with a small in-domain labelled set (few-shot / supervised domain adaptation; value of more in-domain photos)

### Takeaway
Out-of-domain or synthetic data helps most when in-domain labels are scarce. On one benthic dataset it helped at every labelled-set size; on another only below ~100-200 labelled images. Few-shot DA detection papers report that naive fine-tuning on few target images overfits, and use source instances to stabilise training. The project's observation that recall rises with each added batch of in-domain photos matches the gap to the "oracle" in every DA paper found.

### Cited Findings
- Doig et al. 2025 (benthic urchins, Faster R-CNN): adding synthetic data to real labelled data improved AP50 on UDD at every labelled-set size tested, exceeding the oracle. On IMOS AUV it helped only below ~200 labelled images in Section 4.4 (the Discussion says <100; the paper is internally inconsistent). Averages over 3 runs; exact values appear only in a figure. — [Frontiers 2025](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2025.1581778/full)
- In all DA results found, a labelled-target "oracle" stays above unsupervised adaptation:
  - Benthic: 86.9 vs 75.0 (UDD), 92.3 vs 84.3 (IMOS). — [Frontiers 2025](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2025.1581778/full)
  - ConfMix: 70.3 vs 56.3 (Sim10K→CS). — [WACV 2023](https://openaccess.thecvf.com/content/WACV2023/html/Mattolin_ConfMix_Unsupervised_Domain_Adaptation_for_Object_Detection_via_Confidence-Based_Mixing_WACV_2023_paper.html)
- Few-Shot Adaptive Faster R-CNN (Wang et al., CVPR 2019): fine-tuning on limited target data can cause severe overfitting. Proposes bi-level adaptation with few target samples. — [CVPR 2019 paper](https://openaccess.thecvf.com/content_CVPR_2019/papers/Wang_Few-Shot_Adaptive_Faster_R-CNN_CVPR_2019_paper.pdf)
- AsyFOD (CVPR 2023): selects source instances similar to the target to augment the scarce target instances, and aligns the rest asynchronously. +3.1% mAP on Cityscapes→Foggy [snippet-level]. — [CVPR 2023](https://openaccess.thecvf.com/content/CVPR2023/html/Gao_AsyFOD_An_Asymmetric_Adaptation_Paradigm_for_Few-Shot_Domain_Adaptive_Object_CVPR_2023_paper.html)
- IPNet (IEEE TCSVT 2024): cross-domain instance prototypes for few-shot DA detection, reported +10.4% mAP on Cityscapes→Foggy [snippet-level]. — [arXiv 2407.07633](https://arxiv.org/abs/2407.07633v1)
- PICA (WACV 2022): few-shot DA detection with loosely annotated target images. — [mlanthology](https://mlanthology.org/wacv/2022/zhong2022wacv-pica)
- Coral detection with YOLO (Ouassine et al. 2024): 400 images augmented to 580 with rotation, flip, brightness and contrast. Random split (not site-held-out), so no cross-reef generalisation evidence. — [arXiv 2405.14879](https://arxiv.org/pdf/2405.14879); [HAL](https://hal-cnam.archives-ouvertes.fr/UMI-209/hal-04526271v1)

### Inferences
- The project sits in the regime where out-of-domain data still helps: ~150 in-domain labelled images is near the ~100-200 threshold seen on IMOS. More real in-domain boxes remain the most reliable lever, as each oracle gap shows. Among no-new-label options, the evidence ranks roughly as follows. [inference; ranking is judgement, not measured for this task]
  1. Semi-supervised pseudo-labelling on unlabelled CoralNet photos (largest documented gains; targets low-confidence misses).
  2. Several diverse target-style versions of the Roboflow photos (WQT / Diversify & Match pattern).
  3. Physics-plausible appearance variants of the 150 in-domain photos (modest expected gain).
  4. Generic stronger colour jitter (small effect in ReefNet).
- Listing each in-domain photo 3× is oversampling. Ultralytics' online augmentation (mosaic, scale, HSV, flips) already makes each listed copy look different each epoch. Offline "different copies" add information only if they introduce variation that online augmentation cannot produce, such as per-channel attenuation, backscatter haze, depth blur, sensor noise, or FDA/histogram swaps to other CoralNet photos' colour statistics. [inference]
- Any new augmentation should be selected on det_val / quadrat val with ≥3 seeds. The literature effect sizes for colour/style augmentation on the original domain are small (+1.9 to +2.1 mAP in the underwater ablations), within the range seed noise can produce on ~100-200-image validation sets. [inference]

### Gaps
- No study found that combines (a) a small in-domain labelled set, (b) a larger out-of-domain labelled set and (c) YOLOv8, with controlled ablations of offline in-domain copy diversification.
- No retrieved evidence quantifies the "copies × N with different augmentation" strategy against plain oversampling plus online augmentation.
