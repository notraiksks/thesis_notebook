# Gap analysis of the paper, exports of 2026-11-15 03:58

Read: Abstract, Chapters 1 to 6 (Chapter 2 unchanged since 2026-11-14), Bibliography.docx (2026-11-14). Not exported, so
not checked: front matter (title page, table of contents, lists of figures and tables), appendices, curriculum vitae.

## 1. Section 4.8 Verification, Validation, and Testing

| # | Item | Recommendation |
|---|---|---|
| 1 | Figure 11 "Multi-class Confusion Matrix" is a generic template, and Figure 16 in Chapter 5 shows the real one | Remove Figure 11 and keep the paragraph that describes the five rows and columns. Figures 12 to 17 then become 11 to 16 |
| 2 | "Additionally, a comprehensive confusion matrix is constructed to evaluate model accuracy systematically:" (colon, present tense, praise word) | "A confusion matrix was also built for the classifier." |
| 3 | Accuracy is defined in words but has no equation, while every other metric has one | Add Accuracy = (patches with the correct class / all patches) x 100, over the five classes |
| 4 | No acceptance criterion is stated for the detector or the classifier, since the target recall and pass mark were removed | Add the benchmark from the related study once Rai chooses it (rule 9d) |
| 5 | 4.8.1 "validation data only", "a larger and more varied test set" | Already open for Rai |
| 6 | 4.8.2 leave-one-image-out recall is described but not reported in Chapter 5 | Already open for Rai |
| 7 | 4.8.4 inline equations do not show in the export ("satisfy  and ,") and the heading repeats "Verification" | Check the equation objects in the Doc. Heading "Geospatial and Heatmap Verification" |
| 8 | The guideline asks who tested, the procedure, the measures and the criteria for each test | Who tested is missing in 4.8.4 and 4.8.5 ("The researchers tested ...") |

## 2. Mismatches and slips in the current text

| Where | Item |
|---|---|
| Ch1 1.1 | Coastlines, food and tourism are cited to National Ocean Service (2026), but they come from NOAA's "Coral reef ecosystems" page, which is NOAA (2026). The bleaching sentence keeps National Ocean Service (2026) |
| Abstract | The keyword line is styled as a heading (Heading 1) |
| Ch3 | DC and DCA still have the old text, which says things Table 2.5 of English et al. (1997) does not say ("endpoint of severe bleaching", "cyanobacteria", "degraded reef conditions"). The checked versions are in the tab "Chapter 3 Changes" |
| Ch3 | Computer Vision keeps the older wording. The SAS page says "a field of artificial intelligence that trains computers to interpret and understand the visual world" |
| Ch3 | The headings LC, PB, DC and DCA run into their paragraphs |
| Ch4 4.2.1 | Cites "CoralNet (2024)", but the bibliography and Chapters 1 and 3 use Blue Alliance (2024) |
| Ch4 4.2.1 | Cites LifeFormAnnotation (2026), which has no bibliography entry. The bibliography lists Alikhan (2023), the XD38M dataset, which the study does not use |
| Ch4 4.4 | Figure 9 says "Source: Wikimedia Commons". The bibliography has Wells (2013) for that diagram, which is never cited |
| Ch4 4.7 | Names the study "Bleaching Detection in Coral Reefs Using Convolutional Neural Network". Check against the current title |
| Ch4 4.7.1 to 4.7.3 | Schedule, responsibilities and budget are "[EXCLUDED]". The guideline requires them |
| Ch4 | Tables jump from Table 4 to Table 9. Tables 5 to 8 are presumably in the excluded 4.7 |
| Ch4 4.1 | "(3) ... blind expert annotation" (the people who labeled are "the researchers"), colon before the numbered list |
| Ch4 4.2.2.9 | Semicolon in "labeled OTHERS; otherwise" |
| Ch4 4.5 | "The development proceeds in sequential layers:" is present tense with a colon |
| Ch5 | Classifier GPU L4 versus T4 in the records (open for Rai) |
| Ch5 | Figure 12 screenshots still show the "Demo data" badge (open for Rai) |

## 3. Bibliography against the text (automatic check of author and year)

Cited in the text but missing from the bibliography (28): Barz 2020, Beery 2019, Carpenter 2005, Cohen 1960, Dieleman
2015, Fennell 2022, Gadot 2024, Kapoor 2023, Kaufman 2012, Lakshminarayanan 2017, Landis 1977, Licuanan 2017, Licuanan
2019, McHugh 2012, Moshkov 2020, Norouzzadeh 2021, Northcutt 2021, Ouassine 2025, Padilla 2021, Roberts 2017,
Shanmugam 2021, Siebeck 2006, Sokolova 2009, Solovyev 2021, Terven 2023, Willi 2019 (all Chapter 2), LifeFormAnnotation
2026 (Chapter 4), and the four new ones already in "Bibliography Updates" (Hill and Wilkinson 2004, National Ocean
Service 2026, Ravi et al. 2024, SAS n.d.).

Listed in the bibliography but cited nowhere (about 30): Alshahrani 2024, Bautista-Hernandez 2022, Contini 2025, Dogan
2024, Elazab 2024, Ferrario 2014, Ferreira 2024 and 2025, Goodwin 2022, Mahmood 2017 and 2020, Martin-Abadal 2020, Menaga
2025, NasuhcaN 2025, Patel 2024, Perry 2022, Vyshnav 2024, Zheng 2024, Zhu 2022, Agile Alliance n.d., Alikhan 2023,
Brownlee 2019, Google 2023, Kuruma 2023, Petru 2024, StudySmarter n.d., Ultralytics 2023 and 2024a to c, Wells 2013, and
the entries already marked for removal. The guideline requires every cited source to be listed and every listed source
to be cited. Most of the gap comes from the Chapter 2 revision of 2026-11-06, whose new sources never reached the
bibliography.

## 4. Not done yet

1. Chapter 2 revision (about 26,000 characters, the longest chapter after Chapter 4): citation check, the 28 missing
   entries, "NOAA, n.d.", the dead Fiveable link, Ouassine et al. (2025), colons and semicolons.
2. The bibliography itself: apply "Bibliography Updates", add the missing entries, remove the uncited ones.
3. The benchmark from a related study to replace the target recall and pass mark (Chapters 4 and 5).
4. Section 4.7 Project Management.
5. Front matter, appendices and curriculum vitae: not exported, not checked. Renumber the lists if Figure 11 goes.
6. Rai's deferred items in paper_state.md section 7.
