# Delivery: Google Doc tab, Markdown copy, figures

Everything here was worked out on 2026-11-14 on the real Doc and the real Figma file. It is the route that worked.

## Contents
1. The Markdown copy
2. A new tab in the thesis Google Doc
3. Small changes to a tab that already exists
4. Highlight colours
5. What the Docs connector cannot do
6. Figures in Figma
7. Chart PNGs and example images
8. Diagrams
9. Records

## 1. The Markdown copy

`writeup/revision/<part>_<YYYYMMDD>.md`, clean text with no change marks (rule 18a). Conventions that `md2gdoc.py`
understands and that keep the copy readable:

```
# CHAPTER 5
# RESULT AND ANALYSIS
Opening paragraph.
### 5.1 Section            (#### and ##### for deeper levels)
Body paragraph.
Table 10. Caption text.     (caption line, then the pipe table directly under it)
| Column | Column |
|---|---|
| value | value |
Figure 13. Caption text.
[Insert Figma frame "Figure 13 - Detector training"]     (bracketed note = a placeholder for Rai, shown gray italic)
```
Before overwriting an existing file, copy it to `ops/work/backups/<name>.<timestamp>`.

## 2. A new tab in the thesis Google Doc

Doc id `1NU7JWJ1jrUMInuO_gZ7PoaG1CtClP-uyRvUtnG4Mb90`. Tool: the Google Docs connector's `update_doc` (load it with
ToolSearch if it is deferred, and follow the `anthropic-skills:google-workspace` skill for Docs).

1. **Create the tab.** One `update_doc` call with the single request
   `{"addDocumentTab": {"tabProperties": {"title": "<Part> Revisions"}}}`. The request is not in the tool's listed
   requests, but it works. The reply gives the new `tabId` (like `t.gkc31cbnm0ku`) and a `requiredRevisionId`.
2. **Write the highlight list** (optional) as JSON in the scratchpad:
   `[{"text": "<exact text from the Markdown>", "color": [0.85, 0.94, 0.83]}, ...]`.
3. **Build the batch.**
   ```
   "$THESIS_PY" .claude/skills/thesis-revise/scripts/md2gdoc.py <revision.md> <tabId> <requiredRevisionId> <scratch>/batch.json <scratch>/hl.json
   ```
   It prints the number of paragraphs, tables and requests. The file holds `requests` and `writeControl`.
4. **Send it in one `update_doc` call** with those `requests` and that `writeControl`. A fresh tab starts at index 1, so
   every position is known without reading the Doc. The batch is atomic: either everything is applied or nothing. The reply
   must show no errors.
5. **Tell Rai** the tab's name and that the write returned without errors but could not be read back (section 5), so Rai
   checks it by eye. Rai moves the text into the main tab and inserts the images.

Use a new tab for each new round (rule 18). Do not write into the main tab (`t.0`) or over a tab Rai may have edited.
Tab names used so far: "Web App Revisions" (`t.u4waxjvjrnp4`), "Chapter 5 Revisions" (`t.9tv6oauc4u3x`), "Chapter 5
Concise" (`t.ts9pw22skg8x`), "Chapter 5 Concise v2" (`t.gkc31cbnm0ku`), "Chapter 6 Revisions" (`t.ni6bc8x42tqn`), "Chapter 4 and 5 Corrections" (`t.hqatyyyjxlj3`), "Abstract and Chapter 1 Revisions" (`t.mxz4n9uthk80`), "Abstract Shortened" (`t.b8cxwxqfzc5d`), "Chapter 1 Revisions and Citations" (`t.g74nv5coi658`), "Chapter 3 Revisions and Citations" (`t.8fqt14nl177t`), "Chapter 3 Changes" (`t.dqxic95yb8ic`), "Bibliography Updates" (`t.gzgty29taj1z`), "Chapter 2 Revisions and Citations" (`t.n05epxur7mv4`), "SAM 2.1 and Grayscale Revisions" (`t.3ehjinsahy2z`), "Chapter 4 Remaining Fixes" (`t.wkru05s0wh2a`), "Benchmark Comparison" (`t.wfjzt44i6gil`), "Vyshnav Corrections" (`t.fjvbyxqcw36z`), "Final Additions" (`t.jp8na52aq3c`, supersedes the two before it), "Bibliography (Complete)" (`t.w90ovclj3lr0`), "Appeal Letter (Revised)" (`t.7dvnsbtrwmeh`), "Appeal Letter (Short)" (`t.53bt0uv10vpi`, supersedes the long one), "Fixes 2026-11-17" (`t.49aykhg81ixv`), "Decided Fixes 2026-11-17" (`t.gkszjggcnhf`), "Last Fixes 2026-11-17" (`t.bph07vpnk0ou`, superseded), "Last Fixes 2026-11-17 (v2)" (`t.re3vih1mberq`), "Expert Wording Fixes 2026-11-17" (`t.ujltkh93x48o`). For a long batch, merge adjacent paragraph-style requests and send it in chunks of about 30 KB (later chunks without writeControl). Pass `--seq` to md2gdoc.py when highlight texts repeat and are listed in document order.

## 3. Small changes to a tab that already exists

Use `replaceAllText` limited to the tab. It needs no positions and no revision id:

```json
{"replaceAllText": {"containsText": {"text": "<exact old text>", "matchCase": true},
                    "replaceText": "<new text>", "tabsCriteria": {"tabIds": ["t.gkc31cbnm0ku"]}}}
```
Check that each reply reports `occurrencesChanged: 1`. Zero means the text in the tab differs from what you expected
(Rai may have edited it): stop and ask, do not guess. Only do this in a tab made for revisions, never in the main tab.

## 4. Highlight colours (rule 18a)

| Colour | RGB (0 to 1) | Meaning |
|---|---|---|
| Light green | 0.85, 0.94, 0.83 | New or updated text, such as a new figure or table caption |
| Yellow | 1, 0.95, 0.4 | A clarified sentence, and `[VERIFY]` markers |
| Light red with strikethrough | a light red such as 0.96, 0.8, 0.8 | Text proposed for removal (used in the 4.8 check) |

When a whole chapter is rewritten, highlighting every sentence says nothing. Highlight the captions and say in the reply
that the prose is new throughout.

## 5. What the Docs connector cannot do

- **Read the Doc back.** `read_doc` fails on this Doc (about 3 MB) and has no option to read one tab. So a write cannot be
  verified by reading. Say so every time. For the current text use Rai's exports in `writeup/docs/`.
- **Insert a local image.** `insertInlineImage` needs a public URL. Leave a bracketed placeholder that names the Figma
  frame or the file, and Rai inserts it.
- **Create or edit equations.** Equation objects carry no text. Give Rai the formula in words or plain notation.
- A highlighted caption used to colour the table under it. `md2gdoc.py` resets the table cells, so this no longer happens.

## 6. Figures in Figma

File `1dugANbKVkfOB0UDbfcfUF` ("For_Thesis"), page "Figures for Thesis Paper" (node `2004:1884`). Use the Figma plugin
tools and load the `figma:figma-use` skill before `use_figma`.

1. `create_session` with the file key. Reuse the session id in every later call.
2. Read the page first (`get_metadata` on `2004:1884`, or a read-only `use_figma` listing the page's children). Rai renames
   and rebuilds frames, so never rely on node ids from an earlier day.
3. Build one auto-layout frame per figure, named "Figure N - short name", white fill, placed below the last frame with a
   gap of about 300. Inside: an image slot (a rectangle of the PNG's size), then the panel subtitle as text or a legend
   row. Font Inter Regular, black, sized so it reads when the frame is scaled to page width (about 40 to 60 px for a frame
   2,000 to 4,400 px wide).
4. Put the images in with `upload_assets` (`nodeIds` = the slot rectangles, `scaleMode` "FIT"), then POST each file to its
   upload URL with `curl -F "file=@<path>;type=image/png"`. Files above about 5 MB upload more safely as JPEG.
5. Check each frame with `get_screenshot` before reporting.

What goes inside the frame, so the caption can stay short:
- A figure with panels: one line under the image, "(a) ..., (b) ..., and (c) ...".
- A figure with coloured boxes: a legend row of small swatches with the meaning of each colour. Dark swatch fill, so a
  white outline shows.
- A figure that needs neither gets neither.

Colours for health classes in figures follow the web application: LC (43, 196, 154), PB (242, 178, 58), DCA (169, 133,
208), not coral (190, 190, 190), and DC in red (226, 56, 56) so that it differs from PB in print.

## 7. Chart PNGs and example images

`ops/tools/make_ch5_figures.py` rebuilds every Chapter 5 PNG from saved records, with no training and no new inference:

```
"$THESIS_PY" ops/tools/make_ch5_figures.py     # -> writeup/figures/ch5/*.png and figures.json
```
- Charts are serif, 300 dpi, with the seed colours `#1b6f8a`, `#c2602a`, `#5b8c3a`.
- The detection examples use the detector validation images only. The pipeline example uses the saved output of the
  survey run for the web application, for a validation image (`ops/results/ch5_fig17_survey/<photo>.json`).
- To offer Rai another example image: take candidates only from validation images, draw a contact sheet in the
  scratchpad, look at it yourself, and show Rai two or three with one line each on why. The saved survey output for all
  non-test images is in `G:/My Drive/Thesis/V2-Colab/coraldac_survey/out/chunk_*.zip` (`json/<photo>.json`). Do not open
  the test folder next to it.
- When Rai names an image, confirm it is not a test image before using it (the Stage 2 test inputs and the detector
  boxing selections, as `ops/tools/coraldac_demo_archive.py` `held_out()` does), then record the choice in the script.

## 8. Diagrams

Workflow and framework diagrams are drawn in Lucidchart in Rai's plain style (rule 16): white rectangles with a black
border, short generic labels, orthogonal arrows, top to bottom, no numbers, colours or legends. Use the Lucid connector
(read `lucid://skills/readme` first). The conceptual framework document is Lucid id
`b39cd034-284e-4f62-81a7-6788a5e4f86c`: edit it instead of creating a new one. Exported PNGs are in `writeup/`.

## 9. Records

Every revision round gets an entry in `ops/LOG.md` (next V2 id, tier A) with the goal, the files changed, the tab id, the
number of requests and replacements, and what is open for Rai, and `ops/STATUS.md` gets its pointer moved. New rules go
into `writeup/WRITING_RULES.md` and `ops/AGENT_NOTES.md`.
