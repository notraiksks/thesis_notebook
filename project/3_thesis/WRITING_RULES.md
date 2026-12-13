# Thesis writing rules (Rai)

Binding for every revision of the thesis paper, by any agent (Claude Code or Codex). Each rule names when and where Rai set it. Add new rules here with a date. Do not keep them only in private memory.

## Before writing

1. Read the whole paper first, from the first page to the last, for the general and the specific context. (2026-11-14)
2. Study the researchers' writing style before revising, and write the revisions in that style. (2026-11-14)
3. Use the available skills for the task. Rai allows installing missing skills that are needed. (2026-11-14)
3a. Start every document task with the `thesis-revise` skill (`.claude/skills/thesis-revise/`). It holds the workflow, the reasons behind these rules, the state of each chapter and the tools. (2026-11-14)
3b. Take the current text from Rai's exports in `writeup/docs/` (one .docx per chapter), not from an earlier draft in `writeup/revision/`. What Rai changed or removed by hand stays changed or removed. (2026-11-14)
3c. The reference documents in `writeup/docs/reference/` are `00_Sample_Thesis_Document.docx` (the department's guideline: required sections and the tense of each chapter), `01_Sample_1.docx` and `02_Sample_2.pdf` (sample theses). Read the matching sample chapter before revising a chapter. They guide content, tense and density, not our structure. (2026-11-14)
4. When something is unclear, ask Rai instead of guessing. (2026-11-14)

## Content

5. Report only the adopted, final workflow. Leave failed experiments, earlier setups, old scores and comparisons with them out entirely. (2026-11-10, repeated 2026-11-14)
6. Do not mention amendments, and do not say that a test was run before, re-used, or run "once" or "for the first time". (2026-11-12, 2026-11-14)
7. Version 1 of the pipeline is never compared, cited or reported. (2026-10-26)
8. The paper is a Thesis Project, not a Thesis Proposal. Write from a practical point of view about work that was carried out, in the past tense, not as a plan. (2026-11-14)
9. Keep each subsection to its own scope and write it at a general level. Details that another section already covers are left out, not repeated. Example: the upload workflow belongs in 4.3.1.1 and 4.3.2, not in 4.2.2.12. (2026-11-14)
10a. The web app's upload analysis (Modal GPU server) is written as working, since Rai is completing the payment. Do not add [VERIFY] markers for it. Still never state a measured value (such as an upload time) that was not measured. (2026-11-14)
9a. Do not split the Stage 2 test into Part A and Part B anywhere in the paper. Report it as one test set (1,025 patches from 188 images). (2026-11-14)
9b. In Chapter 5, leave out field testing, the agreement between the two people who labeled (kappa, the share of each other's boxes they found), and the target recall and pass mark. Keep accuracy next to macro-F1. (Rai's instructions and hand edits, 2026-11-14)
9c. Call the people who boxed and labeled the images "the researchers", not "annotators". Marine biologists reviewed the dataset. (Rai's hand edits, 2026-11-14)
9d. Leave the target recall and the pass mark out of every chapter for now. Rai plans to set a benchmark from a related study (RRL) instead of the adviser's pass mark, so do not add either back until Rai decides. (2026-11-14)
9e. Keep the abstract short, about 1,600 to 1,700 characters like the colleague's paper. It gives only the headline results (detector recall and precision, classifier accuracy and macro-F1) without confidence intervals, seeds or class abbreviations, and keeps 8 to 10 specific keywords. (2026-11-15)
9f. Chapter 1 sets up the study and reports no results (no recall, macro-F1 or confidence intervals). Results belong in Chapter 5, the abstract and Chapter 6. Follow the guideline: the rationale as a funnel ending in the local context, a main problem question in 1.2, past tense for what the study did. (2026-11-15)
9g. Every citation must say only what the source says. Before revising a chapter, check each cited claim against the source and its bibliography entry (APA 7, title matching the link, correct year and authors), and flag what could not be checked. (2026-11-15)
10. Never invent results. A check that has not been done yet gets a [VERIFY] marker, not a claim. (contract; applied 2026-11-14)

## Style

11. Avoid heavy technical writing. Use technical detail only where it is needed and fits. (2026-11-14)
12. Write complete, natural sentences that are direct. Do not pad the text with repetition or empty justification, and do not cut it into clipped fragments either. A short reason stays when it helps the reader. As a guide, the accepted web-app revision was about 18,000 characters, between a padded draft of 27,000 and a clipped one of 14,000. (2026-11-14)
12b. Be concise and write only the information that is relevant where it applies. The colleague's paper (`writeup/docs/reference/01_Sample_1.docx`, the rice disease detection thesis) is a guide for density, not a template: do not copy its structure or number of subsections, and give our chapters the structure our own work needs. A results chapter states each result, says briefly what it means, and points to its table or figure. (2026-11-14)
13. Use a colon or a semicolon only where it is truly appropriate, for example in an existing heading or caption name. Never use them to compress text. Join clauses with words such as "and", "which" or "so", or split the sentence. (2026-11-14)
13a. Every sentence must have only one reading. Name who does what (for example "the system refuses", not "was refused"), keep each phrase next to what it describes, and define terms such as "per quadrat" where they first appear. Reread each draft once for this before delivering it. (2026-11-14)
14. Labels in list sections end with a period, as in the paper's development model section ("Release Plan.", "FR-1 Viewing.", "Usability."). (2026-11-14)
15. Use American spelling. (2026-11-12)
15a. Metric formulas are written in percentages ("x 100"), not decimals. Apply "x 100" once per formula, never to values that are already percentages. (2026-11-14)
15b. Introduce every table and figure in the text before it appears, and say what it shows. Use the past tense for what was done and measured, and the present tense for what a table or figure shows. (department guideline, 2026-11-14)
15c. Keep figure captions short ("Figure 13. Training of the three detector runs."). Panel descriptions such as "(a) ..., (b) ..." and color legends go inside the figure, which is built as a frame in Rai's Figma file, only where they apply. (2026-11-14)
15d. Example images in figures come from validation images, and Rai chooses or approves them. Look for output that already exists (results folders, the web app's saved survey output) before producing anything new. (2026-11-14)
15e. Call the background step "grayscale": the background is converted to grayscale, and the classifier sees a grayscale background. Never "grayed", "turned gray" or "gray background". Only the background is grayscale, and the coral keeps its color. (Rai, 2026-11-15)
15f. The appeal letter to the panel is one to two pages, general, with no figures or tables, like the department sample (writeup/docs/reference/Appeal_Letter_Sample.pdf). It states the problems, what was changed, and the proposed changes per section, without detailed numbers. (Rai, 2026-11-15)
15g. The detector measure is called mAP50 everywhere in the paper (objectives, methods, results, tables, conclusion), never AP50 or mAP@0.5. (2026-11-17)
15h. The paper names only the final combined detector. Never mention an earlier or single detector, for example in how the classification patches were cut. Write such passages without naming which detector was used, rather than claiming the combined detector did something the records do not show. (2026-11-17)
15i. Describe the labeled patches as one dataset prepared as a whole. Never mention labeling batches, and do not state limits that held only per batch (such as at most eight patches per image). (2026-11-17)
15j. The 10 test images that both researchers boxed are mentioned in 4.2.2.3 ("Each image was assigned to one researcher, except for 10 test images that both researchers boxed independently."), and 4.8.2 keeps that their boxes counted for half. (2026-11-17, replaces the rule of the same day that banned them)
15k. The boxes and health labels of this study were made by the researchers and reviewed by marine biologists, so their steps are never called "expert annotation" or "expert labeling" (for example "Health Labeling", "Annotation Review", "patch labeling"). "Expert" stays only for experts in general, such as expert surveys or the cited studies. (Rai, 2026-11-17)
16. Thesis figures and diagrams use Rai's plain style, with minimal workflow boxes in Lucidchart and no numbers. The conceptual framework figure is low priority while the writing is revised. (earlier sessions, 2026-11-14)

## IEEE conference paper

20. Follow the IEEE template's structure exactly. Each author has an own author block (name, department, university, city and country, email), as in `conference_101719.tex`. Never merge the authors into one shared block. Break a long department name over two lines so the three blocks fit in one row. (Rai, 2026-11-18)
21. Place every figure next to the section that discusses it. A full-width figure (`figure*`) must be defined one page earlier in the source so that it lands at the top of the page where its section starts. Render every page and look at it before reporting. (Rai, 2026-11-18)
22. The field testing of CoralDAC in the IEEE paper is reported as a qualitative statement, like the sample's field-testing subsection: the marine biologists' review of the app and its output on the quadrats they provided, in the CoralDAC section before the Conclusion. Write it only from what the biologists actually said or wrote, with no agreement percentage and nothing added. Until their review is back, the section is not written. (Rai, 2026-11-18)

## Delivery

17a. When Rai has already copied a revision tab, deliver later changes in a new tab that holds only the changed entries, not the whole chapter again. (2026-11-15)

17. Write revisions in Markdown in `writeup/revision/`. Rai moves the text into the official document. (2026-11-14)
18. Changes for the Google Doc (1NU7JWJ1jrUMInuO_gZ7PoaG1CtClP-uyRvUtnG4Mb90) go into a new tab for the specific changes. (2026-11-14)
18a. Mark changed text by highlighting it in the Google Doc tab (yellow for clarified sentences, light green for other updates), never with tags in the Markdown copy, which stays clean. (2026-11-14)
19. When Rai asks for text "in this conversation", give it in the chat ready to copy, and update the Markdown copy when Rai asks for it. (2026-11-14)
