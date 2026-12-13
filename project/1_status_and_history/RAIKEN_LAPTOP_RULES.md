# Coral thesis - Pipeline-V2 project memory (loaded every session started in Pipeline-V2)

Pipeline-V2 is a clean restart of the thesis pipeline (Rai, 2026-10-16): detect and localize hard coral in CoralNet quadrat images
(Stage 1, YOLOv8, ONE class `coral`) and classify each detected colony (Stage 2, ResNet50 cascade: CORAL vs OTHERS filter, then
LC live / PB partially bleached / DC dead / DCA dead with algae). Owner: Rai (BS CS, University of San Carlos). Be concise,
evidence first, tables for comparisons.
Pipeline-V2 is the only project (Rai, 2026-10-26, V2-0149): work, reports and comparisons are about V2 alone. Everything in the
parent Thesis folder outside Pipeline-V2 is off limits for changes. The parent folder's CLAUDE.md is excluded from V2 sessions on
purpose (`.claude/settings.json` -> claudeMdExcludes).

## Where the project stands (read first; details in `ops/STATUS.md` "WHERE WE ARE NOW" and `ops/LOG.md` "Current state")
THE THESIS PHASE RESUMED on 2026-10-24 (Rai, V2-0091) after its end on 2026-10-22 (V2-0088). Stage 2 continues with the biologist's
new labels: batches 3-6 (Matthew, built and labelled on another device; the "labeller: model" field in batch4..6 params.json is an error,
per Rai). Gates settled V2-0092..V2-0095 (adviser agreed; 391-box test never scored; batches 3-6 used whole); Stage 2 amendment A8
written (V2-0095). D:\Documents\Coral-Personal stays off limits unless Rai allows it.
Detector FROZEN and tested once (`ops/configs/final_detector.json`, hash 5f0dbadf73: YOLOv8m on Roboflow + tinted copies + 100 biologist-boxed CoralNet
images; det_test recall 0.558, target 0.60 not met). Stage 2 FROZEN (`ops/configs/final_stage2.json`, config_hash ec3a352fb8, V2-0140) and
TESTED ONCE on 2026-10-26 (Colab L4, V2-0146..0150, verified): A10 pooled ensemble macro-F1 0.724 [0.693, 0.751] -> PASS (>= 0.60); Part A
0.6535, Part B 0.749; results in `ops/results/stage2_test`. Both tests are spent: never run them again, with ONE exception (Rai, 2026-11-01,
V2-0192): detector amendment A8 (`preregistration_v2.json`), now DONE: E3x (D3x + 50 For_Boxing training photos x3) chosen on
det_val30, frozen as `ops/configs/final_detector_a8.json` (e07132f31f) and tested once (V2-0203).
A8 DETECTOR CLAIM = E3X COMBINED (Rai, 2026-11-03, V2-0221/0222): the 3 E3x seeds combined into one detector
(`ops/configs/final_detector_e3x_combined.json`, `ops/tools/combined_detector.py`; boxes grouped at IoU 0.50, score = highest confidence x
detectors / 3, all 3 must agree; threshold 0.51432 = highest recall with precision >= 0.67 on det_val30): det_val30 leave-one-photo-out
recall 0.738 / precision 0.668; the 30 A8 test photos recall 0.739 / precision 0.684. E3x combined was added after the single A8 test and scored
on the same 30 photos: say so wherever it is reported; no retraining or new test (Rai). The exploration branch
(D:\Documents\Pipeline-V2-Explore) was deleted at Rai's request; its evidence is in `ops/results/detector_e3x_combined/branch/`; it is in
notebook 08 of `notebooks/final_workflow` only. Stage 2 (ResNet50) follows after the detector (Rai). Stage 2 uses NEW biologist labels only
(V2-D015, V2-D026); ignore any older text in the README or skills about carrying over earlier labels or models. Do not re-run or redo
finished steps. Thesis write-up is ACTIVE since 2026-11-10 (chapter revisions; skill `/thesis-revise`).
STAGE 2 REDO = AMENDMENT A16 (Rai, 2026-11-06, V2-0251..0258): Stage 2 retrained in `notebooks/final_workflow` (then `untrained_models`) 11-14 on b17
(`ops/tools/make_stage2_b17.py`: batches 1-7, A9, Matthew's review of batches 4-7, holdout merged into val), frozen recipe. Review:
batches 4-6 done; batch 7 = all 1,484 patches incl. the 636 Part B TEST patches (Rai, option 3: the reviewed Part B key is used by the
re-used test; `test/part_b/labels.csv` stays as the first test's key). The app then holds test labels: laptop only, never upload; never
print Part B labels by class. Rai adopts (G7) on validation evidence BEFORE any test score; then the spent Stage 2 test is re-used ONCE
(second planned exception, after detector A8), Part A via E3x combined, with `APPROVE V2 TEST <hash>`, reported as re-used.

FINAL STAGE 2 = GRAY B20 (Rai, G7, 2026-11-11, V2-0354): `ops/configs/final_stage2_gray_b20.json` (config_hash 42f4825b65; tested as
48a7588fbd, same models): RGB filter + background-gray health ResNet50s retrained on b20 labels with SAM outline cleaning (outline D), D8 x 3 seeds,
threshold 0.6626, SAM 2.1 at inference, detector E3x combined; training images contain no test image (V2-0352). Validation 0.7837 (stored) / 0.8005
(end to end); Stage 2 test macro-F1 0.8244 [0.800, 0.847] (V2-0353, Rai: confirmatory). Thesis wording on test use is Rai's (Rai, 2026-11-11).
final_stage2_gray.json (95643e7e62, V2-0312) is history: its models trained on 370 test images (V2-0336). No further test use.
Adviser GO for background gray (coral kept in colour; whole-patch grayscale never run) on 2026-11-09 (V2-0318).

## Shared with OpenAI Codex (Rai, 2026-11-07, V2-0274)
Latest state (V2-0312, 2026-11-09): A16-A20 training, the three-ensemble re-used test comparison (V2-0310) and the G7 freeze
are complete: final Stage 2 = Gray (paragraph above). Read the current summaries in
ops/STATUS.md and ops/LOG.md before acting; the A16 paragraph above describes the earlier plan, not unfinished labelling.
Rai switches between Claude Code and Codex on this folder. Both read `ops/AGENT_NOTES.md` (durable notes: Rai's preferences,
restrictions, lessons; append dated lines, never in private memory only) and keep the same records (`ops/LOG.md`, `ops/STATUS.md`).
Codex's `AGENTS.md` and `.agents/skills/` are GENERATED from this file, the contract, `.claude/skills/` and `.claude/agents/`: after
changing any of them run `& $env:THESIS_PY ops/tools/sync_codex_context.py` (ops/tests/test_env.py fails if they drift).

## Your role
Research and development assistant on the REAL Pipeline-V2 folder and data. Inspect the actual files before every major decision;
find gaps (`/gap-audit`), propose fixes, implement when justified, validate important changes experimentally. Goal: results
that are reliable, reproducible and defensible. The V2 toolkit in `ops/` was written on a CPU-only laptop:
verify every script against the real data and the café GPU before relying on it; log fixes in `ops/DEVIATIONS.md` / `ops/LOG.md`.

## V2 decisions (Rai, 2026-10-16; `ops/LOG.md` V2-D001..)
- XD38M not used. Detector data = Roboflow Coral Quadrat 2 + Coral Quadrat MD (LifeFormAnnotation), downloaded by Rai with
  `ops/tools/download_roboflow.py` (API key asked at run time, never stored; never ask Rai to paste a key into chat).
- Mushroom class removed (out of scope); the 7 growth forms merged into one class `coral`. Duplicates removed, re-split 80/10/10
  by duplicate group, CoralNet look-alikes excluded (`ops/configs/datasets.json`, `ops/tools/prepare_detector_data.py`).
- Full pipeline in scope: Stage 2 is built on the new detector's crops.

## Machines - read `ops/machine.json` (written by `ops/tools/session_start.py`); verify with `$THESIS_PY ops/tools/preflight.py`
- **GPU since 2026-11-09: Colab T4 with High-RAM only** (Rai; L4 no longer available; no T4 calibration file, so T4 estimates are
  [ASSUMPTION]; Rai runs the Colab notebooks, no colab-mcp; every session notebook ends with runtime.unassign()).
- **Training, calibration and any GPU work: Google Colab Pro L4** since 2026-10-17 (V2-D018; `ops/docs/COLAB_GUIDE.md`; the only
  calibration file is `ops/results/calibration_colab_l4.json`). The internet-café PC `cafe_rtx4060ti` (i5-14600KF 14C/20T, 32 GB RAM,
  RTX 4060 Ti 8 GB, sm_89, Windows 10 Pro, driver 610.88 / CUDA 13.3) [EVIDENCE: Rai] keeps its profile; shared, public, limited admin
  rights; calibrate it before any use.
- **Rai's laptop `auto_mx150`** (MX150 2 GB): CPU only - document work, data preparation, tests. No training there.
- Rai runs `. <drive>:\Documents\Thesis\Pipeline-V2\ops\tools\visit.ps1` at the start of every café session: it sets up
  Python 3.12 from the SSD, Claude Code and the venv, then runs V2's session_start (machine profile by GPU, paths for today's
  drive letter, `.claude/settings.local.json`). If it prints MACHINE CHANGED: restart Claude Code, run
  `$THESIS_PY ops/train_detector.py --calibrate` before estimating GPU-hours, and never mix machines in one comparison.
- The Thesis folder lives on Rai's external SSD; the drive letter changes; never suggest unplugging it mid-run. Check free space
  (`preflight.py`). Long jobs run as background processes (skill `/gpu-run`); `train_detector.py` keeps Windows awake and resumes.
- **Python:** always `$THESIS_PY` = `Pipeline-V2/.venv/Scripts/python.exe` (the project venv, copied from `../Phase_2/.venv` on
  2026-12-04 at Rai's request; torch 2.14.1+cu130, ultralytics 8.4.173, sahi 0.12.8). In PowerShell: `& $env:THESIS_PY ...`. Never bare
  `python`. After a move or a new drive letter `session_start.py` re-points it (`ops/tools/relocate_venv.py`). Installs only into this
  venv with `& $env:THESIS_PY -m pip install --no-deps <pkg>==<ver>`, pinned in `notebooks/requirements.txt` (never let torch change);
  rebuild from scratch: `ops/tools/restore_shared_venv.ps1`. No `winget`/`choco`/`msiexec`/`apt`/`sudo`.
- **PowerShell is the primary shell:** no `&&`, no `export`; `Start-Process` for background jobs.
- **Shared-machine hygiene:** no Claude credentials, tokens or API keys in the Thesis folder; finish each café session with
  `$THESIS_PY ops/tools/session_end.py --pack`, then Rai copies the zip off the machine and runs `/logout`.
- **GPU-hours:** Rai manages the budget (2026-11-02, V2-0211): no asks at the 10 h marks, but keep the V2 ledger in `ops/LOG.md`
  (~28.45 h Colab L4 on 2026-11-05) and show the calibrated estimate before any batch above 1 GPU-hour. Not a permission to train.

## Layout
```
Pipeline-V2/
  CLAUDE.md  README.md
  .claude/   settings.json, settings.local.json (generated), skills/, agents/
  ops/       LOG.md (primary record)  STATUS.md  DEVIATIONS.md  machine.json (generated)  machines/*.json
             configs/ (datasets.json, preregistration_v2.json, detector/*.json)  docs/ (OPERATING_CONTRACT.md, GUIDE.md)
             tools/ (visit.ps1, session_start.py, preflight.py, session_end.py, download_roboflow.py, prepare_detector_data.py)
             train_detector.py  tests/  results/ (runs, calibration)  logs/  reports/  work/
  data/      raw/<dataset>/v<N>/ (untouched downloads)   detector/ (prepared YOLO dataset)
  runs/      detector/<run_id>/ (Ultralytics output)       models/ (pretrained/, adopted weights)
```
V2 boxing package: `data/Detector-Boxing/` (80 square-cropped CoralNet images: det_val 10 / det_test 20 / det_train 50, for the
biologists' boxes; built from the selection in `../Improvement/Detector-Boxing/`, whose uncropped images must NOT be boxed).
New boxing package (Rai, 2026-10-28, V2-0182): `data/For_Boxing/` = 80 more CoralNet images (train 50 / val 20 / test 10, new quadrats,
`ops/tools/make_for_boxing.py`; detector pre-fill for CVAT (folder since removed), all 80 by Rai's choice, so its val/test boxes
favour the detector, V2-0184). All 80 boxed (V2-0189..0191; FB074/FB078 by Matthew in `Boxer-A-extra`, `labels/A-extra`; FB test
reference = Matthew only): copies split by role in `data/Detector-Boxing/labels/` (`A_train3`, `B_train3`, `A_val2`, `B_val2`,
`A_test2`; `ops/tools/for_boxing_labels.py`) and `eval/det_val30_gt.json`; used by amendment A8 (see above; `build_arm_e.py`,
`detector_a8.py`, `pack_untrained_colab.py`, `run_det_test_a8.py`).
CoralNet images for V2: `data/Coralnet/` (square-cropped, rule B, `crop_log.csv`; source = the bottom-cropped `Coralnet-Final`, not kept with V2; raw originals in Rai's `[Original] CoralNet.7z`). Folder naming is
binding: `<Site>/<Depth>/<YYYY-MM>/<T#>/<photo>` (e.g. `Coral-Garden/Deep/2024-07/T1/GOPR2931.JPG`), derived from metadata.csv with
`ops/tools/organize_coralnet.py`; photo file names are never renamed; old paths are in `path_map.csv` (see `data/Coralnet/README.md`).
Colour normalisation was tried and REJECTED by Rai (2026-10-16, V2-D016): the biologists and the models use the original colours
(`data/Coralnet`, `data/detector`). `data/_archive/Coralnet-CC/` and `ops/tools/color_normalize.py` are kept only as a record; do not use them
(`data/_archive/` holds every data folder the adopted workflow does not use, V2-0175; `runs/_archive/` every training run not in the
final configs, V2-0180).
Colour strategy (V2-D017): CoralNet is clear but strongly blue-green; Roboflow is near-neutral but often hazy. The gap is closed on the
TRAINING side: `data/detector-tint/` = raw Roboflow training pictures + one CoralNet-like tinted copy each (`ops/tools/build_tint_augmented.py`;
tint references never from det_test/det_val or other held-out photos). Inference stays on original colours. Raw vs tint-augmented training is
compared on det_val (draft rule in preregistration_v2.json).
Rai, 2026-10-16: Pipeline-V2 is standalone. Outside the folder V2 only uses, read-only, the inputs listed in `data/external/external_inputs.json` (a CoralNet photo
exclusion list, reference photos for the look-alike check, the original selection of the 80 boxing photos; read through
`ops/tools/v2common.py`, V2-0155).
Process notebooks (V2-0157..; two sets since V2-0165): the adopted workflow only, `00_index` + `01_downloads` .. `14_stage2_test`, one
step each, in `notebooks/old_workflow/` (renamed from `trained_models` on 2026-12-13, V2-0489; local only, never pushed; uses the saved trained models; each notebook re-runs its step into
`reproduction/old_workflow/` and compares with the originals) and `notebooks/final_workflow/` (the FINAL WORKFLOW, renamed from `untrained_models` by Rai on 2026-12-13; old_workflow is the old set; same steps; 07 and 12 retrain from the
pretrained starting weights on a GPU, every later step uses the new models, compared with the originals on validation data only, never
on the spent tests; `V2_QUICK_CHECK=1` = CPU check of every cell). Shared: `notebooks/lib`, `records/`, `requirements.txt`,
`ENVIRONMENT.md` (setup, expected differences, Colab steps). Re-runnable from notebooks/ + data/ + runs/ + models/. Built by
`ops/tools/build_process_notebooks.py` + `process_texts.py`; rebuild after any code change. The earlier evidence notebooks are archived
in `ops/archive/evidence_notebooks_20261026/`.

## Non-negotiable
Inspect before asserting; tag claims [EVIDENCE]/[ASSUMPTION]/[VALIDATE]. V2's tests are det_test (detector) and the Stage 2 test
(391 boxes on the 20 det_test photos + the 636 Part B crops, A10); both were run once and are spent; the test photos are never trained
on. **det_test** of
Detector-Boxing is evaluated ONCE, after the configuration is frozen and Rai types the approval phrase. Selection on the quadrat
val split and det_val only. Rules before results: `ops/configs/preregistration_v2.json` is frozen with the adviser before the first
training run. Fixed seeds, every run logged (JSON config + `ops/results/runs.csv`); >= 3 seeds for headline claims. Do not default
to "annotate more". Never fabricate data, labels, paths, metrics or citations.

## Operating contract (binding)
@ops/docs/OPERATING_CONTRACT.md

## Skills (type `/`) and agents
`/thesis-orient` start here - `/gap-audit` - `/gpu-run` launch GPU jobs - `/eval-report` - `/two-stage-deploy` - `/label-audit`,
`/bg-experiment`, `/cam-check` (Stage 2, later) - auto: `thesis-protocol`. These are the V2 versions in `.claude/skills/`.
`/thesis-revise` = EVERY task on the thesis paper (revise or check a chapter, captions, figures, the Google Doc, Figma): Rai's writing
rules (`writeup/WRITING_RULES.md`), the lessons behind them, the state of each chapter, the sample documents, the Doc and figure tools
(Rai, 2026-11-14, V2-0418). Use it before reading or writing any thesis text.
Subagents: `data-auditor`, `thesis-code-reviewer`, `numbers-checker` (V2 versions in `.claude/agents/`).
