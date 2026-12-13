"""
keep_awake.py -- run a V2 script with Windows sleep blocked for its whole run (the same call as train_detector.py's keep_awake).
Used for the single Stage 2 test on the laptop CPU (V2-0140), so the runner itself stays as reviewed.

    & $env:THESIS_PY ops/tools/keep_awake.py ops/tools/run_stage2_test.py --approval "APPROVE V2 TEST <config_hash>"
"""
import ctypes
import os
import runpy
import sys

if len(sys.argv) < 2:
    sys.exit(__doc__)
on = os.name == "nt"
if on:
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)    # ES_CONTINUOUS | ES_SYSTEM_REQUIRED
try:
    sys.argv = sys.argv[1:]
    runpy.run_path(sys.argv[0], run_name="__main__")
finally:
    if on:
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
