"""Checks that the Pipeline-V2 Claude Code environment is complete and consistent (no GPU, no data needed).
Run: & $env:THESIS_PY Pipeline-V2\\ops\\tests\\test_env.py"""
import importlib.util
import json
import re
import sys
from pathlib import Path

V2 = Path(__file__).resolve().parents[2]
THESIS = V2.parent
SKILLS = ("thesis-orient", "gap-audit", "gpu-run", "eval-report", "two-stage-deploy", "thesis-protocol", "label-audit",
          "bg-experiment", "cam-check")
AGENTS = ("data-auditor", "numbers-checker", "thesis-code-reviewer")


def frontmatter(p: Path) -> dict:
    txt = p.read_text(encoding="utf-8")
    assert txt.startswith("---\n"), p
    fm = txt.split("\n---\n", 1)[0][4:]
    return dict(re.findall(r"^([a-z-]+): (.+)$", fm, re.M))


def test_skills_present_and_named():
    for s in SKILLS:
        fm = frontmatter(V2 / ".claude" / "skills" / s / "SKILL.md")
        assert fm.get("name") == s and fm.get("description"), s


def test_parent_skills_hand_over_to_v2():
    """Claude Code also loads .claude/skills from parent folders, so a version-1 skill there shows beside the V2 skill of the same name;
    each one that is present must hand over to the V2 skill (V2-D009). Rai turned the version-1 set off on 2026-11-05 (folder renamed to
    skills_v1_off, V2-0247): when the folder is absent nothing loads beside the V2 set and there is nothing to check (V2-0249)."""
    parent = THESIS / ".claude" / "skills"
    if not parent.is_dir():
        return
    for s in SKILLS:
        p = parent / s / "SKILL.md"
        if p.exists():
            assert f"Pipeline-V2/.claude/skills/{s}/SKILL.md" in p.read_text(encoding="utf-8"), s


def test_agents_present():
    for a in AGENTS:
        fm = frontmatter(V2 / ".claude" / "agents" / f"{a}.md")
        assert fm.get("name") == a and "PowerShell" in fm.get("tools", ""), a


def test_settings_valid_and_protective():
    s = json.loads((V2 / ".claude" / "settings.json").read_text(encoding="utf-8"))
    assert any(p.endswith("Documents/Thesis/CLAUDE.md") for p in s["claudeMdExcludes"])
    deny = s["permissions"]["deny"]
    assert "Read(**/.env)" in deny and any("credentials" in d for d in deny)
    assert any("download_roboflow" in a for a in s["permissions"]["ask"]), "the key download must stay a manual step"


def test_claude_md_imports_existing_contract():
    txt = (V2 / "CLAUDE.md").read_text(encoding="utf-8")
    imports = re.findall(r"^@(\S+)$", txt, re.M)
    assert imports and all((V2 / i).exists() for i in imports), imports


def test_machine_profiles_select_cafe_4060ti():
    spec = importlib.util.spec_from_file_location("v2ss", V2 / "ops" / "tools" / "session_start.py")
    ss = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ss)
    gpu = dict(name="NVIDIA GeForce RTX 4060 Ti", vram_gb=8, compute_cap="8.9", driver="610.88")
    prof = ss.select_profile(V2 / "ops" / "machines", gpu, log=lambda *a: None)
    assert prof["name"] == "cafe_rtx4060ti", prof["name"]
    assert "ops/train_detector.py --calibrate" in prof["notes"]


def test_coralnet_site_depth_naming():
    sys.path.insert(0, str(V2 / "ops" / "tools"))
    import organize_coralnet as oc
    assert oc.site_depth("Coral Garden D", 7.5) == ("Coral-Garden", "Deep")
    assert oc.site_depth("Harka Piloto S", 3.0) == ("Harka-Piloto", "Shallow")
    assert oc.site_depth("Giant Clam", 3.5) == ("Giant-Clam", "Shallow")      # no suffix: from the depth in metres
    assert oc.site_depth("Sapangan", 8.0) == ("Sapangan", "Deep")
    for bad in (("Coral Garden D", 3.0), ("Unknown Reef", 4.0)):
        try:
            oc.site_depth(*bad)
        except SystemExit:
            pass
        else:
            raise AssertionError(f"must stop: {bad}")
    assert oc.photo_name("2024_JUL_HPFS_S_T2_GOPR3739.JPG") == "GOPR3739.JPG"
    assert oc.photo_name("2024_AUG_CG_D_T1/GOPR4527.JPG") == "GOPR4527.JPG"


def test_codex_context_in_step():
    """Codex's AGENTS.md and .agents/skills are generated from the Claude files (V2-0274); they must not drift."""
    import subprocess
    r = subprocess.run([sys.executable, "-B", str(V2 / "ops" / "tools" / "sync_codex_context.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert (V2 / "ops" / "AGENT_NOTES.md").exists(), "shared notes file missing"


def test_log_files_exist():
    for f in ("LOG.md", "STATUS.md", "DEVIATIONS.md", "docs/OPERATING_CONTRACT.md", "docs/GUIDE.md"):
        assert (V2 / "ops" / f).exists(), f


def test_codex_skill_invocation_policy():
    """Claude's manual-only skills retain that policy using supported Codex metadata."""
    import yaml
    spec = importlib.util.spec_from_file_location("sync_context", V2 / "ops/tools/sync_codex_context.py")
    sync = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sync)
    generated = sync.wanted()
    for name in SKILLS:
        source = frontmatter(V2 / ".claude" / "skills" / name / "SKILL.md")
        target = V2 / ".agents" / "skills" / name
        fm = yaml.safe_load(generated[target / "SKILL.md"].decode("utf-8").split("---", 2)[1])
        assert fm["name"] == name and fm["description"]
        assert "disable-model-invocation" not in fm, name
        if source.get("disable-model-invocation") == "true":
            metadata = yaml.safe_load(generated[target / "agents" / "openai.yaml"])
            assert metadata["policy"]["allow_implicit_invocation"] is False, name


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for f in fns:
        f()
        print("ok  ", f.__name__)
    print(f"{len(fns)} tests passed")
