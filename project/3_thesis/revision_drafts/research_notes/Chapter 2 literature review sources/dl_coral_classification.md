# Deep learning for coral and benthic image analysis: coral health classification, ResNet transfer learning, CoralNet automated annotation

Research done 2026-11-06 (web search plus publisher pages where reachable). Labels used: VERIFIED-PAGE = publisher, PMC, arXiv or CVF page opened and numbers read from it this session; VERIFIED-INDEX = existence and bibliographic details confirmed from indexes or repository records, but the full text was not read; UNVERIFIED = not found or not confirmable. ScienceDirect and MDPI pages returned HTTP 403 to the fetch tool, so some numbers for those papers come from abstracts in search indexes (marked as such).

## Q1. Seminal and recent automated coral/benthic annotation (CoralNet, Catlin Seaview): accuracies and agreement with humans

### Takeaway
Automated point annotation of reef photo-quadrats agrees with human experts closely on **coral cover** (site-level Pearson r > 0.97, bias of about 1% or less; about 97% expert-machine agreement in the CNN-based Catlin pipeline). Point-level accuracy is much lower, and the gap is largest for the algal groups. Human experts also disagree with each other: inter-annotator Cohen's kappa for coral is 84%, and for crustose coralline algae (CCA) it is 35.5%. This is the strongest literature support for (a) not treating expert labels as perfect and (b) reporting cover or aggregate agreement next to per-patch scores.

### Cited Findings
- **Beijbom et al. 2012, CVPR, "Automated Annotation of Coral Reef Survey Images"** (Beijbom, Edmunds, Kline, Mitchell, Kriegman). It introduced the Moorea Labeled Corals (MLC) dataset with about 400,000 expert point annotations, and a multi-scale texture plus colour descriptor method that beat standard texture classifiers and estimated coral cover accurately across locations and years. VERIFIED-INDEX (IEEE Xplore 6247798; UCSD page). Point accuracy is only available from secondary sources: about 80% against a single expert (Beijbom 2013 talk) and 83% for CoralNet Alpha on Moorea (NOAA slides). Do not cite those secondary numbers as the CVPR paper's own result unless you check the paper's tables. — [IEEE Xplore](https://ieeexplore.ieee.org/abstract/document/6247798); [UCSD Vision page](https://vision.ucsd.edu/node/605); [NOAA AI workshop slides (Kriegman 2021)](https://star.nesdis.noaa.gov/star/documents/meetings/2020AI/presentations/202102/20210211_Kriegman.pdf)
- **Beijbom et al. 2015, PLOS ONE 10(7): e0130312**, "Towards Automated Annotation of Benthic Survey Images: Variability of Human Experts and Operational Modes of Automation", DOI 10.1371/journal.pone.0130312. 15 authors (Beijbom, Edmunds, Roelfsema, Smith, Kline, Neal, Dunlap, Moriarty, Fan, Tan, Chan, Treibitz, Gamst, Mitchell, Kriegman). **Licence CC0.** VERIFIED-PAGE. — [PLOS ONE](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0130312)
  - Design: 6 experts, 4 locations (Moorea, Palmyra, Nanwan Bay, Heron Reef), 200 images each, 10 points per image, about 48,000 manual annotations.
  - Intra-annotator Cohen's kappa ("Hosts", re-annotating their own site): coral 89.7 ± 1.2%, macroalgae 71.0 ± 4.0%, CCA 51.0 ± 9.3%, turf 61.6 ± 6.1% (the Discussion gives 61.1), coral genera 79.4 ± 4.2%.
  - Inter-annotator kappa ("Visitors"): coral 84.0 ± 1.0%, macroalgae 58.7 ± 2.5%, CCA 35.5 ± 3.7%, turf 43.3 ± 3.6%, coral genera 58.6 ± 2.9%.
  - Automated classifier kappa: coral 63.5 ± 4.3%, macroalgae 48.5 ± 11.7%, CCA 28.3 ± 16.3%, turf 43.8 ± 4.2%.
  - Cover mean absolute error (percentage points) for coral: Alleviate (50% of points automated) 1.3 ± 0.4; Hosts 1.3 ± 0.6; Visitors 2.2 ± 0.4; fully automated 1.8 ± 1.5. The fully automated estimates were unbiased but had larger variance.
  - Coral kappa fell by less than 5% at 38–55% automation (Hosts) and at 38–65% (Visitors).
  - Figures: Fig 1 (sample photo-quadrats from the 4 sites), Fig 2 (kappa against alleviation level), Fig 5 (cover differences with 95% CIs), S3 Fig (per-location confusion matrices). CC0, so they can be reused in a thesis with attribution as good practice. Direct URL pattern: https://journals.plos.org/plosone/article/figure?id=10.1371/journal.pone.0130312.g001 (g002 and so on) [ASSUMPTION: standard PLOS figure URL pattern; not opened].
- **Williams et al. 2019, Frontiers in Marine Science 6: 222**, "Leveraging Automated Image Analysis Tools to Transform Our Capacity to Assess Status and Trends of Coral Reefs", DOI 10.3389/fmars.2019.00222. Authors: Williams, Couch, Beijbom, Oliver, Vargas-Ángel, Schumacher, Brainard. **CC BY 4.0.** VERIFIED-PAGE. — [Frontiers](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2019.00222/full)
  - Data: NOAA Pacific RAMP imagery, 913 Main Hawaiian Islands (MHI) sites and 468 American Samoa sites; 30 images × 10 points per site.
  - Site-level coral cover, CoralNet fully automated against human analysts: Pearson r > 0.97 for every scheme; best bias −0.6 ± 3.4% (MHI) and 1.0 ± 2.7% (American Samoa).
  - Common genera: strong for 6 of 7 (r > 0.92, bias ≤ 2%). *Porites* r = 0.98, *Montipora* r = 0.92, *Pocillopora* r = 0.81 (MHI).
  - Algae were mixed. Turf was over-estimated by 10.9 ± 10.0% (MHI) and 6.2 ± 5.7% (American Samoa).
  - CoralNet and the human analysts reached the same significance result for 310 of 325 (95%) MHI island-year comparisons.
  - Simpler label sets helped: 85 classes, then about 31, then 14 classes (BASE) reduced the per-site bias from about 2–3% to about 1% or less. Training within habitat types also helped.
  - This supports the thesis decision to merge growth forms into one `coral` class.
- **González-Rivero et al. 2016, Remote Sensing 8(1): 30**, "Scaling up ecological measurements of coral reefs using semi-automated field image collection and analysis", DOI 10.3390/rs8010030 (Catlin Seaview Survey, pre-deep-learning, with Beijbom as co-author). Automated cover errors were 2–12%, against 1–7% between human annotators. Change in key benthic groups was captured with an average error below 5%. VERIFIED-INDEX (abstract via search). Note that it is in *Remote Sensing*, not *Aquatic Conservation*. — [UVic repository record](https://dspace.library.uvic.ca/items/3e4dfd0e-82de-4bca-a952-c5a3bc7107fd); [marineinfo record](https://marineinfo.org/doc/publication/256739)
- **González-Rivero et al. 2020, Remote Sensing 12(3): 489**, "Monitoring of Coral Reefs Using Artificial Intelligence: A Feasible and Cost-Effective Approach", DOI 10.3390/rs12030489, **CC BY**. A CNN on a global Catlin Seaview dataset reached about 97% agreement between expert and automated annotations. It was at least 200× faster than manual analysis at about 1% of the cost, and detected change about as reliably as experts. VERIFIED-INDEX (abstract via DOAJ and repositories; MDPI page not opened). — [DOAJ](https://doaj.org/article/5f24218fa39a45d0a0528172d18634b9); [Griffith repository](https://research-repository.griffith.edu.au/items/2bb4f59f-514f-4d0a-90c6-eab30a3f2c12); [CORE PDF](https://core.ac.uk/download/351178021.pdf)

### Inferences
- Agreement at the cover level (r > 0.97, about 1% bias) is far higher than point-level kappa (coral 63.5% automated). Classifiers that look weak per patch can still give good aggregate cover. The thesis's patch-level macro-F1 of 0.72 should be framed against per-point agreement, not against the 97% cover-agreement figures. [Inference]
- Human inter-annotator kappa for coral (84%) and especially for CCA (35.5%) sets a realistic ceiling for patch labels. This is relevant to the partially bleached (PB) and dead coral with algae (DCA) boundaries. [Inference]

### Gaps
- The point-accuracy table of the Beijbom 2012 CVPR paper itself was not read (the PDF fetch failed). Use only the dataset size and qualitative claims unless you check the paper.
- The CC BY figures of González-Rivero 2020 were not inspected (MDPI returned 403).

## Q2. CNN classification of coral health / bleaching (2019–2026)

### Takeaway
Peer-reviewed bleaching classifiers are mostly **binary healthy vs bleached** studies on small public web-image datasets, with accuracy in the mid-80s (ML-Net 86.35%; CoralClassify 87.64%). Field-survey multi-class condition work is rarer. Shao et al. 2024 (more than 20,000 images; healthy / compromised / dead / rubble plus stressors) is the closest match to the thesis's four health classes. I found no peer-reviewed study that classifies **detected colony patches** from CoralNet quadrats into live / partially bleached / dead / dead with algae. That is a defensible gap claim, worded carefully.

### Cited Findings
- **Wang et al. 2024, JMSE 12(8): 1266**, "ML-Net: A Multi-Local Perception Network for Healthy and Bleached Coral Image Classification", DOI 10.3390/jmse12081266. First author Sai Wang, 10 authors in total, last author Lei Xiang. Published 28 Jul 2024. Tested on the public "Bleached and Unbleached Corals Classification" dataset (binary). Accuracy 86.35%, which the authors report as +4.36 over ResNet and +8.5 over ConvNeXt. Uses multi-branch local adaptive blocks and multi-scale fusion to keep colour and texture cues. VERIFIED-INDEX (abstract via search, DOAJ, PDF link; MDPI page 403). MDPI is CC BY by default [ASSUMPTION: licence not seen on the page]. — [MDPI](https://www.mdpi.com/2077-1312/12/8/1266); [DOAJ](https://doaj.org/article/f34d1c86d0b74b029ed3551965488720); [PDF](https://mdpi-res.com/d_attachment/jmse/jmse-12-01266/article_deploy/jmse-12-01266.pdf)
- **Anwarul & Tanwar 2025, Procedia Computer Science 259: 88–97**, "CoralClassify: Advancing Coral Health Monitoring using Deep Learning". Authors are **Shahina Anwarul and Rohit Tanwar** (two people). The citation as given makes "Anwarul & Tanwar" correct as surnames. Method: a modified ResNet50, binary healthy vs bleached, with augmentation to balance the classes. Results: accuracy 87.64%, precision 87.99%, recall 87.06%, F1 87.37%. VERIFIED-INDEX (ScienceDirect abstract via search; the page returned 403). The DOI was not confirmed: one index gives 10.1016/j.procs.2025.03.310, and the ScienceDirect PII is S1877050925010543. Check the DOI on ScienceDirect before citing. — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S1877050925010543); [ResearchGate](https://www.researchgate.net/publication/391690965_CoralClassify_Advancing_Coral_Health_Monitoring_using_Deep_Learning)
- **Shao et al. 2024**, "Deep learning for multi-label classification of coral conditions in the Indo-Pacific via underwater photogrammetry", arXiv 2403.05930. Reportedly published in *Aquatic Conservation: Marine and Freshwater Ecosystems* (2024) [VALIDATE: journal version not opened]. More than 20,000 high-resolution field images (mainly Koh Tao, Thailand). Condition labels: healthy, compromised, dead, rubble. Stressor labels: competition, disease, predation, physical. Seven CNN and Transformer architectures were compared using F1 and match ratio. The best model was an ensemble (Swin-S + Swin-B + EfficientNet-B7). Exact F1 values were not retrieved. VERIFIED-INDEX (arXiv listing). — [arXiv](https://arxiv.org/abs/2403.05930)
- **Menaga, Lemi Deborah & Makizhna 2025**, "Deep Learning Models for Coral Reef Health Classification: MobileNetV2, VGG16 and ResNet", Proc. ICSICE 2024 (Atlantis Press, Advances in Computer Science Research), pp. 1241–1251, DOI 10.2991/978-94-6463-718-2_103, published 23 May 2025. Binary task; ResNet best "with very little difference with VGG16"; MobileNetV2 the best accuracy/speed trade-off. Accuracy figures were not found. VERIFIED-INDEX. — [Atlantis Press](https://www.atlantis-press.com/proceedings/icsice-24/126011320)
- **Alshahrani et al. 2024, ETASR 14(5): 16478–16485**, DOI 10.48084/etasr.8044, CC BY 4.0. This is species classification, not health classification (see Q6). VERIFIED-PAGE. — [ETASR](https://www.etasr.com/index.php/ETASR/article/view/8044)
- Lower-quality or preprint items, as context only: a three-class (healthy / bleached / dead) custom CNN reported 84.93% on a larger dataset and 68.75% on a smaller one, using RSMAS, EILAT and ReefBase images (venue unclear, ResearchGate/Scribd copy) — [ResearchGate](https://www.researchgate.net/publication/359274847_Coral_Health_Identification_using_Image_Classification_and_Convolutional_Neural_Networks). An arXiv preprint (2511.00021, 2025) compares ResNet, ViT and CNN for bleached vs healthy, best 88% (PREPRINT) — [arXiv](https://arxiv.org/pdf/2511.00021). ETASR 2025 "Harnessing Computer Vision and Deep Learning to Monitor Coral Reef Health" reports per-class healthy / bleached / dead precision of about 87–92% (model not confirmed) — [ETASR](https://www.etasr.com/index.php/ETASR/article/view/10324).

### Inferences
- The binary web-image benchmarks (healthy vs bleached) are easier than, and not comparable to, a four-class field-quadrat task with a partially bleached class. The thesis should say so explicitly instead of comparing its macro-F1 0.72 with 86–88% accuracies. [Inference]
- Shao et al. 2024 also found that an ensemble beats single models, which matches the thesis's 3-seed ensemble. [Inference]

### Gaps
- Exact metrics of Shao et al. 2024 and the Menaga et al. accuracies were not retrieved.
- No peer-reviewed partially-bleached-specific CNN study on photo-quadrat colony patches was found. Treat this as "not found in this search", not as a proven absence.

## Q3. ResNet / ImageNet transfer learning on small marine datasets

### Takeaway
ImageNet-pre-trained ResNets are the standard, well-supported choice for small coral patch datasets. ResNet-50/152 lead on EILAT and RSMAS at about 98%. ResFeats (ImageNet ResNet features) set the state of the art on MLC, Benthoz15, EILAT and RSMAS. Kornblith et al. show that ImageNet accuracy predicts fine-tuned transfer accuracy (r = 0.96). In-domain self-supervised pre-training (BenthicNet) can beat ImageNet when labels are scarce.

### Cited Findings
- **He, Zhang, Ren & Sun 2016, CVPR, "Deep Residual Learning for Image Recognition"**, pp. 770–778, DOI 10.1109/CVPR.2016.90. Not opened this session [VALIDATE: confirm on CVF open access]. The CVF open-access copy is not CC BY (IEEE copyright), so **redraw** the residual block figure (Fig. 2) yourself instead of copying it. — [CVF open access](https://openaccess.thecvf.com/content_cvpr_2016/html/He_Deep_Residual_Learning_CVPR_2016_paper.html)
- **Kornblith, Shlens & Le 2019, CVPR, "Do Better ImageNet Models Transfer Better?"**, pp. 2661–2671, arXiv 1805.08974. 16 networks on 12 datasets. ImageNet top-1 accuracy correlates with transfer accuracy at r = 0.99 (fixed features, logistic regression) and r = 0.96 (fine-tuning). Common regularisers that improve ImageNet accuracy can hurt the transferability of penultimate-layer features. An earlier abstract on the Google Research page gives different statistics (r² = 0.24 and 0.86), so cite the CVPR version. VERIFIED-INDEX. — [CVF](https://openaccess.thecvf.com/content_CVPR_2019/html/Kornblith_Do_Better_ImageNet_Models_Transfer_Better_CVPR_2019_paper.html)
- **Gómez-Ríos, Tabik, Luengo, Shihavuddin, Krawczyk & Herrera 2019, Expert Systems with Applications 118: 315–328** [VALIDATE: the volume and pages came from index records], DOI 10.1016/j.eswa.2018.10.010, arXiv 1804.00516. VERIFIED-PAGE (ar5iv full text). — [arXiv](https://arxiv.org/abs/1804.00516); [ar5iv full text](https://ar5iv.labs.arxiv.org/html/1804.00516)
  - EILAT: 1,123 patches of 64×64 px, 8 classes. RSMAS: 766 patches of 256×256 px, 14 classes.
  - 5-fold CV accuracy, EILAT / RSMAS: ResNet-50 97.85 / 97.67; ResNet-152 97.85 / 97.95; Inception v3 95.25 / 96.03; DenseNet-121 91.03 / 89.73; classical baseline (Shihavuddin) 95.79 / 92.74.
  - Augmentation gains were under 1% (best 98.03 on EILAT and 98.63 on RSMAS).
  - ImageNet pre-trained weights were used throughout. No from-scratch comparison was run; the authors only assert the datasets are too small to train from scratch.
- **Mahmood, Bennamoun, An, Sohel & Boussaid 2020, Image and Vision Computing 93: 103811**, "ResFeats: Residual network based features for underwater image classification", DOI 10.1016/j.imavis.2019.09.002 (online Nov 2019). Multi-layer features from an ImageNet-pre-trained ResNet, combined and made compact. State-of-the-art accuracy on MLC, Benthoz15, EILAT and RSMAS. The motivation is that expert-labelled underwater data is too scarce to train deep networks from scratch. VERIFIED-INDEX. — [Murdoch repository](https://researchportal.murdoch.edu.au/esploro/outputs/journalArticle/ResFeats-Residual-network-based-features-for/991005542149507891)
- **Mahmood, Bennamoun, An, Sohel, Boussaid, Hovey, Kendrick & Fisher 2017, "Deep Learning for Coral Classification"**, in *Handbook of Neural Computation* (eds. Samui, Roy, Balas), Academic Press, ch. 33, pp. 383–401, DOI 10.1016/B978-0-12-811318-9.00021-1. A book chapter that reviews deep learning for coral classification. It is not peer-reviewed in the journal sense. VERIFIED-INDEX. — [Murdoch record](https://researchportal.murdoch.edu.au/esploro/outputs/bookChapter/Deep-learning-for-coral-classification/991005545165707891); [Curtin record](https://espace.curtin.edu.au/handle/20.500.11937/69952?show=full)
- **Raine et al. 2024 survey**: the likely match is Raine et al., "Reducing Label Dependency for Underwater Scene Understanding: A Survey of Datasets, Techniques and Applications", arXiv 2411.11287 (QUT; covers coral and seagrass; weakly and self-supervised methods; sparse point labels in CPCe). It is a **PREPRINT**; no journal version was found. — [arXiv](https://arxiv.org/pdf/2411.11287v1). The same first author has a peer-reviewed seagrass paper, Raine, Marchant, Kusy, Maire & Fischer, "Image Labels Are All You Need for Coarse Seagrass Segmentation", WACV 2024 (+6.8% absolute class-weighted F1 on DeepSeagrass). — [CVF](https://openaccess.thecvf.com/content/WACV2024/html/Raine_Image_Labels_Are_All_You_Need_for_Coarse_Seagrass_Segmentation_WACV_2024_paper.html)

### Inferences
- ResNet-50 is essentially as accurate as ResNet-152 on both coral texture sets (Gómez-Ríos). This supports ResNet50 as a size and accuracy compromise. [Inference]
- Gómez-Ríos found augmentation gains under 1% on texture patches. The thesis's 8-view rotation/flip test-time averaging should therefore be justified by its own validation evidence, not by this paper. [Inference]

### Gaps
- The He 2016 and Kornblith pages were cited from known records and search results; the PDFs were not opened.
- No coral paper found ran a controlled ImageNet vs from-scratch comparison.

## Q4. Class imbalance (class-weighted loss) and macro-F1 in ecological classifiers

### Takeaway
Imbalance measurably hurts CNNs (Buda et al. 2018). Ecological benchmarks routinely report macro-F1 next to accuracy because accuracy hides weak minority classes, for example plankton classifiers at 97.4% accuracy against 96.2% macro-F1, and 97.9% against 93.0%. Note that Buda found oversampling, not loss weighting, was the dominant fix. The thesis's class weighting is defensible but is not the method that systematic study recommends, so cite it honestly.

### Cited Findings
- **Buda, Maki & Mazurowski 2018, Neural Networks 106: 249–259**, DOI 10.1016/j.neunet.2018.07.011, arXiv 1710.05381. MNIST, CIFAR-10 and ImageNet under controlled imbalance. Imbalance hurts performance. Oversampling dominated in nearly all scenarios and did not cause overfitting. Thresholding on class priors helps when overall accuracy is the goal. Used multi-class ROC AUC because accuracy is misleading under imbalance. VERIFIED-INDEX. — [arXiv](https://arxiv.org/abs/1710.05381v2); [Duke Scholars](https://scholars.duke.edu/publication/1308728)
- iWildCam 2020 (camera traps) baseline with a class-balanced loss: macro-F1 0.62 and accuracy 62% (benchmark paper, arXiv). — [arXiv 2004.10340](https://arxiv.org/pdf/2004.10340)
- Two-phase training for camera-trap imbalance raised class-specific F1 (Snapshot Serengeti; NeurIPS 2021 workshop poster). — [arXiv 2112.14491](https://arxiv.org/abs/2112.14491v1)
- FlowCam plankton (Western English Channel), with some taxa above 600 images and others at 14: best ensemble 97.4% accuracy and 96.2% macro-F1. F1 improved by 6% while accuracy improved by 3.2%. — [Plymouth Marine Lab eprint](https://plymsea.ac.uk/id/eprint/9048/)
- Lake zooplankton: 97.9% accuracy against 93.0% macro-F1 (arXiv 2108.05258; later published in *Limnology & Oceanography: Methods* [VALIDATE]). — [arXiv](https://arxiv.org/pdf/2108.05258)
- **Goodwin et al. 2022, ICES Journal of Marine Science 79(2): 319–336**, "Unlocking the potential of deep learning for marine ecology: overview, applications, and outlook", DOI 10.1093/icesjms/fsab255, **CC BY 4.0**. A review with case studies on plankton, fish, marine mammals, pollution and nutrient cycling. Use it as the general marine deep learning review citation. VERIFIED-INDEX. — [IMR repository](https://imr.brage.unit.no/imr-xmlui/handle/11250/2938707); [arXiv 2109.14737](https://arxiv.org/abs/2109.14737v1)

### Inferences
- The thesis can cite Buda for "imbalance harms CNNs" and the plankton and camera-trap papers for "macro-F1 is the standard imbalance-aware metric in ecological classification". No source found argues directly for class-weighted cross-entropy on coral data. [Inference]

### Gaps
- No coral-specific study comparing class weighting with oversampling was found.
- Authors of the plankton papers were not recorded; get them from the linked pages before citing.

## Q5. Self-supervised / foundation models for benthic imagery (context only)

### Takeaway
BenthicNet (2024) compiles about 11.4 million seafloor images (1.3 million curated subset; CATAMI labels) and trains a large self-supervised ResNet-50. A follow-up shows in-domain self-supervised pre-training beats ImageNet when labelled data is small. Both are preprints on arXiv [VALIDATE: check whether a journal version exists].

### Cited Findings
- Lowe, Misiuk, Xu et al. 2024, "BenthicNet: A global compilation of seafloor images for deep learning applications", arXiv 2405.05241. More than 11.4 million images, 1.3 million representative subset, CATAMI annotations; a large model trained on it showed preliminary usefulness. Summary sources are secondary (themoonlight.io), so check the arXiv abstract. — [Review page](https://www.themoonlight.io/review/benthicnet-a-global-compilation-of-seafloor-images-for-deep-learning-applications); [arXiv similar-papers listing](https://arxiv.deeppaper.ai/papers/2405.05241v3/similar)
- Xu, Misiuk, Lowe et al. 2024, "Hierarchical Multi-Label Classification with Missing Information for Benthic Habitat Imagery", arXiv 2409.06618. Self-supervised in-domain pre-training on BenthicNet beat ImageNet pre-training on small one-hot label sets. The labelled subset is 12% of images, the unlabelled 88%. PREPRINT. — [arXiv](https://arxiv.org/abs/2409.06618v1)

### Inferences
- These are a limitation or future-work point for the thesis (ImageNet ResNet50 against in-domain self-supervised backbones), not a method requirement. [Inference]

### Gaps
- Did not verify whether BenthicNet was later published in a peer-reviewed venue.

## Q6. Verification verdicts on the existing citations

### Takeaway
Seven of the ten given references are real and correctly attributed. However, **Alshahrani 2024 is a species classifier, not a health classifier**, and its 97.8% has no stated test protocol. **Perry 2022 (Ecosystems)** and **Salman 2023** could not be found and must not be cited as given. The Mahmood 2017 chapter and Menaga 2025 are low-weight venues (book chapter; conference proceedings).

### Cited Findings
| Citation as given | Verdict | Correct details / what it reports | Venue quality |
|---|---|---|---|
| Alshahrani (2024) ETASR, 97.8% YOLOv8 | **EXISTS, claim partly correct** | A. Alshahrani, H. Ali, E. Saif, M. Alsayed, F. Alshareef, ETASR 14(5): 16478–16485, DOI 10.48084/etasr.8044, CC BY 4.0. Compares YOLOv5l, YOLOv8l and VGG16 on 1,187 images (augmented) of **5 coral species**. YOLOv8l reached 97.8% accuracy. No train/test protocol or per-class results in the abstract. **Not about health or bleaching**: cite only as species classification. — [ETASR](https://www.etasr.com/index.php/ETASR/article/view/8044) | ETASR is Scopus-indexed open access, a modest-impact engineering journal. Use with caution. |
| Anwarul & Tanwar (2025) Procedia CS 259, CoralClassify 87.64% | **EXISTS, claim correct** | Shahina Anwarul & Rohit Tanwar, Procedia Computer Science 259: 88–97. Modified ResNet50, binary healthy vs bleached. Acc 87.64%, P 87.99%, R 87.06%, F1 87.37%. DOI not confirmed (see Q2). — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S1877050925010543) | Conference proceedings (Elsevier, Scopus). Acceptable for supporting points, not as a key reference. |
| Menaga et al. (2025) ICSICE 2024, Atlantis Press | **EXISTS** | D. Menaga, S. Lemi Deborah, M. Makizhna, pp. 1241–1251, DOI 10.2991/978-94-6463-718-2_103. Binary task; ResNet best, close to VGG16; MobileNetV2 best speed/accuracy trade-off. No numbers retrieved. — [Atlantis Press](https://www.atlantis-press.com/proceedings/icsice-24/126011320) | Low weight (local conference proceedings). Cite only if needed. |
| Wang et al. (2024) ML-Net JMSE 12(8) 1266 | **EXISTS, correct** | Sai Wang et al., DOI 10.3390/jmse12081266. Binary healthy vs bleached; 86.35% accuracy (+4.36 over ResNet). — [MDPI](https://www.mdpi.com/2077-1312/12/8/1266) | Peer-reviewed MDPI journal (SCIE). Fine. |
| Gómez-Ríos et al. (2019) | **EXISTS, correct** | ESWA, DOI 10.1016/j.eswa.2018.10.010. ResNet about 98% on EILAT and RSMAS (see Q3). — [arXiv](https://arxiv.org/abs/1804.00516) | Strong (Elsevier Q1). |
| Mahmood et al. (2020) ResFeats | **EXISTS, correct** | Image and Vision Computing 93: 103811, DOI 10.1016/j.imavis.2019.09.002. — [Murdoch](https://researchportal.murdoch.edu.au/esploro/outputs/journalArticle/ResFeats-Residual-network-based-features-for/991005542149507891) | Strong. |
| Mahmood et al. (2017) Handbook of Neural Computation | **EXISTS** | Ch. 33, pp. 383–401, Academic Press, DOI 10.1016/B978-0-12-811318-9.00021-1; 8 authors. — [Murdoch](https://researchportal.murdoch.edu.au/esploro/outputs/bookChapter/Deep-learning-for-coral-classification/991005545165707891) | Book chapter: review-level. Prefer ResFeats 2020 for claims. |
| Goodwin et al. (2022) ICES JMS | **EXISTS, correct** | 79(2): 319–336, DOI 10.1093/icesjms/fsab255, CC BY 4.0. General marine deep learning review; no coral health numbers. — [IMR repository](https://imr.brage.unit.no/imr-xmlui/handle/11250/2938707) | Strong (Oxford, peer-reviewed). |
| Salman et al. (2023), no reference | **UNVERIFIED / NOT FOUND** | No 2023 coral deep learning paper with a first author Salman was found. The known Salman marine deep learning papers are on **fish** detection in video (e.g., Siddiqui, Salman et al. 2018, ICES JMS, fish species classification, cited in [arXiv 2203.06951](https://arxiv.org/pdf/2203.06951)). Possibly a mis-remembered fish paper. Drop it, or ask the original writer for the source. | n/a |
| Perry et al. (2022) Ecosystems | **UNVERIFIED / NOT FOUND** | Two searches found no Perry 2022 *Ecosystems* paper. Perry-group 2022 papers are in *Limnology & Oceanography* (Lange, Perry & Stuhr) and *Coral Reefs* (Husband, Perry & Lange) on carbonate budgets. Neither is a deep learning paper. Search sources: [results listing](https://link.springer.com/article/10.1007/s00338-022-02247-6). Do not cite until the original is located. | n/a |

### Inferences
- If Alshahrani's 97.8% currently supports a statement about coral **health** classification, the statement is mis-cited and must be reworded to species classification. [Inference]
- Two of the existing citations (Salman, Perry) look like reference-list errors. Replace them with Beijbom 2015, Williams 2019 or González-Rivero 2020, which are verified and stronger. [Inference]

### Gaps
- Exact DOI for CoralClassify; full text of Alshahrani's evaluation protocol (the body PDF was not opened: [ETASR PDF](https://etasr.com/index.php/ETASR/article/download/8044/3999/33512)).
- Openly licensed figures. Confirmed: Beijbom 2015 (CC0, Figs 1, 2, 5); Williams 2019 (CC BY 4.0; figure numbers not recorded); Alshahrani 2024 (CC BY 4.0); Goodwin 2022 (CC BY 4.0). Probably CC BY: González-Rivero 2016/2020 and ML-Net (MDPI) [VALIDATE]. Not CC BY: He 2016 ResNet (redraw the residual block). No openly licensed coral **health class example** figure was confirmed in this search. ML-Net's dataset figure (MDPI) is the most likely candidate; check its figure number on the MDPI page.
