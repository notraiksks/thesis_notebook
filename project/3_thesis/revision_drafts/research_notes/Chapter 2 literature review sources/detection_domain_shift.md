# Coral / underwater object detection with YOLO, and colour/domain shift between underwater datasets

Research notes, 2026-11-06. Verification level is marked on each item:
- VERIFIED-PAGE: the publisher page, arXiv page or proceedings page was fetched, or appeared in search results with matching metadata.
- VERIFIED-SEARCH: confirmed only from search snippets or indexes. Check the DOI before final citation.
- UNVERIFIED: not found, or only recalled from memory.

## Q1. YOLO family background (Redmon 2016; YOLOv8 software; Terven et al. 2023; Ali & Zhang 2024)

### Takeaway
Two reviews can be cited for YOLOv8 being anchor-free with a decoupled head. Terven, Córdova-Esparza & Romero-González (MAKE 2023; arXiv CC BY 4.0) gives the five sizes n/s/m/l/x and YOLOv8x 53.9% AP on COCO at 640 px. Ali & Zhang (Computers 2024) covers v1 to YOLO11. Note the correct first author: Momina Liaqat Ali.

### Cited Findings
- Terven, J., Córdova-Esparza, D.-M., & Romero-González, J.-A. "A Comprehensive Review of YOLO Architectures in Computer Vision: From YOLOv1 to YOLOv8 and YOLO-NAS." *Machine Learning and Knowledge Extraction* 5(4), 83. DOI 10.3390/make5040083. MDPI page: mdpi.com/2504-4990/5/4/83. arXiv preprint 2304.00501. VERIFIED-SEARCH for the journal record: the MDPI page returned HTTP 403 to the fetcher. One index gives the date as "February 2024", but the volume number 5 implies 2023. Check the date on the DOI page. — [MDPI](https://www.mdpi.com/2504-4990/5/4/83); [arXiv](https://arxiv.org/abs/2304.00501)
- The review states: "YOLOv8 uses an anchor-free model with a decoupled head to independently process objectness, classification, and regression tasks." The box loss is CIoU + DFL and the classification loss is binary cross-entropy. YOLOv8 is released in five scaled versions (YOLOv8n, s, m, l, x). YOLOv8x reaches 53.9% AP on MS COCO test-dev at 640 px, against 50.7% for YOLOv5 at the same input size. No AP is given for the smaller sizes in the passage read. VERIFIED-PAGE (arXiv v6 HTML). — [arXiv v6 HTML](https://arxiv.org/html/2304.00501v6)
- The review notes that from YOLOv2 onwards YOLO versions were anchor-based until YOLOX returned to an anchor-free design. VERIFIED-SEARCH. — [arXiv](https://arxiv.org/pdf/2304.00501)
- Ali, M. L., & Zhang, Z. (2024). "The YOLO Framework: A Comprehensive Review of Evolution, Applications, and Benchmarks in Object Detection." *Computers* 13(12), 336, published 14 Dec 2024, DOI 10.3390/computers13120336. It covers YOLOv1 to YOLO11, including anchor boxes, residual connections and training strategies, and the community-led releases (YOLOv5, YOLOv8). VERIFIED-SEARCH. — [MDPI](https://www.mdpi.com/2073-431X/13/12/336); [author page](https://mominalali.github.io/publication/2024-yolo-review)
- Redmon, J., Divvala, S., Girshick, R., & Farhadi, A. (2016). "You Only Look Once: Unified, Real-Time Object Detection." CVPR 2016, pp. 779–788, DOI 10.1109/CVPR.2016.91. UNVERIFIED in this session (metadata from memory, not fetched). Check it on the CVF page. — [CVF Open Access](https://openaccess.thecvf.com/content_cvpr_2016/html/Redmon_You_Only_Look_CVPR_2016_paper.html)
- Ultralytics YOLOv8 software citation as recommended in the repository: Jocher, G., Chaurasia, A., & Qiu, J. (2023). *Ultralytics YOLOv8* (version 8.0.0), https://github.com/ultralytics/ultralytics, licence AGPL-3.0. UNVERIFIED in this session (not fetched). Check the repository's CITATION.cff, and cite the version actually used (ultralytics 8.4.173 per CLAUDE.md). — [GitHub](https://github.com/ultralytics/ultralytics)

### Inferences
- Cite the anchor-free/decoupled-head claim and the n/s/m/l/x scaling to Terven et al. Do not cite Ultralytics docs pages for architecture claims.
- The thesis uses YOLOv8m. Terven et al. give a COCO AP only for YOLOv8x in the passage read. For the m-size COCO figure, cite the Ultralytics model table with a version and access date, or leave it out.

### Gaps
- MDPI full text not read (403). Check the final MAKE pagination and date at doi.org/10.3390/make5040083.
- Ali & Zhang full text not read, so no specific numbers from it.

## Q2. Coral detection with YOLO or other detectors in reef imagery (2019–2026), including requested verifications

### Takeaway
"Ouassine et al." and "Younes et al. (2024) arXiv 2405.14879" are the same paper. The arXiv page lists surnames first ("Ouassine Younes, Zahir Jihad, ..."), so the correct citation is Ouassine, Y., Zahir, J., et al. It is an ECAI 2023 workshop paper (Springer, 2024) using YOLOv5, not YOLOv8. The same group later published a peer-reviewed YOLOv8 + DeepSORT system in *Ecological Informatics* (2025). Vyshnav et al. (OCEANS 2024), Bautista-Hernández et al. (CONESCAPAN 2022) and Patel et al. (theacademic.in) could not be found.

### Cited Findings
- **Ouassine, Y., Zahir, J., Conruyt, N., Kayal, M., Martin, P. A., Chenin, E., Bigot, L., & Vignes Lebbe, R.** "Automatic Coral Detection with YOLO: A Deep Learning Approach for Efficient and Accurate Coral Reef Monitoring." In: ECAI 2023 International Workshops, Kraków (Sep 2023), pp. 170–177. Springer DOI 10.1007/978-3-031-50485-3_16. arXiv:2405.14879 (DOI 10.48550/arXiv.2405.14879). VERIFIED-PAGE. — [arXiv](https://arxiv.org/abs/2405.14879); [HAL](https://hal-cnam.archives-ouvertes.fr/UMI-209/hal-04526271v1)
  - On the "Younes et al." form: the arXiv listing puts surnames first, which explains why some citation tools produce "Younes et al.". The correct form is Ouassine, Y. et al. (2024). [Inference from the author order on arXiv.]
  - What it reports: a YOLOv5 detector, 400 original underwater images from reef videos (Réunion and the Scattered Islands), augmented to 580 images. Colonies are boxed with a single label "coral". The abstract claims the system generalizes to unseen images. The abstract gives no mAP. — [arXiv](https://arxiv.org/abs/2405.14879); [HAL / search summary](https://hal-auf.archives-ouvertes.fr/UMI-209/hal-04526271v1)
  - This paper is a close precedent for the thesis design: a single "coral" class with colony-level boxes.
- Ouassine, Y. et al. (2024). "Automatic coral morphotypes detection with YOLO," in the Springer series *Artificial Intelligence for Knowledge Management, Energy and Sustainability*. 280 original images; detection plus morphotype classification. VERIFIED-SEARCH (IRD record). — [IRD](https://www.documentation.ird.fr/hor/fdi:010094268)
- Ouassine, Y., Zahir, J., et al. (2025). "Deep learning for automated coral reef monitoring: a novel system based on YOLOv8 detection and DeepSORT tracking." *Ecological Informatics* 89, 103170 (received 15 Feb 2025, accepted 27 Apr 2025). Coral detection and tracking in video transects at an outer-reef site in New Caledonia (2021 vs 2022), evaluated with precision, MOTA, MOTP and IDF1. Numbers not retrieved. Full author list not verified. VERIFIED-SEARCH. — [IRD full text](https://horizon.documentation.ird.fr/exl-doc/pleins_textes/2025-07/010093568.pdf); [IRD record](https://www.documentation.ird.fr/hor/fdi:010093568)
- Cordero et al. (2026). "Coral Intel: a YOLOv8 deep learning framework for monitoring Caribbean corals." *Intelligent Marine Technology and Systems* 4(1), 18, DOI 10.1007/s44295-026-00107-5. YOLOv8 on Caribbean scleractinian coral images, with a prototype web app. Metrics not retrieved. VERIFIED-SEARCH. — [Journal page](https://journal.hep.com.cn/imtas/EN/10.1007/s44295-026-00107-5)
- A follow-up preprint from the Coral Intel group (Preprints.org 202609.1583, not peer reviewed) uses YOLO instance segmentation on more than 9,500 hand-annotated images of 57 species. It states that the earlier bounding boxes "can omit important spatial details". — [Preprints.org](https://www.preprints.org/manuscript/202609.1583/v2)
- Red Sea coral health study, *Engineering, Technology & Applied Science Research* (ETASR) article 10324: YOLOv8 vs YOLOv9 on an augmented set of 10,285 images (healthy, bleached, dead). mAP 88% for YOLOv8 and 89% for YOLOv9. Authors not retrieved. ETASR is a lower-tier open-access journal, so use it with care. VERIFIED-SEARCH. — [ETASR](https://www.etasr.com/index.php/ETASR/article/view/10324)
- Lu et al. (2025). SCoralDet, a YOLO-based soft-coral detector, *Ecological Informatics*. Details not retrieved. VERIFIED-SEARCH (mentioned in a search summary only). — [DOAJ listing, Ecological Informatics Mar 2025](https://doaj.org/article/00d9436dc47d4d55ad6886e1497c8c05)
- **Vyshnav et al. (2024), OCEANS 2024 Singapore:** NOT FOUND. A search for the author and venue returned no matching record. UNVERIFIED; do not cite until an IEEE Xplore DOI is located. — [search returned only unrelated Ouassine records](https://arxiv.org/pdf/2405.14879)
- **Bautista-Hernández et al. (2022), CONESCAPAN:** NOT FOUND. No matching record turned up. UNVERIFIED; do not cite without an IEEE Xplore DOI. — (no source found)
- **Patel et al. (2024), theacademic.in, YOLOv8 bleaching:** NOT FOUND. The site "theacademic.in" (*The Academic* journal) did not appear in the results. In my assessment (not from a source), it is not a recognised indexed venue and may be a predatory or low-quality outlet. Do not cite. If bleaching-detection prior work is needed, use the ETASR Red Sea paper (with care) or the *Indian Journal of Geo-Marine Sciences* (Dec 2024) bleaching study, whose model is unverified. — [IJMS download](https://or.niscpr.res.in/index.php/IJMS/article/download/13956/5585/125788)

### Inferences
- The most defensible peer-reviewed coral-YOLO precedents are Ouassine et al. (2024, workshop; 2025, *Ecological Informatics*) and Cordero et al. (2026). Their test images come from the same domain as their training images, so none of them reports a cross-dataset test against expert boxes as the thesis does.
- No Philippine or wider Indo-Pacific coral-detection YOLO study was found in this search. New Caledonia (Ouassine 2025) and Réunion are Indo-Pacific sites, but not Philippine.

### Gaps
- mAP and precision values for Ouassine 2024/2025 and Coral Intel were not retrieved; their full texts need reading.
- No Philippine coral detection paper found. A dedicated search (e.g. "Philippines coral YOLO", the CoralNet Philippines sources) is still to do.
- Earlier non-YOLO coral detection (2019–2022, e.g. Faster R-CNN on reef imagery) was not covered here for lack of tool budget.

## Q3. Underwater image formation, colour cast, and whether enhancement helps detection

### Takeaway
Akkaynak & Treibitz show that underwater colour is not a simple haze: attenuation depends on wavelength and range, and backscatter follows a different coefficient. Detection studies (Chen et al. 2020 preprint; Xu et al. 2023 review) find that enhancement does not raise accuracy within a domain and itself causes a domain shift. Its value lies only in narrowing the gap between training data and target data. This supports closing the gap on the training side rather than enhancing test images.

### Cited Findings
- Akkaynak, D., & Treibitz, T. (2018). "A Revised Underwater Image Formation Model." CVPR 2018, pp. 6723–6732, DOI 10.1109/CVPR.2018.00703. The common model inherits atmospheric-dehazing assumptions in which attenuation barely varies with wavelength. The authors show that backscatter has dependencies this model ignores and propose a revised equation. VERIFIED-PAGE (CVF). — [CVF Open Access](https://openaccess.thecvf.com/content_cvpr_2018/html/Akkaynak_A_Revised_Underwater_CVPR_2018_paper.html)
- Akkaynak, D., & Treibitz, T. (2019). "Sea-Thru: A Method for Removing Water From Underwater Images." CVPR 2019, pp. 1682–1691, DOI 10.1109/CVPR.2019.00178. Uses RGBD images: backscatter is estimated from the darkest pixels and their range, then a range-dependent attenuation coefficient from the spatially varying illuminant. It needs depth (range) information. VERIFIED-PAGE (CVF). — [CVF Open Access](https://openaccess.thecvf.com/content_CVPR_2019/html/Akkaynak_Sea-Thru_A_Method_for_Removing_Water_From_Underwater_Images_CVPR_2019_paper.html)
- Chen, X., Lu, Y., Wu, Z., Yu, J., & Wen, L. (2020). "Reveal of Domain Effect: How Visual Restoration Contributes to Object Detection in Aquatic Scenes." arXiv:2003.01913 (preprint). Findings:
  - Domain quality has an "ignorable effect" on within-domain detection accuracy after enough training.
  - Low-quality domains generalize better across domains.
  - Visual restoration "cannot improve within-domain detection accuracy" but reduces the domain shift between training data and real scenes, which helps detection in the wild.
  - Validated with online detection on an aquatic robot on the seabed.
  - Marked PREPRINT; no journal version was found in this session. VERIFIED-PAGE. — [arXiv](https://arxiv.org/abs/2003.01913)
- Xu, S., Zhang, M., Song, W., Mei, H., He, Q., & Liotta, A. (2023). "A systematic review and analysis of deep learning-based underwater object detection." *Neurocomputing*, DOI 10.1016/j.neucom.2023.01.056. It reviews challenges and trends, classifies enhancement methods (non-physical, physical-model, data-driven), and states that "the domain shift caused by underwater image enhancement cannot be ignored". VERIFIED-SEARCH (volume and pages not retrieved). — [AMiner](https://aminer.org/pub/63be976d90e50fcafdb1f318/a-systematic-review-and-analysis-of-deep-learning-based-underwater-object-detection)
- "Perceptual underwater image enhancement with deep learning and physical priors" (Chen et al., 2020, named in the brief): NOT VERIFIED in this session. Its venue (believed IEEE TCSVT 2021) needs checking. — (no source fetched)

### Inferences
- Together, Chen et al. 2020 and Xu et al. 2023 justify the thesis choice: training on tinted copies moves the source toward the target colour domain, and keeping test images in original colours avoids the enhancement-induced shift. This matches the rejection of colour normalisation in V2-D016 [project record, not literature].
- Sea-thru needs per-pixel range, which CoralNet quadrat photos do not have. This is a citable practical reason not to use physics-based restoration. [Inference]

### Gaps
- Exact Neurocomputing volume and pages for Xu et al.
- Peer-reviewed (non-preprint) evidence that enhancement does not help detection: further candidates are not verified here.

## Q4. Domain shift in ecological/underwater detection and remedies

### Takeaway
Ecological models lose a large share of their accuracy at unseen locations. In camera traps: 95.6% → 68.7% top-1 (Schneider et al. 2020); in Beery et al. 2018, error roughly doubles from seen to unseen locations. The marine literature's common fix is to pretrain on large related data, then fine-tune on a small target-site set, often with augmentation that mixes source and target content. This matches the thesis recipe: tinted copies plus ~150 biologist-boxed CoralNet images ×3.

### Cited Findings
- Beery, S., Van Horn, G., & Perona, P. (2018). "Recognition in Terra Incognita." ECCV 2018, pp. 456–473, DOI 10.1007/978-3-030-01270-0_28. Built from 20 camera traps (Caltech Camera Traps), it measures generalization to new locations and finds generalization "poor, especially for classification systems". A secondary summary gives full-image classification top-1 error of 19.06% (seen locations) vs 41.04% (new locations). Check these figures in the paper. VERIFIED-PAGE (CVF/ECVA). — [CVF Open Access](https://openaccess.thecvf.com/content_ECCV_2018/html/Beery_Recognition_in_Terra_ECCV_2018_paper.html); [arXiv](https://arxiv.org/abs/1807.04975)
- Schneider, S., Greenberg, S., Taylor, G. W., & Kremer, S. C. (2020). "Three critical factors affecting automated image species recognition performance for camera traps." *Ecology and Evolution* 10(7), 3503–3517, DOI 10.1002/ece3.6147. Parks Canada data: 47,279 images, 36 locations, 55 species plus humans. DenseNet201 reaches 95.6% top-1 at trained locations but 68.7% at untrained locations. VERIFIED-SEARCH (PMC). — [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7141055/)
- Ditria, E. M., Lopez-Marcano, S., Sievers, M., Jinks, E. L., Brown, C. J., & Connolly, R. M. (2020). "Automating the Analysis of Fish Abundance Using Object Detection: Optimizing Animal Ecology With Deep Learning." *Frontiers in Marine Science* 7, 429, DOI 10.3389/fmars.2020.00429. Mask R-CNN detecting luderick in seagrass video. Its abundance estimates were 7.1% better than marine experts and 13.4% better than citizen scientists on single images. The bioRxiv preprint states the results are "consistent and transferable across survey locations"; this wording is not confirmed in the published abstract. VERIFIED-SEARCH. Licence: CC BY (Frontiers standard). — [Frontiers](https://www.frontiersin.org/articles/10.3389/fmars.2020.00429/full); [bioRxiv](https://www.biorxiv.org/content/10.1101/805796v1)
- Konovalov et al. (IJCNN 2019). "Underwater fish detection with weak multi-domain supervision." A fish/no-fish detector trained on about 4,000 images from 20 habitats. The authors note that a CNN trained for one habitat loses accuracy on new species or habitats and needs further fine-tuning. VERIFIED-SEARCH. — [JCU ResearchOnline](https://researchonline.jcu.edu.au/60793/)
- Doig et al. (2024), arXiv:2406.01932 (preprint). Pretrain on common species, fine-tune on a rare target class, with bidirectional copy-paste augmentation between base and target images to handle scarce labels and domain shift. Up to +48% AP on AUV handfish imagery. VERIFIED-SEARCH. — [arXiv](https://arxiv.org/html/2406.01932v1)
- Han et al. (2023), *Frontiers in Marine Science*. Few-shot domain-adaptive underwater detection: two-stage training and a lightweight feature-correction module, adapting to a new target domain from a few labelled samples. The DOI 10.3389/fmars.2023.1151112 is inferred from the URL; check it. VERIFIED-SEARCH. — [Frontiers](https://frontiersin.org/journals/marine-science/articles/10.3389/fmars.2023.1151112/text)
- Catalán et al. (2023), *Frontiers in Marine Science*. Suggests that a reduced labelled set (a few hundred objects per category) can be cost-efficient when the images are diverse. Only the abstract-level claim was seen. VERIFIED-SEARCH, weak. — [DOAJ](https://doaj.org/article/f4490e574e82492194135059bc87ce30)
- Physics-informed augmentation for underwater YOLO (arXiv 2506.23505, preprint) exists as related work on synthetic underwater degradation in training. Its numbers look unusually high; use with caution. — [arXiv](https://arxiv.org/pdf/2506.23505)

### Inferences
- The thesis's det_val recall of 0.558 with source plus tint only, rising to ~0.74 after 50 + 50 CoralNet images ×3 [project record, not literature], matches the "fine-tune with a small set of target labels" remedy in Konovalov 2019 and Doig 2024.
- The tinted copies are a simple form of colour style transfer applied to source images. The closest cited rationale is Chen et al. 2020: reduce the train–target domain gap without altering test images.

### Gaps
- No peer-reviewed study was found that tests colour-tint or style-transfer augmentation specifically for coral detection across datasets.
- Other camera-trap and fish generalization papers (e.g. Norouzzadeh 2018, Tabak 2019, Shepley 2021) were not searched.

## Q5. Small objects / high input resolution

### Takeaway
Evidence that higher input resolution raises small-object recall comes mostly from aerial/UAV imagery. A YOLOv8 study on VisDrone reports about +25% from 640 → 1280 px, more than an extra P2 head adds (+6%). Underwater evidence is thin and mostly preprints.

### Cited Findings
- On VisDrone with YOLOv8, raising input resolution from 640 to 1280 improved detection by about 25%, while adding a P2 detection layer gave about +6%. The authors conclude that resolution and capacity matter more than architectural changes for UAV small objects. The specific preprint was not identified from the snippet: it is one of the LAF-YOLOv10 / informatica.si results. Check which paper says this before citing. VERIFIED-SEARCH, weak attribution. — [arXiv 2609.14560](https://arxiv.org/pdf/2609.14560); [Informatica](https://www.informatica.si/index.php/informatica/article/download/8656/4881)
- "Enhanced Detection of Tiny Objects in Aerial Images" (arXiv 2509.17078, preprint) tested YOLOv8 at 640/800/928 px and reports higher resolution as one of its gains. It cites Yan et al. for the claim that "increasing the input image resolution can significantly improve the detection of small-scale objects". — [arXiv](https://arxiv.org/html/2509.17078v1)
- An underwater YOLOv12 preprint (arXiv 2506.23505) compared 320/640/1280 px. It reports 640 as the best accuracy/speed trade-off and 1280 as about 75% more energy-intensive without proportional gains. This partly contradicts the aerial evidence; treat it with caution (single dataset, numbers that look unusually high). — [arXiv](https://arxiv.org/pdf/2506.23505)

### Inferences
- The thesis can justify 1,280 px by the size of quadrat images and small colonies, with the aerial YOLOv8 evidence as support. Its own project-internal validation comparison, if one exists, is stronger evidence than the literature here.

### Gaps
- No rigorous peer-reviewed underwater study isolating the effect of input size was found. SAHI (Akyon et al. 2022, ICIP) is relevant to small-object slicing but was not verified here.

## Q6. Model/seed ensembles and Weighted Boxes Fusion

### Takeaway
Solovyev, Wang & Gabruseva (2021) is the standard citation for fusing boxes from several detectors. Unlike NMS, WBF uses the confidence scores of all boxes in a cluster. The thesis's own method (group at IoU 0.5, all three seeds must agree, score = highest confidence × detectors/3) is a related consensus/voting scheme. It is not WBF and should be described as such.

### Cited Findings
- Solovyev, R., Wang, W., & Gabruseva, T. (2021). "Weighted boxes fusion: Ensembling boxes from different object detection models." *Image and Vision Computing* 107, 104117, DOI 10.1016/j.imavis.2021.104117. The DOI is verified; the volume number 107 is from memory and needs checking. arXiv:1910.13302 (first submitted 29 Oct 2019). The fused box uses the confidence scores of all proposed boxes rather than keeping only the top box as NMS does. Code: ZFTurbo/Weighted-Boxes-Fusion (`ensemble-boxes` package). VERIFIED-SEARCH. — [arXiv](https://arxiv.org/abs/1910.13302); [x-mol record](https://www.x-mol.com/paper/1357096191740198912)

### Inferences
- In the thesis, "all three must agree" is a unanimous-vote rule that favours precision, with a confidence penalty for partial agreement. Cite WBF as related work and as the alternative that averages box coordinates.

### Gaps
- WBF's own reported gains (e.g. on Open Images / COCO) were not retrieved.
- Literature on seed ensembles specifically for detection was not searched.

## Openly licensed figures (for thesis reuse)

### Takeaway
The YOLOv8 architecture figure in Terven et al. is Figure 17 in arXiv v6, and the arXiv HTML is marked CC BY 4.0. Its caption says it is "based in" reference [115], an external source, probably the RangeKing diagram on Ultralytics GitHub (not confirmed). So check the original's licence and credit both. Frontiers articles (e.g. Ditria 2020) are CC BY.

### Cited Findings
- Terven et al., arXiv:2304.00501v6, Figure 17 "YOLOv8 Architecture", page licence CC BY 4.0. The caption credits the diagram as based on reference [115], which was not identified (the fetch did not reach the reference list). — [arXiv v6 HTML](https://arxiv.org/html/2304.00501v6)
- MDPI journals (MAKE, Computers) publish under CC BY 4.0 by default. This is MDPI standard policy and was not checked on the individual article pages (403). — [MDPI](https://www.mdpi.com/2504-4990/5/4/83)
- Ultralytics code and docs: the repository is AGPL-3.0 (UNVERIFIED for the docs images specifically). Do not reuse docs images without checking their licence. — [GitHub](https://github.com/ultralytics/ultralytics)

### Gaps
- No CC BY underwater light-attenuation diagram was found and verified in this session. The CVF Open Access papers by Akkaynak & Treibitz are not CC BY (CVF/IEEE copyright), so redraw that figure rather than reuse it.
- Reference [115] of Terven et al. not identified.
