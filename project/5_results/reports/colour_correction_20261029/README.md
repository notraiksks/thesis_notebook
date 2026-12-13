# Would colour correction fix the LC vs PB confusion? (2026-10-29, ops/LOG.md V2-0187..V2-0188)

Question (Rai, after the adviser's question on PB): the classifier mixes up Live Coral (LC) and Partially Bleached (PB). Would colour
correction help, on each patch or on the full CoralNet photo?

**Answer: no, not in a way that matters.** Correcting the full photo gives at most a very small gain that is not statistically clear;
correcting each patch makes things slightly worse. The confusion comes from the corals and the labels, not from the water colour.

Data: Stage 2 validation material only (b16 train for fitting, val + set-aside for scoring: 750 LC/PB patches from 235 photos);
the spent tests were not used. Nothing in `data/`, `runs/` or the frozen configs was changed.

## 1. No detectable link between the model's errors and the water colour (records)

Cast = blue-green excess of the whole photo, log(mean blue / mean red), not capped. Final model (D8 views, 3 health models).

| Cast (thirds of the 750 patches) | LC called PB | PB called LC | LC vs PB AUC |
|---|---|---|---|
| Weak | 0.126 [0.083, 0.175] | 0.184 [0.096, 0.288] | 0.897 [0.842, 0.941] |
| Middle | 0.173 [0.106, 0.245] | 0.099 [0.049, 0.159] | 0.937 [0.905, 0.965] |
| Strong | 0.167 [0.107, 0.235] | 0.095 [0.042, 0.150] | 0.924 [0.885, 0.956] |
| Strong minus weak | +0.040 [-0.037, +0.125] | -0.089 [-0.200, +0.013] | +0.027 [-0.032, +0.088] |

95% intervals: photo bootstrap, 2,000 resamples. Adjusted for site x depth and true class, the odds of an LC/PB error per standard
deviation of cast = 0.81 [0.59, 1.04] (no increase). None of the differences is statistically clear, so a moderate effect is not
ruled out; the thirds are also partly sites (weak: 166 of 250 patches from Harka-Piloto Shallow; strong: 132 of 249 from Harka-Piloto
Deep), which the adjusted model accounts for. The share of PB labels rises with cast between sites (0.32 -> 0.40) but not within
a site x depth group (0.366 vs 0.364), so it reflects where the reefs are, not how the water looks.
The val patches were used to pick each model's best epoch; on the set-aside patches alone (220) the picture is the same (AUC 0.933,
LC called PB 0.178, PB called LC 0.110).

## 2. The experts disagree on PB about as much as the model does (blind first-pass labels)

| | PB F1 | LC/PB swaps |
|---|---|---|
| Biologists, batch 1 (90 shared patches) | 0.52 | 13 |
| Biologists, batch 2 (86 shared patches) | 0.80 | 3 |
| Biologists, test boxes (logged, V2-0086) | 0.38 | - |
| Model vs Matthew's labels (val + set-aside, 1,118 health patches) | 0.70 | 106 of 750 |

Health classes only (4 x 4); with OTHERS in the counts, batch 1 PB F1 is 0.51 as logged in V2-0077. Agreement on PB is the lowest of
the four classes for the biologists too. The model scores inside the experts' own range, so the
labels set a ceiling that no input change can lift.

## 3. Experiment: the same patches in four colour versions

R = original patch. W = full-photo white balance (gray-world gains of the whole photo applied to the patch). C = full-photo correction
exactly as tried on 2026-10-16 (white balance + CLAHE, cut from `data/_archive/Coralnet-CC`). P = patch white balance (gains from the
patch itself). Fitted on train, scored on val + set-aside; difference vs R with a paired photo bootstrap.

| Test (LC vs PB AUC) | R | W full photo | C full photo + CLAHE | P patch |
|---|---|---|---|---|
| Colour statistics, all 2,789 train patches | 0.797 | 0.806 (+0.009 [-0.008, +0.026]) | - | 0.787 (-0.010 [-0.028, +0.007]) |
| Colour statistics, 800 train patches | 0.798 | 0.810 (+0.013 [-0.005, +0.029]) | 0.796 (-0.001 [-0.036, +0.033]) | 0.789 (-0.009 [-0.026, +0.009]) |
| Frozen ImageNet ResNet50 features, 800 train patches | 0.692 | 0.694 (+0.001 [-0.033, +0.036]) | 0.695 (+0.003 [-0.036, +0.041]) | 0.695 (+0.003 [-0.032, +0.038]) |
| 4 health classes, colour statistics (macro-F1) | 0.546 | 0.547 (+0.001 [-0.026, +0.030]) | - | 0.529 (-0.016 [-0.044, +0.011]) |
| For comparison: the trained classifier (original colours) | 0.922 | | | |

- No version is clearly better than the original. Patch correction (P) is the only one where a gain of +0.02 is ruled out.
- White balance makes "pale" pixels easier to define by a fixed rule (Cohen's d of the pale-pixel share, PB vs LC: 0.21 -> 0.79), but
  lightness, the strongest cue, is unchanged (0.78 -> 0.76), and a model that learns from the data already finds the paleness in the
  original colours.
- Patch correction pulls each patch's average colour to grey, so the colony's own tint is partly removed (mean yellow-blue value LC vs
  PB: -0.1 vs -5.0 original, 0.6 vs -0.2 after).

By eye (`sheets/lc_as_pb_3ways.jpg`, `sheets/pb_right_3ways.jpg`): correction removes the teal tint and sometimes shows brown living
tissue more clearly, but pale tips and cream branches stay pale, white areas can turn pink, and the patch version is uneven.

## 4. Why (theory and literature)

- White balance multiplies each colour channel by a constant for the photo. That can be undone, so it adds no information; a model
  trained on the original colours can learn the same thing. It only helps if the cast varies in ways the model cannot learn, and part 1
  shows the errors do not follow the cast.
- Red light is absorbed quickly in sea water (Pope & Fry 1997, Applied Optics 36:8710); at 3-10 m, white balance only amplifies a weak,
  noisy red channel; true restoration needs the distance to every pixel (Akkaynak & Treibitz 2019, CVPR, Sea-thru).
- Healthy branching corals have naturally white growing tips with few algae (Pearse & Muscatine 1971, Biological Bulletin 141:350;
  Oliver 1984, Coral Reefs 3:139). Correction cannot turn real white into brown.
- Judging bleaching by colour needs a reference; without one, observers differ (Siebeck et al. 2006, Coral Reefs 25:453).
- Colour preprocessing gave at most about +1 point for coral annotation (Beijbom et al. 2012, CVPR) and no gain for underwater
  detection (Wang et al. 2024, IEEE J. Oceanic Engineering 49:606); colour augmentation, not normalisation, is the remedy that holds
  up in other fields (Tellez et al. 2019, Medical Image Analysis 58:101544; Afifi & Brown 2019, ICCV).

## 5. Limits and what a definitive test would cost

- The CNN test uses frozen ImageNet features, not a fine-tuned model; with 750 patches it can detect differences of about 0.03-0.04 AUC,
  not smaller. A gain of +0.02 from full-photo white balance is therefore not ruled out, only unlikely to be large.
- The cast measure is a gray-world estimate (scene content affects it).
- Definitive test: retrain the 3 health models on white-balanced patches (Colab L4, about 6-7 min each, ~0.5 GPU-h in all; ledger
  14.65 h -> ~15.2 h) and compare on validation only, with the project's +0.02 rule fixed beforehand. Stage 2 is frozen and its test is
  spent, so a gain could not be confirmed on a test set.

## Files

`scripts/` (cc_stats.py, cc_stats2.py, cc_probe.py, cc_probe_w.py, cc_eval.py), `outputs/` (stats.json, stats2.json, eval.json,
check.json, photo_means.csv, logs), `sheets/` (patch sheets). Checks: crop coordinates reproduce the patch files (mean abs difference
1.4 of 255, 0 size mismatches); no photo or quadrat in both train and evaluation; code review by the thesis-code-reviewer agent (its
fixes applied: plain white balance added, uncapped cast, blind human agreement, class-specific rates); numbers re-derived by the
numbers-checker agent: all match within 0.002 (ops/LOG.md V2-0188; its scripts were in the session scratchpad, nc/).
