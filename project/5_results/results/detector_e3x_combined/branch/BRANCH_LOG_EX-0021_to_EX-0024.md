# Exploration branch log, entries EX-0021..EX-0024 (setting B), copied 2026-11-03 before the branch was deleted (V2-0221)

### [EX-0021] 2026-11-03 22:00 +08 | Launch: combine the 3 detectors with balanced scores - tune how they are combined | tier A
Goal and why: Rai: "Let's go ahead and try to combine the 3 detectors. I also want my scores balanced." The plain combination is
measured (EX-0007, max-F1: det_val30 LOO R 0.6747 / P 0.6991; re-used test 0.6999 / 0.7062). Try whether another way of combining the
3 E3x seeds raises the balanced point. Balanced = max-F1 threshold.
Method (ops/tools/explore/fusion_tune.py; saved predictions only, laptop CPU, no GPU, no training): 45 settings = box-fusion IoU
{0.45, 0.50, 0.55, 0.60, 0.65} x confidence rule {wbf_avg (current: sum / max(3, n)), max (top member x min(detectors, 3) / 3), mean
(no penalty for a missing detector)} x detectors that must agree {1, 2, 3}. Control: current setting = fast_wbf box for box and
reproduces EX-0007.
Rule fixed now: winner = highest det_val30 leave-one-photo-out F1 at the max-F1 threshold; replaces the current setting (IoU 0.55,
wbf_avg, 1) only if its LOO F1 is MORE than 0.01 higher. Test = 30 re-used test photos (not held-out), threshold from all det_val30;
paired photo bootstrap (2,000, rng 0) winner - current. Output ops/results/explore_fusion_tune/result.json.

### [EX-0022] 2026-11-03 22:50 +08 | Close EX-0021: new way of combining the 3 detectors adopted by the rule; it trades precision for recall | tier A
Actions: fusion_tune.py run (first attempt failed writing result.json: numpy bool; fixed with bool() and default=o.item(), re-run, exit 0);
log ops/logs/explore_fusion_tune_20261103.log, ops/results/explore_fusion_tune/result.json. Precision-floor table for the current and the
winning setting (reporting only, not part of the rule): scratchpad fusion_floors.py -> ops/results/explore_fusion_tune/floors.json, log
ops/logs/explore_fusion_floors_20261103.log. Laptop CPU, saved predictions, no GPU.
Results (recall / precision / F1; det_val30 leave-one-photo-out | 30 re-used test photos, not held-out, threshold from all det_val30):
| combination | rule | det_val30 LOO | test |
| current (IoU 0.55, wbf_avg, agree>=1) | max-F1 (thr 0.3175) | 0.6747 / 0.6991 / 0.6867 | 0.6999 / 0.7062 / 0.7031 |
| winner (IoU 0.50, max, agree>=3) | max-F1 (thr 0.4792) | 0.7549 / 0.6601 / 0.7043 | 0.7534 / 0.6636 / 0.7057 |
| winner | P>=0.70 (thr 0.5913) | 0.6899 / 0.7015 / 0.6957 | 0.7072 / 0.7195 / 0.7133 |
| winner | P>=0.67 (thr 0.5143) | 0.7383 / 0.6676 / 0.7011 | 0.7388 / 0.6839 / 0.7103 |
| winner | P>=0.65 (thr 0.4594) | 0.7595 / 0.6469 / 0.6987 | 0.7632 / 0.6544 / 0.7046 |
| current | P>=0.67 / P>=0.65 | 0.6944 / 0.6701; 0.7020 / 0.6535 | 0.7194 / 0.6919; 0.7348 / 0.6721 |
Winner - current at max-F1 (paired photo bootstrap 2,000, rng 0): det_val30 recall +0.0802 [0.0455, 0.1171], precision -0.0390
[-0.0663, -0.0076], F1 +0.0176 [-0.0064, 0.0456]; test recall +0.0535 [0.0365, 0.0726], precision -0.0426 [-0.0564, -0.0282], F1 +0.0026
[-0.0112, 0.0176]. Rule: +0.0176 > 0.01 -> winner adopted as the branch's combination.
Verification: numbers-checker, own fusion code (detector ids), own threshold search, LOO and bootstrap: items 1-5 ALL MATCH (current,
winner, thresholds, bootstraps, floors, (0.5, max, 1), (0.65, wbf_avg, 1)); the other 42 grid rows were not re-derived (run too slow).
Its notes: agree>=3 > agree>=1 in recall is a threshold effect, not a bug (same threshold: 504 vs 507 TP); under the max rule agree>=1
and agree>=2 are identical and the winner ties (0.5, max, 1) to 4 decimals, so the gain comes from the confidence rule "max", not the
agreement filter; F1 gain not significant; winner picked from 45 settings on 30 photos (optimistic); (0.65, wbf_avg, 1) is a more
precise alternative (val 0.6717 / 0.7255, test 0.7048 / 0.7389).
Decisions (tier B, by the rule fixed in EX-0021): branch combination = IoU 0.50, max, agree>=3. Reading: it does not make the detector
better overall (test F1 0.706 vs 0.703); it moves the balance toward recall on BOTH photo sets (0.75 at precision 0.66). Operating point
(max-F1 / P>=0.67 / P>=0.70) for Rai to choose; the floors were looked at after the results (exploratory).
Follow-ups: report to Rai; Pipeline-V2 pointer V2-0219 (V2-0218 was taken by a parallel session's /thesis-orient entry, 21:57).

### [EX-0023] 2026-11-03 23:14 +08 | DECISION + launch: setting B (Rai: "I'll pick B" ... "Proceed"); fixed settings file, runner, from-scratch check | tier C (Rai decided)
Goal and why: Rai chose B from EX-0022 ("I'll pick B. Before you proceed ... I'd like to know the details"; after the details: "Proceed.
If we see gains that surpasses our current, please report it to me."). B = the 3 frozen E3x seeds (final_detector_a8.json weights, no
retraining), whole photo 1,280 px CPU; groups at box IoU 0.50, score = highest member confidence x min(detectors, 3) / 3, all 3
detectors must agree; threshold = highest recall with precision >= 0.67 on all 30 det_val30 photos (0.5143). Expected (EX-0022): det_val30
LOO R 0.7383 / P 0.6676; re-used test (not held-out) 0.7388 / 0.6839. Branch only, not a thesis configuration.
Actions: NEW ops/tools/explore/combined_b.py (freeze | run | verify). freeze writes ops/configs/explore/combined_detector_b.json once
(weights sha256 checked against final_detector_a8.json; threshold recomputed from the saved predictions and asserted). verify re-runs the 3
detectors from scratch on det_val30 + the 30 re-used test photos (laptop CPU), compares the raw predictions with the saved ones
(rehearsal_det_val30_a8, det_test_a8) and re-scores B; pass = threshold, val LOO and test equal EX-0022 to 4 decimals. Output
ops/results/explore_combined_b/verify.json (+ verify_boxes.json); log ops/logs/explore_combined_b_verify_20261103.log. No GPU.

### [EX-0024] 2026-11-03 23:30 +08 | Close EX-0023: setting B saved, runner written, reproduced from scratch, verified | tier A
Actions: combined_b.py freeze -> ops/configs/explore/combined_detector_b.json (made 23:14:56; sha256 d7fce7d25438...; threshold 0.51432;
weights sha256 = final_detector_a8.json). combined_b.py verify (23:15-23:23, laptop CPU, exit 0; log
ops/logs/explore_combined_b_verify_20261103.log; ops/results/explore_combined_b/verify.json, verify_boxes.json).
Results: raw predictions of the 3 detectors re-made from scratch on 60 photos = saved predictions (max abs diff boxes 0.0, conf 0.0, 0 count
mismatches); threshold recomputed 0.51432 = config; det_val30 LOO R 0.7383 / P 0.6676 / F1 0.7011; re-used test (not held-out)
R 0.7388 / P 0.6839 / F1 0.7103 = EX-0022 -> reproduced: true. Speed 7.9 min / 60 photos (~8 s per photo, 3 detectors).
Verification: numbers-checker, own fusion + threshold search + scoring: config (weights sha256, settings, threshold), val LOO, test (also
scoring the kept boxes in verify_boxes.json directly: 666 predictions, same R/P), kept boxes = own fusion of the saved predictions on all
30 test photos, seed-0 spot check on DB021_GOPR2963 (val) and DB001_GOPR2952 (test): 0.0 difference -> ALL MATCH. Code review: inference
path = eval_coralnet.predict's; agreement filter and score formula as described; no bug in run() / verify() (run() skips non-image files
inside folders; output keys are the paths as given).
Notes: val LOO precision 0.6676 sits just below the 0.67 floor (pooled det_val30 at the final threshold: R 0.7428 / P 0.6708), expected for
leave-one-out; do not read it as "P >= 0.67 achieved" on every photo set. Correction to the checker's note 4: at B's threshold (0.514) a
group found by 2 detectors can score up to 2/3, so "all 3 must agree" can remove boxes in B (its effect at this threshold was not
measured; EX-0022's "agree>=1 = agree>=2" holds, agree>=3 differs). Selection caveats unchanged (best of 45 on 30 photos; floor chosen after
results; test re-used; For_Boxing val/test boxes pre-filled by the detector).
Follow-ups: report to Rai; Pipeline-V2 pointer V2-0220. Rai: "If we see gains that surpasses our current, please report it to me."
