# Pipeline-V2 guide: a session from start to finish

## A. Start of every session (café PC or laptop)
1. Plug in the SSD; note its drive letter (for example `E:`).
2. Open PowerShell and run (use today's letter):
   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
   . E:\Documents\Thesis\Pipeline-V2\ops\tools\visit.ps1
   ```
   It reinstalls Python 3.12 and Claude Code if the café PC lost them, repairs the shared venv, picks the machine profile from the GPU,
   writes today's paths, and leaves you in `Pipeline-V2`. If it prints **MACHINE CHANGED**, Claude Code must be (re)started after it.
3. `claude` (then `/login` if asked), then type `/thesis-orient`.

## B. One-time steps
| When | Who | Command or action |
|---|---|---|
| Before data preparation | Rai, own PowerShell window | `& $env:THESIS_PY ops\tools\download_roboflow.py --list`, then `--dataset <name> --version <N>` for both datasets. The script asks for the Roboflow API key; do not paste it into Claude Code or a file |
| After the downloads | Claude | `prepare_detector_data.py` dry run, review of the report, then `--apply` |
| Before any training | Rai + adviser | Agree and freeze `ops/configs/preregistration_v2.json` (success rule, seeds, starting weights, inference mode) |
| First session on the café RTX 4060 Ti | Claude | `& $env:THESIS_PY ops\train_detector.py --calibrate` |
| Before training is judged on CoralNet | Biologists | Box `Pipeline-V2/data/Detector-Boxing` (cropped) batches 1-2 (det_test, det_val) |

## C. Training (café PC only)
Type `/gpu-run --config ops/configs/detector/baseline.json --seeds 0 1 2`. Claude checks the machine, shows the calibrated estimate,
writes the launch entry in `ops/LOG.md`, and starts the run in the background with logs in `ops/logs/`. A run cut by a logoff or reboot
continues when the same command is run again.

## D. End of every session
1. Ask Claude to close the session (log entries, `ops/STATUS.md`).
2. `& $env:THESIS_PY ops\tools\session_end.py --pack`, then copy the zip from `_archive\session_packs` to a second drive or cloud.
3. In Claude Code type `/logout`; sign out of claude.ai and Roboflow in the browser; eject the SSD.

## E. Where things are
`CLAUDE.md` (rules Claude follows), `ops/LOG.md` (every decision, run and number), `ops/STATUS.md` (one page), `ops/DEVIATIONS.md`
(method changes), `ops/docs/OPERATING_CONTRACT.md` (gates and reporting), `README.md` (overview and roadmap).

## F. Switching between Claude Code and Codex (V2-0275)

Open either tool on the same Pipeline-V2 folder. Both use `ops/AGENT_NOTES.md` for durable working preferences,
`ops/LOG.md` for actions and decisions, and `ops/STATUS.md` for the latest state. Record unfinished work there before switching.
Private chat history is not a shared record; any context needed later must be written into these project files.

Claude's instruction sources are `CLAUDE.md`, `ops/docs/OPERATING_CONTRACT.md`, `.claude/skills/` and `.claude/agents/`.
Codex receives generated `AGENTS.md` and `.agents/skills/`: nine project skills plus three reviewer skills used as separate read-only passes.
The generator translates Claude-only invocation flags into Codex `agents/openai.yaml` policies and removes unsupported frontmatter.
Edit the source files even when working in Codex, then regenerate and check:

```powershell
& $env:THESIS_PY ops/tools/sync_codex_context.py
& $env:THESIS_PY ops/tools/sync_codex_context.py --check
& $env:THESIS_PY ops/tests/test_env.py
```

Shared notes, logs and status are edited directly; they are not overwritten by synchronization. Keep edits by the two tools sequential.
Claude invokes skills with `/thesis-orient`; Codex uses `$thesis-orient` (and the corresponding other skill names).
Current owner decisions and dated amendments take precedence over older planning text copied into skills.

If a Codex child shell lacks THESIS_PY after visit completed, check `ops/machine.json` has today's project root and a valid Python path,
then set the variable in that shell before commands (shell variables may not persist between tool calls):

```powershell
$env:THESIS_PY = (Get-Content ops/machine.json -Raw | ConvertFrom-Json).python
& $env:THESIS_PY ops/tools/preflight.py
```

This handoff covers project context recorded on disk, including the durable notes exported by Claude in V2-0274.
Any unrecorded private conversation or private memory cannot be verified from this workspace.

V2-0276 installation status: corrected skills are installed; live synchronization, all 12 skills and all 10 environment tests pass.
If a future Codex session cannot write the protected `.agents/` directory, run regeneration in your own PowerShell.
Staging can be refreshed without touching live skills using
`sync_codex_context.py --output-root ops/work/codex_handoff` (add `--check` to verify staging).
