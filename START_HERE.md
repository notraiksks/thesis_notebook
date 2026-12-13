# Start here

This repository holds our thesis notebooks and the records behind them, so that Raiken and Hestia work from the same facts.
Snapshot: **14 December 2026**. It does not update itself. Raiken refreshes it from the project laptop.

**Keep this repository private.** It holds the test answer keys, Raiken's signature, and papers that are not yet published.

## Using it with Claude

1. Clone the repository and open the folder in Claude Code. Claude reads `CLAUDE.md` by itself.
2. Ask, for example: "What is our current progress?", "What is left for the conference paper?", or "Where does the 82.4% come from?"
3. To get an update later, run `git pull`.

## The project in short

Our pipeline finds hard coral colonies in photo-quadrat images and grades the health of each one.

1. **Detector.** Three YOLOv8m detectors are combined into one. A box is kept only when all three agree.
2. **Filter.** A ResNet50 model removes the patches that are not a gradable hard coral colony (OTHERS).
3. **Health classifier.** SAM 2.1 outlines the colony and its background is converted to grayscale. A second ResNet50 model then labels it
   as Living Coral (LC), Partially Bleached (PB), Dead Coral (DC), or Dead Coral with Algae (DCA).
4. **CoralDAC.** The web application shows the results on a map. Its code is in a separate repository (`CoralDAC`).

## Final results

| What was measured | Images | Result | Record in `project/5_results/results/` |
|---|---|---|---|
| Detector, validation | 30 | Recall 74.3%, precision 67.1% | `detector_e3x_combined/` |
| Detector, test | 30 | Recall 73.9%, precision 68.4%, mAP50 73.3% | `detector_e3x_combined/` |
| Classifiers, validation | 1,245 patches | Macro-F1 78.4% | `../final_settings/final_stage2_gray_b20.json` |
| Classifiers, test | 1,025 patches from 188 images | Accuracy 80.1%, macro-F1 82.4% | `stage2_test_b20/` |
| Complete pipeline, validation | 268 | 75.7% of patches found, macro-F1 80.1% on those found | `e2e_gray_val/` |
| Complete pipeline, test | 188 | 73.9% of patches found, macro-F1 81.9% on those found | `e2e_gray_test/` |

With missed colonies counted as errors, the complete pipeline gave the correct health label to 61.7% of the test colonies on average
across the four classes. On the 20 test images where every colony was boxed, this was 53.8%. The detector is the weaker stage.

## Where we are now

**Conference paper (ICCIDS 2027, ID 2165): accepted. The camera-ready version is due on 18 December 2026.**

| Task | State | Who |
|---|---|---|
| Responses to the 13 reviewer comments | In the paper. Some are stated as limitations only | Done |
| Read the highlighted paper, mainly Section III-C on how we labeled | Open | Hestia and Raiken |
| AI declaration | Open. The paper is nearly full at six pages | Hestia and Raiken |
| Numbers cited from other papers | To be checked once more | Raiken, with Claude |
| Registration, copyright form, signed undertaking | Open, as far as these records show | Hestia and Raiken |
| Similarity and AI-writing reports, then PDF eXpress | After the text is final | Hestia and Raiken |
| Final ZIP and upload | Last | Raiken |

The easiest way to review the paper is `project/2_conference_paper/pdf/Reviewer_Comment_Tracker_NOT_FOR_SUBMISSION.pdf`. Click a reviewer
comment to jump to our answer.

**Full thesis:** the chapters are written. The changes made for the conference paper still have to be carried over where they apply, and the
field-testing part waits for the feedback of the marine biologists.

**Notebooks:** finished. Open `final_workflow/00_index.ipynb`.

## Please confirm these together

The records and what we remember do not fully match on these points. Settle them before the paper is submitted.

1. **Who labeled the patches.** Raiken states that the two of us divided every batch equally. The sheets of batches 1 and 2 show this. The
   sheets of batches 3 to 9 carry only one name. The paper says that 635 test patches were divided between us, so Hestia should confirm it.
2. **The review by the marine biologists.** The full thesis file holds a Dataset Review Acknowledgment signed by four reviewers on
   27 October 2026 and approved by the department chair on 28 October 2026. It says that they reviewed the coral image dataset. Our records
   show label work after that date: the second look at batches 4 to 7, batch 8, and the corrections to batch 9 (6 to 10 November). Raiken
   states that the biologists reviewed all our work, so confirm whether they also saw these later labels.
3. **How often the test images were scored.** Raiken's position is that the test set was used only once. The log shows more than one scoring
   on the same images (entries V2-0044, V2-0147, V2-0203, V2-0221, V2-0310, V2-0353, and V2-0499). The paper does not mention this, and
   it should never claim that the test images were scored only once.
4. **The meaning of "independent test dataset" (Reviewer 1, comment 3).** We answered with our 188 test images, which were not used for
   training or validation. Raiken thinks the reviewer may have meant data from outside our survey. The paper lists other reefs as future work.

## Words used in the records

| In the records | Meaning |
|---|---|
| Rai, Matthew, labeller A | Raiken |
| Janice, labeller B | Hestia |
| "Biologists" as boxers or labellers | In older entries, Raiken and Hestia. Raiken states that the marine biologists were the reviewers |
| Stage 1, Stage 2 | The detector, the two ResNet50 classifiers |
| Part A, Part B | Test patches from the 20 fully boxed images, test patches from the other 168 images |
| b20 | The final label file (`project/4_data/health_labels/b20/labels_consensus.csv`) |
| E3x combined, Gray b20 | The final detector, the final classifiers |
| V2-0499 | An entry number in `project/1_status_and_history/LOG.md` |

## What is in this repository

| Folder | What it holds |
|---|---|
| `final_workflow/`, `lib/`, `records/` | The notebooks, their code, and the results they compare with (see `README.md`) |
| `project/1_status_and_history/` | Current status, full log, method changes, and working rules |
| `project/2_conference_paper/` | LaTeX, figures, PDFs, reviewer comments, and build scripts |
| `project/3_thesis/` | Thesis chapters, revision drafts, and writing rules |
| `project/4_data/` | Boxes, health labels, splits, and image lists |
| `project/5_results/` | Final settings, result files, and reports |
| `project/6_code/` | Tools, tests, training code, and the CoralDAC model server |
| `project/7_private/` | Raiken's signature |
| `project/FILE_LIST.csv` | Every file, with its original path on the project laptop |

**Test answer keys:** `project/4_data/health_labels/test/`, the test boxes in `project/4_data/detector_boxes/`, and the prediction files in
`project/5_results/results/`. Use them only to check reported numbers, never to train, choose, or tune a model.

**Not here:** the images, the trained models, passwords and keys, the PDFs of related studies, the adviser's signature,
and the combined thesis file (`Final_Thesis_Project.docx`), because its letters carry the signatures of other people. Ask Raiken for these.

## Working together

- Tell each other before editing the paper. Overleaf and `project/2_conference_paper/latex/main.tex` do not update each other.
- Files in `project/` are replaced at the next refresh. Put your own notes and edits in a new folder named `hestia/`, or send them to Raiken.
