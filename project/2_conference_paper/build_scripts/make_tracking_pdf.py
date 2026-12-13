"""One PDF for Rai: the reviewer comments and the highlighted paper, linked both ways. Not for submission."""
from pathlib import Path
D = Path("writeup/docs/IEEE_Conference_Template")
t = (D / "coral_ieee_camera_ready.tex").read_text(encoding="utf8")
X = "Own"   # change by the authors, not asked for by a reviewer
# every \rev in order: (how it starts, comments, place); None = too small to tag
M = [("23101967", X, ""), ("21102926", X, ""), ("coral bleaching, coral health", X, ""), ("Two-stage pipeline.", "R1.8", "Fig. 1"),
 ("Automated point", X, ""), ("which removes the color", "R1.4", "Section I"), ("CoralDAC, a web application that puts", "R3.4", "Section I"),
 ("Other studies", X, ""), ("The data of each stage", X, ""), ("Class labels were matched", "R1.7", "Section III-A"), ("For 78 of the 210", X, ""),
 ("Number of Images", "R1.8", "Table I"), ("YOLOv8m, pretrained", "R1.7", "Section III-B"), ("Colony patches were", X, ""),
 ("The patches were split", "R1.7", "Section III-C"), ("For 390 of them", "R3.1", "Section III-C"), ("\\cite{he2016}", None, ""),
 ("Both models were trained", "R1.7", "Section III-D"), ("Training ran for up to 40", None, ""), ("Recall is the share", "R2", "Section III-E"),
 ("of the detector", None, ""), ("the mean of the F1", "R2", "Section III-E"), ("To check that", X, ""), ("The mAP50-95 rose", "R2", "Section IV-A"),
 ("On the 10 test images", "R1.2", "Section IV-A"), ("Detector Results", "R1.8", "Table II"), ("Boxes of the combined", "R1.8", "Fig. 3"),
 ("Fig.~", X, ""), ("On the 30 validation images", "R1.5", "Section IV-A"), ("On the validation patches, the complete", X, ""),
 ("By site,", "R3.2", "Section IV-B"), ("although the two", X, ""), ("This follows partly", "R1.6", "Section IV-B"),
 ("Confusion matrix", "R1.8", "Fig. 4"), ("Effect of the Tinted", None, ""), ("Both treatments", "R1.4", "Section IV-C"),
 ("Without the 10 images", X, ""), ("the health class found", "R1.5", "Section IV-D"), ("The complete pipeline was also run", "R1.3", "Section IV-D"),
 ("CoralDAC web application:", "R1.8", "Fig. 5"), ("Once a colony", X, ""), ("The detector is the weaker", "R1.5", "Section V"),
 ("More boxed examples", "R1.5 R1.6", "Section V"), ("only 30 images", "R1.1", "Section V"), ("The validation images of", "R1.3", "Section V"),
 ("The labels of 474", X, ""), ("Most test patches", "R3.1", "Section V"), ("All four sites also", "R3.2", "Section V"), ("The cascade was not", "R3.3", "Section V"),
 ("also", None, ""), ("It shows how", "R3.4", "Section VI"), ("By default", X, ""), ("An image page", X, ""),
 ("test the pipeline on reefs", "R1.3 R3.2", "Section VII"), ("compare it with", "R3.3", "Section VII"), ("small and", "R1.5", "Section VII")]
for a, b in ((" The cascade was not compared", "} \\rev{The cascade was not compared"), (" compare it with a single-stage", "} \\rev{compare it with a single-stage")):
    assert t.count(a) == 1; t = t.replace(a, b)
assert t.count("\\rev{") == len(M), (t.count("\\rev{"), len(M))
ans, i = {}, 0
for n, (start, tags, place) in enumerate(M):
    i = t.index("\\rev{", i); assert t[i + 5:].startswith(start), (start, t[i:i + 60])
    if tags:
        t = t[:i] + "\\revt{%d}{%s}{" % (n, tags.replace(" ", ",")) + t[i + 5:]
        for c in tags.split():
            if c != X and place not in [p for _, p in ans.get(c, [])]: ans.setdefault(c, []).append((n, place))
    i += 5
PX = 612 / 952; S = .80     # reviewer page pixels -> points; pages printed at 80% so the links fit on the right
Y = {1: {"R1.1": 947, "R1.2": 1003, "R1.3": 1059, "R1.4": 1115, "R1.5": 1171}, 2: {"R1.6": 86, "R1.7": 142, "R1.8": 198, "R2": 693},
     3: {"R3.1": 142, "R3.2": 170, "R3.3": 198, "R3.4": 226}}
NOTE = {"R1.1": "limitation stated, no new test images", "R1.4": "made with earlier versions of the models", "R3.2": "results by site: validation only", "R3.3": "stated as a limitation, not tested", "R3.1": "existing labels explained, none added"}
TOP = 46
def page(k):
    o = ["\\thispagestyle{empty}\\null\\begin{tikzpicture}[remember picture,overlay]",
         "\\node[anchor=north west,inner sep=0,draw=black!25] at ([yshift=-%dbp]current page.north west) {\\includegraphics[page=%d,scale=%.2f]{../ICCIDS_2027_ReviewerComments.pdf}};" % (TOP, k, S),
         "\\node[anchor=west,font=\\sffamily\\bfseries\\footnotesize] at ([xshift=14bp,yshift=-24bp]current page.north west) {Reviewer comments, page %d of 3. Click a place on the right to see the answer in the paper.};" % k]
    last = -99
    for c, y in Y[k].items():
        yy = TOP + y * PX * S; a = ans[c]; lines = -(-len(a) // 2)
        yt = max(yy, last + 9); last = yt + 9.2 * (lines - 1) + (7 if c in NOTE else 0) + 3
        o.append("\\draw[cmt%s,line width=.6pt] (current page.north west) ++(%.1fbp,%.1fbp) -- ++(8bp,%.1fbp);" % (c[:2], 476, -yy, yy - yt))
        o.append("\\node[anchor=west,pill=cmt%s] at ([xshift=484bp,yshift=-%.1fbp]current page.north west) {\\raisebox{0pt}[5pt][0pt]{\\hypertarget{c%s}{}}%s};" % (c[:2], yt, c, c))
        for m, (n, pl) in enumerate(a):
            o.append("\\node[anchor=west,inner sep=1pt,font=\\sffamily\\fontsize{6}{7}\\selectfont] at ([xshift=%.1fbp,yshift=-%.1fbp]current page.north west) {\\hyperlink{a%d}{\\color{blue}\\underline{%s}}};" % (505 + 49 * (m % 2), yt + 9.2 * (m // 2), n, pl))
        if c in NOTE:
            o.append("\\node[anchor=west,inner sep=1pt,font=\\sffamily\\itshape\\fontsize{5.5}{6}\\selectfont] at ([xshift=484bp,yshift=-%.1fbp]current page.north west) {%s};" % (yt + 9.2 * lines, NOTE[c]))
    if k == 3:
        o.append("\\node[anchor=north west,text width=400bp,font=\\sffamily\\footnotesize,align=left,draw=black!40,fill=white,inner sep=8pt] at ([xshift=60bp,yshift=-250bp]current page.north west) {"
          "\\textbf{How to use this file}\\\\[3pt] Reviewer pages: click a section, table, or figure name to jump to the answer.\\\\ Paper pages: blue text is a change. The tag in the margin names the comment it answers. Click the tag to come back to that comment.\\\\[6pt]"
          "\\hypertarget{cOwn}{\\textbf{Tag ``Own'': changes the reviewers did not ask for}}\\\\[3pt] University emails, at most six keywords, sentences shortened to stay within six pages, and details added so that the paper matches the records.\\\\[6pt]"
          "\\textbf{This file is for tracking only. Do not submit it.}};")
    return "\n".join(o) + "\\end{tikzpicture}\\clearpage\n"
pre = r"""\usetikzlibrary{calc}
\definecolor{cmtR1}{HTML}{B3261E}\definecolor{cmtR2}{HTML}{6A3FA0}\definecolor{cmtR3}{HTML}{1B6E3C}\definecolor{cmtOw}{HTML}{777777}
\tikzset{pill/.style={fill=#1,text=white,rounded corners=1.5pt,inner xsep=2pt,inner ysep=1.5pt,font=\normalfont\sffamily\bfseries\upshape\fontsize{6}{6}\selectfont}}
\makeatletter\def\firsttwo#1#2#3\@nil{#1#2}
\newcommand{\tagpills}[1]{\def\sep{}\@for\c:=#1\do{\sep\edef\cc{cmt\expandafter\firsttwo\c\@nil}\hyperlink{c\c}{\tikz[baseline]\node[pill=\cc]{\c};}\def\sep{\kern1pt}}}
\DeclareRobustCommand{\revt}[3]{\leavevmode\smash{\raisebox{9pt}[0pt][0pt]{\hypertarget{a#1}{}}}\tikz[remember picture,overlay]{\path let \p1=(0,2pt), \p2=(current page.center) in
 \ifdim\x1<\x2 node[anchor=east,inner sep=0] at ($(current page.west |- 0,2pt)+(44pt,0)$) {\tagpills{#2}}\else node[anchor=west,inner sep=0] at ($(current page.east |- 0,2pt)+(-44pt,0)$) {\tagpills{#2}}\fi;}{\color{blue}#3}}
\makeatother
"""
t = t.replace("\\begin{document}\n", pre + "\\begin{document}\n" + page(1) + page(2) + page(3), 1)
(D / "tracking.tex").write_text(t, encoding="utf8"); print({k: [p for _, p in v] for k, v in sorted(ans.items())})
