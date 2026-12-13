# What the three reference documents teach

Folder: `writeup/docs/reference/`. Plain-text copies are made by `scripts/extract_paper.py` into `ops/work/thesis_text/`.
Read the relevant sample chapter itself before revising the same chapter of our paper. This file is the summary, read on
2026-11-14.

| File | What it is | How to use it |
|---|---|---|
| `00_Sample_Thesis_Document.docx` | The department's guideline for the thesis document (USC, Department of Computer, Information Sciences and Mathematics, dated October 2026). It says what each chapter and section must contain and which tense to use | The authority on required sections, their content and tense. When Rai's rules and this guide differ, Rai's rules win, and the difference is mentioned to Rai |
| `01_Sample_1.docx` | A finished Thesis Project by Rai's colleagues, "Explainable Rice Disease Detection..." (December 2025): Swin Transformer classifier, Grad-CAM, an LLM, a mobile app. Rai calls it "concise yet accurate" | The guide for density and tone. A machine-learning thesis with an application, like ours. Not a template for structure (lessons.md, section 6) |
| `02_Sample_2.pdf` | A Thesis Proposal, "An Empirical Analysis of Using Blockchain Technology in E-Voting Systems" (December 2021), follows the full department outline including 4.9 and 4.10 | Shows the complete department outline in use and how a testing chapter with many result tables is written. It is a proposal, so much of it is in the future tense. Do not copy that tense |

## Contents
1. The department outline
2. Tense, chapter by chapter
3. What each chapter must contain
4. How the colleague's paper is concise
5. Habits of the two samples worth keeping
6. Habits of the samples that we do not copy
7. Sizes for orientation

## 1. The department outline

Front matter: title page, abstract, table of contents, lists of figures, tables (and equations).
Chapter 1 Introduction: 1.1 Rationale of the Study, 1.2 Statement of the Problem (1.2.1 General Objective, 1.2.2 Specific
Objectives), 1.3 Significance of the Study, 1.4 Scope and Limitation.
Chapter 2 Review of Related Literature (themes as unnumbered headings).
Chapter 3 Technical Background (terms and technologies as unnumbered headings).
Chapter 4 Design and Methodology: Research Environment and Respondents, Research Instrument or Sources of Data, Research
Procedure (Gathering of Data, Treatment of Data), Concept, Analysis and Design, Development Model, Development Approaches,
Software Development Tools, Project Management (Schedule and Timeline, Responsibilities, Budget and Cost Management),
Verification, Validation and Testing.
Chapter 5 Results and Analysis. Chapter 6 Conclusion and Recommendation. Bibliography (APA, latest edition, 20 to 30
sources for an undergraduate thesis, every cited source listed and every listed source cited). Appendices (each with a
short introductory paragraph, each referenced from the main text). Curriculum vitae.

Our paper and the colleague's both adapt this outline (for example our Chapter 4 starts with 4.1 Concept and 4.2 Research
Procedure). Keep our paper's existing section names and order.

## 2. Tense, chapter by chapter (department guideline)

| Part | Tense |
|---|---|
| Abstract | Background and gap, then objective and method, then key results with numbers, then significance. One flowing paragraph |
| 1.1 Rationale | Present for general facts and standing problems, past for what the study did |
| 1.2 Objectives | Past. "This study aimed to...". Specific objectives as completed actions: "Collected...", "Trained...", "Evaluated..." |
| 1.3 Significance | Present or modal: "provides", "helps", "can" |
| 1.4 Scope and Limitation | Past: "The study utilized...", "The model was restricted to..." |
| Chapter 2 | Past for what a study did or found, present for established facts. Themes, not a list of summaries |
| Chapter 3 | Present for what a technology is and how it works, past for how the study used or configured it |
| Chapter 4 | Past for what was done, present for what a figure shows and for a framework's own definition |
| Chapter 5 | Past for what was done and measured, present for what tables and figures show and for what the results indicate |
| Chapter 6 | Past for what was done and found, present for conclusions and implications, "should / are recommended" for recommendations |

The guideline's reminder for a finished thesis: remove "will", "aims to", "will be gathered". This matches Rai's rule 8.
Our Chapter 1 already follows it ("The general objective of this study was to...", objectives as "Collected...").

## 3. What each chapter must contain (points that affect revisions)

- **Abstract.** Four moves in one paragraph: why it matters and the gap, the objective and method with the models and the
  data, the key results with specific numbers, the significance. Keywords follow.
- **1.1 Rationale.** A funnel: the broad context, the problem with current practice, how technology helps, then the local
  context and what this study does.
- **1.4 Scope and Limitation.** Scope: the focus, the subjects, place, time frame, methods. Limitations: constraints outside
  the researchers' control and what they mean for generalizing the findings.
- **Chapter 2.** Grouped by theme so that the studies talk to each other, moving from broad to specific, ending in the gap
  this study fills. Critical and objective. At least 5 pages and 20 to 30 citations.
- **Chapter 3.** The technologies the reader needs before Chapter 4. No code. Briefly justify the choices.
- **Chapter 4, Verification, Validation and Testing.** Distinguish verification ("are we building the system right?"),
  validation ("are we building the right system?") and testing ("does the system work correctly?"). Name who tested what,
  the procedure, the measures and the criteria. Metrics with their meaning.
- **Chapter 5.** Either system-centric (outputs, then evaluation results, then discussion) or data-centric (findings by
  objective, then interpretation), or a mix. Two rules: never leave a table or figure "naked" (introduce it in the text
  before it, and interpret it), and be objective about weak results.
- **Chapter 6.** Brief. No new data. Summary, conclusions that answer every specific objective of Chapter 1, and
  recommendations framed constructively for future researchers and for users.

## 4. How the colleague's paper is concise (Sample 1, Chapter 5)

About 8,400 characters in four sections, with 1 table and 6 figures.

- **One paragraph per result, built as result, then meaning, then pointer.** Example pattern: "After model training, the
  [model] achieved an overall accuracy of 96.22% and a precision of 96.21%, indicating a high correct classification rate
  across all categories..." followed by "The classification results for each class in Table 7 and the confusion matrix in
  Figure 6 indicate that...". The number comes first, the interpretation is one clause or one sentence, and the table or
  figure is named.
- **Interpretation names the cause of an error once**: "minor misclassification was observed with rice blast, likely due to
  similar lesion patterns". It does not list every cell of the matrix.
- **Training is one paragraph about the curves**: where the loss fell, where validation turned, that early stopping
  triggered, what this means (minor overfitting).
- **No environment table, no dataset tables, no per-run tables, no method caveats** in the results chapter. Those live in
  Chapter 4 or are simply absent.
- **Chapter 6 is four short subsections** (Summary of Results, Putting the Results into Context, Evaluation of the Study,
  Recommendations for Future Work), about 4,700 characters in total. The summary repeats only the headline numbers. The
  evaluation gives strengths in one paragraph and limitations in one paragraph. Our Chapter 6 uses the same four headings.
- **Chapter 1 scope** is written as plain paragraphs: what the system does, what it is limited to, what may affect it, what
  it needs, and that it supports rather than replaces experts.

## 5. Habits of the two samples worth keeping

- Each chapter opens with one short paragraph that says what the chapter covers.
- Percentages for metrics, with the per-class table giving precision, recall and F1.
- Captions are short names: "Figure 6. Confusion Matrix.", "Table 7. Model Classification Report". Panel letters appear in
  the caption only for a simple list of panels. Rai wants those inside the figure instead (lessons.md, section 7).
- Tables are introduced in the sentence before them ("Table 7 presents...", "The table below shows the tools...").
- Software tools are given in a table of software, version and use.
- Sample 2 explains each metric in words before using it and states the test conditions before the results (50 threads,
  250 seconds), then gives one short reading per table.
- Sample 2's conclusion is three bullet findings and one paragraph of recommendations. Short is acceptable.

## 6. Habits of the samples that we do not copy

- Praise words without evidence: "robust", "excellent", "strong", "seamlessly", "successfully", "empowers". State the
  number and its meaning instead.
- Repetition (Sample 1 repeats a sentence in 6.3, and Sample 2 repeats its Chapter 2 definition of blockchain in Chapter 3).
- Decimals mixed with percentages (Sample 1 gives ROC-AUC as 99.38 next to percentages, and losses as 0.3685).
- Future tense in a finished paper ("Future work will focus on...", Sample 2 throughout). Recommendations use "should" or
  "could".
- Colons after bold labels in lists ("System Requirements: In this phase..."). Our paper ends such labels with a period.
- Figure references that do not match the figure numbers (both samples have them). Check every reference against the
  caption it points to.
- Their outlines and their number of subsections.

## 7. Sizes for orientation (characters of text per chapter, not targets)

| Chapter | Sample 1 (finished project) | Our paper on 2026-11-14 |
|---|---|---|
| 1 | about 10,000 | about 9,800 |
| 2 | about 9,800 | about 26,100 |
| 3 | about 7,500 | about 13,700 |
| 4 | about 22,500 | about 36,400 |
| 5 | about 8,400 | about 6,300 |
| 6 | about 4,700 | about 9,600 |

Our work has two models, a dataset-building effort and a web application, so it needs more room than Sample 1 in Chapter 4.
The comparison only shows where our paper is heavy relative to a paper Rai considers well judged: Chapters 2, 3 and 6.
Do not cut a chapter because of this table. Cut only when Rai asks for that chapter.
