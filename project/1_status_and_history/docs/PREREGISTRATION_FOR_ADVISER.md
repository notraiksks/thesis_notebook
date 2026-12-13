# Pipeline-V2 coral detector: rules fixed before training

**For:** __CHRISTIAN V. MADERAZO, M.Eng__., thesis adviser   **From:** Rai   **Date:** __October 17, 2026__
**Purpose:** agree on the rules below *before* any model is trained, so the results cannot be shaped by choices made after seeing them.

## 1. What "pre-registration" means here
Before training, we write down what we will train, which data we will use for each purpose, how we will choose between options,
and what counts as success. The adviser approves it, and the file is locked: a digital fingerprint (SHA-256 hash) of it is recorded
in the project log. After that, any change has to be written down as a dated amendment with a reason. This keeps the evaluation
honest: the test result cannot be improved by quietly changing the rules afterwards.

## 2. What will be trained
- **Model:** YOLOv8s object detector (pre-trained on the general COCO dataset), trained to find one class: **hard coral colony**.
- **Training data:** 279 photo-quadrat pictures from two public Roboflow datasets (Coral Quadrat 2 and Coral Quadrat MD,
  licence CC BY 4.0), 3,602 colony boxes. Mushroom corals removed (out of scope). Split: 223 training / 28 validation / 28 test.
- **Settings:** training images at 640 px; up to 100 rounds (epochs), stopping early when no improvement for 20 rounds; batch 16;
  AdamW optimiser, learning rate 0.001.
- **Computer:** Google Colab Pro, NVIDIA L4 GPU for all compared runs; at most 50 compute units this month.

## 3. The CoralNet images used to judge the detector
The detector must work on our CoralNet survey images (Puerto Galera / Calapan), which it never trains on. Marine biologists draw a
box around every hard coral colony on:
- **10 validation images** - used to choose between the options in section 4;
- **20 test images** - used **once**, at the very end, to report the final result;
- 10 of the test images are boxed by both biologists separately, to measure how much two experts agree.
None of these images is used for training. The CoralNet images are square-cropped (blurry edges removed) and keep their original colours.

## 4. Choices made only on the validation images
| Choice | Options | How it is decided |
|---|---|---|
| Colour handling | A: original training pictures only; B: plus copies tinted like CoralNet water | Higher recall on the 10 validation images (Roboflow validation split as tie-breaker) |
| Image size | 640 px; 1,280 px only if small colonies are clearly missed | Same rule |
| How the large CoralNet images are processed | Cut into overlapping 640 px tiles, or the whole image at once | Same rule |
Each option is trained with **3 different random seeds**; results are averaged.

## 5. How success is measured
- **Main measure: recall** - the share of the biologists' colonies that the detector finds (a found box must overlap the biologist's
  box by at least 50%, IoU >= 0.5). Also reported: precision (share of detections that are real colonies), F1, AP50.
- Uncertainty is reported with 95% intervals (bootstrap over images).
- **Success target (adviser to decide):** recall on the 20 test images of at least **__0.60__** (suggested: 0.60).
- Also reported, for context: the agreement between the two biologists on the 10 double-boxed images (no model can be expected to
  agree with an expert much better than another expert does).

## 6. The single test run
The 20 test images are evaluated **once**, after the settings in section 4 are chosen and frozen. Rai must type an approval phrase
before the program will run the test. The result is reported whatever it is, including if the target is not reached.

## 7. Not covered by this approval
Stage 2 (classifying coral health) needs new health labels from the biologists first. Its rules will be brought to the adviser
separately, before its training starts.

## 8. Adviser decisions
| Decision | Proposed | Adviser's decision |
|---|---|---|
| Success target: recall on the 20 test images | 0.60 | ____0.60____ |
| Number of seeds per option | 3 | ____3____ |
| Choices made only on the 10 validation images (+ Roboflow validation as tie-breaker) | Yes | Yes |
| Test images evaluated only once | Yes | Yes |

Other comments: The researchers shall not limit themselves to a success target of 0.60. If the researchers can achieve more than that, then that's better. The researchers shall not also limit themselves to a fixed decision. The researchers may use any kind of ways and means necessary (if any and where appropriate) that would give them better results. I trust that the researchers will make rational and logical decisions.

Approved by: __CHRISTIAN V. MADERAZO, M.Eng.__ (adviser)   Signature: __<adviser's_signature.jpg>__   Date: __October 17, 2026__
Prepared by: Rai                                Signature: __<rai's_signature.jpg>__   Date: __October 17, 2026__

*Technical version of these rules: `Pipeline-V2/ops/configs/preregistration_v2.json`.*
