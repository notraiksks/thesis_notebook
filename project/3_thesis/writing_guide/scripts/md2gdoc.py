"""md2gdoc.py -- a revision Markdown file -> ONE Google Docs batchUpdate request for an EMPTY new tab of the thesis Doc.

  & $env:THESIS_PY .claude/skills/thesis-revise/scripts/md2gdoc.py <revision.md> <tabId> <revisionId> <out.json> [highlights.json]

<tabId>, <revisionId>: from the reply of the addDocumentTab call (see references/delivery.md).
highlights.json (optional): [{"text": "<exact text in the Markdown>", "color": [r, g, b]}, ...]
  green [0.85, 0.94, 0.83] = new or changed captions and other updates; yellow [1, 0.95, 0.4] = clarified sentences.
Output: {"requests": [...], "writeControl": {...}} -> pass both to the Google Docs update_doc tool in one call.
Markdown it understands: # title, ## .. ##### headings, paragraphs, "- " bullets, "**Label.** text", pipe tables placed right
after their caption line, caption lines starting "Table N." / "Figure N.", and [bracketed notes] (shown gray italic).
Styles copy the thesis Doc: Arial 12, 1.5 line spacing, justified body with a first-line indent, tables Arial 10.
Table cells are reset without a background so a highlighted caption does not colour the table.
"""
import json, re, sys

src, tab, rev, out = sys.argv[1:5]
L = lambda s: len(s.encode("utf-16-le")) // 2
PT = lambda v: {"magnitude": v, "unit": "PT"}
BLACK = {"color": {"rgbColor": {"red": 0, "green": 0, "blue": 0}}}
GRAY = {"color": {"rgbColor": {"red": 0.4, "green": 0.4, "blue": 0.4}}}
YELLOW = {"color": {"rgbColor": {"red": 1, "green": 0.95, "blue": 0.4}}}

BOLD = set()
blocks = []  # (kind, text) or ("table", rows)
lines = open(src, encoding="utf-8").read().splitlines()
appendix = False
i = 0
while i < len(lines):
    s = lines[i].rstrip()
    i += 1
    if not s or s == "---":
        continue
    if s.startswith("|"):
        rows = []
        i -= 1
        while i < len(lines) and lines[i].startswith("|"):
            cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            if not all(re.fullmatch(r"-+", c) for c in cells):
                rows.append(cells)
            i += 1
        blocks.append(("table", rows))
        continue
    m = re.match(r"(#+) (.*)", s)
    if m:
        lvl, t = len(m.group(1)), m.group(2).replace("`", "")
        if t.startswith("APPENDIX D"):
            appendix = True
        if t.startswith("Notes for"):
            appendix = False
        if lvl == 1:
            kind = "title"
        elif lvl == 2:
            kind = "h2"
        elif appendix:
            kind = "ah4" if lvl == 3 else "ah5"
        else:
            kind = {3: "h3", 4: "h4", 5: "h5"}[lvl]
        blocks.append((kind, t))
        continue
    if s.startswith("- "):
        blocks.append(("bullet", s[2:]))
        continue
    if re.match(r"\d+\. ", s) and blocks and blocks[-1][0] in ("h2", "note") and any(isinstance(b[1], str) and b[1].startswith("Notes for") for b in blocks):
        blocks.append(("note", s))
        continue
    if s.startswith("[IMAGE]") or re.match(r"(Table|Figure) \d+\. ", s):
        blocks.append(("caption", s))
        continue
    if s.startswith("[") and s.endswith("]"):
        blocks.append(("note", s))
        continue
    if s.startswith("Revised text for"):
        blocks.append(("note", s.replace("`", "")))
        continue
    mb = re.match(r"\*\*(.+?)\*\* (.*)", s)
    if mb:
        BOLD.add(mb.group(1)); s = mb.group(1) + " " + mb.group(2)
    blocks.append(("body", s))

paras = []  # (kind, text) for text blocks, tables keep a reference to their caption paragraph index
tables = []
for k, t in blocks:
    if k == "table":
        tables.append((len(paras) - 1, t))  # placed after the previous paragraph (the caption)
    else:
        paras.append((k, t))

text = "\n".join(t for _, t in paras)
reqs = [{"insertText": {"location": {"index": 1, "tabId": tab}, "text": text}}]
R = lambda a, b: {"startIndex": a, "endIndex": b, "tabId": tab}
ranges = []
pos = 1
for k, t in paras:
    ranges.append((pos, pos + L(t) + 1))
    pos += L(t) + 1
end_all = pos - 1

base = {"lineSpacing": 150, "spaceAbove": PT(12), "spaceBelow": PT(12), "direction": "LEFT_TO_RIGHT"}
pstyle = {
    "title": dict(base, namedStyleType="HEADING_2", alignment="CENTER", indentFirstLine=PT(0), indentStart=PT(0)),
    "h2": dict(base, namedStyleType="HEADING_2", alignment="CENTER", indentFirstLine=PT(0), indentStart=PT(0)),
    "h3": dict(base, namedStyleType="HEADING_3", alignment="START", indentFirstLine=PT(0), indentStart=PT(0)),
    "h4": dict(base, namedStyleType="HEADING_4", alignment="START", indentFirstLine=PT(36), indentStart=PT(0)),
    "h5": dict(base, namedStyleType="HEADING_5", alignment="START", indentFirstLine=PT(0), indentStart=PT(72)),
    "ah4": dict(base, namedStyleType="HEADING_4", alignment="START", indentFirstLine=PT(0), indentStart=PT(0)),
    "ah5": dict(base, namedStyleType="HEADING_5", alignment="START", indentFirstLine=PT(0), indentStart=PT(36)),
    "body": dict(base, namedStyleType="NORMAL_TEXT", alignment="JUSTIFIED", indentFirstLine=PT(36), indentStart=PT(0)),
    "bullet": dict(base, namedStyleType="NORMAL_TEXT", alignment="JUSTIFIED", spaceAbove=PT(6), spaceBelow=PT(6)),
    "caption": dict(base, namedStyleType="NORMAL_TEXT", alignment="START", indentFirstLine=PT(0), indentStart=PT(0)),
    "note": dict(base, namedStyleType="NORMAL_TEXT", alignment="START", indentFirstLine=PT(0), indentStart=PT(0)),
}
F = "namedStyleType,alignment,lineSpacing,spaceAbove,spaceBelow,indentFirstLine,indentStart,direction"
FB = "namedStyleType,alignment,lineSpacing,spaceAbove,spaceBelow,direction"
for (k, t), (a, b) in zip(paras, ranges):
    reqs.append({"updateParagraphStyle": {"range": R(a, b), "paragraphStyle": pstyle[k], "fields": FB if k == "bullet" else F}})
# whole text: Arial 12 black, not bold/italic; then heading/caption bold, notes italic gray
reqs.append({"updateTextStyle": {"range": R(1, end_all), "textStyle": {"weightedFontFamily": {"fontFamily": "Arial", "weight": 400},
            "fontSize": PT(12), "bold": False, "italic": False, "foregroundColor": BLACK}, "fields": "weightedFontFamily,fontSize,bold,italic,foregroundColor"}})
LEADS = ("Release Plan.", "Iteration Plan.", "Acceptance Test.", "Stand-Up Meeting.", "Pair Negotiation.", "Unit Test.", "Code.")
for (k, t), (a, b) in zip(paras, ranges):
    if k in ("title", "h2", "h3", "h4", "h5", "ah4", "ah5", "caption"):
        reqs.append({"updateTextStyle": {"range": R(a, b - 1), "textStyle": {"bold": True}, "fields": "bold"}})
    elif k == "note":
        reqs.append({"updateTextStyle": {"range": R(a, b - 1), "textStyle": {"italic": True, "foregroundColor": GRAY}, "fields": "italic,foregroundColor"}})
    else:
        lead = next((x for x in tuple(LEADS) + tuple(BOLD) if t.startswith(x)), None) if k == "body" else None
        if k == "bullet":
            m = re.match(r"([^.:]{2,45}[.:]) ", t)
            lead = m.group(1) if m else None
        if lead:
            reqs.append({"updateTextStyle": {"range": R(a, a + L(lead)), "textStyle": {"bold": True}, "fields": "bold"}})
        for m in re.finditer(r"\[VERIFY[^\]]*\]", t):
            s0 = a + L(t[: m.start()])
            reqs.append({"updateTextStyle": {"range": R(s0, s0 + L(m.group(0))), "textStyle": {"backgroundColor": YELLOW}, "fields": "backgroundColor"}})
# bullets: consecutive bullet paragraphs as one list
j = 0
while j < len(paras):
    if paras[j][0] == "bullet":
        k2 = j
        while k2 + 1 < len(paras) and paras[k2 + 1][0] == "bullet":
            k2 += 1
        reqs.append({"createParagraphBullets": {"range": R(ranges[j][0], ranges[k2][1] - 1), "bulletPreset": "BULLET_DISC_CIRCLE_SQUARE"}})
        j = k2 + 1
    else:
        j += 1
# optional highlights: argv[5] = JSON list of {"text": ..., "color": [r,g,b], "strike": optional bool}; first occurrence is used, so keep texts unique
if len(sys.argv) > 5:
    seq = len(sys.argv) > 6 and sys.argv[6] == "--seq"  # highlights listed in document order: search after the previous one
    pos = 0
    for h in json.load(open(sys.argv[5], encoding="utf-8")):
        i = text.find(h["text"], pos if seq else 0)
        if seq and i >= 0:
            pos = i + len(h["text"])
        if i < 0:
            raise SystemExit("highlight text not found: " + h["text"][:60])
        a0 = 1 + L(text[:i])
        r, g, b = h["color"]
        st = {"backgroundColor": {"color": {"rgbColor": {"red": r, "green": g, "blue": b}}}}
        if h.get("strike"):  # text proposed for removal: light red + strikethrough
            st["strikethrough"] = True
        reqs.append({"updateTextStyle": {"range": R(a0, a0 + L(h["text"])), "textStyle": st, "fields": ",".join(st)}})
# tables, last first so earlier indices stay valid
for pidx, rows in reversed(tables):
    at = ranges[pidx][1] - 1
    nR, nC = len(rows), len(rows[0])
    reqs.append({"insertTable": {"rows": nR, "columns": nC, "location": {"index": at, "tabId": tab}}})
    after = at + 3 + nR * (2 * nC + 1)
    reqs.append({"updateParagraphStyle": {"range": R(after, after + 1), "paragraphStyle": pstyle["body"], "fields": F}})
    cells = [(r, c) for r in range(nR) for c in range(nC)]
    for r, c in reversed(cells):
        if rows[r][c]:
            reqs.append({"insertText": {"location": {"index": at + 4 + r * (2 * nC + 1) + 2 * c, "tabId": tab}, "text": rows[r][c]}})
    total = sum(L(rows[r][c]) for r, c in cells)
    t0, t1 = at + 1, at + 1 + 2 + nR * (2 * nC + 1) + total
    reqs.append({"updateParagraphStyle": {"range": R(t0 + 1, t1 - 1), "paragraphStyle": {"lineSpacing": 100, "spaceAbove": PT(0), "spaceBelow": PT(0),
                 "alignment": "START", "indentFirstLine": PT(0), "indentStart": PT(0), "namedStyleType": "NORMAL_TEXT"},
                 "fields": "lineSpacing,spaceAbove,spaceBelow,alignment,indentFirstLine,indentStart,namedStyleType"}})
    reqs.append({"updateTextStyle": {"range": R(t0 + 1, t1 - 1), "textStyle": {"weightedFontFamily": {"fontFamily": "Arial", "weight": 400}, "fontSize": PT(10),
                 "bold": False, "italic": False, "foregroundColor": BLACK}, "fields": "weightedFontFamily,fontSize,bold,italic,foregroundColor,backgroundColor"}})
    hs = at + 4
    he = at + 4 + 2 * (nC - 1) + sum(L(x) for x in rows[0]) + 0
    reqs.append({"updateTextStyle": {"range": R(hs, he), "textStyle": {"bold": True}, "fields": "bold"}})

json.dump({"requests": reqs, "writeControl": {"requiredRevisionId": rev}}, open(out, "w", encoding="utf-8"), ensure_ascii=False)
print(len(paras), "paragraphs,", len(tables), "tables,", len(reqs), "requests, text", L(text))

