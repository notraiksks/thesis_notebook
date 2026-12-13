# Adviser suggestion: grayscale and Stage 2 ambiguity

Status: analysis and proposed experiment only. No training, new amendment, label change or test access.

## Interpretation

Rai clarified: grayscale the background only, keeping the target coral in RGB. The experiment therefore tests suppression of background colour while preserving colony colour and surrounding texture/brightness. Whole-patch grayscale is outside this proposal. Background-only grayscale has not been run in the evidence reviewed.

Background-only grayscale removes chromatic background variation while retaining its texture, luminance and spatial context. Unlike black-background removal, it does not erase the surroundings. It still requires a target-colony mask. Whole-patch grayscale needs no mask but removes chromatic information from the target as well; it preserves texture and luminance contrast. Neither operation fixes ambiguous labels or reveals tissue detail absent from a small/blurred patch.

## Existing evidence

The archived Explore2 README and saved result.json files record the earlier, verified 357-patch holdout comparison: full-colour baseline macro-F1 0.7249; dimmed background 0.7028; SAM background removal 0.6855; RGB plus a mask channel 0.7214. These are historical models/data, not a direct comparison with current S100 or b19. In the removal comparison, the paired 95% interval for removal minus baseline was [-0.0872, +0.0079], so the lower point estimate should not be described as conclusive proof of harm.

The colony-hidden diagnostic scored 0.1990 versus shuffled chance 0.1906 on 313 coral holdout patches. It supplies little evidence that the old classifier could predict health from background alone. It does not prove that background cannot influence predictions jointly with the coral; masking also changes the input distribution. The original README's categorical claim that models do not rely on background is too strong.

Sources: ops/results/stage2_explore2_branch/README.md; results/explore2_e6/result.json; results/explore2_e6/colony_removed_check/result.json; results/explore2_e7/result.json. No archived test units were opened.

## Biological and visual reasoning

CoralWatch relates coral brightness and saturation to symbiont density and chlorophyll. Its chart emphasizes brightness, so grayscale is not automatically useless for bleaching. However, a generic RGB-to-gray conversion is not calibrated symbiont measurement or underwater colour correction. It discards saturation/hue and retains illumination/shadow and some water-cast effects in luminance. AIMS also describes bleaching as loss of algae revealing the white skeleton, with variation within colonies and cases of fluorescent bleaching.

Inference: whole-patch grayscale could reduce distracting colour variation and encourage structure/texture use, but could also collapse useful differences between live tissue, bleached tissue, bare skeleton and algae cover. The direction for LC/PB/DC/DCA cannot be predicted confidently. Background-only grayscale is the more targeted test if the concern is the surroundings' colour. It cannot solve two colonies with different conditions inside one crop unless the mask identifies the intended colony; mask errors that gray out bleached tissue or algae-covered skeleton could remove the evidence needed for PB or DCA.

Primary references:
- https://coralwatch.org/faqs/
- https://www.aims.gov.au/research-topics/environmental-issues/coral-bleaching/what-coral-bleaching

## Smallest useful proposed Explore3 experiment

Read-only inspection confirms D:/Documents/Pipeline-V2-Explore3 exists; its last branch entry is EX3-0007 (S100 completed). Do not overwrite that experiment. Baseline data should be fixed before any grayscale scores: use the exact same labels, train/validation membership and recipe as the baseline chosen for the comparison. If the main b19 run is the chosen baseline, wait for its results and compare with an RGB model trained on b19, not a grayscale b19 model against RGB S100 trained on fewer patches. S100 can be reported separately as the adoption reference.

1. Define the intended grayscale operation. If background-only: use an automatic, label-independent target mask and a fixed fallback for all classes, including OTHERS; never choose a mask/fallback using the health label. Audit a fixed training-only sample for pale tissue, algae-covered skeleton, branching edges and multiple colonies. Missing/invalid masks must not silently drop difficult examples.
2. Pilot one seed with the same data, initialization and training recipe. Train and validate with the same transformation; keep 3-channel input for the existing ResNet50. If the first experiment changes only the health classifier, reuse the identical RGB filter to isolate its effect and avoid changing OTHERS handling at the same time. Whole-patch grayscale could instead be an explicitly separate hypothesis.
3. Evaluate on exactly the same 1,258 validation patches, preserving early-stopping and threshold rules. Report health-only and cascade macro-F1, per-class precision/recall/F1, confusion matrices, filter rejection/coverage and a paired image-clustered bootstrap of the difference. Diagnose LC/PB and DC/DCA errors explicitly. A transformation of the existing RGB model at inference alone is only a sensitivity diagnostic, not the trained grayscale method's performance.
4. If the prewritten pilot rule justifies continuing, complete three seeds for a reportable comparison. Pin continuation and adoption rules before scores; >+0.02 over the matched RGB baseline is a proposed continuation of the project's practical margin, not an approved new rule here. Confirm any adoption against S100 separately. Validation is reused for tuning and remains optimistic; do not present it as fresh independent confirmation.

Masks, if needed, add segmentation runtime and another inference dependency. Include those costs and deployment parity in the decision. No calibrated runtime estimate for this new mask workflow is available; estimate from inspected runs before packaging a GPU batch above one hour. Only one Colab GPU session can run at a time. Both original tests remain spent and are excluded.

Recommendation: a small controlled test is scientifically reasonable; there is currently no evidence that grayscale will resolve ambiguity. Prefer background-only grayscale if that is the adviser's intended hypothesis. Keep the current RGB workflow as the reference until experimental evidence supports a change.
