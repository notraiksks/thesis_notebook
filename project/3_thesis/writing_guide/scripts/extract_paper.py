"""extract_paper.py -- plain text of Rai's current chapters and of the reference samples, for reading before a revision.

  & $env:THESIS_PY .claude/skills/thesis-revise/scripts/extract_paper.py            # everything
  & $env:THESIS_PY .claude/skills/thesis-revise/scripts/extract_paper.py Chapter_4  # only files whose name contains this

Reads  writeup/docs/*.docx            (Rai's current chapters, the source of truth for the paper's text)
       writeup/docs/reference/*       (sample documents; .pdf needs pdftotext, which Git Bash provides)
Writes ops/work/thesis_text/<name>.txt  (headings as <Heading3> ..., tables between [TABLE] lines, [IMAGE], [EQUATION])
Prints one line per file: characters, headings, tables, images. Read-only for writeup/.
"""
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V2 = HERE.parents[3]
DOCS = V2 / "writeup" / "docs"
OUT = V2 / "ops" / "work" / "thesis_text"


def main() -> None:
    want = sys.argv[1].lower() if len(sys.argv) > 1 else ""
    OUT.mkdir(parents=True, exist_ok=True)
    files = sorted(DOCS.glob("*.docx")) + sorted((DOCS / "reference").glob("*"))
    for f in files:
        if f.name.startswith("~$") or want not in f.name.lower():
            continue
        out = OUT / (f.stem + ".txt")
        if f.suffix.lower() == ".docx":
            subprocess.run([sys.executable, "-I", str(HERE / "docx2txt.py"), str(f), str(out)], check=True)
        elif f.suffix.lower() == ".pdf":
            exe = shutil.which("pdftotext") or r"C:\Program Files\Git\mingw64\bin\pdftotext.exe"
            if not Path(exe).exists():
                print(f"SKIPPED {f.name}: pdftotext not found (run this script from the Bash tool, or read the PDF another way)")
                continue
            subprocess.run([exe, "-layout", "-enc", "UTF-8", str(f), str(out)], check=True)
        else:
            continue
        t = out.read_text(encoding="utf-8", errors="replace")
        print(f"{f.name:40s} {len(t):7,d} chars  {t.count('<Heading'):3d} headings  {t.count('[TABLE]'):2d} tables  "
              f"{t.count('[IMAGE]'):2d} images -> {out.relative_to(V2)}")


if __name__ == "__main__":
    main()
