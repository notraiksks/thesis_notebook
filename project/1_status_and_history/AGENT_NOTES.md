# Shared agent notes (Claude Code and Codex)

Durable notes for any AI assistant working in Pipeline-V2. Both Claude Code and Codex read this file at the start of a session and add to
it when they learn something durable about how Rai wants the work done (append a dated line; never delete Rai's statements). Facts about
the work itself go in `ops/LOG.md` (primary record) and `ops/STATUS.md` (snapshot), not here. Created 2026-11-07 from Claude's memory
(V2-0274).

## How Rai wants the work done
- Offer recommended options (AskUserQuestion in Claude; a short numbered choice in Codex); Rai usually picks the recommended one. Explain
  trade-offs plainly. Simple, plain answers with short descriptions before any decision; numbers honest (measured vs estimated).
- A question or "I don't understand" from Rai is NOT a decision: answer it, show what is needed, then ask again. Change rules, data or docs
  only on an explicit choice (2026-10-24: a question was once read as a decision and rule files were edited; Rai called it rude).
- Say what a thing is in plain words; Rai does not recognise internal names (amendment codes, "Part A / Part B") even when Rai decided the
  content earlier. Part A = the 391 biologist boxes on the 20 det_test photos, scored end to end; Part B = the 636 extra test patches from
  173 never-used photos, labelled by Matthew. Report rejected options in plain words, not codes.
- Biologists: labeller A = Matthew, labeller B = Janice. Never overwrite their label folders or sheets. Frozen b16: batch-1 disagreements ->
  Matthew, batch-2 -> Janice; future training (A9 onward): disagreements -> Matthew. Test answer key = Matthew's labels.
- Traceability matters to Rai: EXIF kept on crops, 10% crop margin, archives (move, not delete) before big changes, backups before edits.
- Do NOT run long jobs on Rai's laptop (minutes only: code, label files, tests, packing). Training, 8-view inference and long scoring go to
  Colab. Test material never goes to Colab/Drive or anywhere else without Rai's explicit OK.
- GPU-hours: Rai manages the budget (2026-11-02): no asks at the 10 h marks, but keep the ledger in ops/LOG.md and show the calibrated
  estimate before any batch above 1 GPU-hour. That is not a permission to train.
- Rai's Colab account allows ONE GPU session at a time: opening a second runtime ends the first (2026-11-06). When Rai runs Colab, prepare
  a self-contained notebook + plain instructions; the runtime ends itself when done (watchdog) and the tab is then closed without running cells.
- Diagrams (conceptual framework, Lucidchart document b39cd034): Rai's minimal plain style, workflow boxes, no numbers in thesis figures.
- Fingerprinting (sha256) training images and the Colab zips is allowed (2026-11-01).

## Scope and restrictions
- Pipeline-V2 is the only project (2026-10-26): never compare with, cite or report Version 1; do not read V1 result files for comparisons.
- D:\Documents\Coral-Personal is off limits unless Rai explicitly allows it (ask first).
- Everything in D:\Documents\Thesis outside Pipeline-V2 is read-only (shared venv, setup script, data/external inputs only).
- Divergent / out-of-scope methods go in a cloned branch folder in D:\Documents (e.g. Pipeline-V2-Explore3, its own ops/BRANCH_LOG.md),
  never in Pipeline-V2; a branch result enters Pipeline-V2 only by Rai's decision and a dated amendment.
- Never open `.env` or other credential files; never ask Rai to paste keys.
- The tests are spent: any test scoring needs Rai to type `APPROVE V2 TEST <config_hash>` (G1), and is reported as a re-used test.

## Lessons from earlier sessions
- Check the last LOG id before adding one (parallel sessions have written entries). Never reconstruct log entries later.
- Estimate Stage 2 GPU time from measured runs (6 runs ~49 min on L4 for ~5,600 training patches), not from older, smaller runs.
- Drive for desktop: copy files with Python shutil (Copy-Item can fail); check zip sha256 against MANIFEST before using a bundle.
- On Colab, read patches from the local disk (not the Drive link) and save each finished run to Drive at once (resume = skip finished runs).
- An independent number check (numbers-checker) of hand-written prose has found real errors: re-derive every number that will be reported.

## Where the project stands (short; details in ops/STATUS.md and ops/LOG.md "Current state")
2026-11-07 (V2-0273): Stage 2 redo under amendments A16/A17. Base adopted by Rai = S100 (patches < 100 px removed from training, validation
and test). Batch 8 (Matthew: 1,268 new PB/DC/DCA training patches + 300 unclear patches relabelled) -> training file b18; Colab run done:
b18 0.7366 vs S100 0.7287 macro-F1 on the same 1,258 validation patches (+0.008 < +0.02 rule; verified). OPEN: Rai chooses which setup
(S100 or b18) goes to the one re-used Stage 2 test; then freeze (final_stage2_a16.json), update the test runner (E3x combined for Part A,
Matthew's reviewed Part B key, < 100 px removed), re-run untrained notebook 08 before 14, and the test with Rai's phrase.

## Codex handoff lessons (2026-11-07, V2-0275)
- Codex shells may lack THESIS_PY even after Rai runs visit.ps1. After checking the current machine.json root and Python path,
  set THESIS_PY from its python field in each command shell; do not repeatedly send Rai through the same initialization loop.
- Rai explicitly authorized continuing this context-transfer task while ignoring .env. It remains unopened; this is scoped to the
  handoff and does not remove the preflight check or establish a general exception for future work.
- Shared handoff instructions are in ops/docs/GUIDE.md section F. Record needed context on disk before switching tools;
  generated context shares recorded instructions and skills, not the tools' private conversation histories.

- 2026-11-09 (V2-0312): Final Stage 2 = Gray (final_stage2_gray.json, 95643e7e62), Rai's G7 choice. Always report: +0.02 rule not met, chosen after the re-used test was seen, health n_train 6703 vs 6578 (Rai: no leakage, closed). S100 is history.

- 2026-11-09 (V2-0318): Colab GPU is now T4 High-RAM only (no L4). Rai runs Colab notebooks personally (no colab-mcp). Every Colab session notebook must end the runtime itself (runtime.unassign() in a finally block). Adviser gave GO for background gray (coral in colour); never call it 'grayscaling' in reports. Drive V2-Colab residues deleted (V2-0319); test material must never sit on Drive.

- 2026-11-10 (Rai): thesis chapters report the adopted (latest) workflow only: no experiments, no old scores, no earlier adopted setups or earlier test uses. History stays in ops/LOG.md and the revision notes.

- 2026-11-10: the final Gray Stage 2 trained on b19_review + Matthew's 370 Batch 9 corrections (data/correction/label_correction.csv; A20 run_labels_source.csv sha f766b512). Matthew's relabels are the biologist's decision: record and apply them, do not question them (Rai).

- 2026-11-10 CORRECTION (V2-0336): the line above is wrong. The 370 Batch 9 rows of the final A20 run are byte-identical to test patches (208 Part A, 162 Part B); data/correction/label_correction.csv lists exactly those 370 IDs. Never apply that file to training labels.
- 2026-11-10 (V2-0338, Rai): Matthew's 370 Batch 9 corrections ARE adopted as training labels (b20, data/stage2-crops/b20/labels_consensus.csv, sha f766b512), applied to the repository's own Batch 9 patches. This supersedes the V2-0336 "never apply" line for training labels; the V2-0336 finding about the earlier A20 run stays recorded.
- 2026-11-11 (V2-0354, Rai, G7): FINAL Stage 2 = ops/configs/final_stage2_gray_b20.json (42f4825b65; tested as 48a7588fbd): Gray retrained on b20 + outline D; Stage 2 test 0.8244 [0.800, 0.847] (V2-0353). final_stage2_gray.json (95643e7e62) is history. Thesis wording on test use is Rai's: do not add test-history caveats to thesis text; report results plainly; never write that the test was used for the first time; LOG/DEVIATIONS keep the full history. No further test use.
- 2026-11-12 (Rai, V2-0361): CoralDAC has NO curator/reviewer: uploads count at once, sign-in (e-mail link) only to upload, only the uploader may correct or delete their own photo.
- 2026-11-12 (Rai, thesis wording): do not put section cross-references (e.g. 'Section 4.2.2.3') inside thesis paragraphs; describe the thing instead. Describe the Stage 2 test as one set (no Part A / Part B split) in thesis text.
- 2026-11-13 (Rai, V2-0377): CoralDAC repository (webapp/CoralDAC, github notraiksks/CoralDAC): Rai handles version control. Agents do not commit, push or add co-author / session trailers there; leave changes uncommitted and tell Rai what changed. CLAUDE.md is git-ignored in that repo.
- 2026-11-13 (Rai): after any change in webapp/CoralDAC, give Rai the exact git commands (status, add, commit with a suggested message, push) and the changed-file list.
- 2026-11-14 (Rai, V2-0401): thesis text must be direct and short; no restating, no padding or long justifications.
- 2026-11-14 (Rai, V2-0402): not clipped either; complete natural sentences, and ':' / ';' only where truly appropriate, never to compress text.
- 2026-11-14 (Rai, V2-0403): all thesis writing rules are collected in writeup/WRITING_RULES.md; read it before any revision and add new rules there.
- 2026-11-14 (Rai, V2-0418): every thesis-paper task starts with the skill thesis-revise (.claude/skills/thesis-revise, synced to .agents/skills): workflow, lessons from Rai's corrections, chapter state, sample documents (writeup/docs/reference), Doc and Figma tools. Current text = Rai's exports in writeup/docs/*.docx; Rai's hand edits stand (e.g. 'researchers' not 'annotators'; no annotator agreement, target or pass mark in Chapter 5). New corrections go into writeup/WRITING_RULES.md + the skill's references/lessons.md.

- 2026-11-14 (Rai, V2-0421): target recall and pass mark stay out of every chapter for now; Rai will set a benchmark from a related study (RRL). The 41,798 web-app detections include 5,514 OTHERS; colony counts use 36,284.
- 2026-11-15 (Rai, V2-0424): the abstract must be short (about 1,600-1,700 characters, headline results only, no CIs); keywords specific, not generic (WRITING_RULES 9e).
- 2026-11-15 (Rai, V2-0425): Chapter 1 has no results; verify every citation against its source and the bibliography before revising a chapter (WRITING_RULES 9f, 9g; skill step 2b).
- 2026-11-15 (Rai, V2-0429): after Rai copies a revision tab, later changes go into a new tab with only what changed (WRITING_RULES 17a).
- 2026-11-15 (Rai, V2-0438): the SAM background step is called "grayscale" ("background converted to grayscale", "grayscale background"), never "grayed" or "turned gray" (WRITING_RULES 15e).
- 2026-11-15 (Rai, V2-0442): after the whole-paper review, Rai keeps Ch5 'L4', the Ch2 intro, the Ch4 4.1/4.2.2.9/4.5/4.8.4/4.8.5 wording; formatting, figure numbers and the bibliography are done last by the researchers. Do not propose these again (paper_state.md).
- 2026-11-15 (Rai, V2-0451): the appeal letter is 1-2 pages, general, no figures or tables, following writeup/docs/reference/Appeal_Letter_Sample.pdf (WRITING_RULES 15f).
- 2026-11-17 (Rai, V2-0455): the detector measure is "mAP50" everywhere in the paper (WRITING_RULES 15g); the paper names only the final combined detector and never an earlier one, without claiming the combined detector cut the training patches (15h).
- 2026-11-17 (Rai, V2-0456): the paper never mentions labeling batches; the patch dataset is described as done as a whole, and per-batch limits such as eight patches per image are not stated (WRITING_RULES 15i).
- 2026-11-17 (Rai, V2-0459): never mention images boxed by two researchers or half-weighted boxes (WRITING_RULES 15j); the bibliography and 5.4.3 stay as they are.
- 2026-11-17 (Rai, V2-0460): reversed V2-0459; 4.2.2.3 mentions the 10 test images both researchers boxed, and 4.8.2 keeps the counted-for-half sentence (WRITING_RULES 15j rewritten).

- 2026-11-17 (V2-0461): Rai: no "expert annotation/labeling" for this study's labels (researchers labeled, biologists reviewed); WRITING_RULES 15k. When a term changes, search the whole paper incl. headings, Gantt and figure boxes.

- 2026-11-18 (Rai, V2-0466): IEEE paper (writeup/docs/IEEE_Conference_Template/coral_ieee.tex) keeps one author block per author as in the template, never a merged block; full-width figures are placed next to their section. WRITING_RULES 20-21.
- 2026-11-18 (Rai, V2-0470): IEEE paper field testing of CoralDAC = qualitative statement from the marine biologists' review, as in the sample paper; no agreement percentage; written only from what they said, once their review is back (WRITING_RULES 22).
- 2026-12-04 (Rai, V2-0483): the project venv is Pipeline-V2/.venv (copied from ../Phase_2/.venv); nothing in start-up uses thesis_ops any more. After a folder move or drive-letter change session_start.py re-points it (ops/tools/relocate_venv.py). Installs: pinned --no-deps pip into .venv only. Rai plans to move Pipeline-V2 to D:\Documents and delete the Thesis folder.
- 2026-12-05 (Rai, V2-0487): Pipeline-V2 was NOT moved; it stays at D:\Documents\Thesis\Pipeline-V2 (keeps Claude Code conversations and memory). Everything else in the Thesis folder was deleted; V2 is standalone.
- 2026-12-13 (V2-0488): notebooks/final_workflow (renamed from untrained_models) is the final workflow; trained_models is the old set. Its markdown comes from ops/tools/final_workflow_texts.py (short, Rai's style; researchers boxed and labeled, marine biologists reviewed); edit texts there, not in process_texts.py, then rebuild with --set final_workflow --no-run. notebooks/.gitignore keeps the test answer key out of any repository.
- 2026-12-13 (V2-0489, Rai): in public text and the notebooks, the researchers Raiken (boxer/labeller A) and Hestia (B) boxed and labeled; the marine biologists only reviewed, validated and confirmed the work. notebooks/old_workflow (was trained_models) is local only, never pushed (notebooks/.gitignore).
- 2026-12-13 (V2-0497, Rai): Matthew and Janice are aliases of Raiken (A) and Hestia (B). The rename and re-hash of V2-0490 was undone: project files keep the aliases and the original hashes (final Stage 2 42f4825b65, A8 detector e07132f31f). Only the notebooks (and the tools they copy) say Raiken, Hestia and researchers. final_workflow holds only the workflow that was used: its cells are in ops/tools/final_workflow_cells.py and its texts in ops/tools/final_workflow_texts.py. On Windows, edit files as bytes: Python write_text turns LF into CRLF.
