#!/usr/bin/env python3
"""
session_start.py (Pipeline-V2) -- run at the start of every session. Standard library only, so any Python 3 works:

    py -3.12 <drive>:\\Documents\\Thesis\\Pipeline-V2\\ops\\tools\\session_start.py

Normally `visit.ps1` runs it for you, right after it has put Python 3.12 and Claude Code back. What it does
(idempotent, no admin, never touches site-packages or data; standalone since 2026-12-04, nothing outside Pipeline-V2 is used):
  1. finds Pipeline-V2 from its own location (a new drive letter or a moved folder is fine);
  2. picks the machine profile from today's GPU (ops/machines/*.json, longest gpu_match wins; an unknown GPU gets
     ops/machines/auto_<gpu>.json) and writes ops/machine.json; prints MACHINE CHANGED when the GPU differs from last time;
  3. checks the project venv (Pipeline-V2/.venv) starts: if the base Python moved it runs `py -3.12 -m venv --upgrade`; if the
     folder moved it runs ops/tools/relocate_venv.py (activate scripts and command launchers, offline);
  4. writes Pipeline-V2/.claude/settings.local.json (env for Claude Code) and ops/env.ps1 (env for your own terminal), keeping
     any other keys; Ultralytics settings and downloads are pointed at the SSD so they survive a café restart;
  5. prints torch / CUDA / Ultralytics status.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

V2 = Path(__file__).resolve().parents[2]
OPS = V2 / "ops"
VENV = V2 / ".venv"                                  # moved here from <Thesis>/Phase_2/.venv on 2026-12-04 (Rai)
VENV_PY = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
MODEL_CACHE = OPS / "work" / "model_cache"           # ImageNet / HF weights (TORCH_HOME, HF_HOME); was thesis_ops/work/model_cache


def python_version(py) -> str | None:
    """Version string if `py` starts and runs code, else None."""
    try:
        r = subprocess.run([str(py), "-c", "import sys;print(sys.version.split()[0])"], capture_output=True, text=True, timeout=60)
        return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else None
    except Exception:                                                   # noqa: BLE001
        return None


def base_python_cmd() -> list[str] | None:
    """A command that starts a Python 3.12 (the version the venv was built for), or None."""
    if os.name == "nt" and shutil.which("py"):
        return ["py", "-3.12"]
    if sys.version_info[:2] == (3, 12):
        return [sys.executable]
    return None


def repair_venv() -> bool:
    """Point the venv at today's base Python 3.12 (venv --upgrade keeps site-packages)."""
    cmd = base_python_cmd()
    if cmd is None:
        print("  cannot repair: no Python 3.12 found. Install Python 3.12 (per user; visit.ps1 does it), then run this script again.")
        return False
    print(f"  repairing venv: {' '.join(cmd)} -m venv --upgrade {VENV}")
    r = subprocess.run(cmd + ["-m", "venv", "--upgrade", str(VENV)], capture_output=True, text=True)
    if r.returncode:
        print("  venv --upgrade failed:", (r.stderr or r.stdout).strip()[-400:])
        return False
    return True


def relocate_venv() -> None:
    """Activate scripts and command launchers follow the folder (a move or a new drive letter); no-op when already right."""
    r = subprocess.run([str(VENV_PY), str(OPS / "tools" / "relocate_venv.py")], capture_output=True, text=True)
    lines = [l for l in r.stdout.strip().splitlines() if l.startswith(("rewrote", "regenerated", "after fix"))]
    if lines:
        print("  venv moved: " + "; ".join(lines))
    if r.returncode:
        print("  WARNING relocate_venv.py:", (r.stderr or r.stdout).strip()[-300:], "(use `$THESIS_PY -m <tool>` instead of the .exe launchers)")


def detect_gpu() -> dict | None:
    """name / vram_gb / compute capability / driver of GPU 0 from nvidia-smi, or None (no NVIDIA driver here)."""
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,compute_cap,driver_version", "--format=csv,noheader,nounits"],
                           capture_output=True, text=True, timeout=60)
        name, mem, cap, drv = [s.strip() for s in r.stdout.strip().splitlines()[0].split(",")]
        return dict(name=name, vram_gb=round(float(mem) / 1024), compute_cap=cap, driver=drv)
    except Exception:                                                   # noqa: BLE001
        return None


def select_profile(machines_dir: Path, gpu: dict, log=print) -> dict:
    """The profile in ops/machines/ whose gpu_match occurs in today's GPU name (longest match wins, so '4060 Ti' beats '4060').
    No match = a new machine: write machines/auto_<gpu>.json from the detected hardware so results are never logged under another machine's name."""
    best = None
    for f in sorted(machines_dir.glob("*.json")):
        p = json.loads(f.read_text(encoding="utf-8"))
        gm = (p.get("gpu_match") or "").lower()
        if gm and gm in gpu["name"].lower() and (best is None or len(gm) > len(best["gpu_match"])):
            best = p
    if best is not None:
        return best
    short = gpu["name"].replace("NVIDIA", "").replace("GeForce", "").strip()
    slug = "".join(c if c.isalnum() else "_" for c in short.lower()).strip("_")
    prof = dict(name=f"auto_{slug}", status=f"AUTO-CREATED {dt.date.today()} by session_start.py: unknown GPU; complete cpu/os/network with Rai",
                gpu_match=short, gpu_arch=f"compute capability {gpu['compute_cap']}", vram_gb=gpu["vram_gb"], driver=gpu["driver"],
                cpu=f"{os.cpu_count()} logical CPUs (model not recorded)", workers=min(6, max(2, (os.cpu_count() or 4) // 2)), data_on_gpu=False,
                micro_batch="auto", shared_machine=True,
                notes="New machine: do not mix its results with another machine's inside one comparison; run `ops/train_detector.py --calibrate` before estimating GPU-hours.")
    machines_dir.mkdir(parents=True, exist_ok=True)
    (machines_dir / f"{prof['name']}.json").write_text(json.dumps(prof, indent=2), encoding="utf-8")
    log(f"  new GPU '{gpu['name']}': created ops/machines/{prof['name']}.json (review it)")
    return prof


def write_env_files(py: Path, machine: str, workers: str, log=print) -> dict:
    mc = MODEL_CACHE
    yolo_cfg = OPS / "work" / "ultralytics_settings"
    for d in (mc, yolo_cfg, V2 / "models" / "pretrained", OPS / "logs", OPS / "results" / "runs", OPS / "reports"):
        d.mkdir(parents=True, exist_ok=True)
    sep = ";" if os.name == "nt" else ":"
    env = dict(THESIS_ROOT=V2.as_posix(), V2_ROOT=V2.as_posix(), THESIS_PY=py.as_posix(), THESIS_MACHINE=machine,
               THESIS_WORKERS=workers, PYTHONUTF8="1", PYTHONPATH=sep.join([(OPS / "tools").as_posix(), OPS.as_posix()]),
               TORCH_HOME=mc.as_posix(), HF_HOME=(mc / "hf").as_posix(), YOLO_CONFIG_DIR=yolo_cfg.as_posix())
    loc = V2 / ".claude" / "settings.local.json"
    cur = json.loads(loc.read_text(encoding="utf-8")) if loc.exists() else {}
    cur.setdefault("env", {}).update(env)
    if os.name == "nt":                       # Bash deny rules would otherwise switch the PowerShell tool off when Git for Windows is installed
        cur["env"]["CLAUDE_CODE_USE_POWERSHELL_TOOL"] = "1"
        cur.setdefault("defaultShell", "powershell")
    loc.parent.mkdir(parents=True, exist_ok=True)
    loc.write_text(json.dumps(cur, indent=2), encoding="utf-8")
    ps = ["# generated by ops/tools/session_start.py - dot-source it in your own PowerShell window:  . .\\ops\\env.ps1"]
    ps += [f'$env:{k} = "{v}"' for k, v in env.items()]
    (OPS / "env.ps1").write_text("\r\n".join(ps) + "\r\n", encoding="ascii", errors="replace")
    log(f"  wrote  .claude/settings.local.json and ops/env.ps1  (V2 {V2}, python {py})")
    return env


def main() -> int:
    print(f"Pipeline-V2 : {V2}")
    mf = OPS / "machine.json"
    prof = json.loads(mf.read_text(encoding="utf-8")) if mf.exists() else {}
    if prof.get("v2_root") and Path(prof["v2_root"]).resolve() != V2:
        print(f"  note: machine.json said {prof['v2_root']} - the folder is at a different path today (drive letter changed?)")
    gpu = detect_gpu()
    if gpu is None:
        print(f"GPU         : nvidia-smi not available - keeping machine profile '{prof.get('name', 'generic')}'")
        if not prof:
            prof = json.loads((OPS / "machines" / "generic.json").read_text(encoding="utf-8"))
    else:
        new = select_profile(OPS / "machines", gpu)
        print(f"GPU         : {gpu['name']} ({gpu['vram_gb']} GB, cc {gpu['compute_cap']}, driver {gpu['driver']}) -> profile '{new['name']}'")
        if prof.get("name") and prof["name"] != new["name"]:
            print(f"\n  *** MACHINE CHANGED: {prof['name']} -> {new['name']}. Restart Claude Code (env is read at start). Do not mix machines"
                  f"\n      inside one comparison; run `& $env:THESIS_PY ops/train_detector.py --calibrate` here before estimating GPU-hours. ***\n")
        prof = dict(new, detected_gpu=gpu["name"], profile_selected_at=dt.datetime.now().isoformat(timespec="seconds"))
    machine, workers = prof.get("name", "generic"), str(prof.get("workers", 4))

    py = VENV_PY
    ver = python_version(py) if py.exists() else None
    if ver:
        print(f"Venv Python : {py}  ({ver}) - starts fine")
    else:
        print(f"Venv Python : {py} does not start")
        if VENV.exists() and repair_venv():
            ver = python_version(py)
            print(f"  after repair: {ver or 'still not starting'}")
    if not ver:
        print("\nNOT READY: the project venv is not usable. Run ops/tools/visit.ps1 (or notebooks/ENVIRONMENT.md section 2), then this script again.")
        return 1
    relocate_venv()

    write_env_files(py, machine, workers)
    prof.pop("thesis_root", None)
    prof.update(v2_root=str(V2), python=str(py), last_session_start=dt.datetime.now().isoformat(timespec="seconds"))
    mf.write_text(json.dumps(prof, indent=2), encoding="utf-8")

    probe = ("import json\ntry:\n import torch, ultralytics, sahi\n ok=torch.cuda.is_available()\n"
             " print(json.dumps(dict(torch=torch.__version__, cuda=ok, gpu=(torch.cuda.get_device_name(0) if ok else None),"
             " ultralytics=ultralytics.__version__, sahi=sahi.__version__)))\n"
             "except Exception as e:\n print(json.dumps(dict(error=type(e).__name__+': '+str(e)[:160])))\n")
    r = subprocess.run([str(py), "-c", probe], capture_output=True, text=True, env=dict(os.environ, PYTHONUTF8="1"))
    print("stack       :", (r.stdout.strip().splitlines() or [r.stderr.strip()[-200:]])[-1])
    print("claude CLI  :", shutil.which("claude") or "NOT on PATH (run visit.ps1, or open a new terminal)")
    print(f"\nReady. Next:  cd {V2} ;  claude    (then /login if asked, and /thesis-orient)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
