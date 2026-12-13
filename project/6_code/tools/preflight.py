"""
preflight.py (Pipeline-V2) -- read-only check of the machine, the Python stack and the V2 data before any work.

    & $env:THESIS_PY ops/tools/preflight.py            (from the Pipeline-V2 folder)

Prints OK / WARN / FAIL per check and writes ops/reports/preflight.json. Exit code 1 if any FAIL. Never changes anything.
"""
from __future__ import annotations

import ctypes
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

V2 = Path(__file__).resolve().parents[2]
THESIS = V2.parent
OPS = V2 / "ops"
EXPECTED = {"torch": "2.14.1+cu130", "ultralytics": "8.4.173", "sahi": "0.12.8"}
V1_FROZEN_PREFIX = "d2b22160e7cf"          # sha256(thesis_ops/results/frozen_config.json)[:12], version 1's approval code
results: list[dict] = []


def add(name, status, detail):
    results.append(dict(check=name, status=status, detail=detail))
    print(f"[{status:<4}] {name:<26} {detail}")


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def ram_available_gb() -> float | None:
    if os.name != "nt":
        try:
            return os.sysconf("SC_AVPHYS_PAGES") * os.sysconf("SC_PAGE_SIZE") / 1e9
        except (ValueError, OSError, AttributeError):
            return None
    class MS(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong), ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong), ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong), ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
    m = MS(); m.dwLength = ctypes.sizeof(MS)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ullAvailPhys / 1e9


def main() -> int:
    print(f"Pipeline-V2 preflight  {datetime.now():%Y-%m-%d %H:%M}  ({V2})\n")
    # --- machine and env
    mf = OPS / "machine.json"
    prof = json.loads(mf.read_text(encoding="utf-8")) if mf.exists() else {}
    env_m = os.environ.get("THESIS_MACHINE")
    if not prof:
        add("machine profile", "FAIL", "ops/machine.json missing: run ops/tools/visit.ps1 (or session_start.py)")
    elif env_m and env_m != prof.get("name"):
        add("machine profile", "WARN", f"machine.json '{prof.get('name')}' but THESIS_MACHINE '{env_m}': restart Claude Code")
    else:
        add("machine profile", "OK", f"{prof.get('name')} ({prof.get('detected_gpu', 'no GPU detected')})")
    if prof.get("v2_root") and Path(prof["v2_root"]).resolve() != V2:
        add("root path", "WARN", f"machine.json says {prof['v2_root']}: run session_start.py for today's drive letter")
    else:
        add("root path", "OK", str(V2))
    exe = Path(sys.executable).resolve()
    venv = (V2 / ".venv").resolve()                    # project venv inside Pipeline-V2 since 2026-12-04 (was <Thesis>/Phase_2/.venv)
    add("python", "OK" if venv in exe.parents else "FAIL", f"{exe} ({platform.python_version()})"
        + ("" if venv in exe.parents else " - not the project venv Pipeline-V2/.venv; use $THESIS_PY"))

    # --- stack
    try:
        import torch
        cuda = torch.cuda.is_available()
        add("torch", "OK" if torch.__version__ == EXPECTED["torch"] else "WARN", f"{torch.__version__} (expected {EXPECTED['torch']})")
        if cuda:
            name = torch.cuda.get_device_name(0)
            cap = "sm_%d%d" % torch.cuda.get_device_capability(0)
            try:
                x = torch.randn(256, 256, device="cuda"); float((x @ x).sum()); torch.cuda.synchronize()
                free, total = torch.cuda.mem_get_info()
                add("CUDA", "OK", f"{name} {cap}, kernel ok, VRAM free {free/1e9:.1f} / {total/1e9:.1f} GB")
            except Exception as e:                                       # noqa: BLE001
                add("CUDA", "FAIL", f"{name} {cap}: GPU kernel failed ({type(e).__name__}: {str(e)[:120]})")
        else:
            gpu_machine = "cafe" in str(prof.get("name", ""))
            add("CUDA", "FAIL" if gpu_machine else "WARN", "not available" + (" on a GPU machine" if gpu_machine else " (CPU-only machine: no training here)"))
    except Exception as e:                                               # noqa: BLE001
        add("torch", "FAIL", f"import failed: {e}")
    for mod in ("ultralytics", "sahi", "cv2", "PIL", "numpy", "pandas", "yaml", "requests"):
        try:
            m = __import__(mod)
            v = getattr(m, "__version__", "?")
            exp = EXPECTED.get(mod)
            add(mod, "OK" if exp in (None, v) else "WARN", v + (f" (expected {exp})" if exp and exp != v else ""))
        except Exception as e:                                           # noqa: BLE001
            add(mod, "FAIL", f"import failed: {e}")

    # --- resources
    du = shutil.disk_usage(V2)
    free_gb = du.free / 1e9
    add("disk free", "FAIL" if free_gb < 3 else ("WARN" if free_gb < 10 else "OK"), f"{free_gb:.1f} GB on {V2.anchor}")
    ram = ram_available_gb()
    if ram is not None:
        add("RAM available", "WARN" if ram < 8 else "OK", f"{ram:.1f} GB")
    try:
        r = subprocess.run(["nvidia-smi", "--query-compute-apps=pid,process_name,used_memory", "--format=csv,noheader"],
                           capture_output=True, text=True, timeout=30)
        apps = [l for l in r.stdout.strip().splitlines() if l.strip()]
        add("GPU processes", "WARN" if apps else "OK", "; ".join(apps) if apps else "none")
    except Exception:                                                    # noqa: BLE001
        add("GPU processes", "WARN", "nvidia-smi not available")

    # --- V2 data and rules
    cfg = json.loads((OPS / "configs" / "datasets.json").read_text(encoding="utf-8"))
    for ds in cfg["datasets"]:
        found = sorted(p.name for p in (V2 / "data" / "raw" / ds["name"]).glob("v*") if (p / "download_info.json").exists())
        add(f"raw {ds['short']}", "OK" if found else "WARN", ", ".join(found) if found else "not downloaded (Rai: download_roboflow.py)")
    dy = V2 / "data" / "detector" / "data.yaml"
    if dy.exists():
        counts = {s: sum(1 for _ in (V2 / "data" / "detector" / "images" / s).glob("*")) for s in ("train", "val", "test")}
        add("detector dataset", "OK", f"{counts}")
    else:
        add("detector dataset", "WARN", "data/detector not prepared yet (prepare_detector_data.py --apply)")
    pr = OPS / "configs" / "preregistration_v2.json"
    st = json.loads(pr.read_text(encoding="utf-8")).get("_status", "")
    add("pre-registration", "OK" if st.startswith("FROZEN") else "WARN", f"{st[:60]}... sha256 {sha256(pr)[:12]}")
    cal = OPS / "results" / f"calibration_{prof.get('name', 'generic')}.json"
    add("calibration", "OK" if cal.exists() else "WARN", cal.name if cal.exists() else
        "none for this machine: train_detector.py --calibrate (GPU machine) before estimating GPU-hours")
    db = V2 / "data" / "Detector-Boxing"                    # cropped V2 package (V2-0009)
    n_img = sum(1 for _ in (db / "images").glob("*.JPG")) if db.exists() else 0
    has_labels = (db / "labels").exists()
    add("Detector-Boxing", "OK" if n_img == 80 else "WARN", f"{n_img}/80 images; boxes {'present' if has_labels else 'not returned yet'}")

    # --- version 1 untouched, no secrets
    fc = THESIS / "thesis_ops" / "results" / "frozen_config.json"
    if fc.exists():
        ok = sha256(fc).startswith(V1_FROZEN_PREFIX)
        add("version 1 frozen config", "OK" if ok else "FAIL", f"sha256 {'= ' if ok else '!= '}{V1_FROZEN_PREFIX}...")
    elif not (THESIS / "thesis_ops").exists():
        add("version 1 frozen config", "OK", "no version 1 folder next to Pipeline-V2 (standalone since 2026-12-04)")
    else:
        add("version 1 frozen config", "FAIL", "thesis_ops/results/frozen_config.json missing")
    bad = []
    for dp, dns, fns in os.walk(V2):                   # the venv holds certifi's cacert.pem etc.: not credentials
        dns[:] = [d for d in dns if d not in (".venv", "__pycache__")]
        bad += [str((Path(dp) / n).relative_to(V2)) for n in fns if n in (".credentials.json", ".claude.json", ".env")
                or n.lower().startswith("id_rsa") or n.lower().endswith((".pem", ".key"))]
    loc = V2 / ".claude" / "settings.local.json"
    if loc.exists() and "ROBOFLOW" in loc.read_text(encoding="utf-8").upper():
        bad.append(".claude/settings.local.json mentions ROBOFLOW (an API key must never be stored)")
    add("credentials scan", "FAIL" if bad else "OK", "; ".join(bad) if bad else "no credential-like files in Pipeline-V2")

    out = OPS / "reports" / "preflight.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(dict(time=datetime.now().isoformat(timespec="seconds"), machine=prof.get("name"), checks=results), indent=1),
                   encoding="utf-8")
    n_fail = sum(r["status"] == "FAIL" for r in results)
    n_warn = sum(r["status"] == "WARN" for r in results)
    print(f"\n{'FAIL' if n_fail else 'OK'}: {n_fail} fail, {n_warn} warn  -> {out.relative_to(V2)}")
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
