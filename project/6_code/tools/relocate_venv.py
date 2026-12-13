#!/usr/bin/env python3
"""
relocate_venv.py (Pipeline-V2) -- re-point Pipeline-V2/.venv after the folder was moved or the SSD got another drive letter.

Run it WITH THE VENV'S OWN PYTHON (session_start.py does this for you when needed):

    & <Pipeline-V2>\\.venv\\Scripts\\python.exe ops\\tools\\relocate_venv.py [--check]

A Windows venv keeps its own location in three places; site-packages itself has no absolute paths (checked 2026-12-04):
  1. Scripts/activate and Scripts/activate.bat (VIRTUAL_ENV=<old path>)       -> rewritten to the current location;
  2. the command launchers Scripts/<name>.exe (pip.exe, ultralytics.exe, jupyter.exe, torchrun.exe, ...), which embed the
     python.exe path they were made for -> regenerated offline from each installed package's entry points (pip's own distlib);
  3. pyvenv.cfg `command =` (informational only, not used by Python) -> left as is.
python.exe / pythonw.exe in Scripts find the base Python through pyvenv.cfg `home =`; if the base Python itself moved, run
`py -3.12 -m venv --upgrade <venv>` first (session_start.py does).  Nothing is downloaded, site-packages is never changed.
--check only reports.  Exit code 0 = venv points at its current location (after the fix), 1 = something still points elsewhere.
"""
from __future__ import annotations

import argparse
import importlib.metadata as md
import re
import sys
from pathlib import Path

VENV = Path(sys.prefix).resolve()
SCRIPTS = VENV / ("Scripts" if sys.platform == "win32" else "bin")


def recorded_location() -> str | None:
    """The venv location the activate scripts were written for."""
    bat = SCRIPTS / "activate.bat"
    if bat.exists():
        m = re.search(r"^set\s+\"?VIRTUAL_ENV=([^\"\r\n]+)", bat.read_text(encoding="utf-8", errors="replace"), re.M)
        if m:
            return m.group(1).strip()
    return None


def stale_launchers() -> list[Path]:
    """Command launchers whose embedded python.exe path is not this venv's."""
    if sys.platform != "win32":
        return []
    want = str(SCRIPTS / "python.exe").lower().encode()
    out = []
    for exe in SCRIPTS.glob("*.exe"):
        if exe.name.lower() in ("python.exe", "pythonw.exe"):
            continue
        data = exe.read_bytes()
        i = data.rfind(b"#!")                       # distlib launcher: <stub exe> #!<python path>\n <zip>
        if i >= 0 and want not in data[i:i + 600].lower():
            out.append(exe)
    return out


def fix_activate(old: str) -> list[str]:
    done = []
    for name in ("activate", "activate.bat"):
        p = SCRIPTS / name
        if p.exists():
            txt = p.read_text(encoding="utf-8", errors="replace")
            if old in txt:
                p.write_text(txt.replace(old, str(VENV)), encoding="utf-8", newline="")
                done.append(name)
    return done


def regenerate_launchers() -> int:
    from pip._vendor.distlib.scripts import ScriptMaker
    maker = ScriptMaker(None, str(SCRIPTS), add_launchers=True)
    maker.executable = str(SCRIPTS / "python.exe")
    maker.clobber = True
    maker.variants = {""}
    n = 0
    seen = set()
    for dist in md.distributions():
        for ep in dist.entry_points:
            if ep.group not in ("console_scripts", "gui_scripts") or ep.name.lower() in seen:
                continue
            seen.add(ep.name.lower())
            maker.make(f"{ep.name} = {ep.value}", options={"gui": ep.group == "gui_scripts"})
            n += 1
    for exe in stale_launchers():                   # launchers made by venv/ensurepip itself (e.g. pip3.12.exe): rebuild from their own script
        spec = embedded_entry(exe)
        if spec:
            maker.make(f"{exe.stem} = {spec}", options={"gui": exe.stem.lower().endswith("w")})
            n += 1
    return n


def embedded_entry(exe: Path) -> str | None:
    """'module:function' from the __main__.py zipped inside a distlib launcher, or None."""
    import io
    import zipfile
    try:
        with zipfile.ZipFile(io.BytesIO(exe.read_bytes())) as z:
            src = z.read("__main__.py").decode("utf-8", errors="replace")
    except Exception:                                # noqa: BLE001
        return None
    m = re.search(r"^from\s+([\w.]+)\s+import\s+(\w+)", src, re.M)
    return f"{m.group(1)}:{m.group(2)}" if m else None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="report only")
    a = ap.parse_args()
    old = recorded_location()
    stale_act = bool(old) and Path(old) != VENV
    stale_exe = stale_launchers()
    print(f"venv      : {VENV}")
    print(f"activate  : written for {old or '?'}{'  (STALE)' if stale_act else ''}")
    print(f"launchers : {len(stale_exe)} point elsewhere")
    if a.check or (not stale_act and not stale_exe):
        return 1 if (stale_act or stale_exe) else 0
    if stale_act:
        print("rewrote   :", ", ".join(fix_activate(old)) or "nothing")
    if stale_exe:
        print(f"regenerated {regenerate_launchers()} launchers from installed entry points")
    left = stale_launchers()
    print(f"after fix : {len(left)} launchers point elsewhere" + (": " + ", ".join(p.name for p in left) if left else ""))
    return 1 if left or (recorded_location() or str(VENV)) != str(VENV) else 0


if __name__ == "__main__":
    sys.exit(main())
