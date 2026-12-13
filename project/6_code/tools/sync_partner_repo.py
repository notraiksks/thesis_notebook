"""Copy the project records into notebooks/project/ (the private thesis_notebook repository) so that Hestia and Hestia's Claude can read
them. Images, model weights and credentials are never copied. Never commits or pushes: Rai does that.   --check = list only, write nothing"""
import csv, hashlib, re, shutil, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; OUT = R / "notebooks" / "project"
TXT = {".csv", ".json", ".md", ".txt", ".py", ".ps1", ".sh", ".tex", ".yaml", ".yml", ".ipynb", ".sql", ".log", ".xml", ".jsonl", ".js", ".toml"}
DOC = {".docx", ".pdf", ".png", ".jpg", ".cls", ".bib"}
SKIP = {"node_modules", ".git", ".next", "__pycache__", "crops", "images", "_views", "_unclear_crops", "build_cr", "lookalike_reference", "backups"}
W = "writeup/docs/"; I = W + "IEEE_Conference_Template/"
# (source, destination, file types); a folder is copied with its subfolders
JOBS = [
 ("ops/STATUS.md", "1_status_and_history/STATUS.md", TXT), ("ops/LOG.md", "1_status_and_history/LOG.md", TXT),
 ("ops/DEVIATIONS.md", "1_status_and_history/DEVIATIONS.md", TXT), ("ops/AGENT_NOTES.md", "1_status_and_history/AGENT_NOTES.md", TXT),
 ("CLAUDE.md", "1_status_and_history/RAIKEN_LAPTOP_RULES.md", TXT), ("ops/docs", "1_status_and_history/docs", TXT), ("ops/archive/STATUS_until_V2-0313.md", "1_status_and_history/STATUS_until_V2-0313.md", TXT),
 (I + "coral_ieee.tex", "2_conference_paper/submitted_version.tex", TXT), (I + "coral_ieee_camera_ready.tex", "2_conference_paper/latex/main.tex", TXT),
 *[(I + f, "2_conference_paper/latex/" + f, DOC) for f in ("IEEEtran.cls", "fig_grayscale_patches.jpg", "fig_detection_examples_cr.jpg", "fig_confusion_cr.pdf", "fig_coraldac_map.png", "fig_coraldac_image.png")],
 (W + "ICCIDS2027_2165_CameraReady", "2_conference_paper/pdf", DOC), (W + "Reviewer_Comment_Tracker_NOT_FOR_SUBMISSION.pdf", "2_conference_paper/pdf/Reviewer_Comment_Tracker_NOT_FOR_SUBMISSION.pdf", DOC),
 (W + "ICCIDS_2027_ReviewerComments.pdf", "2_conference_paper/from_the_conference/ReviewerComments.pdf", DOC), (W + "ICCIDS_2027_AcceptanceEmail.pdf", "2_conference_paper/from_the_conference/AcceptanceEmail.pdf", DOC),
 *[("ops/work/" + f, "2_conference_paper/build_scripts/" + f, TXT) for f in ("make_camera_ready.py", "make_fig4_cr.py", "make_tracking_pdf.py", "make_overleaf_zip.py", "build_cr.sh")],
 *[(W + f + ".docx", "3_thesis/chapters/" + f + ".docx", DOC) for f in ("Abstract", "Chapter_1", "Chapter_2", "Chapter_3", "Chapter_4", "Chapter_5", "Chapter_6", "Bibliography")],
 ("writeup/revision", "3_thesis/revision_drafts", TXT), ("writeup/WRITING_RULES.md", "3_thesis/WRITING_RULES.md", TXT), ("writeup/figures/ch5/figures.json", "3_thesis/chapter5_figure_numbers.json", TXT),
 (".claude/skills/thesis-revise", "3_thesis/writing_guide", TXT), ("writeup/test_design_defense_notes.md", "3_thesis/test_design_defense_notes.md", TXT),
 ("data/Coralnet", "4_data/survey_images_info", {".csv", ".md"}), ("data/detector", "4_data/roboflow_dataset_info", {".csv", ".json", ".md", ".yaml"}), ("data/detector-tint", "4_data/tinted_copies_info", {".csv", ".yaml"}),
 ("data/detector-armE3x", "4_data/final_detector_training_list", {".csv", ".yaml"}), ("data/detector-armE", "4_data/final_detector_training_list/before_repeats", {".csv"}),
 ("data/Detector-Boxing", "4_data/detector_boxes", {".csv", ".json", ".md"}), ("data/For_Boxing", "4_data/detector_boxes_later_80", {".csv", ".json", ".md"}),
 ("data/stage2-crops", "4_data/health_labels", {".csv", ".json"}), ("data/correction", "4_data/health_labels/correction", {".csv"}), ("data/external", "4_data/external_lists", {".csv", ".json"}),
 ("ops/configs", "5_results/final_settings", TXT), ("ops/results", "5_results/results", {".csv", ".json", ".jsonl", ".md", ".txt", ".log"}), ("ops/reports", "5_results/reports", {".csv", ".json", ".md"}),
 ("ops/tools", "6_code/tools", TXT), ("ops/tests", "6_code/tests", TXT), ("ops/train_detector.py", "6_code/train_detector.py", TXT), ("ops/train_stage2.py", "6_code/train_stage2.py", TXT),
 ("webapp/serving", "6_code/coraldac_model_server", TXT), ("reports", "6_code/coraldac_notes", TXT),
 ("ops/docs/rai's_signature.jpg", "7_private/signature_raiken.jpg", DOC),   # left out: the adviser's signature, and Final_Thesis_Project.docx (its appendix letters carry the adviser's and reviewers' signatures)
]
KEYS = [rb"-----BEGIN [A-Z ]*PRIVATE KEY", rb"eyJ[\w-]{15,}\.eyJ[\w-]{15,}\.", rb"gh[pousr]_[A-Za-z0-9]{30,}", rb"github_pat_\w{20,}", rb"sk-[\w-]{24,}", rb"AIza[\w-]{35}", rb"AKIA[0-9A-Z]{16}", rb"sb_secret_[\w-]{10,}|sbp_[a-z0-9]{30,}",
        rb"(?i)(?:api[_-]?key|secret|passw(?:or)?d|token)[\"']?\s*[:=]\s*[\"'][\w+/\-]{12,}[\"']"]
def files():
    for src, dst, types in JOBS:
        s = R / src
        if s.is_file(): yield s, OUT / dst; continue
        if not s.is_dir(): print("MISSING", src); continue
        for p in sorted(s.rglob("*")):
            rel = p.relative_to(s)
            if p.is_file() and not set(rel.parts[:-1]) & SKIP and p.suffix.lower() in types and p.stat().st_size: yield p, OUT / dst / rel
def main():
    L = {}
    for s, d in files():
        if s.name.lower().startswith(".env") or "credential" in s.name.lower(): print("left out (may hold a key):", s.relative_to(R)); continue
        assert d not in L, d; L[d] = s
    bad = [s for s in L.values() if s.suffix.lower() in TXT and any(re.search(k, s.read_bytes()) for k in KEYS)]
    if bad: raise SystemExit("STOPPED, possible key in: " + ", ".join(map(str, bad)))
    big = [(round(s.stat().st_size / 1e6, 1), str(s.relative_to(R))) for s in L.values() if s.stat().st_size > 4.5e7]
    print(len(L), "files", round(sum(s.stat().st_size for s in L.values()) / 1e6, 1), "MB; over 45 MB:", big, "; longest path", max(len(str(d)) for d in L))
    assert all(b[0] < 95 for b in big), "GitHub refuses files over 100 MB"
    if "--check" in sys.argv: return
    man = OUT / "FILE_LIST.csv"
    if man.exists():      # files of an earlier copy that no longer have a source
        for r in csv.DictReader(man.open(encoding="utf8")):
            p = OUT / r["file"]
            if p not in L and p.is_file() and OUT in p.resolve().parents: p.unlink()
    rows = []
    for d, s in sorted(L.items()):
        d.parent.mkdir(parents=True, exist_ok=True)
        if not d.exists() or d.read_bytes() != s.read_bytes(): shutil.copy2(s, d)
        rows.append([d.relative_to(OUT).as_posix(), s.relative_to(R).as_posix(), d.stat().st_size, hashlib.sha256(d.read_bytes()).hexdigest()[:16]])
    with man.open("w", newline="", encoding="utf8") as f: csv.writer(f).writerows([["file", "path_on_raiken_laptop", "bytes", "sha256_16"], *rows])
    print("written", len(rows), "files to", OUT)
if __name__ == "__main__": main()
