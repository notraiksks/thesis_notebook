r"""Unit tests for ops/tools/pack_untrained_colab.py: the Colab setup cell sets the data loader workers and the machine name exactly as
the adopted Colab notebook (ops/colab/make_notebook.py, cell 5) did for the frozen D3x runs (workers 8, V2-0192) and checks the zip
before unzipping; the bundle holds no test material; the packed notebook is notebook 07 with only that cell added. No Drive, no data
packed. Run: & $env:THESIS_PY Pipeline-V2\ops\tests\test_pack_untrained_colab.py"""
import json
import sys
from pathlib import Path

V2 = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(V2 / "ops" / "tools"))
import pack_untrained_colab as pk  # noqa: E402


def test_setup_cell_matches_adopted_colab():
    adopted = (V2 / "ops" / "colab" / "make_notebook.py").read_text(encoding="utf-8")
    for line in ("os.environ['THESIS_WORKERS'] = str(min(8, os.cpu_count()))", "os.environ['THESIS_MACHINE'] = 'colab_l4'"):
        assert line in adopted, f"adopted Colab notebook changed: {line}"
        assert line.replace("'", '"') in pk.SETUP_CELL, f"setup cell lacks: {line}"
    compile(pk.SETUP_CELL, "setup", "exec")


def test_setup_cell_checks_zip_first():
    s = pk.SETUP_CELL
    assert s.index('man["zip_sha256"]') < s.index("unzip") < s.index("symlink_to") < s.index("pip"), "zip check, unzip, link, install"
    assert pk.FOLDER in pk.DRIVE_DIR


def test_bundle_has_no_test_material():
    assert set(pk.NB_SKIP) == {"old_workflow", "records/results/stage2_test", "records/results/det_test"}
    assert not any(d.startswith(("Detector-Boxing", "For_Boxing", "Coralnet", "raw", "stage2")) for d in pk.DATA_DIRS)


def test_packed_notebook_is_07_plus_one_cell():
    nb = pk.colab_notebook()
    orig = json.loads(pk.NOTEBOOK.read_text(encoding="utf-8"))
    assert nb["cells"][1:] == orig["cells"] and nb["cells"][0]["id"] == "colab-setup"


def test_step12_bundle():
    """A16 (V2-0259): the 12+13 bundle holds the batch 1-7 patch folders, the starting weights and data/external, never test material,
    a label sheet or reproduction/; its setup cell checks its own zip; the two notebooks are 12 and 13 plus that cell (file lists only)."""
    fs = pk.files_12()
    rel = [p.relative_to(V2).as_posix() for p in fs]
    assert not any("/test/" in f"/{r}" or "Stage2-Labelling" in r or r.startswith("reproduction/") or r.startswith("data/Coralnet")
                   for r in rel)
    assert {f"data/stage2-crops/batch{n}/crops" for n in range(1, 8)} <= {r.rsplit("/", 1)[0] for r in rel}
    assert "data/external/external_inputs.json" in rel and "models/pretrained/resnet50-11ad3fa6.pth" in rel
    s = pk.SETUP_CELL_12
    assert pk.ZIP_12 in s and pk.FOLDER_12 in s and "v2_untrained_07" not in s
    assert s.index('man["zip_sha256"]') < s.index("unzip") < s.index("symlink_to")
    compile(s, "setup12", "exec")
    for p in pk.NOTEBOOKS_12:
        nb, orig = pk.colab_notebook(p, s), json.loads(p.read_text(encoding="utf-8"))
        assert nb["cells"][1:] == orig["cells"] and nb["cells"][0]["id"] == "colab-setup"


if __name__ == "__main__":
    tests = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for fn in tests:
        fn()
        print(f"ok   {fn.__name__}")
    print(f"{len(tests)} tests passed")
