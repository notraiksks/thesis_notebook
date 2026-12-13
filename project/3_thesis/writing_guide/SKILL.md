---
name: thesis-revise
description: Revise, check, shorten, restructure or write any part of Rai's thesis paper (abstract, Chapters 1-6, appendices, captions, tables), make or update its figures (Figma, chart PNGs, Lucidchart), and deliver the result to the thesis Google Doc and writeup/revision. Use this skill for EVERY document-related request in Pipeline-V2, even a short one - "revise chapter 4", "check 4.8", "make this more concise", "fix the caption", "is this paragraph okay", "update the abstract", "put it in the Doc", "make the figure", "what does my paper say about X" - and whenever Rai mentions the paper, the manuscript, a chapter or section number, the Google Doc, a tab, a figure or table number, the panel, the adviser's comments on the text, or the writing style. It carries Rai's writing rules, the lessons from every correction Rai has made, the department's guideline and two sample theses, the current state of each chapter, verified numbers, and the tools for the Doc and Figma.
---

# Thesis revision for Rai's paper

Rai (BS Computer Science, University of San Carlos) is finishing a **Thesis Project** paper on a two-stage coral pipeline
(YOLOv8 detector, then a ResNet50 cascade) and its web application, CoralDAC. Rai has corrected the writing many times. This
skill exists so that none of those corrections has to be given twice. Read it fully, then read the references it points to
for the task at hand. Do not start writing before step 3 below is done.

## What a good revision is, in Rai's eyes

Rai's own words, in order of how often they came up:

1. **Concise, and only what is relevant where it applies.** "Too populated with information even if it's relevant or not"
   was the complaint about a results chapter that was accurate but carried 14 tables. A chapter that takes few pages is
   good. Every sentence must earn its place in *that* subsection.
2. **Not clipped either.** Complete, natural sentences. Never compress with colons, semicolons or dashes.
3. **A guide is not a template.** When Rai points at a sample ("see how concise it is"), take its density and tone. Do not
   copy its outline or its number of subsections. Our chapters keep the structure our own work needs.
4. **The adopted, final workflow only**, as finished work in the past tense, with nothing invented.
5. **Rai's edits are decisions.** What Rai changed or deleted in the official document stays changed or deleted.

When a request is ambiguous, ask one precise question instead of guessing (Rai asked for this). When it is clear, do it.

## Workflow

### 1. Load the rules and the state (every time)
- `writeup/WRITING_RULES.md` - the binding rules, each with its date. This file is the authority. If this skill and that
  file ever disagree, the file wins, and the skill should be corrected.
- `references/lessons.md` - why each rule exists, the mistakes that led to it, and what Rai edited by hand afterwards.
- `references/paper_state.md` - what each chapter currently contains, numbering, terms, open items, where the numbers live.
- For a results, methods or style question, `references/samples.md` - what the department's guideline and the two sample
  theses teach (tenses per chapter, how a result paragraph is built, caption and table habits).

### 2. Get the current text from Rai's document, not from an old draft
Rai edits the official document by hand and exports it to `writeup/docs/` (one .docx per chapter). Those files are the
source of truth. The Markdown files in `writeup/revision/` are drafts that Rai may have changed since.

```powershell
& $env:THESIS_PY .claude/skills/thesis-revise/scripts/extract_paper.py          # -> ops/work/thesis_text/<name>.txt
```
(From the Bash tool: `"$THESIS_PY" .claude/skills/thesis-revise/scripts/extract_paper.py`. The PDF sample needs `pdftotext`,
which the Bash tool has.)

Read the whole paper once per session, first page to last (rule 1), then the part to revise closely. If an earlier draft of
the same part exists in `writeup/revision/`, compare it with Rai's current text before writing anything: every difference
is a preference to keep. Never bring back a sentence, a term or a number that Rai removed or changed. If the export looks
older than the Google Doc (Rai says so, or the text misses a change Rai mentions), ask Rai for a fresh export or the text.

### 2b. Check the citations of the part (rule 9g)
For every in-text citation, find the bibliography entry (`writeup/docs/Bibliography.docx`) and the source itself, and
check that the source says what the sentence claims and that the entry is complete and correct. Use the web for this.
Rewrite claims to what the source supports, and list entries to fix. Read the guideline section for the chapter in
`ops/work/thesis_text/00_Sample_Thesis_Document.txt` as well as `references/samples.md`.

### 3. Decide the scope before writing
State to yourself, in one line each: which subsection, what it is for, what the neighbouring subsections already cover
(those details are left out, not repeated), and which numbers it needs. Take every number from
`writeup/revision/numbers_final.md`, `writeup/figures/ch5/figures.json` or the result files named in `paper_state.md`, and
give percentages. A number that is not in a record is not written. A check that was not done gets `[VERIFY]`.

### 4. Write
Follow `WRITING_RULES.md`. The pattern that Rai accepted for results: state the result, say briefly what it means, point to
its table or figure. Introduce a table or figure in the text before it appears. Keep figure captions short and put panel
descriptions and legends inside the figure itself (see `references/delivery.md`).

### 5. Check before delivering
```powershell
& $env:THESIS_PY .claude/skills/thesis-revise/scripts/style_check.py <draft.md> --compare <earlier version>
```
It lists colons, semicolons, dashes, decimals that should be percentages, test-history words, future tense, British
spelling, cross-references, long sentences and banned terms, and compares the length with the earlier version. Then reread
the draft once yourself for the two things a script cannot see: does every sentence have only one reading, and is every
sentence relevant to this subsection. For any number that will be reported and was not already checked, have the
`numbers-checker` subagent re-derive it (operating contract).

### 6. Deliver
- Clean Markdown in `writeup/revision/<part>_<YYYYMMDD>.md`, without change marks. Back up a file before overwriting it
  (`ops/work/backups/<name>.<timestamp>`).
- A **new tab** in the thesis Google Doc with the changes highlighted, built with `scripts/md2gdoc.py`. The steps, the
  colours and the traps (the Doc is too large to read back) are in `references/delivery.md`.
- Figures as frames in Rai's Figma file, chart PNGs from `ops/tools/make_ch5_figures.py`. Also in `references/delivery.md`.
- When Rai asks for text "in this conversation", put it in the chat ready to copy.
- Log the work in `ops/LOG.md` (next V2 id) and move the pointer in `ops/STATUS.md`, in the same work unit.

### 7. Report to Rai
Short and plain: what changed and where it is, anything that could not be checked (say so), and the decisions that are
Rai's. If Rai's document contains something that looks like a slip (a duplicated heading number, a value that differs from
the records), mention it once as a question. Do not correct it silently and do not argue.

## When Rai corrects something
A correction from Rai is a new rule. In the same turn: add it to `writeup/WRITING_RULES.md` with the date, add the lesson
(what was wrong, why, what to do instead) to `references/lessons.md`, and add a dated line to `ops/AGENT_NOTES.md` so Codex
sees it too. If a script could have caught it, add the pattern to `scripts/style_check.py`. After changing anything in
`.claude/skills/`, run `& $env:THESIS_PY ops/tools/sync_codex_context.py`.

## Limits that always hold
- Test labels are never read and Part B labels are never printed by class. No test is run again. Showing or using test
  material needs Rai's typed phrase (gate G1 of the operating contract). Figures use validation images.
- The wording about how the tests were used is Rai's. Do not add test-history caveats to the paper.
- Nothing outside Pipeline-V2 is edited. `D:\Documents\Coral-Personal` is not opened. No keys in the Thesis folder.
- In `webapp/CoralDAC` Rai owns git: no commits or pushes by agents.
- The official document is Rai's. Deliver into a new tab or a Markdown file. Do not rewrite Rai's main tab.
