# Pipeline-V2 Stage 2 (coral health): rules fixed before training

**For:** CHRISTIAN V. MADERAZO, M.Eng., thesis adviser   **From:** Rai   **Date:** __October 21, 2026__
**Purpose:** agree on the rules below *before* any health classifier is trained, as was done for the detector (approved 2026-10-17).

## 1. Where the detector stands (for context)
The frozen detector (YOLOv8m, trained on the Roboflow pictures plus 100 CoralNet images boxed by the biologists) was tested once on the
20 test images: it finds **55.8% of the biologists' colonies** (95% interval 49.0-61.4%), precision 63.1%. The 0.60 target was not
reached, although the interval includes 0.60. Two biologists agree with each other on about 85% of colonies. Stage 2 is built on this
frozen detector; the detector is not changed again.

## 2. What will be classified
Every colony the detector finds is cut out of the photo (the box plus a 10% margin) and classified in two steps:
1. **Filter:** hard coral colony (CORAL) or not (OTHERS: soft coral, giant clam, sponge, rubble, ...);
2. **Health** of the colonies the filter keeps: **LC** live, **PB** partially bleached, **DC** dead, **DCA** dead with algae.
Both steps use a ResNet50 network pre-trained on ImageNet. Original colours are kept (health is largely a colour question).

## 3. Where the labels come from
- The two biologists label crops of the detector's boxes, **blind** (they see the colony, never a model's answer). Each crop gets one
  of: LC, PB, DC, DCA, OTHERS, or UNSURE (excluded from training and counted).
- **Batch 1:** 1,200 crops from 300 CoralNet photos (25 per site x depth x month), 4 random colonies per photo; 600 per biologist;
  100 crops are labelled by both, to measure agreement (Cohen's kappa).
- Photos come only from the 1,500 CoralNet photos that are **not** in the 180-photo test cohort, its quadrats, or the detector's
  validation/test quadrats.
- If a class has fewer than 30 training crops after batch 1, Rai decides with the counts in hand (more labels for that class, merging
  DC and DCA, or reporting it as not learnable). Nothing is decided automatically.

## 4. Training and choosing (validation data only)
- Labelled crops are split **80% training / 20% validation by quadrat** (all photos of one quadrat stay on one side), per site and depth.
- Settings: 224 px input, up to 40 rounds with early stopping, class weighting for rare classes, flips/rotations; **3 seeds** per option.
- Choices use the validation split only: **macro-F1** over the 4 health classes (balanced accuracy for the filter). A new option
  replaces the baseline only if it is better by more than 0.02 (averaged over 3 seeds). Every new option is written down before it runs.
- The filter's threshold is set on validation so that at least 95% of real corals pass it.

## 5. The single test
- **Test data:** the same 20 test photos as the detector. Both biologists give a health label to every colony they boxed there (391
  colonies), independently; disagreements are settled in one meeting, and the agreed label is the answer key. These labels are never
  used for training or choosing.
- **End-to-end test:** detector + filter + health model run on the 20 photos. For each biologist colony: found and correctly labelled /
  found but wrongly labelled / not found.
- **Reported:** macro-F1 and per-class recall on the colonies the detector found; the same counting missed colonies as errors;
  the share of real corals wrongly removed by the filter; confusion matrices; 95% intervals; each seed and the average.
- Run **once**, after the Stage 2 settings are frozen and Rai types the approval phrase. Reported whatever the outcome.

## 6. Adviser decisions
| Decision | Proposed | Adviser's decision |
|---|---|---|
| Labels LC / PB / DC / DCA / OTHERS / UNSURE, by the two biologists, blind | Yes | __Yes__ |
| Batch 1 = 1,200 crops (100 double-labelled) | Yes | __Yes__ |
| Split 80/20 by quadrat; choices on validation only; 3 seeds; > 0.02 margin | Yes | __Yes__ |
| Test = the 20 detector test photos, consensus labels, evaluated once | Yes | __Yes__ |
| Success target for Stage 2 | report without a pass/fail target, or macro-F1 >= 0.60 on found colonies | __report without a pass/fail target, or macro-F1 >= 0.60 on found colonies__ |

Other comments: The researchers shall not limit themselves to a certain target or to this preregistration. If the researchers can achieve more than that, then that's better. The researchers shall not also limit themselves to a fixed decision. The researchers may use any kind of ways and means necessary (if any and where appropriate) that would give them better results. I trust that the researchers will make rational and logical decisions.


Signatures: __<adviser's_signature.jpg>__ (adviser)   __<rai's_signature.jpg>__ (Rai)
