"""style_check.py -- mechanical check of a thesis draft against Rai's writing rules (writeup/WRITING_RULES.md).

  & $env:THESIS_PY .claude/skills/thesis-revise/scripts/style_check.py <draft.md or extracted .txt> [--compare <earlier.md or .txt>]

It finds what a machine can find. It does not judge relevance, tone or whether a sentence has one reading: reread the draft
for those. Every finding is a line to look at, not automatically an error (a colon in a caption name can be right).
--compare prints the size of the draft next to an earlier version of the same section.
Exit code 0 always; the findings are printed.
"""
import re
import sys
from pathlib import Path

BANNED = [  # (pattern, rule, why)
    (r"\bbatch(es)?\b", "15i", "the patch dataset is described as a whole, never in labeling batches"),
    (r"\b[Ee]xpert ([Aa]nnotations?|[Ll]abel(s|ing|ed)?|[Bb]ounding)", "15k", "the researchers labeled and the biologists reviewed: not 'expert' annotation"),
    (r"\bPart [AB]\b", "9a", "the Stage 2 test is one set (1,025 patches from 188 images)"),
    (r"\bamendments?\b|\bA\d{1,2}\b(?= (amendment|detector|test))", "6", "amendments are not mentioned"),
    (r"\bre-?used?\b|\bfor the first time\b|\b(run|tested|evaluated|scored|used) (only )?once\b|\bspent\b", "6", "no test-history wording"),
    (r"\b[Vv]ersion 1\b|\bV1\b|\bPipeline-V2\b|\bV2-\d+", "7", "Version 1 and internal record ids stay out of the paper"),
    (r"\b(will|shall) (be|[a-z]+)\b|\bis going to\b|\bproposed (system|study|pipeline|model|method)\b|\baims to\b", "8",
     "Thesis Project: finished work in the past tense (future is allowed only in recommendations)"),
    (r"\bSection \d|\bsection \d|\bsubsection \d", "notes", "no section cross-references inside paragraphs; describe the thing"),
    (r"\b(colour|grey|centre|metre|analyse|behaviour|labelled|labelling|modelled|modelling|neighbour|favour|organis|recognis|"
     r"generalis|normalis|visualis|optimis|summaris|utilis|categoris|minimis|maximis|standardis|artefact|programme\b)", "15", "American spelling"),
    (r"\bannotators?\b", "term", "Rai's chapters say 'researchers' for the people who boxed and labeled; ask before using 'annotator'"),
    (r"\bgrayscal(e|ing) (the|each|every) (image|patch|photo)|\bgrayscaling\b", "term", "it is the background that is turned gray; the coral stays in color"),
    (r"\bgrayed\b|\bturned (to )?gray\b|\bgray background\b|\bto gray the\b|\bin gray\b", "15e", "Rai says 'converted to grayscale' / 'grayscale background'"),
    (r"\b(experiment|pilot|ablation|baseline|earlier setup|previous (setup|version|model)|first frozen)\b", "5", "adopted workflow only"),
    (r"\bas (mentioned|stated|discussed|described) (above|earlier|previously|before)\b|\bit (is|should be) (worth )?not(ed|ing) that\b|"
     r"\bin order to\b|\bit is important to\b", "12", "padding"),
    (r"—|–(?!\d)| -- ", "13", "a dash used to join clauses; use 'and', 'which', 'so', or split the sentence"),
    (r"\bCodex\b|\bClaude\b|\bCLAUDE-GENERATED\b", "delivery", "tool names do not belong in the paper"),
]
DECIMAL_METRIC = re.compile(r"(?<![\d.,])0\.\d{2,4}(?![\d%])")


def kind(line: str) -> str:
    s = line.strip()
    if not s:
        return "blank"
    if s.startswith(("#", "<Heading")):
        return "heading"
    if s.startswith("|") or s in ("[TABLE]", "[/TABLE]") or " | " in s:
        return "table"
    if re.match(r"(<Caption> )?(Table|Figure|Equation) \d+[.:]? ", s):
        return "caption"
    if s.startswith("[") and s.endswith("]"):
        return "note"
    return "body"


def body_chars(path: Path) -> int:
    return sum(len(l) for l in path.read_text(encoding="utf-8", errors="replace").splitlines() if kind(l) == "body")


def main() -> None:
    args = sys.argv[1:]
    if not args:
        raise SystemExit(__doc__)
    src = Path(args[0])
    lines = src.read_text(encoding="utf-8", errors="replace").splitlines()
    found = 0
    n_body = n_sent = 0

    def report(i: int, rule: str, msg: str, text: str) -> None:
        nonlocal found
        found += 1
        print(f"  line {i:4d} [rule {rule}] {msg}\n            {text.strip()[:150]}")

    for i, line in enumerate(lines, 1):
        k = kind(line)
        if k in ("blank", "table", "note"):
            continue
        for pat, rule, why in BANNED:
            for m in re.finditer(pat, line):
                if rule == "8" and re.search(r"recommend|future (work|stud|research)|should|could", line, re.I):
                    continue
                a = max(0, m.start() - 50)
                report(i, rule, f"'{m.group(0)}': {why}", line[a:m.end() + 60])
        if k != "body":
            continue
        n_body += len(line)
        text = re.sub(r"^\*\*[^*]+\*\* ", "", line.strip())           # a bold lead-in label is not prose
        text = re.sub(r"^[A-Z][A-Za-z0-9 ,/&()-]{1,60}[.:] ", "", text, count=1) if re.match(r"^[A-Z][A-Za-z0-9 ,/&()-]{1,40}\. [A-Z]", text) else text
        for m in re.finditer(r";", text):
            report(i, "13", "semicolon: join with a word or split the sentence", text[max(0, m.start() - 60):m.start() + 40])
        for m in re.finditer(r":(?!//)(?=\s)", text):
            if re.search(r"\d$", text[:m.start()]) and re.match(r"\s?\d", text[m.end():]):
                continue                                                # a ratio or time such as 80:10
            report(i, "13", "colon in running text: allowed only where truly appropriate", text[max(0, m.start() - 60):m.start() + 40])
        for m in DECIMAL_METRIC.finditer(text):
            if re.search(r"κ|kappa|IoU|threshold|learning rate|momentum|decay|p-value", text[max(0, m.start() - 60):m.start()]):
                continue                                                # values that are not percentages by nature
            report(i, "15a", f"'{m.group(0)}' looks like a metric written as a decimal: Rai wants percentages", text[max(0, m.start() - 50):m.end() + 30])
        for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", text):
            n_sent += 1
            w = len(s.split())
            if w > 45:
                report(i, "12", f"sentence of {w} words: check that it still reads naturally and has one reading", s)
            if re.search(r"\b(was|were|is|are|been) \w+ed\b(?! by)", s) and re.search(r"\b(refused|rejected|removed|decided|chosen|checked)\b", s):
                report(i, "13a", "passive without an actor: name who does what", s)
    print(f"\n{src.name}: {n_body:,} characters of body text, {n_sent} sentences, {found} lines to look at"
          f"{', [VERIFY] markers: ' + str(sum(l.count('[VERIFY') for l in lines)) if any('[VERIFY' in l for l in lines) else ''}")
    if "--compare" in args:
        old = Path(args[args.index("--compare") + 1])
        o = body_chars(old)
        print(f"compared with {old.name}: {o:,} characters of body text -> {n_body:,} ({100 * (n_body - o) / max(o, 1):+.0f}%)")


if __name__ == "__main__":
    main()
