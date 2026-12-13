# Verified sources rebuild the Chapter 2 evidence base

About 45 peer-reviewed or agency sources found in the five research notes are strong enough to support a revised Chapter 2. Each one maps onto one of the eight planned sections, and the strongest of them were opened and read page by page: Beijbom et al. (2015) for expert disagreement (inter-annotator Cohen's kappa 84.0% for coral, 58.6% for coral genera), Williams et al. (2019) for CoralNet agreement at the cover level (r > 0.97), Rivera-Sosa et al. (2025) for monitoring methods, Gómez-Ríos et al. (2019) for ResNet-50 on coral patches (about 98%), Schneider et al. (2020) and Beery et al. (2018) for location shift, and Kapoor & Narayanan (2023) for leakage. The current reference list needs real repair. Of the roughly 25 citations named in the brief, about ten can be kept as they stand, about ten need corrections (wrong author, wrong venue, wrong model version, or a claim the paper does not make), and seven must be dropped because no record of them could be found (Salman 2023, Perry 2022, Vyshnav 2024, Bautista-Hernández 2022, Patel 2024, Ferreira 2024/2025), along with the blog sources. The most serious mis-citation is Alshahrani et al. (2024): its 97.8% is a five-species classifier, not a health or bleaching classifier. The literature does not show that a one-class detector plus a crop classifier beats a single multi-class detector for coral, it does not give a kappa for colony health classes, and it reports no Philippine coral-detection study, so the chapter must not claim any of these. Only one figure is fully cleared for reuse: Beijbom et al. (2015), released under CC0. The other open-licence candidates need a licence or figure-number check, and the ResNet, YOLO-architecture, underwater-optics, blocking and pipeline diagrams should be redrawn in Rai's minimal Lucidchart style.

## Three verification levels decide how much weight each source can carry

The five notes used different labels. This report reduces them to the three levels requested. **Page-checked** means the publisher, PMC, arXiv or CVF page was opened and the numbers were read from it (notes: OPENED, VERIFIED-PAGE, V-text, VERIFIED). **Record only** means the bibliographic details were confirmed from a DOI resolver, index or repository record, but the claim itself came from an abstract, a search extract or background knowledge (notes: RECORD, VERIFIED-INDEX, VERIFIED-SEARCH, V-meta, PARTIAL, V-sec, KNOWN). **Unverified** means the source could not be confirmed. Numbers from a record-only source should be checked against the full text before they go into the thesis, and unverified sources must not be cited at all. Several publisher sites (MDPI, ScienceDirect, Wiley) blocked automated access, which is why many solid papers stay at the record-only level even though they exist. Where a note lists a DOI as "from prior knowledge" or "inferred", the table below says so.

## Section-by-section source list

### 1. Coral reefs, bleaching and the Philippine context: 84% of reef area heat-stressed, Philippine cover about 22%

The newest numbers come from an agency, so pair them with a peer-reviewed editorial. NOAA's June 2026 release gives the final figures for the fourth global bleaching event: **84% of reef area at bleaching-level heat stress from early 2023 to mid-2025, mass bleaching in at least 83 countries and territories, event confirmed 15 April 2024** ([NOAA NESDIS](https://www.nesdis.noaa.gov/news/worlds-fourth-mass-coral-bleaching-event-likely-ended-2025)). Earlier press reports gave "82 countries" and a March-2025 cutoff, so cite only the 2026 page. For the Philippines, the two national assessments by Licuanan and colleagues are the anchor: **22% weighted hard-coral cover (95% CI 19.4–24.9) at 166 stations** in 2017 ([Philippine Journal of Science](https://philjournalsci.dost.gov.ph/53-vol-146-no-2-june-2017/640-initial-findings-of-the-nationwide-assessment-of-philippine-coral-reefs)), and **22.8% (±1.2 SE) at 206 + 101 stations, with no reef in the excellent class** in 2019 ([DLSU repository](https://animorepository.dlsu.edu.ph/faculty_research/1989)). No peer-reviewed coral-cover or 2024-bleaching figure was found for Puerto Galera, Calapan or the Verde Island Passage, so the local context has to rest on national figures plus biodiversity framing.

| Source | Level | Exact numbers / what it supports |
|---|---|---|
| NOAA NESDIS (2026) | Page-checked | 84% of reef area, early 2023 to mid-2025; at least 83 countries/territories; confirmed 15 Apr 2024; earlier global events 1998, 2010, 2014–2017; quote "era where reefs will bleach on a near-annual basis" (Manzello) ([NOAA](https://www.nesdis.noaa.gov/news/worlds-fourth-mass-coral-bleaching-event-likely-ended-2025)) |
| Reimer et al. (2024), *Coral Reefs* editorial | Record only | NOAA/ICRI confirmed the event on 15 Apr 2024; new Bleaching Alert levels up to Level 5; author order differs between records ([NOAA repository](https://repository.library.noaa.gov/view/noaa/68148)) |
| Souter et al. (2021), GCRMN *Status of Coral Reefs of the World: 2020* | Record only (press release) | About 14% of the world's coral lost 2009–2018 (about 11,700 km²); 1998 bleaching killed about 8%; algae cover up about 20%; East Asian Coral Triangle less affected ([UNEP](https://www.unep.org/news-and-stories/press-release/rising-sea-surface-temperatures-driving-loss-14-percent-corals-2009)) |
| Hughes et al. (2017), *Nature* | Record only | 2015–2016 was the third global-scale event; earlier bleaching did not reduce 2016 severity; local protection gave little resistance ([JCU](https://portfolio.jcu.edu.au/publications/JCU158694)) |
| Fujise et al. (2014), *PLOS ONE* | Record only | Corals actively expel damaged symbionts under moderate heat stress ([PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4262390/)) |
| Rivera-Sosa et al. (2025), introduction | Page-checked | Plain-language mechanism: bleaching when temperatures exceed thermal tolerance; also follows sedimentation and salinity changes ([Frontiers](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2025.1547870/full)) |
| Licuanan et al. (2017), *Phil. J. Sci.* | Record only | 166 stations, 31 provinces; 22% cover (95% CI 19.4–24.9); none excellent; over 90% poor or fair ([PJS](https://philjournalsci.dost.gov.ph/53-vol-146-no-2-june-2017/640-initial-findings-of-the-nationwide-assessment-of-philippine-coral-reefs)) |
| Licuanan et al. (2019), *Mar. Pollut. Bull.* | Record only | 206 + 101 stations (307 in all); 22.8% ± 1.2 SE; about one third of corals lost over a decade; no consistent change 2015–2018 ([DLSU](https://animorepository.dlsu.edu.ph/faculty_research/1989)) |
| Carpenter & Springer (2005), *Env. Biol. Fishes* | Record only | 2,983 species; peak shore-fish diversity in the central Philippines ([Smithsonian](https://repository.si.edu/items/b8d1ff17-76c9-4550-964f-1def1b01c75d)) |

The PMC review on cellular mechanism (PMC7692791) is **unverified** (title and authors unreadable) and should not be cited until it is identified. Hoegh-Guldberg (1999) and Hughes et al. (2018, *Science*) are also unverified.

### 2. Monitoring and the annotation bottleneck: photo-quadrats are 1.84% of bleaching records, and annotators agree only moderately on fine classes

Rivera-Sosa et al. (2025) is the backbone of this section. It reviewed **77,370 bleaching observations (1963–2022) and 29 monitoring methods**. Belt, line and point transects make up about 92% of observations with a stated method, while photo-quadrats are only **1.84% of database records but 16.93% of practitioner survey responses**, which the authors describe as "emerging yet underrepresented". The review also says colony-level metrics are "more detailed" than point- or site-level cover ([Frontiers](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2025.1547870/full)). That is direct support for grading at the colony level on photo-quadrats. For time cost and agreement, Beijbom et al. (2015) is the best source because it was page-checked and is CC0: **about 1 minute per image for 10 points** (about 15 hours per expert), and Cohen's kappa that falls from coral (84.0 ± 1.0% between annotators) to coral genera (58.6 ± 2.9%) and CCA (35.5 ± 3.7%) ([PLOS ONE](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0130312)). Ninio et al. (2003) found hard-coral life forms the least reliable level (**74 ± 16%**) ([Inter-Research](https://int-res.com/abstracts/meps/v265/p107-116)). This is the closest published analogue to the difficulty of the LC/PB/DC/DCA labels. Agreement statistics need Cohen (1960) for the definition, with Landis & Koch (1977) and McHugh (2012) for interpretation bands. McHugh calls 0.60–0.79 only "moderate", so the thesis's first-pass kappa of 0.42–0.79 should be described with both scales.

| Source | Level | Exact numbers / what it supports |
|---|---|---|
| Rivera-Sosa et al. (2025), *Front. Mar. Sci.* | Page-checked | 77,370 obs. (70,126 with method); 29 methods; belt 41.88%, line/point 33%, random 16.90%; photo-quadrats 1.84% vs 16.93% in survey; severity scale none <1%, low 1–10%, medium 10–50%, high 50–90%, extreme >90%; WCS 7 categories; colony level "more detailed"; satellites lack fine-scale resolution |
| English, Wilkinson & Baker (1997), *Survey Manual* | Record only | Source of the life-form codes DC and DCA ([UP catalogue](https://tuklas.up.edu.ph/Record/UP-99796217608336826)) |
| Siebeck et al. (2006), *Coral Reefs* | Record only | CoralWatch card: 6-point brightness/saturation scale in 4 hues; scores relate to chlorophyll a and symbiont density; graded per colony ([Springer](https://link.springer.com/doi/10.1007/s00338-006-0123-8)) |
| Beijbom et al. (2015), *PLOS ONE* | Page-checked | 6 experts, 4 sites, 200 images/site, 10 points/image, 48,000 annotations, 17 categories; about 1 min/image; intra-annotator kappa coral 89.7 ± 1.2%, genera 79.4 ± 4.2%, macroalgae 71.0 ± 4.0%, turf 61.6 ± 6.1%, CCA 51.0 ± 9.3%; inter-annotator coral 84.0 ± 1.0%, genera 58.6 ± 2.9%, macroalgae 58.7 ± 2.5%, turf 43.3 ± 3.6%, CCA 35.5 ± 3.7% |
| Ninio et al. (2003), *MEPS* | Record only | Benthic groups 90 ± 8%, hard-coral families 91 ± 7%, life forms 74 ± 16%; observer variation widened CIs by only ±0.22% |
| González-Rivero et al. (2020), *Remote Sensing* | Record only | AI analysis at least 200× faster, about 1% of the cost, 97% agreement with experts ([DOAJ](https://doaj.org/article/5f24218fa39a45d0a0528172d18634b9)) |
| Cohen (1960) | Record only | κ = (p_o − p_e)/(1 − p_e) |
| Landis & Koch (1977) | Record only | Bands: slight 0–0.20, fair 0.21–0.40, moderate 0.41–0.60, substantial 0.61–0.80, almost perfect 0.81–1.00; described by the authors as arbitrary |
| McHugh (2012), *Biochemia Medica* | Record only | Stricter bands: 0.40–0.59 weak, 0.60–0.79 moderate, 0.80–0.90 strong, >0.90 almost perfect (check the table before quoting) ([PDF](https://www.biochemia-medica.com/assets/images/upload/xml_tif/McHugh_ML_Interrater_reliability.pdf)) |
| Northcutt et al. (2021), NeurIPS D&B | Page-checked | At least 3.3% label errors on average across 10 benchmarks; at least 6% of ImageNet val mislabelled; corrected labels can reorder models ([arXiv](https://arxiv.org/abs/2103.14749)) |

Couch et al. (2021) and Obura (2015) appear only as citations inside Rivera-Sosa et al. and are **unverified**. Cite them as "as cited in" or not at all.

### 3. Deep learning for benthic images: automation matches experts on cover, not on individual points

Williams et al. (2019) gives the cleanest result on CoralNet in practice. Fully automated site-level coral cover correlated with human analysts at **Pearson r > 0.97, with best bias −0.6 ± 3.4% (Hawaiʻi) and 1.0 ± 2.7% (American Samoa)**, over 913 + 468 sites. CoralNet reached the same significance result as the humans in **310 of 325 (95%)** island-year comparisons ([Frontiers](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2019.00222/full)). Williams et al. also found that coarser label sets cut per-site bias from about 2–3% to about 1% or less, which is direct support for merging the seven growth forms into one `coral` class. The contrast that matters for the thesis is between cover and points. Beijbom et al. (2015) report an automated per-point coral kappa of only **63.5 ± 4.3%**, so the thesis's per-patch macro-F1 should be framed against per-point agreement, not against the 97% cover-agreement figure. Beijbom et al. (2012, CVPR) introduced the Moorea Labeled Corals dataset (about 400,000 points). Only its dataset size and qualitative claims should be cited, because the 80–83% accuracy figures in circulation come from talks and slides, not from the paper's own tables. Goodwin et al. (2022) is the general marine deep-learning review.

| Source | Level | Exact numbers / what it supports |
|---|---|---|
| Beijbom et al. (2012), CVPR | Record only | MLC dataset, about 400,000 expert points; texture + colour descriptors estimate cover across years ([IEEE](https://ieeexplore.ieee.org/abstract/document/6247798)) |
| Williams et al. (2019), *Front. Mar. Sci.* | Page-checked | 913 MHI + 468 Am. Samoa sites, 30 images × 10 points; r > 0.97; bias −0.6 ± 3.4% / 1.0 ± 2.7%; *Porites* r = 0.98, *Montipora* 0.92, *Pocillopora* 0.81; turf over-estimated 10.9 ± 10.0%; 310/325 same conclusions; 85 → 14 classes reduces bias |
| González-Rivero et al. (2016), *Remote Sensing* | Record only | Automated cover errors 2–12% vs 1–7% between humans; change detected with error below 5% ([UVic](https://dspace.library.uvic.ca/items/3e4dfd0e-82de-4bca-a952-c5a3bc7107fd)) |
| González-Rivero et al. (2020), *Remote Sensing* | Record only | CNN, 97% expert–machine agreement, ≥200× faster, about 1% of the cost |
| Chen et al. (2021), ICCV Workshops, "A New Deep Learning Engine for CoralNet" | Record only | CoralNet classifies patches around points: a "localise then classify a patch" analogue ([CVF](https://openaccess.thecvf.com/content/ICCV2021W/OceanVision/papers/Chen_A_New_Deep_Learning_Engine_for_CoralNet_ICCVW_2021_paper.pdf)) |
| Goodwin et al. (2022), *ICES J. Mar. Sci.* | Record only | Marine deep-learning review (plankton, fish, mammals, pollution); no coral-health numbers ([IMR](https://imr.brage.unit.no/imr-xmlui/handle/11250/2938707)) |
| Raine et al. (2024), arXiv 2411.11287 | Record only, PREPRINT | Survey of label-efficient underwater scene understanding (coral, seagrass, sparse point labels) ([arXiv](https://arxiv.org/pdf/2411.11287v1)) |
| Lowe et al. (2024) BenthicNet; Xu et al. (2024), arXiv | Record only, PREPRINTS | About 11.4 M seafloor images (1.3 M curated); in-domain self-supervised pre-training beats ImageNet on small label sets. Use as future work only ([arXiv 2409.06618](https://arxiv.org/abs/2409.06618v1)) |

### 4. YOLO and coral detection: one-class coral boxes have a precedent, but no cross-dataset expert test does

For the YOLO background, Terven et al. (2023) is the citation for the architecture: YOLOv8 is **anchor-free with a decoupled head**, CIoU + DFL box loss, five sizes n/s/m/l/x, and YOLOv8x **53.9% AP on COCO test-dev at 640 px** ([arXiv v6](https://arxiv.org/html/2304.00501v6)). The passage read gives no COCO AP for YOLOv8m, so leave that figure out or cite the Ultralytics model table with a version and access date. The closest coral precedent is Ouassine et al. (2024). It is a **YOLOv5** detector (not YOLOv8) trained on **400 images augmented to 580, boxing colonies with the single label "coral"**, which is a close match to the thesis's one-class design ([arXiv](https://arxiv.org/abs/2405.14879)). The same group's YOLOv8 + DeepSORT system in *Ecological Informatics* (2025) and Cordero et al.'s "Coral Intel" (2026) are peer-reviewed YOLOv8 coral systems, but their metrics were not retrieved. None of them tests across datasets against expert boxes. The thesis's det_val30 and test-photo evaluation on CoralNet is therefore a different and harder test than any published coral-YOLO figure.

| Source | Level | Exact numbers / what it supports |
|---|---|---|
| Redmon et al. (2016), CVPR | Unverified (metadata from memory) | Original YOLO; confirm on CVF before citing ([CVF](https://openaccess.thecvf.com/content_cvpr_2016/html/Redmon_You_Only_Look_CVPR_2016_paper.html)) |
| Terven et al. (2023), *MAKE* | Page-checked (arXiv v6); journal record only | Anchor-free, decoupled head; n/s/m/l/x; YOLOv8x 53.9% AP vs YOLOv5 50.7% at 640 px |
| Ali & Zhang (2024), *Computers* | Record only | YOLOv1 to YOLO11 review; no numbers taken ([MDPI](https://www.mdpi.com/2073-431X/13/12/336)) |
| Jocher, Chaurasia & Qiu (2023), Ultralytics YOLOv8 software | Unverified | Software citation; cite the version used (8.4.173), check CITATION.cff ([GitHub](https://github.com/ultralytics/ultralytics)) |
| Ouassine et al. (2024), ECAI 2023 workshops | Page-checked | YOLOv5; 400 → 580 images (Réunion, Scattered Islands); single class "coral"; no mAP in the abstract |
| Ouassine et al. (2025), *Ecological Informatics* 89, 103170 | Record only | YOLOv8 + DeepSORT on video transects, New Caledonia 2021 vs 2022; precision, MOTA, MOTP, IDF1 (values not retrieved) ([IRD](https://www.documentation.ird.fr/hor/fdi:010093568)) |
| Cordero et al. (2026), *Intell. Mar. Technol. Syst.* | Record only | YOLOv8 on Caribbean scleractinians, web app; metrics not retrieved ([journal](https://journal.hep.com.cn/imtas/EN/10.1007/s44295-026-00107-5)) |
| Coral-YOLO (2025), *Sensors* | Record only | Single-stage detector with 4 health states, 82.7% accuracy forecasting future health: the one-detector contrast to the cascade ([PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12694129/)) |
| Solovyev, Wang & Gabruseva (2021), *Image Vis. Comput.* | Record only | Weighted Boxes Fusion uses all box scores, unlike NMS; related work for the E3x combined detector, which is a unanimous-vote rule, not WBF ([arXiv](https://arxiv.org/abs/1910.13302)) |

The ETASR Red Sea YOLOv8/YOLOv9 health study (mAP 88% / 89%, 10,285 augmented images) is record only, from a lower-tier journal, and its authors were not retrieved ([ETASR](https://www.etasr.com/index.php/ETASR/article/view/10324)). Use it only as a weak example. Resolution evidence (640 → 1,280 px) comes from aerial preprints whose attribution is uncertain, so the thesis's own validation comparison is the better justification.

### 5. Colour and domain shift: enhancement fixes the gap, not the detector

Akkaynak & Treibitz (2018) established that underwater colour is not a simple haze: attenuation depends on wavelength and range, and backscatter follows its own coefficient ([CVF](https://openaccess.thecvf.com/content_cvpr_2018/html/Akkaynak_A_Revised_Underwater_CVPR_2018_paper.html)). Sea-thru (2019) removes water effects but **needs per-pixel range (RGBD)**, which CoralNet quadrat photos do not have ([CVF](https://openaccess.thecvf.com/content_CVPR_2019/html/Akkaynak_Sea-Thru_A_Method_for_Removing_Water_From_Underwater_Images_CVPR_2019_paper.html)). Chen et al. (2020, preprint) found that restoration **"cannot improve within-domain detection accuracy"** but narrows the gap between training and target data ([arXiv](https://arxiv.org/abs/2003.01913)), and Xu et al. (2023) warn that "the domain shift caused by underwater image enhancement cannot be ignored" ([AMiner](https://aminer.org/pub/63be976d90e50fcafdb1f318/a-systematic-review-and-analysis-of-deep-learning-based-underwater-object-detection)). Together they support closing the colour gap on the training side (tinted copies) and keeping test images in their original colours. The size of the shift is best shown with camera-trap numbers: Schneider et al. (2020) report **95.6% top-1 at trained locations against 68.7% at untrained ones** ([PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7141055/)). The usual remedy in marine work is fine-tuning on a small target set (Konovalov et al., 2019; Doig et al., 2024, up to +48% AP), which mirrors the biologist-boxed CoralNet images.

| Source | Level | Exact numbers / what it supports |
|---|---|---|
| Akkaynak & Treibitz (2018), CVPR | Page-checked | Revised image-formation model; wavelength- and range-dependent attenuation |
| Akkaynak & Treibitz (2019), CVPR | Page-checked | Sea-thru requires RGBD/range; practical reason not to use physics-based restoration |
| Chen, Lu, Wu, Yu & Wen (2020), arXiv | Page-checked, PREPRINT | Domain quality has an "ignorable effect" within domain; restoration reduces train–target shift |
| Xu et al. (2023), *Neurocomputing* | Record only | Systematic review; enhancement-induced shift; volume and pages missing |
| Beery, Van Horn & Perona (2018), ECCV | Page-checked (claim); record only (numbers) | Generalisation to new locations "poor"; top-1 error 19.06% → 41.04% comes from a secondary summary, so check it |
| Schneider et al. (2020), *Ecol. Evol.* | Page-checked | 47,279 images, 36 locations, 55 classes; 95.6% vs 68.7%; recall 0.750 ± 0.329 (<500 images) vs 0.971 ± 0.0137 (>1,000) |
| Ditria et al. (2020), *Front. Mar. Sci.* | Record only | Mask R-CNN fish abundance 7.1% better than experts, 13.4% better than citizen scientists |
| Konovalov et al. (2019), IJCNN | Record only | About 4,000 images, 20 habitats; one-habitat models need fine-tuning for new habitats ([JCU](https://researchonline.jcu.edu.au/60793/)) |
| Doig et al. (2024), arXiv | Record only, PREPRINT | Pretrain + fine-tune + copy-paste augmentation; up to +48% AP ([arXiv](https://arxiv.org/html/2406.01932v1)) |
| Han et al. (2023), *Front. Mar. Sci.* | Record only | Few-shot domain-adaptive underwater detection; DOI inferred from URL ([Frontiers](https://frontiersin.org/journals/marine-science/articles/10.3389/fmars.2023.1151112/text)) |

No peer-reviewed study tests colour-tint or style-transfer augmentation for coral detection across datasets. The tint strategy is therefore justified by reasoning from Chen et al. (2020) plus the thesis's own det_val evidence, and the chapter should not claim a literature precedent for it.

### 6. ResNet50 and transfer learning: ResNet-50 matches ResNet-152 on coral textures; binary health benchmarks are not comparable

He et al. (2016) is the architecture citation, though it was not opened this session ([CVF](https://openaccess.thecvf.com/content_cvpr_2016/html/He_Deep_Residual_Learning_CVPR_2016_paper.html)). Gómez-Ríos et al. (2019) give the key coral result: with ImageNet weights and 5-fold CV, **ResNet-50 reached 97.85% (EILAT) and 97.67% (RSMAS), essentially level with ResNet-152 (97.85 / 97.95)**, and augmentation added under 1% ([ar5iv](https://ar5iv.labs.arxiv.org/html/1804.00516)). That supports ResNet50 as a reasonable compromise between size and accuracy. It also means the 8-view TTA must be justified by the thesis's own validation data, not by this paper. Kornblith et al. (2019) show that ImageNet accuracy predicts fine-tuned transfer accuracy at **r = 0.96** ([CVF](https://openaccess.thecvf.com/content_CVPR_2019/html/Kornblith_Do_Better_ImageNet_Models_Transfer_Better_CVPR_2019_paper.html)). Published coral-health classifiers are almost all **binary healthy-vs-bleached on web images**: ML-Net 86.35% ([MDPI](https://www.mdpi.com/2077-1312/12/8/1266)) and CoralClassify (a modified ResNet50) 87.64% ([ScienceDirect](https://www.sciencedirect.com/science/article/pii/S1877050925010543)). Shao et al. (2024), with more than 20,000 field images labelled healthy / compromised / dead / rubble and a best ensemble of Swin-S + Swin-B + EfficientNet-B7, is the closest multi-class match ([arXiv](https://arxiv.org/abs/2403.05930)). For imbalance, Buda et al. (2018) found **oversampling, not loss weighting, the dominant fix** ([arXiv](https://arxiv.org/abs/1710.05381v2)). That deserves an honest sentence, since the thesis uses class weights.

| Source | Level | Exact numbers / what it supports |
|---|---|---|
| He, Zhang, Ren & Sun (2016), CVPR | Record only | Residual learning; ResNet50 |
| Kornblith, Shlens & Le (2019), CVPR | Record only | 16 networks, 12 datasets; r = 0.99 (fixed features), 0.96 (fine-tuning); cite the CVPR version, not the earlier abstract (r² 0.24 / 0.86) |
| Gómez-Ríos et al. (2019), *ESWA* | Page-checked (ar5iv) | EILAT 1,123 patches 64 px, 8 classes; RSMAS 766 patches 256 px, 14 classes; ResNet-50 97.85 / 97.67; ResNet-152 97.85 / 97.95; Inception v3 95.25 / 96.03; DenseNet-121 91.03 / 89.73; augmentation best 98.03 / 98.63 |
| Mahmood et al. (2020), *Image Vis. Comput.*, ResFeats | Record only | ImageNet ResNet features; state of the art on MLC, Benthoz15, EILAT, RSMAS |
| Mahmood et al. (2017), book chapter | Record only | Review-level; prefer ResFeats for claims |
| Wang et al. (2024), *JMSE*, ML-Net | Record only | Binary; 86.35%, +4.36 over ResNet, +8.5 over ConvNeXt |
| Anwarul & Tanwar (2025), *Procedia CS* | Record only | Modified ResNet50, binary; Acc 87.64%, P 87.99%, R 87.06%, F1 87.37%; DOI unconfirmed |
| Shao et al. (2024), arXiv (journal version VALIDATE) | Record only | More than 20,000 images (Koh Tao); 4 condition + 4 stressor labels; 7 architectures; best is an ensemble; F1 values not retrieved |
| Menaga et al. (2025), ICSICE | Record only | Binary; ResNet best, close to VGG16; no numbers; low weight |
| Buda, Maki & Mazurowski (2018), *Neural Netw.* | Record only | Imbalance hurts CNNs; oversampling dominant; thresholding on priors helps accuracy |
| Plankton benchmarks (PML eprint; arXiv 2108.05258) | Record only; authors not recorded | 97.4% acc vs 96.2% macro-F1; 97.9% vs 93.0%. Shows why macro-F1 is reported next to accuracy ([PML](https://plymsea.ac.uk/id/eprint/9048/)) |

### 7. Two-stage pipelines, reject classes, ensembles and TTA: crops beat whole images; cascade-vs-detector is untested

The best evidence for detect-then-classify comes from camera traps. Gadot et al. (2024) report about **+25% macro-F1 when a detection stage is added** to a whole-image pipeline ([Wiley/IET](https://ietresearch.onlinelibrary.wiley.com/doi/full/10.1049/cvi2.12318)). Norouzzadeh et al. (2021) matched state-of-the-art accuracy on 3.2 million images with about 14,100 labels by classifying crops ([arXiv](https://arxiv.org/abs/1910.09716v1)). Beery et al. (2019, MegaDetector) give the "general detector, then a small region-specific classifier" logic ([arXiv](https://arxiv.org/abs/1907.06772)). That logic is the same reason the thesis trains the detector on public boxes and the classifier on biologist crop labels. The closest marine structure is Knausgård et al. (2022): YOLO finds any fish, then an SE-ResNet-style classifier labels each one. Its temperate accuracy was **lower with augmentation (83.68%) than without (87.74%)** ([arXiv](https://arxiv.org/pdf/2005.07518)). For the OTHERS class, the closest analogue is the camera-trap "empty" class (Willi et al., 2019: empty accuracy 91.2–98.0%) and threshold-as-operating-point reporting (Fennell et al., 2022: 0.90 threshold, 82% P / 92% R for animals). For ensembles, Lakshminarayanan et al. (2017) cover independently initialised members. Rotation/flip TTA is justified for imagery with no canonical "up" by Dieleman et al. (2015, galaxies) and Moshkov et al. (2020, microscopy; DSB 0.633 → 0.644). Shanmugam et al. (2021) supply the caveat that **plain averaging can flip correct predictions to wrong ones**, which is the reason TTA had to be checked on validation.

| Source | Level | Exact numbers / what it supports |
|---|---|---|
| Beery, Morris & Yang (2019), KDD workshop | Page-checked, workshop/PREPRINT | Classifiers fail in new regions; pretrained general detector + small regional classifier |
| Norouzzadeh et al. (2021), *Methods Ecol. Evol.* | Record only | 3.2 M images, about 14,100 labels (more than 99.5% less labelling); crops "significantly better" than full images |
| Gadot et al. (2024), *IET Comput. Vis.* | Record only | About +25% macro-F1 with a detection stage; authors and pages not read |
| Knausgård et al. (2022), *Appl. Intell.* | Record only | YOLO → SE-CNN; 99.27% Fish4Knowledge; 83.68% (aug) vs 87.74% (no aug); detector mAP 86.96% (arXiv) |
| Fennell, Beirne & Burton (2022), *Glob. Ecol. Conserv.* | Record only | At 0.90: humans 99% P / 95% R; animals 82% P / 92% R; about 500% speed-up |
| Willi et al. (2019), *Methods Ecol. Evol.* | Record only | Whole-image classifier with an explicit empty class: empty 91.2–98.0%, species 88.7–92.7% |
| Jung & Rhee (2022), *Sustainability* | Record only (citation) | Exact YOLOv5 → ResNet cascade (heat-staking inspection), Fig. 4; metrics not retrieved |
| Lakshminarayanan, Pritzel & Blundell (2017), NeurIPS | Page-checked | Deep ensembles of independently trained networks; uncertainty as good as or better than Bayesian NNs |
| Dieleman, Willett & Dambre (2015), *MNRAS* | Record only | Rotation-invariant CNN; >99% agreement with volunteer consensus on high-agreement images |
| Moshkov et al. (2020), *Sci. Rep.* (+ Author Correction 2021) | Record only | Rotation/flip TTA improves segmentation (DSB 0.633 → 0.644); cite the correction too |
| Shanmugam et al. (2021), ICCV | Page-checked | Averaging TTA is often suboptimal; learned aggregation is better |

The PubMed YOLOv8 → ResNet50 coral-health paper (PMID 42269499; mAP@50 0.986, ResNet50 92.51%) would be the most direct precedent, but it is **unverified** (page not loaded, title search failed). Do not cite it until the journal and DOI are confirmed.

### 8. Partitioning, leakage and evaluation: duplicates and shared images inflate scores

Kapoor & Narayanan (2023) supply the framing: leakage reported in **22 papers across 17 fields, affecting 294 papers**, with a taxonomy whose items L1.4 (duplicates in train and test) and L3.2 (non-independent samples) map directly onto the thesis's duplicate-group and whole-image split rules ([PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10499856/)). Barz & Denzler (2020) give the concrete computer-vision number: **3.3% of CIFAR-10 and 10% of CIFAR-100 test images have near-duplicates in training** ([arXiv](https://arxiv.org/abs/1902.00423)). The quoted 9–14% accuracy drop needs re-reading before use. Roberts et al. (2017) add the ecological principle that blocked cross-validation is "nearly universally more appropriate" for prediction to new data ([Regensburg record](https://pred.uni-regensburg.de/id/eprint/1455/)). Hastie et al. (2009) supply the "vault" rule that justifies using each test once. For metrics, cite Everingham et al. (2010, 2015) for IoU ≥ 0.5 AP, Padilla et al. (2021) for differences between toolkits, Sokolova & Lapalme (2009) for macro-F1, and Brodersen et al. (2010) for balanced accuracy. For uncertainty, Field & Welsh (2007) is the authority on resampling whole clusters (images), Bouthillier et al. (2021) on seed variance, and Picard (2021, preprint) on lucky seeds. Pre-registration follows Nosek et al. (2018) and Parker et al. (2019).

| Source | Level | Exact numbers / what it supports |
|---|---|---|
| Kapoor & Narayanan (2023), *Patterns* | Page-checked | 22 papers, 17 fields, 294 papers affected (lower bound); L1–L3 taxonomy; 21-question model info sheets |
| Kaufman et al. (2012), *ACM TKDD* | Record only | Classic definition of leakage |
| Barz & Denzler (2020), *J. Imaging* | Page-checked (abstract) | 3.3% / 10% near-duplicates; check the "9–14% drop" wording |
| Roberts et al. (2017), *Ecography* | Record only | Random CV underestimates error on structured data; block CV preferred; blocking can force extrapolation |
| Hastie, Tibshirani & Friedman (2009) | Record only (wording via secondary quote) | Sec. 7.2 "vault"; reusing the test set underestimates true error; p. 222 to check |
| Kuhn & Johnson (2013) | Record only | Ch. 4: splitting, resampling; a small test set gives an imprecise estimate |
| Raschka (2018), arXiv | Page-checked, PREPRINT | Holdout "not recommended" for small datasets; nested CV |
| Everingham et al. (2010; 2015), *IJCV* | Record only | IoU > 0.5; duplicates count as FP; 11-point → all-point AP |
| Padilla et al. (2021), *Electronics* | Record only | Toolkits compute AP differently; IoU illustration (figure number unknown) |
| Sokolova & Lapalme (2009), *IP&M* | Record only | Macro vs micro averaging |
| Brodersen et al. (2010), ICPR | Record only | Balanced accuracy = mean per-class recall |
| Efron & Tibshirani (1993) | Record only | Percentile and BCa bootstrap intervals |
| Field & Welsh (2007), *JRSS-B* | Record only | Resampling whole clusters keeps within-cluster correlation: basis for the image-level bootstrap |
| Bouthillier et al. (2021), MLSys | Page-checked | Seed, data and hyperparameter variance "impact markedly the results"; 51× cheaper estimator |
| Picard (2021), arXiv | Page-checked, PREPRINT | Up to 10⁴ seeds; outlier seeds easy to find |
| Nosek et al. (2018), *PNAS*; Parker et al. (2019); Fraser et al. (2018) | Record only | Pre-registration separates confirmatory from exploratory analysis; reported deviations are acceptable; QRPs common in ecology |
| PMLR vol. 148 (2020) | Page-checked (title) | NeurIPS workshop on pre-registration in ML |

No peer-reviewed paper applies an image-clustered bootstrap specifically to detection AP or recall. Present it as an application of Field & Welsh. Cawley & Talbot (2010) and Davison & Hinkley (1997) are **unverified**.

## Verdicts on the current citations: ten keep, ten correct, seven drop

The table covers every citation the research brief named as being in the current chapter or requested for checking. The chapter text itself was not part of the notes, so citations outside this list have no verdict yet. Corrections are listed concretely so they can be applied directly.

| Citation as given | Verdict | Reason and correction |
|---|---|---|
| Alshahrani et al. (2024), ETASR, "97.8% YOLOv8" | **Correct** | Real (DOI 10.48084/etasr.8044), but it classifies **5 coral species** with YOLOv8l on 1,187 augmented images and reports no test protocol. Move it out of any health or bleaching sentence; cite it as species classification only ([ETASR](https://www.etasr.com/index.php/ETASR/article/view/8044)) |
| Anwarul & Tanwar (2025), CoralClassify | **Keep** | Numbers correct (87.64% acc); binary task; conference proceedings, so supporting use only; confirm the DOI (10.1016/j.procs.2025.03.310 per one index) |
| Menaga et al. (2025), ICSICE | **Keep (optional, low weight)** | Exists; no numbers retrieved; cite only for "ResNet competitive with VGG16 on binary health" |
| Wang et al. (2024), ML-Net | **Keep** | Correct; state that it is binary |
| Gómez-Ríos et al. (2019) | **Keep** | Correct; confirm vol. 118, pp. 315–328 |
| Mahmood et al. (2020), ResFeats | **Keep** | Correct |
| Mahmood et al. (2017), handbook chapter | **Keep (secondary)** | Review chapter; use ResFeats for claims |
| Goodwin et al. (2022) | **Keep** | Correct; general review only |
| Terven et al. (2023) | **Keep** | Check the date on the DOI page (one index says Feb 2024; vol. 5 implies 2023) |
| Redmon et al. (2016) | **Keep after check** | Metadata recalled, not fetched; confirm on CVF |
| "Younes et al. (2024)" / Ouassine et al. | **Correct** | Same paper (arXiv 2405.14879). First author is **Ouassine, Y.**; ECAI 2023 workshop (Springer 2024); the model is **YOLOv5**, not YOLOv8 |
| Ali & Zhang (2024) | **Correct** | First author is **Momina Liaqat Ali** (Ali, M. L.) |
| González-Rivero et al. (2016) | **Correct** | Venue is ***Remote Sensing* 8(1): 30**, not *Aquatic Conservation* |
| Licuanan et al. (2019), "1,064 sites" | **Correct** | The paper reports **307 stations** (206 + 101); 1,064 is unsupported |
| "Ferreira" YOLO + ResNet heat-staking example | **Correct** | The paper is **Jung & Rhee (2022)**, *Sustainability* 14(23): 15892 |
| Elazab, Gab-Allah & Elmogy (2024) | **Correct or drop** | YOLOv5 with a ResNet50 backbone + XGBoost grader; not a clean YOLO-crop → ResNet cascade |
| Leorna & Brinkman (2022) | **Correct** | Venue is ***Ecological Informatics* 72, 101876**, not *Remote Sensing in Ecology and Conservation*; content unverified |
| Raine et al. (2024) survey | **Correct** | Label as **arXiv preprint 2411.11287**; no journal version |
| Chen et al. (2020), "Perceptual underwater image enhancement…" | **Hold** | Unverified (possibly IEEE TCSVT 2021); cite Chen, Lu et al. (2020) "Reveal of Domain Effect" instead |
| Salman et al. (2023) | **Drop** | Not found; known Salman papers are on fish |
| Perry et al. (2022), *Ecosystems* | **Drop** | Not found; Perry-group 2022 papers are carbonate budgets, not deep learning |
| Vyshnav et al. (2024), OCEANS | **Drop** | No record found |
| Bautista-Hernández et al. (2022), CONESCAPAN | **Drop** | No record found |
| Patel et al. (2024), theacademic.in | **Drop** | Not found; the venue is not a recognised indexed outlet |
| Ferreira et al. (2024, NCA; 2025, *Evolving Systems*) | **Drop** | Not found |
| Blog sources (V7 Labs, Roboflow blog, Machine Learning Mastery) | **Drop** | Replace with Kapoor & Narayanan 2023, Hastie et al. 2009, Padilla et al. 2021, Sokolova & Lapalme 2009 |
| Face-mask detect-then-classify example | **Unchecked** | Not verified; replace with Knausgård et al. (2022) or Jung & Rhee (2022) |

## Claims the chapter must not make

Each claim below either lacks support in what was read or contradicts a source. The right-hand column gives the defensible wording.

| Do not claim | Why | Say instead |
|---|---|---|
| Alshahrani et al. reached 97.8% on coral health/bleaching | It is species classification | "…classified five coral species at 97.8% (YOLOv8l)" |
| Ouassine et al. used YOLOv8 (2024) | It used YOLOv5 | YOLOv5 (2024); YOLOv8 + DeepSORT (2025) |
| Philippine monitoring covers 1,064 sites | The paper reports 307 stations | 166 (2017) and 206 + 101 (2019) stations |
| Carpenter & Springer named the Verde Island Passage | The paper says "central Philippines"; the VIP link and "1,736 species" are news-sourced | "the central Philippines … the VIP is often called the 'center of the center'" |
| A one-class detector + classifier is proven better than a multi-class detector for coral | No controlled comparison found | Crops beat whole images (Gadot; Norouzzadeh); the cascade separates label sources |
| Prior work published inter-observer kappa for LC/PB/DC/DCA | None found | Closest analogues: genus-level kappa (Beijbom 2015) and life forms 74 ± 16% (Ninio 2003) |
| PB is a defined standard category | No source defines it; it falls in the intermediate percent-bleached classes | Describe PB as the intermediate, most ambiguous grade |
| Prior studies classify detected CoralNet colony patches into four health classes | Not found in this search | "No such study was found in this search" |
| Tint/style-transfer augmentation has a coral-detection precedent | Not found | Reason from Chen et al. 2020; cite own det_val evidence |
| The thesis's macro-F1 is lower or higher than the 86–88% benchmarks | Binary web-image tasks are not comparable | Contrast the tasks explicitly |
| The E3x combined detector is Weighted Boxes Fusion | It is a unanimous-vote scheme | "a consensus rule related to WBF" |
| The 3-seed ensemble follows Lakshminarayanan et al. in full | Adversarial training not used | "following the ensembling part of…" |
| Rotation TTA or augmentation reliably helps on coral patches | Gómez-Ríos <1%; Knausgård lower with aug; Shanmugam caveat | TTA was checked on validation data |
| Class weighting is the recommended imbalance fix | Buda 2018 found oversampling dominant | Class weighting as a reasonable, cited-honestly choice |
| Coral cover or 2024 bleaching numbers for Puerto Galera / Calapan / VIP | None found | Use national figures |
| Quantified global mortality from the 2023–2025 event | No peer-reviewed synthesis found | Heat-stress extent only (84%, NOAA 2026) |
| Beijbom 2012's own accuracy was 80–83% | Figures come from talks and slides | Cite only the dataset and qualitative claims |
| YOLOv8m's COCO AP, from Terven et al. | Only YOLOv8x is given | Cite the Ultralytics table with version and date, or omit |
| Any claim resting on the PubMed YOLOv8 → ResNet50 coral paper, PMC7692791, Hoegh-Guldberg 1999, Hughes 2018, Couch 2021, Obura 2015, Dietterich 2000, Geng 2021, Cawley & Talbot 2010, Davison & Hinkley 1997, Akyon 2022 (SAHI) | Unverified | Verify first or leave out |

## Figures: one is cleared for reuse, the rest need a licence check or a redraw

Beijbom et al. (2015) is the only source whose licence (CC0) and figure numbers were both confirmed on the page ([PLOS ONE](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0130312)). The others below are openly licensed according to the publisher's record or default policy, but their figure numbers or article-level licence were not seen, so check each before use. Terven et al.'s YOLOv8 diagram carries a further condition: its caption says it is "based in" an external reference [115], so the original's licence also applies. Since Rai's diagram style calls for minimal workflow boxes with no numbers, the pipeline, ResNet and YOLO schematics are better redrawn in any case.

| Source | Figure | URL | Licence | Status |
|---|---|---|---|---|
| Beijbom et al. 2015 | Fig 1 (photo-quadrats, 4 sites), Fig 2 (kappa vs automation), Fig 5 (cover differences, 95% CI), S3 Fig (confusion matrices) | [PLOS ONE](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0130312) | CC0 (page-checked) | **Reusable**; attribute as good practice |
| Terven et al. 2023 (arXiv v6) | Fig 17 "YOLOv8 Architecture" | [arXiv HTML](https://arxiv.org/html/2304.00501v6) | CC BY 4.0 (page) | Conditional: derived from ref. [115], whose licence is unknown |
| Rivera-Sosa et al. 2025 | Fig 2 (method typology by scale), Fig 6 (bleaching metrics from eight methods; itself modified from Bongaerts et al. 2021) | [Frontiers](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2025.1547870/full) | Probably CC BY 4.0 | VALIDATE licence line; Fig 6 is already an adaptation |
| Williams et al. 2019 | Figure numbers not recorded | [Frontiers](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2019.00222/full) | CC BY 4.0 | Pick figure, then reuse |
| Schneider et al. 2020 | Trained vs untrained location results (no. unchecked) | [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7141055/) | CC BY 4.0 | Check figure number |
| Kapoor & Narayanan 2023 | Leakage taxonomy/survey (no. unchecked) | [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10499856/) | CC BY | Check figure number |
| Padilla et al. 2021 | IoU illustration, PR/AP diagrams (no. unchecked) | [PDF](https://www.mdpi.com/2079-9292/10/3/279/pdf?version=1611566795) | CC BY 4.0 | Check figure number |
| Barz & Denzler 2020 | Near-duplicate example pairs (no. unchecked) | [arXiv](https://arxiv.org/abs/1902.00423) | CC BY 4.0 | Check figure number |
| Jung & Rhee 2022 | Fig 4 (YOLOv5 + ResNet network) | [MDPI](https://mdpi.com/2071-1050/14/23/15892) | MDPI default CC BY (not seen) | VALIDATE |
| Reimer et al. 2024; González-Rivero et al. 2020; Ditria et al. 2020; Alshahrani et al. 2024; Goodwin et al. 2022; Fraser et al. 2018; McHugh 2012 | Not identified | see section tables | CC BY per record | Possible, figure not chosen |

These must be **redrawn** (cite "adapted from"): the ResNet residual block (He et al. 2016, IEEE/CVF copyright); the underwater attenuation/backscatter model (Akkaynak & Treibitz 2018/2019, CVF/IEEE); the blocked-CV diagram (Roberts et al. 2017, closed access); the MegaDetector pipeline (Beery et al. 2019, arXiv non-exclusive licence); anything from Everingham et al., Sokolova & Lapalme, Field & Welsh and Padilla et al. 2020 (IWSSIP, IEEE); Ultralytics documentation images (licence unchecked); and the CoralWatch health chart (licence unknown). NOAA Coral Reef Watch images are probably US public domain, but check NOAA's image policy first. No openly licensed figure of coral health class examples, bleaching mechanism or photo-quadrat layout was found, so the thesis's own CoralNet patches (with permission from the data owners) are the natural choice for the LC/PB/DC/DCA example figure.

## Conclusion

The revised chapter can make a stronger argument than the current one, built on what the literature actually measures. Experts disagree more as categories get finer, automation agrees with experts on cover far better than on individual points, and models lose a large share of their accuracy at new locations. Each of these facts motivates one design choice in the pipeline: expert review and kappa reporting, a one-class detector, and training-side colour adaptation with fine-tuning on target images. The gaps found are just as useful. No published study grades detected colonies from Philippine photo-quadrats into four health classes, none tests a coral detector across datasets against biologist boxes, and none reports agreement on health classes. Framed as "not found in this search", these gaps define the thesis's contribution more honestly than benchmark comparisons that do not apply.

Before submission, the most valuable remaining work is to turn the record-only sources that carry headline numbers into page-checked ones: Licuanan 2017/2019, Ninio 2003, González-Rivero 2020, Gadot 2024, Knausgård 2022 and Hastie et al. sec. 7.2. Rivera-Sosa et al.'s licence and full author list should be confirmed, and the PubMed YOLOv8 → ResNet50 coral paper should be resolved, because if it is real it becomes the nearest precedent and must be discussed.

## References (APA 7)

Entries marked ‡ have author initials, a full author list or a title that the notes did not record. Where such details appear in a ‡ entry, they come from general bibliographic knowledge, not from this session's checks, and must be confirmed on the DOI page before submission. "[VALIDATE]" flags a detail the notes marked as unconfirmed. Unverified sources are not listed.

Akkaynak, D., & Treibitz, T. (2018). A revised underwater image formation model. In *Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition* (pp. 6723–6732). https://doi.org/10.1109/CVPR.2018.00703

Akkaynak, D., & Treibitz, T. (2019). Sea-thru: A method for removing water from underwater images. In *Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition* (pp. 1682–1691). https://doi.org/10.1109/CVPR.2019.00178

Ali, M. L., & Zhang, Z. (2024). The YOLO framework: A comprehensive review of evolution, applications, and benchmarks in object detection. *Computers, 13*(12), 336. https://doi.org/10.3390/computers13120336

Alshahrani, A., Ali, H., Saif, E., Alsayed, M., & Alshareef, F. (2024). [Title to confirm on the article page]. *Engineering, Technology & Applied Science Research, 14*(5), 16478–16485. https://doi.org/10.48084/etasr.8044

Anwarul, S., & Tanwar, R. (2025). CoralClassify: Advancing coral health monitoring using deep learning. *Procedia Computer Science, 259*, 88–97. https://doi.org/10.1016/j.procs.2025.03.310 [VALIDATE DOI]

Barz, B., & Denzler, J. (2020). Do we train on test data? Purging CIFAR of near-duplicates. *Journal of Imaging, 6*(6), 41. https://doi.org/10.3390/jimaging6060041

Beery, S., Morris, D., & Yang, S. ‡ (2019). *Efficient pipeline for camera trap image review* [Workshop paper, KDD 2019 Data Mining and AI for Conservation Workshop]. arXiv. https://doi.org/10.48550/arXiv.1907.06772

Beery, S., Van Horn, G., & Perona, P. (2018). Recognition in terra incognita. In *Computer Vision – ECCV 2018* (Lecture Notes in Computer Science, Vol. 11220, pp. 472–489 [VALIDATE: another note gives 456–473]). Springer. https://doi.org/10.1007/978-3-030-01270-0_28

Beijbom, O., Edmunds, P. J., Kline, D. I., Mitchell, B. G., & Kriegman, D. ‡ (2012). Automated annotation of coral reef survey images. In *2012 IEEE Conference on Computer Vision and Pattern Recognition* (IEEE Xplore 6247798) [DOI not recorded]. https://ieeexplore.ieee.org/abstract/document/6247798

Beijbom, O., Edmunds, P. J., Roelfsema, C., Smith, J., Kline, D. I., Neal, B. P., Dunlap, M. J., Moriarty, V., Fan, T.-Y., Tan, C.-J., Chan, S., Treibitz, T., Gamst, A., Mitchell, B. G., & Kriegman, D. (2015). Towards automated annotation of benthic survey images: Variability of human experts and operational modes of automation. *PLOS ONE, 10*(7), e0130312. https://doi.org/10.1371/journal.pone.0130312

Bouthillier, X., Delaunay, P., Bronzi, M., Trofimov, A., Nichyporuk, B., Szeto, J., Mohammadi Sepahvand, N., Raff, E., Madan, K., Voleti, V., Ebrahimi Kahou, S., Michalski, V., Arbel, T., Pal, C., Varoquaux, G., & Vincent, P. (2021). Accounting for variance in machine learning benchmarks. *Proceedings of Machine Learning and Systems, 3*. https://proceedings.mlsys.org/paper_files/paper/2021/hash/0184b0cd3cfb185989f858a1d9f5c1eb-Abstract.html

Brodersen, K. H., Ong, C. S., Stephan, K. E., & Buhmann, J. M. (2010). The balanced accuracy and its posterior distribution. In *2010 20th International Conference on Pattern Recognition* (pp. 3121–3124). https://doi.org/10.1109/ICPR.2010.764

Buda, M., Maki, A., & Mazurowski, M. A. ‡ (2018). A systematic study of the class imbalance problem in convolutional neural networks [title to confirm]. *Neural Networks, 106*, 249–259. https://doi.org/10.1016/j.neunet.2018.07.011

Carpenter, K. E., & Springer, V. G. (2005). The center of the center of marine shore fish biodiversity: The Philippine Islands. *Environmental Biology of Fishes, 72*(4), 467–480. https://doi.org/10.1007/s10641-004-3154-4

Chen, X., Lu, Y., Wu, Z., Yu, J., & Wen, L. (2020). *Reveal of domain effect: How visual restoration contributes to object detection in aquatic scenes* [Preprint]. arXiv. https://doi.org/10.48550/arXiv.2003.01913

Cohen, J. (1960). A coefficient of agreement for nominal scales. *Educational and Psychological Measurement, 20*(1), 37–46. https://doi.org/10.1177/001316446002000104

Cordero et al. ‡ (2026). Coral Intel: A YOLOv8 deep learning framework for monitoring Caribbean corals. *Intelligent Marine Technology and Systems, 4*(1), 18. https://doi.org/10.1007/s44295-026-00107-5

Dieleman, S., Willett, K. W., & Dambre, J. ‡ (2015). Rotation-invariant convolutional neural networks for galaxy morphology prediction. *Monthly Notices of the Royal Astronomical Society, 450*(2), 1441–1459. https://doi.org/10.1093/mnras/stv632

Ditria, E. M., Lopez-Marcano, S., Sievers, M., Jinks, E. L., Brown, C. J., & Connolly, R. M. (2020). Automating the analysis of fish abundance using object detection: Optimizing animal ecology with deep learning. *Frontiers in Marine Science, 7*, 429. https://doi.org/10.3389/fmars.2020.00429

Doig et al. ‡ (2024). [Title to confirm] [Preprint]. arXiv. https://doi.org/10.48550/arXiv.2406.01932

Efron, B., & Tibshirani, R. J. (1993). *An introduction to the bootstrap*. Chapman & Hall/CRC. https://doi.org/10.1201/9780429246593

Elazab, N., Gab-Allah, W. A., & Elmogy, M. ‡ (2024). A multi-class brain tumor grading system based on histopathological images using a hybrid YOLO and RESNET networks. *Scientific Reports, 14*, 4584. https://doi.org/10.1038/s41598-024-54864-6

English, S., Wilkinson, C., & Baker, V. (Eds.). (1997). *Survey manual for tropical marine resources* (2nd ed.). Australian Institute of Marine Science.

Everingham, M., Van Gool, L., Williams, C. K. I., Winn, J., & Zisserman, A. (2010). The PASCAL Visual Object Classes (VOC) challenge. *International Journal of Computer Vision, 88*(2), 303–338. https://doi.org/10.1007/s11263-009-0275-4

Everingham, M., Eslami, S. M. A., Van Gool, L., Williams, C. K. I., Winn, J., & Zisserman, A. (2015). The PASCAL Visual Object Classes challenge: A retrospective. *International Journal of Computer Vision, 111*(1), 98–136. https://doi.org/10.1007/s11263-014-0733-5

Fennell, Beirne, & Burton ‡ (2022). Use of object detection in camera trap image identification: Assessing a method to rapidly and accurately classify human and animal detections for research and application in recreation ecology. *Global Ecology and Conservation, 35*, e02104. https://doi.org/10.1016/j.gecco.2022.e02104

Field, C. A., & Welsh, A. H. (2007). Bootstrapping clustered data. *Journal of the Royal Statistical Society: Series B (Statistical Methodology), 69*(3), 369–390. https://doi.org/10.1111/j.1467-9868.2007.00593.x

Fraser, H., Parker, T., Nakagawa, S., Barnett, A., & Fidler, F. (2018). Questionable research practices in ecology and evolution. *PLOS ONE, 13*(7), e0200303. https://doi.org/10.1371/journal.pone.0200303

Fujise, L., et al. ‡ (2014). Moderate thermal stress causes active and immediate expulsion of photosynthetically damaged zooxanthellae (*Symbiodinium*) from corals. *PLOS ONE, 9*(12), e114321. https://doi.org/10.1371/journal.pone.0114321

Gadot et al. ‡ (2024). To crop or not to crop: Comparing whole-image and cropped classification on a large dataset of camera trap images. *IET Computer Vision, 18*(8) [pages to confirm]. https://doi.org/10.1049/cvi2.12318

Gómez-Ríos, A., Tabik, S., Luengo, J., Shihavuddin, A., Krawczyk, B., & Herrera, F. ‡ (2019). [Title to confirm from arXiv 1804.00516]. *Expert Systems with Applications, 118*, 315–328 [VALIDATE vol./pages]. https://doi.org/10.1016/j.eswa.2018.10.010

González-Rivero et al. ‡ (2016). Scaling up ecological measurements of coral reefs using semi-automated field image collection and analysis. *Remote Sensing, 8*(1), 30. https://doi.org/10.3390/rs8010030

González-Rivero, M., Beijbom, O., Rodriguez-Ramirez, A., Bryant, D. E. P., Ganase, A., Gonzalez-Marrero, Y., Herrera-Reveles, A., Kennedy, E. V., Kim, C. J. S., Lopez-Marcano, S., Markey, K., Neal, B. P., Osborne, K., Reyes-Nivia, C., Sampayo, E. M., Stolberg, K., Taylor, A., Vercelloni, J., Wyatt, M., & Hoegh-Guldberg, O. (2020). Monitoring of coral reefs using artificial intelligence: A feasible and cost-effective approach. *Remote Sensing, 12*(3), 489. https://doi.org/10.3390/rs12030489 [VALIDATE author list]

Goodwin et al. ‡ (2022). Unlocking the potential of deep learning for marine ecology: Overview, applications, and outlook. *ICES Journal of Marine Science, 79*(2), 319–336. https://doi.org/10.1093/icesjms/fsab255

Han et al. ‡ (2023). [Few-shot domain-adaptive underwater object detection; title to confirm]. *Frontiers in Marine Science*. https://doi.org/10.3389/fmars.2023.1151112 [VALIDATE DOI]

Hastie, T., Tibshirani, R., & Friedman, J. (2009). *The elements of statistical learning: Data mining, inference, and prediction* (2nd ed.). Springer. https://doi.org/10.1007/978-0-387-84858-7

He, K., Zhang, X., Ren, S., & Sun, J. ‡ (2016). Deep residual learning for image recognition. In *Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition* (pp. 770–778). https://doi.org/10.1109/CVPR.2016.90

Hughes, T. P., et al. ‡ (2017). Global warming and recurrent mass bleaching of corals. *Nature, 543*, 373–377. https://doi.org/10.1038/nature21707

Jung, H., & Rhee, J. (2022). Application of YOLO and ResNet in heat staking process inspection. *Sustainability, 14*(23), 15892. https://doi.org/10.3390/su142315892

Kapoor, S., & Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based science. *Patterns, 4*(9), 100804. https://doi.org/10.1016/j.patter.2023.100804

Kaufman, S., Rosset, S., Perlich, C., & Stitelman, O. (2012). Leakage in data mining: Formulation, detection, and avoidance. *ACM Transactions on Knowledge Discovery from Data, 6*(4), Article 15. https://doi.org/10.1145/2382577.2382579

Knausgård et al. ‡ (2022). Temperate fish detection and classification: A deep learning based approach. *Applied Intelligence, 52*, 6988–7001 [online 2021; DOI not recorded; arXiv 2005.07518].

Kornblith, S., Shlens, J., & Le, Q. V. ‡ (2019). Do better ImageNet models transfer better? In *Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition* (pp. 2661–2671) [DOI not recorded]. https://openaccess.thecvf.com/content_CVPR_2019/html/Kornblith_Do_Better_ImageNet_Models_Transfer_Better_CVPR_2019_paper.html

Kuhn, M., & Johnson, K. (2013). *Applied predictive modeling*. Springer. https://doi.org/10.1007/978-1-4614-6849-3

Lakshminarayanan, B., Pritzel, A., & Blundell, C. ‡ (2017). Simple and scalable predictive uncertainty estimation using deep ensembles. In *Advances in Neural Information Processing Systems 30* (pp. 6402–6413). https://proceedings.neurips.cc/paper/2017/hash/9ef2ed4b7fd2c810847ffa5fa85bce38-Abstract.html

Landis, J. R., & Koch, G. G. (1977). The measurement of observer agreement for categorical data. *Biometrics, 33*(1), 159–174. https://doi.org/10.2307/2529310

Leorna, S., & Brinkman, T. J. (2022). Human vs. machine: Detecting wildlife in camera trap images. *Ecological Informatics, 72*, 101876 [DOI not recorded].

Licuanan, W. Y., Robles, R., Dygico, M., Songco, A., & van Woesik, R. (2017). Initial findings of the nationwide assessment of Philippine coral reefs. *Philippine Journal of Science, 146*(2), 177–185. https://philjournalsci.dost.gov.ph/53-vol-146-no-2-june-2017/640-initial-findings-of-the-nationwide-assessment-of-philippine-coral-reefs [VALIDATE author list; no DOI recorded]

Licuanan, W. Y., Robles, R., & Reyes, M. (2019). Status and recent trends in coral reefs of the Philippines. *Marine Pollution Bulletin, 142*, 544–550. https://doi.org/10.1016/j.marpolbul.2019.04.013 [VALIDATE DOI]

Mahmood, A., Bennamoun, M., An, S., Sohel, F., Boussaid, F., Hovey, R., Kendrick, G., & Fisher, R. B. ‡ (2017). Deep learning for coral classification. In P. Samui, S. S. Roy, & V. E. Balas (Eds.), *Handbook of neural computation* (pp. 383–401). Academic Press. https://doi.org/10.1016/B978-0-12-811318-9.00021-1 [initials to confirm]

Mahmood, A., Bennamoun, M., An, S., Sohel, F., & Boussaid, F. ‡ (2020). ResFeats: Residual network based features for underwater image classification. *Image and Vision Computing, 93*, 103811. https://doi.org/10.1016/j.imavis.2019.09.002 [initials to confirm]

McHugh, M. L. (2012). Interrater reliability: The kappa statistic. *Biochemia Medica, 22*(3), 276–282. https://doi.org/10.11613/BM.2012.031

Menaga, D., Lemi Deborah, S., & Makizhna, M. (2025). Deep learning models for coral reef health classification: MobileNetV2, VGG16 and ResNet. In *Proceedings of ICSICE 2024* (Advances in Computer Science Research, pp. 1241–1251). Atlantis Press. https://doi.org/10.2991/978-94-6463-718-2_103

Moshkov, Mathe, Kertesz-Farkas, Hollandi, & Horvath ‡ (2020). Test-time augmentation for deep learning-based cell segmentation on microscopy images. *Scientific Reports, 10*, 5068. https://doi.org/10.1038/s41598-020-61808-3 (Author Correction: https://doi.org/10.1038/s41598-021-81801-8)

NOAA National Environmental Satellite, Data, and Information Service. (2026, June 2). *World's fourth mass coral bleaching event likely ended in 2025*. https://www.nesdis.noaa.gov/news/worlds-fourth-mass-coral-bleaching-event-likely-ended-2025

Ninio, R., Delean, S., Osborne, K., & Sweatman, H. (2003). Estimating cover of benthic organisms from underwater video images: Variability associated with multiple observers. *Marine Ecology Progress Series, 265*, 107–116. https://doi.org/10.3354/meps265107 [VALIDATE DOI]

Norouzzadeh et al. ‡ (2021). A deep active learning system for species identification and counting in camera trap images. *Methods in Ecology and Evolution, 12*(1), 150–161. https://doi.org/10.1111/2041-210X.13504

Northcutt, C. G., Athalye, A., & Mueller, J. (2021). Pervasive label errors in test sets destabilize machine learning benchmarks. In *Proceedings of the Neural Information Processing Systems Track on Datasets and Benchmarks*. https://doi.org/10.48550/arXiv.2103.14749

Nosek, B. A., Ebersole, C. R., DeHaven, A. C., & Mellor, D. T. (2018). The preregistration revolution. *Proceedings of the National Academy of Sciences, 115*(11), 2600–2606. https://doi.org/10.1073/pnas.1708274114

Ouassine, Y., Zahir, J., Conruyt, N., Kayal, M., Martin, P. A., Chenin, E., Bigot, L., & Vignes Lebbe, R. (2024). Automatic coral detection with YOLO: A deep learning approach for efficient and accurate coral reef monitoring. In *ECAI 2023 International Workshops* (pp. 170–177) [editors and series to confirm]. Springer. https://doi.org/10.1007/978-3-031-50485-3_16

Ouassine, Y., Zahir, J., et al. ‡ (2025). Deep learning for automated coral reef monitoring: A novel system based on YOLOv8 detection and DeepSORT tracking. *Ecological Informatics, 89*, 103170 [DOI not recorded].

Padilla, R., Passos, W. L., Dias, T. L. B., Netto, S. L., & da Silva, E. A. B. (2021). A comparative analysis of object detection metrics with a companion open-source toolkit. *Electronics, 10*(3), 279. https://doi.org/10.3390/electronics10030279

Parker, T. H., Fraser, H., & Nakagawa, S. (2019). Making conservation science more reliable with preregistration and registered reports. *Conservation Biology, 33*(4), 747–750. https://doi.org/10.1111/cobi.13342

Picard, D. (2021). *Torch.manual_seed(3407) is all you need: On the influence of random seeds in deep learning architectures for computer vision* [Preprint]. arXiv. https://doi.org/10.48550/arXiv.2109.08203

Raine et al. ‡ (2024). *Reducing label dependency for underwater scene understanding: A survey of datasets, techniques and applications* [Preprint]. arXiv. https://doi.org/10.48550/arXiv.2411.11287

Raschka, S. (2018). *Model evaluation, model selection, and algorithm selection in machine learning* [Preprint]. arXiv. https://doi.org/10.48550/arXiv.1811.12808

Reimer, J. D., et al. ‡ (2024). The fourth global coral bleaching event: Where do we go from here? *Coral Reefs, 43*(4), 1121–1125. https://doi.org/10.1007/s00338-024-02504-w [VALIDATE author list and order]

Rivera-Sosa, A., Muñiz-Castillo, A. I., Charo, B., Asner, G. P., Roelfsema, C. M., Donner, S. D., Bambic, B. D., Bonelli, A. G., Pomeroy, M., Manzello, D., Martin, P., Fox, H. E., et al. ‡ (2025). Six decades of global coral bleaching monitoring: A review of methods and call for enhanced standardization and coordination. *Frontiers in Marine Science, 12*, 1547870. https://doi.org/10.3389/fmars.2025.1547870 [three further authors to add]

Roberts, D. R., Bahn, V., Ciuti, S., Boyce, M. S., Elith, J., Guillera-Arroita, G., Hauenstein, S., Lahoz-Monfort, J. J., Schröder, B., Thuiller, W., Warton, D. I., Wintle, B. A., Hartig, F., & Dormann, C. F. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography, 40*(8), 913–929. https://doi.org/10.1111/ecog.02881

Schneider, S., Greenberg, S., Taylor, G. W., & Kremer, S. C. (2020). Three critical factors affecting automated image species recognition performance for camera traps. *Ecology and Evolution, 10*(7), 3503–3517. https://doi.org/10.1002/ece3.6147

Shanmugam, D., Blalock, D., Balakrishnan, G., & Guttag, J. ‡ (2021). Better aggregation in test-time augmentation. In *Proceedings of the IEEE/CVF International Conference on Computer Vision* (pp. 1214–1223) [DOI not recorded]. https://openaccess.thecvf.com/content/ICCV2021/html/Shanmugam_Better_Aggregation_in_Test-Time_Augmentation_ICCV_2021_paper.html

Shao et al. ‡ (2024). *Deep learning for multi-label classification of coral conditions in the Indo-Pacific via underwater photogrammetry* [Preprint; journal version in *Aquatic Conservation* to VALIDATE]. arXiv. https://doi.org/10.48550/arXiv.2403.05930

Siebeck, U. E., Marshall, N. J., Klüter, A., & Hoegh-Guldberg, O. (2006). Monitoring coral bleaching using a colour reference card. *Coral Reefs, 25*(3), 453–460. https://doi.org/10.1007/s00338-006-0123-8

Sokolova, M., & Lapalme, G. (2009). A systematic analysis of performance measures for classification tasks. *Information Processing & Management, 45*(4), 427–437. https://doi.org/10.1016/j.ipm.2009.03.002

Solovyev, R., Wang, W., & Gabruseva, T. (2021). Weighted boxes fusion: Ensembling boxes from different object detection models. *Image and Vision Computing, 107* [VALIDATE volume], 104117. https://doi.org/10.1016/j.imavis.2021.104117

Souter, D., Planes, S., Wicquart, J., Logan, M., Obura, D., & Staub, F. (Eds.). (2021). *Status of coral reefs of the world: 2020*. Global Coral Reef Monitoring Network / International Coral Reef Initiative / UNEP [VALIDATE editors; DOI not recorded]. https://www.unep.org/news-and-stories/press-release/rising-sea-surface-temperatures-driving-loss-14-percent-corals-2009

Terven, J., Córdova-Esparza, D.-M., & Romero-González, J.-A. (2023). A comprehensive review of YOLO architectures in computer vision: From YOLOv1 to YOLOv8 and YOLO-NAS. *Machine Learning and Knowledge Extraction, 5*(4), 83 [VALIDATE page range and year]. https://doi.org/10.3390/make5040083

Wang, S., et al. ‡ (2024). ML-Net: A multi-local perception network for healthy and bleached coral image classification. *Journal of Marine Science and Engineering, 12*(8), 1266. https://doi.org/10.3390/jmse12081266

Williams, Couch, Beijbom, Oliver, Vargas-Ángel, Schumacher, & Brainard ‡ (2019). Leveraging automated image analysis tools to transform our capacity to assess status and trends of coral reefs. *Frontiers in Marine Science, 6*, 222. https://doi.org/10.3389/fmars.2019.00222

Willi et al. ‡ (2019). Identifying animal species in camera trap images using deep learning and citizen science. *Methods in Ecology and Evolution, 10*, 80–91. https://doi.org/10.1111/2041-210X.13099

Xu, S., Zhang, M., Song, W., Mei, H., He, Q., & Liotta, A. (2023). A systematic review and analysis of deep learning-based underwater object detection. *Neurocomputing* [volume and pages to confirm]. https://doi.org/10.1016/j.neucom.2023.01.056
