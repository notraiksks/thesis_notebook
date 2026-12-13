# Notes for transferring `Chapter_2_Revision.md` (not part of the paper)

Written 2026-11-06. Sources: `writeup/docs/Chapter_2.docx`, `writeup/docs/Thesis_Proposal_Paper.docx`, `writeup/revision/Chapters_4-6_Revision.md`
(the adopted workflow), and the literature search in `writeup/revision/research_notes/Chapter 2 literature review sources/` (5 notes)
with its summary `writeup/revision/reports/Chapter 2 literature review sources.md`.

Scope: Chapter 2 only. Chapter 3 (Technical Background), which sits in the same Word file, was not edited (see section 6).

## 1. Section structure: old vs new

| Old section (Chapter_2.docx) | New section | What happened |
|---|---|---|
| Opening paragraph | Opening paragraph | Rewritten to list the new sections |
| Coral Reef Ecology and Coral Bleaching | Same title | Kept; updated with the 2023–2025 global event and a new **Philippine Coral Reefs** paragraph |
| Traditional Coral Monitoring Methods | **Coral Reef Monitoring Methods** | Kept and expanded: Rivera-Sosa et al. review, colony grading, **Photo-Quadrat Surveys**, **The Manual Annotation Bottleneck** (expert agreement) |
| Deep Learning Techniques ... (Early Applications, Broadening, Predictive Modeling, Transition, Advances) | Same title, with **Broadening to Marine Monitoring** + **Automated Annotation of Reef Images** | The four short sub-parts were merged; Predictive Modeling removed (out of scope); CoralNet studies added |
| YOLOv8 and the Role of Object Detection in Coral Bleaching Localization | YOLOv8 and the Role of Object Detection in **Coral Localization** | Rewritten: the detector finds colonies, it does not grade bleaching; unfindable studies removed; Ouassine corrected |
| (none) | **Underwater Image Colour and Domain Shift** | New: supports the tinted training copies and the biologist-boxed CoralNet training images |
| ResNet50 Architecture in Image-Based Coral Bleaching Classification | ... Coral **Health** Classification | Kept and tightened; class imbalance paragraph added |
| Combining Object Detection and Classification using YOLO and ResNet | Combining Object Detection and Classification | Rewritten with ecological examples; **Ensembles and Multiple Views** added |
| Common Practices in Dataset Partitioning | ... Partitioning **and Evaluation** | Rewritten with peer-reviewed sources: leakage, metrics, expert agreement, uncertainty |
| (none) | **Summary of Related Coral Studies** (Table 1) | New: synthesis table and the three gaps |

## 2. Literature: removed, retained, added

### 2.1 Removed

| Source | Reason |
|---|---|
| Ferreira et al. (2024) and (2025), face recognition / mask detection | **Real** (Crossref: *Neural Computing and Applications* 36(35), 22037–22052; *Evolving Systems* 16(2), article 70). Removed for relevance only: the camera-trap and fish pipelines are closer analogues. Re-add if you want a non-ecological example beside Jung & Rhee |
| Elazab et al. (2024), brain tumour grading | Exists, but it is not a "YOLO crops → separate ResNet" cascade as the old text said (YOLOv5 with a ResNet50 backbone + XGBoost); off-topic |
| Salman et al. (2023) | No reference entry in the old bibliography and no DOI; a Crossref search found no matching paper. Send the DOI if you have it |
| Zheng et al. (2024), editorial on SST/pH prediction | Predictive modelling of ocean variables is outside the study's scope |
| Dogan et al. (2024), book chapter | General overview, replaced by peer-reviewed CoralNet studies (Beijbom 2015; Williams 2019) |
| "Younes et al. (2024)" | Duplicate of Ouassine et al. (2024): arXiv lists the first author as "Younes Ouassine"; the two entries were one paper |
| Fiveable (2024) | Study-guide website, not a scholarly source |
| V7 Labs (2024), Roboflow (2023) blog, Brownlee (2019) | Blogs; replaced by Hastie et al. (2009), Kapoor & Narayanan (2023), Roberts et al. (2017) |
| Ultralytics (2024b) speed claim ("sub-millisecond on A100", real-time field use) | Real-time deployment is outside the scope (1.4: static imagery); COCO figures now cited from the peer-reviewed review (Terven et al., 2023) |
| The 70/10/20 split argument | Not the adopted method (Chapters 4-6 revision: splits by duplicate group and by whole image/quadrat) |

### 2.2 Retained (some corrected)

| Source | Change |
|---|---|
| NOAA (n.d.), Coral Reef Alliance (n.d.), Ferrario et al. (2014), Hughes et al. (2017), English et al. (1997), Contini et al. (2025), Sully et al. (2019), Raine et al. (2024, Figure 2), Goodwin et al. (2022), Redmon et al. (2016), He et al. (2016), Kuhn & Johnson (2013), Géron (2022), Everingham et al. (2015), Jung & Rhee (2022) | Kept. Jung & Rhee: its numbers (95.1% mAP, 98% F1, 200,000 points) were removed because they could not be checked; the sentence now describes only the structure |
| Mahmood et al. (2017) | Claim softened: it is a review chapter, so "reviewed early applications" instead of "first demonstrated" |
| Ali & Zhang (2024) | First author corrected to **Ali, M. L.** (Momina Liaqat Ali) |
| Ouassine et al. (2024) | Corrected: **YOLOv5, not YOLOv8**; 400 images (580 after augmentation), single class "coral"; ECAI 2023 workshops, pp. 170–177. The old claim about "images with high coral concentrations" was removed (not found in the paper's abstract) |
| Alshahrani et al. (2024) | Corrected: it classifies **five coral species**, not coral health; volume corrected to 14(5); authors and DOI added |
| Gómez-Ríos et al. (2019) | Kept with the exact accuracies (ResNet-50 97.85 / 97.67; ResNet-152 97.85 / 97.95; DenseNet-121 91.03 / 89.73) |
| Mahmood et al. (2020), ResFeats | Kept; see checklist (volume/article number differ between sources) |
| Wang et al. (2024), Anwarul & Tanwar (2025), Menaga et al. (2025) | Kept, now clearly described as **binary** healthy-vs-bleached studies on photographs, not comparable to the four-class task |
| Jocher et al. (2023), Ultralytics | Kept as the software citation only |
| Vyshnav et al. (2024), Bautista-Hernández et al. (2022), Patel et al. (2024) | **Restored** after the DOI check (2026-11-06): Vyshnav and Bautista-Hernández are registered on Crossref (IEEE OCEANS 2024; IEEE CONESCAPAN 2022, whose record spells the title "Indentification"); Patel's PDF exists at the theacademic.in link. Their numbers (94% / 79%, 94.12%, 1,555 images, 78%) are kept from your old text: Crossref has no abstracts, so confirm them from your copies. Patel's outlet is not an indexed journal: low weight. Vyshnav is now used to show that a three-class task with "partially bleached" scores lower than the binary ones |
| Perry et al. (2022), *Ecosystems* 25(8), 1700–1718 | **Restored** (Crossref confirmed; first author George L. W. Perry). Claim kept modest, from its abstract: a review of deep learning methods for ecosystem ecologists, incl. interpretable models |
| Rivera-Sosa et al. (2025), Souter et al. (2020) | Were only in the bibliography (used by Chapter 1); now used in the chapter body |

### 2.3 Added (by section)

| Section | Sources | What they support |
|---|---|---|
| Bleaching, Philippines | NOAA (2026), Reimer et al. (2024), Licuanan et al. (2017, 2019), Carpenter & Springer (2005) | 84% of reef area heat-stressed in 2023–2025, ≥83 countries; Philippine hard coral cover about 22%; central Philippines biodiversity |
| Monitoring | Siebeck et al. (2006), Beijbom et al. (2015), Ninio et al. (2003) | Colony-level grading; time cost of manual annotation; experts agree less on finer categories |
| DL for reef images | Williams et al. (2019), González-Rivero et al. (2020) | Automation matches experts on cover (r > 0.97; 97%), not on single colonies |
| Colour / domain shift | Akkaynak & Treibitz (2018, 2019), Chen et al. (2020), Xu et al. (2023), Schneider et al. (2020), Beery et al. (2018) | Why the colour gap is closed on the training side and why some CoralNet training images are needed |
| ResNet50 | Kornblith et al. (2019), Shao et al. (2024), Buda et al. (2018) | ImageNet transfer; closest multi-class field study; class imbalance (honest note: oversampling did best in Buda et al.; the study uses class weights) |
| Two-stage pipeline | Beery et al. (2019), Norouzzadeh et al. (2021), Gadot et al. (2024), Knausgård et al. (2022), Willi et al. (2019), Fennell et al. (2022) | Detect-then-classify in ecology; crops beat whole images (+25% macro-F1); a filtering class / threshold |
| Ensembles, views | Lakshminarayanan et al. (2017), Dieleman et al. (2015), Moshkov et al. (2020), Shanmugam et al. (2021), Solovyev et al. (2021) | 3-seed ensemble; 8 rotation/flip views (checked on validation); combining detector boxes |
| Evaluation | Hastie et al. (2009), Kaufman et al. (2012), Kapoor & Narayanan (2023), Barz & Denzler (2020), Roberts et al. (2017), Everingham et al. (2010), Padilla et al. (2021), Sokolova & Lapalme (2009), Cohen (1960), Landis & Koch (1977), McHugh (2012), Northcutt et al. (2021), Efron & Tibshirani (1993), Field & Welsh (2007), Bouthillier et al. (2021), Nosek et al. (2018) | Test set used once; grouped splits; IoU/AP; macro-F1; kappa; image-level bootstrap; seeds; rules fixed before testing |

## 3. Claims deliberately NOT made (no support found)

- That the two-stage design is proven better than one detector predicting all health classes (no direct comparison exists; the text says so).
- That any study reports expert agreement on LC/PB/DC/DCA, or defines PB as a standard category (PB is described as the in-between grade).
- That tinted training copies have a published coral precedent (the text says none was found and that the study's validation data decide).
- That the thesis's scores are higher or lower than the 86–88% binary benchmarks, or Vyshnav's 78% three-class result (different tasks and data).
- Local coral cover or 2024 bleaching numbers for Puerto Galera / Calapan (none found; national figures used).
- Final mortality of the 2023–2025 event (only the heat-stress extent is reported).
- The study's own results: Chapter 2 does not report them (they belong to Chapter 5).

## 4. Figures

| Figure | Recommendation | Source and licence |
|---|---|---|
| **Figure 1** (Coral Bleaching Classifications) | **Replace.** The current image is four web photographs with no source given, and one carries a watermark ("Coral…", bottom right). Use one patch per class from the study's own CoralNet data instead; it matches the four classes exactly as the biologists labelled them. I can build it from the labelled patches if you want (training patches only, no test patches). Caption: "Figure 1. Coral Health Categories Used in This Study. Source: CoralNet (Blue Alliance, 2024)." | Blue Alliance (2024), CoralNet source 5363, already in the bibliography; check the source's terms of use |
| **Figure 2** (monitoring data types, Raine et al.) | Keep, but confirm reuse: arXiv's default licence is not CC BY; check the licence shown on https://arxiv.org/abs/2411.11287 or redraw it. Alternative: Rivera-Sosa et al. (2025) Fig. 2 (method typology by scale), Frontiers, normally CC BY 4.0 | https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2025.1547870/full |
| Optional new figure: photo-quadrat examples and expert agreement | Beijbom et al. (2015) Fig. 1 (survey images from four sites) or Fig. 2 (agreement vs. automation). **CC0, free to reuse** | https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0130312 (download the figure from the article's "Figures" tab) |
| Optional new figure: domain shift | Schneider et al. (2020), figure comparing trained vs. new camera locations; CC BY 4.0 (check the figure number) | https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7141055/ |
| YOLOv8 architecture (better in Chapter 3) | Terven et al. arXiv v6, Fig. 17, CC BY 4.0, but its caption says it is based on another source, so credit both or redraw | https://arxiv.org/html/2304.00501v6 |
| ResNet residual block, underwater light model, detect-then-classify pipeline | **Redraw** in your Lucidchart style ("adapted from He et al., 2016 / Akkaynak & Treibitz, 2018 / Beery et al., 2019"); the originals are not openly licensed | — |

Please download the figures yourself from these pages; I did not download any images.

## 5. Check before transfer (details not confirmed on the full page)

Bibliography details filled from records or memory, to confirm on the DOI page:
- Alshahrani et al. (2024): author list and exact title (index record; title kept from the old entry).
- Mahmood et al. (2020): old entry said vol. 94, 103861; index says vol. 93, 103811 with DOI 10.1016/j.imavis.2019.09.002. Check https://doi.org/10.1016/j.imavis.2019.09.002.
- Terven et al. (2023): pages 1680–1716; Xu et al. (2023): vol. 527, pp. 204–232; Bouthillier et al. (2021): pp. 747–769; Solovyev et al. (2021): vol. 107 (from memory).
- Full author lists: Norouzzadeh et al. (2021), Willi et al. (2019), Williams et al. (2019), Moshkov et al. (2020; also cite its Author Correction, https://doi.org/10.1038/s41598-021-81801-8), Fennell et al. (2022), Hughes et al. (2017), Wang et al. (2024), Licuanan et al. (2017), Rivera-Sosa et al. (2025; one record lists more authors), Shao et al. (2024; first author and a possible journal version), Ouassine et al. (2025; DOI not recorded), Kornblith et al. (2019; DOI not recorded).
- Beery et al. (2018): pages 472–489 vs. 456–473 in another record.
- Ultralytics citation: use the version you trained with (8.4.173) and the repository's CITATION.cff wording.

Numbers taken from abstracts or records, worth a quick look in the paper: Licuanan 2017/2019 (22%, >90% poor/fair, 22.8%, no excellent), Ninio 2003 (74%, ~90%), González-Rivero 2020 (97%, 200×, 1%), Gadot 2024 (~25%), Norouzzadeh 2021 (14,100 labels, 99.5%), Kornblith 2019 (0.96), Wang 2024 (86.35%, +4.36), Anwarul 2025 (87.64%, 87.37%), Souter 2020 (14%).

Not cited because they could not be confirmed (send me the DOI if you have it): the PubMed paper PMID 42269499 (a YOLOv8 → ResNet50 coral-health pipeline; it would be the closest precedent if real), Hoegh-Guldberg (1999), Hughes et al. (2018, *Science*).

## 6. Knock-on changes outside Chapter 2 (not edited)

- Chapter 3, same Word file: "YOLOv8 ... is the latest" is no longer true (newer YOLO versions exist; say "a recent version"); the heatmap and web-map terms (Class-Count Heatmap ... Spatial Resolution) follow the web app, which the Chapters 4-6 revision left out for now; "Stratified Sampling" describes splitting by quadrat, which matches the adopted method.
- Old bibliography entries no longer cited in Chapter 2 but possibly used elsewhere (check before deleting): Cantin & Spalding (2018), Hamylton (2017), Martin-Abadal et al. (2020), Zhu et al. (2022), Kuruma & Siva Kumar (2023), NasuhcaN (2025), Lenawala (2024), Petru (2024), Ultralytics (2023, 2024a, 2024c), Google (2023), StudySmarter, Agile Alliance, Wells (2013), Alikhan (2023, XD38M; no longer used by the study).
- Section 1.4 and 4.2.1 of the proposal still name XD38M (already listed in `REVISION_NOTES.md`).
