# State of the paper

Snapshot of 2026-11-14 (log entry V2-0418). The paper moves: before relying on a line here, extract the current text
(`scripts/extract_paper.py`) and check `ops/STATUS.md` and the last entries of `ops/LOG.md`. Update this file at the end of
a revision session.

## Contents
1. The paper and where its text lives
2. The study in one paragraph
3. Chapter by chapter
4. Numbering in use
5. Where the numbers come from
6. Figures
7. Open items for Rai
8. Earlier drafts and what they are

## 1. The paper and where its text lives

- **Kind of paper:** a Thesis Project (finished work), BS Computer Science, University of San Carlos. Owner: Rai.
- **Official document:** Google Doc `1NU7JWJ1jrUMInuO_gZ7PoaG1CtClP-uyRvUtnG4Mb90`. Rai edits the main tab by hand. The Doc
  is about 3 MB and cannot be read back in full through the connector.
- **Current text for reading:** `writeup/docs/Abstract.docx`, `Chapter_1.docx` ... `Chapter_6.docx`, exported by Rai
  (2026-11-14 20:12). Older exports are in `writeup/docs/_archive/` and are history. Do not use them as the current text.
- **Drafts and deliveries:** `writeup/revision/` (section 8).
- **Rules:** `writeup/WRITING_RULES.md`. **Figures:** `writeup/figures/ch5/`, screenshots in `writeup/screenshots/`.

## 2. The study in one paragraph (final workflow, as the paper tells it)

A two-stage deep learning pipeline for hard coral colonies in underwater photo-quadrat images from the CoralNet survey of
Puerto Galera and Calapan, Philippines (1,796 images, six stations, 2024). Stage one: three YOLOv8m detectors, combined
into one detector, localize coral colonies as a single class. They were trained on two public Roboflow Universe datasets
(279 images and 3,602 boxes after cleaning), CoralNet-tinted copies of those pictures, and 150 boxed CoralNet images.
Stage two: a cascade of two ResNet50 models. A filter removes detections that are not a gradable hard coral colony
(OTHERS), and a health classifier labels the rest as Living Coral (LC), Partially Bleached (PB), Dead Coral (DC) or Dead
Coral with Algae (DCA). Before the health classification, SAM 2.1 outlines the colony and its surroundings are turned gray.
The final setup averages three seeds over eight versions of each patch. The classified colonies are counted per image and
per station and shown in CoralDAC, a web application with a station map, a heatmap, station and image pages, and photo
upload analyzed by the same pipeline. Marine biologists reviewed the dataset.

## 3. Chapter by chapter

| Part | Size (chars) | State on 2026-11-14 | Known issues to raise when it is revised |
|---|---|---|---|
| Abstract | 1,650 (shortened) | Shortened 2026-11-15 (V2-0424): `writeup/revision/abstract_short_20261115.md`, tab "Abstract Shortened" (`t.b8cxwxqfzc5d`), new keywords. Before that: | Revised 2026-11-15 (V2-0423), `writeup/revision/abstract_ch1_revision_20261115.md`, tab "Abstract and Chapter 1 Revisions" (`t.mxz4n9uthk80`): percentages, no target or pass mark, accuracy added, "turned gray while the colony kept its colors", dataset sentence shortened, significance sentence added. Rai's export holds the old text until Rai moves it | - |
| Chapter 1 Introduction | 9,800 | Superseded by V2-0425: `writeup/revision/ch1_revision_20261115.md`, tab "Chapter 1 Revisions and Citations" (`t.g74nv5coi658`): rationale rewritten as a funnel with checked citations, local context, results removed from 1.3 and 1.4, main problem question in 1.2, bibliography corrections listed. Earlier: revised 2026-11-15 (V2-0423), same file and tab: opening paragraph added, percentages in 1.3, agreement and "fingerprints" removed from 1.3, "Stage 1/2" -> first/second stage, semicolons removed, "annotator" -> "researcher". Objectives in 1.2.2 unchanged (Table 12 of Ch6 copies them) | - |
| Chapter 2 Review of Related Literature | 19,500 (revision) | Revised 2026-11-15 (V2-0435): `writeup/revision/ch2_revision_20261115.md`, tab "Chapter 2 Revisions and Citations" (`t.n05epxur7mv4`). Citations checked on the web, off-topic studies and Agreement Among Experts removed, new Underwater Color, Related Systems and Synthesis sections, bibliography list in `bibliography_updates_20261115.md` | Rai adopted it into Chapter_2.docx (2026-11-15 16:48). Figures 1 and 2 stay as they are (Figure 1 is the researchers' own, Figure 2 approved by its authors); ReefCloud not cited (Rai). SAM 2.1 / grayscale additions to Chapters 1 and 2 in tab "SAM 2.1 and Grayscale Revisions" (`t.3ehjinsahy2z`, V2-0438), clean copy `writeup/revision/sam_grayscale_20261115.md`. Bibliography.docx still lacks the Chapter 2 "Add" entries |
| Chapter 3 Technical Background | 8,900 (revision) | Revised 2026-11-15 (V2-0426): `writeup/revision/ch3_revision_20261115.md`, tab "Chapter 3 Revisions and Citations" (`t.8fqt14nl177t`). 13 entries removed (generic or Chapter 4 detail), 4 added (IoU, Transfer Learning, Model Ensemble, Image Classification), citations corrected | Closed V2-0427..0429: quadrat, LC, PB = Hill & Wilkinson (2004); DC, DCA = English et al. (1997) Table 2.5 p. 39 (excerpt in writeup/docs/RRL); SAS and Ravi entries written; tab "Chapter 3 Changes" (`t.dqxic95yb8ic`) holds only the late changes |
| Chapter 4 Design and Methodology | 36,400 | 4.1 Concept, 4.2 Research Procedure (4.2.2.1 to 4.2.2.12), 4.3 Analysis and Design (4.3.1.1 functional, 4.3.1.2 non-functional requirements, 4.3.2 activity diagram), 4.4 Development Model, 4.5 Development Approach, 4.6 Software Development Tools, 4.7 Project Management, 4.8 Verification, Validation, and Testing (4.8.1 to 4.8.6). The web-app parts and 4.8 were revised on 2026-11-14 | One test-history phrase left ("used only once", in the detector part). Open 4.8 items in section 7 |
| Chapter 5 Result and Analysis | 6,300 | The concise version, then edited by Rai (lessons.md, section 10). Sections: Dataset Verification, Application Output Verification, Model Training and Performance Result (Detector Training, Classifier Training), Data Testing of the Trained Models (Detector Test, Classifier Test, Complete Pipeline on the Validation Images). Tables 10 and 11, Figures 12 to 17 | Two repeated heading numbers. Rai's text still has the earlier Figure 15 sentence ("found nearly every colony..."), while the right-hand image was replaced on 2026-11-14 |
| Chapter 6 Conclusion and Recommendation | 6,150 (revision) | Revised 2026-11-14 (V2-0420): `writeup/revision/ch6_revision_20261114.md`, Doc tab "Chapter 6 Revisions" (`t.ni6bc8x42tqn`). Percentages, no target or pass mark, no annotator agreement, Table 12 with the six objectives of 1.2.2, recommendation on per-image GPS replaces the deployment one. Rai's export still holds the old text until Rai moves it | Rai to decide: target and pass mark in Ch6, three limitations removed (pre-filled test boxes, shared quadrat numbers, images in both detector training and patches), the "[CLAUDE-GENERATED]" tag |
| Appendices | not exported | Appendices A to C hold the biologists' review material, Appendix D the web application screens | Ask Rai for an export before revising |

## 4. Numbering in use (check against the current export before adding anything)

- Figures: 1 and 2 in Chapter 2, 3 to 11 in Chapter 4, 12 to 17 in Chapter 5.
- Tables: 1 to 9 in Chapter 4 (Table 9 is in 4.8), 10 and 11 in Chapter 5. Chapter 6 refers to a "Table 28" from an older
  numbering and has one table (evaluation of the specific objectives), which would be Table 12.
- Captions are written "Figure 12. Main screens of the web application." and "Table 10. Detector results on the CoralNet
  validation and test images.", with the caption above a table and below a figure, as in Rai's document.

## 5. Where the numbers come from

| Need | Source |
|---|---|
| Datasets, training runs, thresholds, validation and test results, with fields and an independent check | `writeup/revision/numbers_final.md` |
| Numbers printed inside the Chapter 5 charts and the images chosen for the example figures | `writeup/figures/ch5/figures.json` (written by `ops/tools/make_ch5_figures.py`) |
| Detector on the CoralNet validation and test images | `ops/results/detector_e3x_combined/`, `ops/configs/final_detector_e3x_combined.json` |
| Classifier test (pooled result, confusion matrix) | `ops/results/stage2_test_b20/result.json` (read the stored result only) |
| Complete pipeline on the 268 validation images | `ops/results/e2e_gray_val/l4_new/result.json` |
| Final setup | `ops/configs/final_stage2_gray_b20.json` |
| Web application checks (1,796 images, 41,798 colonies, station totals, 13 colonies matched) | `ops/LOG.md`, entries around V2-0386 to V2-0410 |

The headline values, as percentages: detector on the 30 test images recall 73.9% (95% CI [66.4%, 81.1%]), precision 68.4%,
F1 71.0%, AP50 73.3%. Classifier on the 1,025 test patches accuracy 80.1%, macro-F1 82.4% (95% CI [80.0%, 84.7%]), per
class F1 LC 84.6%, PB 76.0%, DC 86.7%, DCA 82.4%, OTHERS caught 52.2%. Complete pipeline on the 268 validation images:
908 of 1,199 labeled colonies found (75.7%), macro-F1 80.1% (95% CI [77.0%, 82.9%]), 63.4% of the labeled colonies given
the correct health label on average across the four health classes, a median of 2.1 seconds per image on an NVIDIA L4 GPU.
Copy values from the records, not from this paragraph, when writing.

## 6. Figures (Chapter 5)

Built in Rai's Figma file `1dugANbKVkfOB0UDbfcfUF` ("For_Thesis"), page "Figures for Thesis Paper" (node `2004:1884`), one
frame per figure, with panel subtitles and legends inside the frame. Rai edits these frames by hand too.

| Figure | Figma frame | Image source |
|---|---|---|
| 12 Main screens of the web application | "Figure 12 - Web application screens" | `writeup/screenshots/coraldac_20261110/01_map.png`, `04_station_detail.png`, `05_image_detail.png` (they show a "Demo data" badge. Rai to decide on retaking) |
| 13 Training of the three detector runs | "Figure 13 - Detector training" | `writeup/figures/ch5/fig_detector_training.png` |
| 14 Training of the ResNet50 models | "Figure 14 - Classifier training" | `fig_classifier_training.png` |
| 15 The combined detector on two CoralNet validation images | "Figure 15 - Detection examples" | `fig_detection_examples_val.png` (left: best image, right: DB030_GOPR5082, chosen after Rai disliked the first one) |
| 16 Confusion matrix of the final setup on the 1,025 test patches | Rai rebuilt it as "Frame 1" | `fig_confusion_test.png` |
| 17 The complete pipeline on a CoralNet validation image | "Figure 17 - Complete pipeline output" | `fig_pipeline_example_val.png` = GOPR3883 (Harka Piloto, Shallow, T1, Quadrat 16), **chosen by Rai**, drawn from the saved survey output |

Earlier-chapter frames on the same page: "Figure 5 - Coral Quadrat samples", "Figure 10 - Roboflow raw vs CoralNet tint",
"Figure 14 - Original vs background gray" (its number clashes with Chapter 5's Figure 14. Ask Rai which is right).
Unused but available: `fig_patches_by_class.png`, `fig_detector_pr_val.png`.

## 7. Open items for Rai (carry forward until Rai answers)

1. Chapter 4.8.1 says thresholds and choices used "validation data only". Confirm the wording.
2. Table 9 in 4.8 has a struck-through "Classifier test" row waiting for Rai's decision.
3. The accuracy equation in 4.8.3 sums over C classes. With OTHERS included it is 5.
4. The station-total formula wording in 4.8.4.
5. Figure 12 screenshots: retake without the "Demo data" badge?
6. Two Figma frames are both named Figure 14.
7. Chapter 5: classifier training GPU written as L4, records say T4. Repeated heading numbers 5.2 and 5.2.1.
8. Google Doc tabs that can be deleted once Rai has taken what is needed: "Chapter 5 Revisions" (`t.9tv6oauc4u3x`),
   "Chapter 5 Concise" (`t.ts9pw22skg8x`). Current tab: "Chapter 5 Concise v2" (`t.gkc31cbnm0ku`).
9. Target recall and pass mark are out of every chapter until Rai picks a benchmark study (rule 9d). Whether the abstract should switch to percentages and drop the target and pass mark, as Chapters 5 and 6 (revision) did.
10. (Delivered V2-0421 in Doc tab "Chapter 4 and 5 Corrections", t.hqatyyyjxlj3; Rai to apply) Chapter 4 slips: 4.8.1 "1,027 patches" (records 1,025), 4.2.2.7 "final classification dataset held 8,897" (8,844 used), "Table [?]" in 4.2.2.8. Chapter 1.3 still mentions "a measure of agreement between the two annotators".

### Deferred by Rai (2026-11-15, V2-0422): raise these when the revisions are almost done
- 4.2.2.11 heading "Carthogenic", meant "Cartographic"?
- 4.8.2 leave-one-image-out validation recall (73.8%) is described but not reported in Chapter 5 (Table 10 has 74.3%). Report it or drop the sentence.
- Chapter 5 classifier training GPU written as L4, records say T4.
- Ambiguous sentences: 4.2.2.6 "No patch came from ... first boxing package ... except ..." and 4.8.1 "a larger and more varied test set" (than what?).
- Target recall and pass mark stay out until Rai picks a benchmark from a related study (rule 9d).
- Rai removes the "[CLAUDE-GENERATED]" tag from the Chapter 6 heading.

### Bibliography
All new and corrected sources found while revising are collected in `writeup/revision/bibliography_updates_20261115.md` and the Doc tab "Bibliography Updates" (`t.gzgty29taj1z`). Add to that file whenever a revision finds a new source, so Rai has one list when the bibliography is revised. Current bibliography export: `writeup/docs/Bibliography.docx`.

### Gap analysis (2026-11-15, V2-0431)
`writeup/revision/gap_analysis_20261115.md`: 4.8 items (Figure 11, accuracy equation, acceptance criterion), slips per chapter, 28 citations missing from the bibliography and about 30 uncited entries (mostly Chapter 2), and what is not done yet. Read it before the next revision.

## 8. Earlier drafts in `writeup/revision/` and what they are

| File | What it is |
|---|---|
| `ch5_concise_20261114.md` | The concise Chapter 5 as delivered. Rai's document has since changed (use the export) |
| `ch5_revision_20261114.md` | The first, overloaded Chapter 5 revision. History and a source of checked numbers only |
| `webapp_revision_20261114.md` | The accepted web-application revision (about 18,000 characters): the style reference for method sections |
| `thesis-project_revision.md`, `thesis-project_REVISION_NOTES.md` | The full-paper revision of 2026-11-12 |
| `numbers_final.md` | Verified numbers with sources. Not part of the paper |
| `Chapters_4-6_Revision*.md`, `REVISION_NOTES*.md`, `Chapter_2_Revision.md`, `Chapter_2_REVISION_NOTES.md` | Older rounds. History |

2026-11-15 (V2-0440): Chapter 4 remaining fixes in tab "Chapter 4 Remaining Fixes" (`t.wkru05s0wh2a`), clean copy `writeup/revision/ch4_remaining_fixes_20261115.md`. Rai removed the leave-one-out recall from 4.8.2 (do not report it anywhere). Acceptance criterion still open (benchmark not chosen).

Rai's decisions on the V2-0441 review (2026-11-15, V2-0442), do not propose again:
- Ch5 5.3.2 keeps "NVIDIA L4" for classifier training (records say T4; Rai's choice).
- Ch2 introduction stays as is (double "and" kept).
- Ch5 figure numbers, all heading styles and formatting: the researchers fix them by eye at the end.
- Ch4 4.1 colon, 4.2.2.9 semicolon, 4.5 colon, 4.8.4 and 4.8.5 passive sentences stay unchanged.
- Bibliography (incl. LifeFormAnnotation in 4.2.1) is done last, after all chapters.
- Ch6 Table 12 objective 3 row fixed by Rai.

Benchmark (V2-0443): Ouassine et al. (2024) for the detector (precision 59.9%, recall 48.6%) and Vyshnav et al. (2024) for the classifier (YOLOv8m classification model on whole images, top-1 accuracy 77.6% on 420 validation images, three classes; full text read V2-0444), phrased as a comparison with earlier work, never as a target set in advance. Tab "Benchmark Comparison" (`t.wfjzt44i6gil`).

Bibliography (V2-0448): complete APA 7 list of 83 entries in `writeup/revision/bibliography_complete_20261115.md` and tab "Bibliography (Complete)" (`t.w90ovclj3lr0`); supersedes bibliography_updates_20261115.md. Needs Rai's 4.2.1 change to (LifeFormAnnotation, n.d.-a, n.d.-b); italics applied by the researchers.

Appeal letter (V2-0449): separate document `writeup/docs/Appeal_Letter.docx` (template `writeup/docs/reference/Appeal Letter template.docx`); revised in `writeup/revision/appeal_letter_20261115.md` and tab "Appeal Letter (Revised)" (`t.7dvnsbtrwmeh`). Old Models numbers are Rai's (proposal-era) and were not re-verified; New Models numbers are the final setup.
Appeal letter shortened (V2-0451): one page, general, no figures, in `writeup/revision/appeal_letter_short_20261115.md` and tab "Appeal Letter (Short)" (`t.53bt0uv10vpi`); this is the current version.

Rai's decisions on the V2-0452 review (2026-11-17, V2-0454), do not propose again: Table 8 total (includes the laptops), Table 6 header cell, 4.7.2 old title, "bluegreen" in 4.2.2.8 and the old Appeal_Letter.docx export stay as they are. Rai removes the 7 uncited bibliography entries. Fixes for 4.2.2.3, 4.2.2.6, 1.1 NOAA, 4.2.1 LifeFormAnnotation and 20 bibliography entries are in tab "Fixes 2026-11-17" (`t.49aykhg81ixv`), clean copy `writeup/revision/fixes_20261117.md`.

Rai's decisions of 2026-11-17 (V2-0455), do not propose again: image sizes 5,184 x 3,888 in 4.2.1/4.2.2.2 are the camera originals and stay; Figure 11 "Demo data" badge stays; Appendices A-D are reviewed by the researchers, not exported; 4.8.1 sentence "All choices ... validation data only" is final; the acceptance criterion in 4.8 is closed (results are compared with Ouassine et al. 2024 and Vyshnav et al. 2024, no target). Metric name = mAP50 everywhere (rule 15g). Only the combined detector is named (rule 15h). Second fixes set (1.2.1 two-stage, 1.2.2/4.8.2/5.4.1/Table 10/Ch6 table mAP50, Table 1 mosaic clause removed, 4.2.2.6 last clause, 4.3.1.1 uploads with a station, 4.8.1 Roboflow test split kept aside, 5.4.2 filter threw away 4.2% of coral patches (38 of 912, stored test confusion matrix), 5.4.3/6.1 "labeled patches, including the OTHERS patches" and 80.2%) in `writeup/revision/flag_fixes_20261117.md` and tab "Decided Fixes 2026-11-17" (`t.gkszjggcnhf`).

Rai, 2026-11-17 (V2-0457), do not propose again: the 4.2.2.2 crop rule (top 10% and bottom 22% removed) is correct as written, together with the 5,184 x 3,888 camera size.

Rai, 2026-11-17 (V2-0459), do not propose again: the bibliography stays as it is (the 20 corrections of "Fixes 2026-11-17" were not adopted, so 4.2.1 keeps "(LifeFormAnnotation, 2026)"); 5.4.3 stays as it is (including the comma after "(75.7%)"); 6.2 "almost the same" fixed by Rai; no mention of double-boxed images (rule 15j). Tab "Last Fixes 2026-11-17" (`t.bph07vpnk0ou`, `writeup/revision/last_fixes_20261117.md`): 4.8.2 "counted for half" sentence removed, Table 10 header mAP50.

Rai, 2026-11-17 (V2-0460): the 10 double-boxed test images are mentioned again in 4.2.2.3, and 4.8.2 keeps "On the images boxed by two researchers, the boxes of each researcher counted for half." Tab "Last Fixes 2026-11-17 (v2)" (`t.re3vih1mberq`) replaces "Last Fixes 2026-11-17" (`t.bph07vpnk0ou`, superseded): 4.2.2.3 clause and Table 10 header mAP50.

- 2026-11-17 (V2-0461): "expert" taken out of the names of the labeling steps, tab "Expert Wording Fixes 2026-11-17" (`t.ujltkh93x48o`), clean copy `writeup/revision/expert_wording_20261117.md`: 4.2 "patch labeling", 4.2.1 lead-in "Annotation Review.", 4.2.2.6 heading "Cropping Detected Colonies and Health Labeling", 4.5 "Patch Extraction & Health Labeling" (Figure 10 box too, if it shows the word), Gantt 9.3, two 6.4 recommendations. General uses ("expert surveys", "expert outlines", Chapter 2 citation) stay.

- 2026-11-17 (V2-0462): Rai now exports the whole paper as one file, `writeup/docs/Final_Thesis_Project.docx` (title page, lists, Ch1-6, bibliography, Appendices A-D with the SRS, CVs). Use it as the current text (`extract_paper.py Final_Thesis`). Chapter 5 figures are now numbered 11 to 16 (Figure 11 = web app screens).

- 2026-11-18 (V2-0464): IEEE conference version (ICCIDS 2027, 6 pages incl. references) in `writeup/docs/IEEE_Conference_Template/coral_ieee.tex`, built from Final_Thesis_Project.docx. Same writing rules apply. CoralDAC section = deployment testing only (no field test exists).

- 2026-11-18 (V2-0470): IEEE field testing = qualitative statement from the marine biologists' review (as in the sample), written only after their review is back (rule 22). About 45% of page 6 is free for it. Fig. 6 = (a) live map, (b) GOPR2963 image page; Fig. 5 = GOPR3883 pipeline output.
