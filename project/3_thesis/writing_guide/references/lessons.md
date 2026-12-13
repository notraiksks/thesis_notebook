# Lessons from Rai's corrections

Each entry: what happened, why it was wrong, what to do instead. The rule numbers refer to `writeup/WRITING_RULES.md`.
Add new entries at the end with the date. These are the reasons behind the rules, so that a new situation the rules do not
name can still be judged the way Rai would judge it.

## Contents
1. Length and density
2. Sentences and punctuation
3. Scope of a subsection
4. What may be reported
5. Numbers
6. Structure and samples
7. Figures, tables and captions
8. Terms
9. Working with Rai
10. What Rai changed by hand in Chapter 5 (2026-11-14)

## 1. Length and density

- **Padded, then clipped (2026-11-14, V2-0400..0402).** The first web-app revision was about 27,000 characters, with
  restated points and long justifications. Rai: too long. The second was about 14,000 and read like notes, with clauses
  packed behind colons and semicolons. Rai: too short. The accepted version was about 18,000. *Do:* say each thing once, in
  a full sentence, with a short reason only where it helps the reader. Use `style_check.py --compare` to see which way a
  rewrite moved.
- **Accurate but overloaded (2026-11-14, V2-0410, V2-0411).** The first Chapter 5 revision had 14 tables and 8 figures: the
  environment, the dataset per split, images by site, a kappa table, per-seed tables, validation versus test, and more.
  Every number was right. Rai: "too populated with information even if it's relevant or not." The accepted version has 2
  tables and 6 figures and about 4,400 characters of body text. *Do:* for each table, figure and sentence ask whether the
  reader of this chapter needs it to understand the result. Supporting detail belongs to the chapter that owns it
  (Chapter 4 for method, the appendices for evidence) or nowhere.
- **A page count is not a target (2026-11-14).** Rai mentioned that a sample chapter took 6 pages. I treated that as room
  to fill. Rai: "Just because I said 6 pages doesn't mean..." and "Chapter 5 shouldn't take a lot of pages." *Do:* never
  write up to a length. Shorter is fine when everything needed is there.

## 2. Sentences and punctuation

- **Colons and semicolons used to compress (rule 13).** They are allowed only where truly appropriate, such as an existing
  heading or a caption name. Join clauses with "and", "which", "so", or split the sentence. The same holds for dashes.
- **One reading per sentence (rule 13a).** Rai flagged sentences that could be read two ways. Typical causes: a passive
  with no actor ("was refused" - by whom? write "the system refuses"), a phrase far from what it describes, a term such as
  "per quadrat" used before it is defined, a comparison that does not say what is compared ("higher than any single seed"
  - higher in what? name the metric). Reread every draft once only for this.
- **Unsupported filler claims.** "Many boxes surround real coral" had no evidence behind it and was rewritten to what the
  records support. A sentence that sounds reasonable still needs a source.
- **Labels in list sections end with a period (rule 14)**, as in the paper: "Release Plan.", "FR-1 Viewing.".
- **American spelling (rule 15)**: labeled, color, gray, center, analyze, neighboring.

## 3. Scope of a subsection

- **"Generalize" 4.2.2.12 (2026-11-14, V2-0403).** The Web Application Integration subsection carried the upload workflow in
  detail, which 4.3.1.1 and 4.3.2 already own. Rai asked to generalize it. *Do:* before writing a subsection, list what the
  neighbouring sections cover and leave those details out. A subsection describes its own subject at a general level.
- **No section cross-references in paragraphs (2026-11-12).** Do not write "see Section 4.2.2.3". Describe the thing.
  Pointing to a table or figure by number is fine and expected.
- **Each result sits where it belongs.** In Chapter 5 the detector table and the detection examples moved into the detector
  test, not into a general "pipeline output" section.

## 4. What may be reported

- **Adopted workflow only (rule 5, 2026-11-10).** No experiments, pilots, earlier setups, old scores or comparisons with
  them. The history lives in `ops/LOG.md`, never in the paper.
- **No amendments and no test history (rule 6, 2026-11-12).** Never write that a test was run before, re-used, run once or
  run for the first time. How the tests were used is Rai's wording to write, if at all.
- **One Stage 2 test set (rule 9a).** 1,025 patches from 188 images. Never Part A and Part B.
- **Thesis Project, not Proposal (rule 8).** Finished work, past tense, practical point of view. The department guideline
  agrees: past tense for what was done, present tense for what a table or figure shows and for standing facts, and
  "should / are recommended" in the recommendations.
- **The upload analysis (Modal GPU server) is written as working (rule 10a)**, with no [VERIFY] marker, but no measured
  value (such as an upload time) is stated unless it was measured.
- **Field testing is left out of Chapter 5 (2026-11-14).** Rai: "Leave field testing out."
- **Accuracy stays (2026-11-14).** Rai: "Keep accuracy because that's what will be judged." Report accuracy next to
  macro-F1 for the classifier.
- **Never invent (rule 10).** No made-up value, citation or check. Unknown means ask or mark `[VERIFY]`.

## 5. Numbers

- **Percentages everywhere (rule 15a, "All percentage").** 82.4%, not 0.824. Formulas are written with "x 100", applied
  once. Cohen's kappa and thresholds such as an IoU of 0.50 are not percentages by nature and stay as they are.
- **Every number comes from a record.** `writeup/revision/numbers_final.md` (with sources and an independent check),
  `writeup/figures/ch5/figures.json`, and the result files listed in `paper_state.md`. Confidence intervals are written as
  "(95% CI [80.0%, 84.7%])".
- **Give the class sizes when per-class scores are shown.** Table 11 got its Patches column back because the scores cannot
  be read without them.

## 6. Structure and samples

- **I copied the colleague's outline (2026-11-14, V2-0411 to V2-0412).** Asked to learn conciseness from the colleague's
  paper, I also adopted its four sections without subsections. Rai: "It seems that you've also copied my colleague's number
  of subsection... I'm just trying to convey to be concise and only write relevant information where appropriate and if
  applicable." *Do:* a sample teaches density, tone and how a paragraph is built. Our structure comes from our own paper
  and the department's outline. Change structure only when Rai asks.
- **Keep the paper's existing headings and numbering** unless the task is to change them. The official outline follows the
  department's template (see `samples.md`).

## 7. Figures, tables and captions

- **Short captions, description inside the figure (2026-11-14, V2-0413).** Rai: the captions were too long. Panel
  descriptions ("(a) ..., (b) ...") and colour legends go into the figure in Figma, and the caption keeps only the name:
  "Figure 13. Training of the three detector runs." Do this only where it applies. A figure without panels needs no
  subtitle.
- **Thesis diagrams are plain (rule 16).** Few generic boxes, no numbers, Rai's Lucidchart style. A detailed framework
  diagram was rejected as "too heavily loaded with information, and unnecessary" (2026-10-27).
- **Look for what already exists before producing something new (2026-11-14, V2-0415 to V2-0416).** For the pipeline example
  figure I started a slow CPU run of the pipeline. Rai: "Didn't we already have all the CoralNet dataset boxed for the web
  app? Why don't we use that?" The saved survey output had everything. *Do:* search the repository, the results folders and
  the web app's stored output first.
- **Example images are Rai's to like or dislike.** Rai disliked one detection example and chose the pipeline example
  personally (GOPR3883). Offer a small set to choose from, say how each was selected, and keep the selection reproducible
  in the figure script. Use validation images, and say in the caption what kind of image it is.
- **A highlighted caption must not colour its table.** The Doc tool resets table cells for this reason.

## 8. Terms

- **"Researchers", not "annotators".** Rai replaced every "annotator" in Chapter 5 with "researchers" (the people who boxed
  and labeled). Marine biologists *reviewed* the dataset. Use Rai's wording, and ask before introducing another word for
  the same people.
- **Background gray.** The colony keeps its colours and only its surroundings are turned gray. Never "grayscaling the
  image".
- **Class names** are written out with the short form at first use: Living Coral (LC), Partially Bleached (PB), Dead Coral
  (DC), Dead Coral with Algae (DCA), and OTHERS for detections that are not a gradable hard coral colony.
- **"The combined detector"** for the three YOLOv8m detectors used as one, **"the filter"** and **"the health classifier"**
  for the two ResNet50 models, **"the cascade"** for both, **"the final setup"** for the ensemble as tested, **"the complete
  pipeline"** for detector plus cascade, **"patch"** for a cropped colony, **"image"** for a quadrat photo.
- Internal names never appear in the paper: E3x, b20, A8, G7, config hashes, V2 ids, seeds' run ids, "Stage 2".

## 9. Working with Rai

- Rai reads carefully and answers briefly. A short correction is complete information. Apply it everywhere it applies, not
  only to the sentence Rai quoted.
- Rai asks for the recommended option. Give one, with the reason, not a survey.
- Say plainly what could not be verified (for example, a Doc tab that could not be read back). Rai then checks it by eye.
- When Rai's document differs from the records (for example a GPU type), mention it once as a question. It may be a
  deliberate choice.
- Deliver the way it was done before unless told otherwise: a new Doc tab with highlights, a clean Markdown copy, figures.

## 10. What Rai changed by hand in Chapter 5 (2026-11-14)

Found by comparing `writeup/docs/Chapter_5.docx` with `writeup/revision/ch5_concise_20261114.md`. Treat each as a standing
preference.

| Rai's change | What it tells us |
|---|---|
| "annotators" became "researchers" in every sentence | Use "researchers" for the people who boxed and labeled |
| The sentence on agreement between the two annotators (Cohen's kappa 0.51 and 0.78, Landis and Koch) was removed | Annotator-agreement detail is not wanted in the results chapter |
| "For comparison, one annotator found on average 84.6% of the colonies boxed by the other..." was removed | Same |
| "...and these were also the classes on which the two annotators most often disagreed" was removed | Same |
| "The target recall of 60% was met" and "above the pass mark of 60%" were removed | Chapter 5 states the results without the target and pass mark. Do not add them back there. Ask before using them elsewhere |
| The parent heading "5.1 Assets Verification" was dropped, with Dataset Verification and Application Output Verification as their own sections | Rai prefers a flatter outline here |
| "NVIDIA T4 GPU" for classifier training became "NVIDIA L4 GPU" | Rai's wording. The run records say T4 (`numbers_final.md` row 9). Mention once, do not revert |
| ", which the annotators labeled" lost its comma | Minor. Do not "fix" Rai's punctuation unless asked |

Two heading numbers repeat in that export ("5.2" twice, "5.2.1" twice). They look like renumbering slips. Mention them when
Chapter 5 is next touched.

## 11. Benchmark and cross-chapter checks (2026-11-14, V2-0421)

- **Target recall and pass mark out, for now (rule 9d).** Rai: "my idea was to mention an RRL and set that RRL as our
  benchmark rather than relying on adviser pass mark. Remove them temporarily." *Do:* leave both out of every chapter,
  including 4.4 Acceptance Test, until Rai names the benchmark study.
- **Rai approved dropping the over-detailed limitations from Chapter 6** (pre-filled test boxes, shared quadrat numbers,
  images used in both stages): "Your decision is wise." A conclusion chapter keeps only the limitations a reader needs.
- **A mismatch check delivers only the changed paragraphs.** Rai: "Just highlight what changed in the current Chapter 4 and
  Chapter 5." The Doc tab shows each affected paragraph as it stands, with removals in red strikethrough and corrections in
  green or yellow (`md2gdoc.py` highlight entries accept `"strike": true`). The Markdown copy holds the corrected text.
- **Detections are not colonies.** The 41,798 stored detections include 5,514 OTHERS. Counts of colonies use 36,284.
- **The abstract was still too long at about 2,300 characters (2026-11-15, V2-0424).** Rai accepted the corrected
  abstract, then asked to shorten it "since its too long". Cut to about 1,650: confidence intervals, the three seeds and
  eight views, class abbreviations and the validation-only pipeline result went out; the four moves stayed. Keywords:
  generic or overlapping terms (deep learning, image classification, marine conservation, geospatial visualization)
  were replaced by specific ones (coral health classification, Segment Anything Model, photo-quadrat images) (rule 9e).
- **Chapter 1 kept results and unchecked citations (2026-11-15, V2-0425).** My first Chapter 1 revision only changed
  decimals to percentages in 1.3, so the recall and macro-F1 stayed in the introduction, and I did not check the
  citations or read the guideline's own Chapter 1 section. Rai: "our Chapter 1 may had contain irrelevant information not
  fitting for Chapter 1 like discussing our results", and asked to validate the cited articles. Checking found a source
  cited for a claim it does not make (Raine et al., 2024, on single-stage models), overstated claims (Souter: "14%
  mortality" is a 14% loss of coral; Rivera-Sosa: diver safety not in the paper), a NOAA entry whose title does not match
  its link and whose page gives 25% of fish, not of species, the GCRMN report dated 2020 instead of 2021, and one paper
  listed twice with different authors. *Do:* read the department guideline section for the chapter itself, not only
  samples.md, and verify every citation against the source before revising (rules 9f, 9g).

## 12. What Rai changed by hand in the exports of 2026-11-15 03:58

| Rai's change | What it tells us |
|---|---|
| Removed the chapter opening paragraphs I added to Chapters 1 and 3 (Chapters 4 to 6 keep theirs) | Do not add an opening paragraph to Chapter 1 or 3 |
| Removed "Most health labels came from one researcher" from 1.4 and from the 6.3 limitations | Leave the single-labeler limitation out |
| Abstract "two public Roboflow Universe datasets" became "two public datasets"; kept "deep learning" in the keywords | Rai's choices |
| Took Quadrat, LC and PB from "Chapter 3 Changes" but kept the old DC and DCA texts | Rai's choice (2026-11-15): DC and DCA stay as Rai wrote them. Do not propose them again |

## 13. The background step is called "grayscale" (Rai, 2026-11-15)

Chapters 1 to 4 and the Abstract said "turned gray", "grayed" or "in gray". Rai prefers "grayscale": the background is converted to grayscale, and the classifier sees a grayscale background. The rule is WRITING_RULES 15e, and style_check flags the old phrasings. The coral itself is never called grayscale (whole-patch grayscale was never run).

## 14. The appeal letter is short and general (Rai, 2026-11-15)

The first revision (V2-0449) kept the long template form with six challenges, old and new results tables, and suggested evidence figures. Rai changed plans: the letter must be one to two pages, general, with no images, like the real department sample (`writeup/docs/reference/Appeal_Letter_Sample.pdf`, about one page: request, problems, what is proposed, bullet list of changes, thanks, signatures). Rule 15f.

## 15. One metric name and only the final detector (Rai, 2026-11-17, V2-0455)

The paper used mAP@0.5 (4.8.2), mAP50 (5.3.1) and AP50 (1.2.2, 5.4.1, Table 10, Chapter 6) for the same detector measure. Rai chose one name, the easier and common one: mAP50 (rule 15g). Check every chapter and table header when a term is unified.

Rai also asked that 4.2.2.6 name no earlier detector. The training patches were in fact cut by the first frozen detector (data/stage2-crops/*/params.json, detector_run 1a74128a7c), so writing that the combined detector produced them would be false. The accepted way out: describe the cutting without naming the detector, and say that the pipeline cuts the boxes of the combined detector in the same way (rule 15h). Tell Rai once when a requested wording would go beyond the records.

## 16. No labeling batches in the paper (Rai, 2026-11-17, V2-0456)

The 4.2.2.6 fix (V2-0454) described the patches as "drawn in batches" with "at most eight patches from one image" per batch. Rai rejected it: Rai had already decided that the paper does not mention batches and describes the dataset as done as a whole. This decision had never been written down, so it was missed. The eight-patch cap held only per batch (304 training images have more than eight patches overall), so it cannot be stated for the whole dataset either and was removed (rule 15i). Check the style_check pattern "batch" before delivering.

## 17. No double-boxed images in the paper (Rai, 2026-11-17, V2-0459)

The 4.2.2.3 fix (V2-0454) added "except for 10 test images that both researchers boxed independently" to match 4.8.2 ("the boxes of each researcher counted for half"). Rai removed the clause and does not want those images mentioned at all. Consistency is restored by deleting the 4.8.2 sentence instead (rule 15j). When two passages disagree, offer both ways of making them agree and let Rai choose which detail stays.

Update (Rai, 2026-11-17, V2-0460): Rai reversed section 17 the same day and asked to add the 10 double-boxed test images to 4.2.2.3 again; the 4.8.2 sentence stays. Rule 15j now requires the clause. Tab "Last Fixes 2026-11-17 (v2)" replaces "Last Fixes 2026-11-17".


## 18. "Expert annotation" for labels the researchers made (2026-11-17)
What was wrong: "Expert" was removed from the 4.2.2.3 heading earlier, but "expert annotation" or "expert labeling" stayed in 4.2, 4.2.1 ("Expert Annotations."), the 4.2.2.6 heading, the 4.5 layer list, the Gantt row 9.3 and a Chapter 6 recommendation, and no review caught it. Rai: "We forgot about the expert annotation words in our paper." Why it matters: the researchers drew the boxes and labels, and the marine biologists only reviewed them, so "expert" overstates who labeled. Instead: when a term is changed in one place, search the whole paper (headings, tables, Gantt, figure boxes) for every other use. Rule 15k, style_check pattern 15k.

- **IEEE author blocks and figure placement (2026-11-18).** To fit the three authors in one row, Claude merged them into one shared IEEE affiliation block, and the full-width Fig. 1 floated to the top of page 3, away from Section III. Rai: "You also did not follow the format in which the authors has it's own placement, and that it shouldn't be combined. Placement of Figure 1 is also weird." Keep the template's one-block-per-author format (split the department name over two lines instead), define `figure*` floats early so they land where their section starts, and check every rendered page before saying the layout is done.
