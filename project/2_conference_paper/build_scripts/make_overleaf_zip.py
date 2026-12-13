"""ZIP of the camera-ready paper for Overleaf: main.tex (paper), tracker.tex (links to the reviewer comments), only the figures used."""
import re, zipfile
from pathlib import Path
D = Path("writeup/docs/IEEE_Conference_Template"); O = Path("writeup/docs/ICCIDS2027_2165_Overleaf.zip")
main = (D / "coral_ieee_camera_ready.tex").read_text(encoding="utf8"); tr = (D / "tracking.tex").read_text(encoding="utf8")
top = "% CLEAN version: keep the next line as a comment. HIGHLIGHTED version (changes in blue): remove the % at its start.\n%\\def\\HIGHLIGHT{1}\n"
tr = "% For tracking only, not for submission. A copy of the paper with links to the reviewer comments; edits in main.tex do not change it.\n\\def\\HIGHLIGHT{1}\n" + tr.replace("../ICCIDS_2027_ReviewerComments.pdf", "ICCIDS_2027_ReviewerComments.pdf")
figs = sorted(set(re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", main)))
with zipfile.ZipFile(O, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("main.tex", top + main); z.writestr("tracker.tex", tr)
    for f in figs: z.write(D / f, f)
    z.write(D / "IEEEtran.cls", "IEEEtran.cls")
    z.write(D.parent / "ICCIDS_2027_ReviewerComments.pdf", "ICCIDS_2027_ReviewerComments.pdf")
print(*zipfile.ZipFile(O).namelist(), sep="\n")
