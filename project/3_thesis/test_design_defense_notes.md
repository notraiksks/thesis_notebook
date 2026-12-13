# Stage 2 test design: defense notes (Pipeline-V2, 2026-10-24)

Source: chat with Claude, 2026-10-24 (ops/LOG.md V2-0117). Numbers in [brackets] are filled in after the test patches are labelled.

## What to say if challenged

**"Why didn't you just use the detector's test photos?"**
We did, for Part A. But the health score on those photos is computed only on the colonies the detector actually found (matched to a
biologist box at IoU >= 0.5): about 56% of the 391 colonies, so roughly 220 patches from 20 photos. That is too few for a firm conclusion.
Part B adds independent evidence, collected under the same rules.

**"Isn't Part B easier?"**
No. Its patches are drawn at random from the frozen detector's output on photos never used for anything, and they include the
detector's mistakes (non-coral boxes, labelled OTHERS by the biologist). It is, if anything, closer to real use.

**"Did you add it because the result was bad?"**
No. It was added and recorded as a dated amendment (A10) before the test was run; no test result existed at that time.

## Key facts behind the answers

- A valid test needs photos that neither model was trained on or tuned with. The 173 never-used photos meet this rule as strictly
  as the 20 detector-test photos (photo roles: ops/reports/coralnet_audit_20261024/photos.csv).
- Part A (20 locked photos, every colony boxed and health-labelled by the biologists) measures the whole pipeline: detection and
  health classification, including missed colonies.
- Part B (patches from the 173 never-used photos) measures the classifier on detector output only; it cannot measure missed
  colonies, so detection is evaluated on Part A only.
- Evaluating a two-stage system end to end and at component level is standard; what would be weak is changing the test after
  seeing its result, hiding a change, or mixing evidence without saying so.

## Methodology draft (to adapt)

**3.X Evaluation Design**

**3.X.1 Independence of the test data.** All test material comes from CoralNet photos that were never used to train either model, to
select model settings, or to set decision thresholds. The role of each of the 1,796 CoralNet photos (detector training, detector tuning,
classifier training or validation, test, unused) was recorded in a single file before the final test, so independence can be verified
photo by photo.

**3.X.2 Test Part A: end-to-end test (20 photos).** Twenty square-cropped CoralNet photos, distributed across sites, depths and
months, were set aside before any model was trained. In these photos, two marine biologists drew a bounding box around every hard coral
colony, and each box was assigned a health class (LC, PB, DC, DCA, or OTHERS) by blind labelling, with disagreements resolved to the
reference labeller (391 colonies). The frozen detector is run on each photo; each biologist box is matched one-to-one to a detection
at IoU >= 0.5. Matched detections are cropped exactly as in training and classified by the frozen two-step classifier. Unmatched
biologist boxes count as missed colonies. Part A therefore measures detection (recall, precision, F1, AP50), health classification of
the colonies the system actually detects, and end-to-end recall per health class.

**3.X.3 Test Part B: classifier test on unused photos (173 photos).** Because Part A contains a limited number of detected colonies, the
health classification was additionally evaluated on 173 CoralNet photos that had not been used for any purpose. The frozen detector,
with the same settings as in Part A, was run on each photo, and [N] detections per photo were drawn at random (no selection by model
prediction), giving [n] patches. Each patch was cropped as in training and labelled blind by the reference marine biologist using the same
label set; patches marked UNSURE were excluded. Part B reflects the inputs the classifier receives in deployment. It cannot measure
missed colonies, since not every colony in these photos was annotated; detection is therefore evaluated on Part A only. The addition of
Part B was recorded as a dated amendment to the pre-registered protocol (A10) before the final test was run and before any test result
was seen.

**3.X.4 Metrics and success criterion.** Detection: recall, precision, F1 and AP50 on Part A. Health classification: macro-averaged F1
over the four health classes (LC, PB, DC, DCA), per-class recall, and a confusion matrix including OTHERS. The success criterion, fixed
before testing, is a health macro-F1 of at least 0.60 on [Parts A and B combined / Part A, as decided before the test]; Part A and
Part B are also reported separately.

**3.X.5 Statistical analysis.** 95% confidence intervals are obtained by bootstrap resampling of photos (2,000 resamples), so patches from
the same photo stay together.

**3.X.6 Protocol.** Decision rules were written before results and frozen with the adviser; every later change was recorded as a dated
amendment with its reason. The final configuration was frozen before the test, and the test was run exactly once.
