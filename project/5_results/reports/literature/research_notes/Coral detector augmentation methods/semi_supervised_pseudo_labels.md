# Semi-supervised object detection, self-training and pseudo-labelling to "multiply" a small in-domain labelled set (YOLO focus, recall focus)

Scope note (researcher, 2026-11-02): web research only, about 20 searches and fetches. Numbers marked "verified" were read from the
fetched page or table in this session. Numbers marked [VALIDATE] are recalled from the papers and were not re-fetched; check them
before quoting them in the thesis. COCO "1% / 5% / 10%" = about 1.2k / 5.9k / 11.8k labelled images of train2017 (arithmetic on 118k),
with the remaining ~100k+ images used unlabelled. All COCO numbers are mAP50:95 unless stated.

## Q1. Teacher-student SSOD methods (STAC ... MixTeacher): gains at 1-10% labelled data, and which have YOLO implementations

### Takeaway
On COCO, teacher-student SSOD adds about +5 mAP50:95 (offline STAC) to about +16 mAP50:95 (Consistent-Teacher) over a labelled-only
baseline at 1-10% labelled data. The only mature YOLO implementation is Efficient Teacher (a YOLOv5 fork): +9.5 mAP at 10% COCO.
None of these runs inside Ultralytics 8.x. All the headline gains assume thousands of labelled images and ~100k unlabelled images
from the same distribution, many classes, and multi-GPU schedules, which is far from 150 labelled photos and one class.

### Cited Findings
**Main comparison table (verified, Consistent-Teacher paper, Table 1, COCO val2017, mAP50:95; 1% / 2% / 5% / 10% labelled)** — [Consistent-Teacher, Wang et al., CVPR 2023 (ar5iv)](https://ar5iv.labs.arxiv.org/html/2209.01589)

| Method (detector family) | 1% | 2% | 5% | 10% | Gain at 10% over the matching labelled-only row |
|---|---|---|---|---|---|
| Labelled only, two-stage (Faster R-CNN) | 9.05 | 12.70 | 18.47 | 23.86 | - |
| STAC (offline pseudo-labels) | 13.97 | 18.25 | 24.38 | 28.64 | +4.78 |
| Instant Teaching | 18.05 | 22.45 | 26.75 | 30.40 | +6.54 |
| Humble Teacher | 16.96 | 21.72 | 27.70 | 31.61 | +7.75 |
| Unbiased Teacher | 20.75 | 24.30 | 28.27 | 31.50 | +7.64 |
| Soft Teacher | 20.46 | - | 30.74 | 34.04 | +10.18 (own baseline differs, see below) |
| PseCo | 22.43 | 27.77 | 32.50 | 36.06 | +12.20 |
| Labelled only, single-stage (RetinaNet) | 10.22 | 13.80 | 19.40 | 24.10 | - |
| Mean Teacher (RetinaNet) | 20.40 | 26.00 | 30.40 | 35.50 | +11.40 |
| Unbiased Teacher v2 (anchor-free) | 22.71 | 26.03 | 30.08 | 32.61 | +8.51 |
| DSL | 22.03 | 25.19 | 30.87 | 36.22 | +12.12 |
| Dense Teacher | 22.38 | 27.20 | 33.01 | 37.13 | +13.03 |
| Consistent-Teacher | 25.30 | 30.40 | 36.10 | 40.00 | +15.90 |

- Pascal VOC (VOC07 labelled, VOC12 unlabelled, VOC07 test; verified, same paper, Table 3): labelled only AP50 72.63 / AP50:95 42.13;
  STAC 77.45 / 44.64; Unbiased Teacher 77.37 / 48.69; Humble Teacher 80.94 / 53.04; Unbiased Teacher v2 81.29 / 56.87; Mean Teacher
  77.02 / 53.61; Consistent-Teacher 81.00 / 59.00. So AP50 gains are about +5 to +9 points, and the newer methods gain more on the strict
  AP50:95 than on AP50 — [Consistent-Teacher (ar5iv)](https://ar5iv.labs.arxiv.org/html/2209.01589)
- Consistent-Teacher's diagnosis (verified): SSOD is "largely hindered by the inconsistency in pseudo-targets". Static IoU anchor assignment
  is "sensitive to noise in the bounding boxes predicted by the teacher", and a fixed confidence threshold lets the number of pseudo-boxes
  swing from too few to too many during training. Its fixes: adaptive sample assignment (ASA, matching-cost based), 3-D feature alignment
  (FAM-3D, about 1% extra compute) and a per-class two-component GMM that sets the pseudo-label threshold adaptively — [Consistent-Teacher (ar5iv)](https://ar5iv.labs.arxiv.org/html/2209.01589)
- Soft Teacher (ICCV 2021; verified from the abstract): it weights each unlabelled box's classification loss by the teacher's score ("soft
  teacher") and uses box jittering to pick reliable pseudo-boxes for regression. With the full labelled COCO (40.9 mAP baseline) plus 123k
  unlabelled images it gains +3.6 to 44.5 mAP; on a Swin detector it gains 58.9 -> 60.4 (+1.5) — [Soft Teacher, Xu et al., arXiv 2106.09018](https://arxiv.org/abs/2106.09018)
- Soft Teacher's own labelled-only baseline differs from the table's row (about 10.0 / 20.9 / 26.9 at 1/5/10% in its paper [VALIDATE]).
  Cross-paper "gains" therefore move by 1-3 points depending on which baseline is used — [Soft Teacher, arXiv 2106.09018](https://arxiv.org/abs/2106.09018)
- Efficient Teacher (Xu, Chen, Guan, Hu; arXiv 2023, Alibaba): "first attempt" at SSOD for YOLOv5. Components: Dense Detector (a RetinaNet
  extended with YOLOv5-style dense sampling), Pseudo Label Assigner (uses low-quality pseudo-labels more carefully) and Epoch Adaptor
  (domain/distribution adaptation for a stable end-to-end schedule). It claims SOTA on VOC, COCO-standard and COCO-additional with fewer
  FLOPs — [Efficient Teacher, arXiv 2302.07577](https://arxiv.org/abs/2302.07577)
- Efficient Teacher README: YOLOv5l at 640 px, COCO 10% labelled: supervised 28.45 -> Efficient Teacher 37.9 mAP50:95 (+9.45). The paper's
  own COCO table uses a different (Dense Detector) baseline (9.05 / 12.70 / 18.47 / 23.86), so repo and paper numbers are not directly
  comparable — [Efficient Teacher repo (fork with README)](https://github.com/becauseofai/efficientteacher); [paper PDF](https://arxiv.org/pdf/2302.07577); [Papers with Code entry](https://astro.paperswithcode.com/paper/efficient-teacher-semi-supervised-object)
- Current COCO leaders (verified, quoted in a 2026 comparison): COCO 5%: MixPL 40.10, Semi-DETR 40.10, Consistent-Teacher 36.10; COCO 10%:
  MixPL 44.60, Semi-DETR 43.50, Consistent-Teacher 40.00 — [Practical Insights into SSOD Approaches, arXiv 2601.13380](https://arxiv.org/html/2601.13380v1)
- Small-label regime (verified, k labelled images per class, COCO, mAP50:95): k=1: MixPL 8.80, Semi-DETR 6.00, Consistent-Teacher 6.13;
  k=10 (800 images): 26.10 / 24.60 / 20.18; k=50: 35.80 / 37.10 / 29.14; k=100: 40.00 / 35.40 / 32.39. Semi-DETR fell from 37.10 (k=50) to
  35.40 (k=100), which the authors put down to label or pseudo-label noise. On a 7-class beetle dataset, Consistent-Teacher had the best
  1-shot score (13.08) and MixPL reached 71.1 at 100 shots, then plateaued. They trained on 4x A100 80 GB with the official configs. The
  authors call Consistent-Teacher "a reasonable choice" for very low-data, low-resource settings (9.8 ms/image versus 37-43 ms for the DETR
  methods) — [Practical Insights, arXiv 2601.13380](https://arxiv.org/html/2601.13380v1)
- Method mechanisms (recalled, not re-fetched) [VALIDATE]: STAC trains a teacher once, pseudo-labels the unlabelled set offline with a high
  score threshold (0.9 in the paper) and trains a student under strong augmentation — [STAC, arXiv 2005.04757](https://arxiv.org/abs/2005.04757).
  Unbiased Teacher uses an EMA teacher, weak-to-strong augmentation and focal loss against pseudo-label class imbalance — [arXiv 2102.09480](https://arxiv.org/abs/2102.09480).
  Unbiased Teacher v2 extends this to anchor-free detectors and filters box regression with "listen to student" uncertainty — [arXiv 2206.09500](https://arxiv.org/abs/2206.09500).
  Humble Teacher uses soft targets from many teacher proposals — [arXiv 2106.10456](https://arxiv.org/abs/2106.10456).
  Dense Teacher replaces thresholded boxes with dense, post-sigmoid "dense pseudo-labels" (no NMS, no box threshold) — [arXiv 2207.02541](https://arxiv.org/abs/2207.02541).
  PseCo combines pseudo-labelling with label-level and feature-level consistency — [arXiv 2203.16317](https://arxiv.org/abs/2203.16317).
  MixTeacher uses a mixed-scale teacher for scale variation — [arXiv 2303.09061](https://arxiv.org/abs/2303.09061)
- YOLO implementations found: Efficient Teacher (YOLOv5) — [arXiv 2302.07577](https://arxiv.org/abs/2302.07577); SSDA-YOLO (YOLOv5 +
  Mean Teacher, for domain adaptation) — [arXiv 2211.02213](https://arxiv.org/abs/2211.02213), [code](https://github.com/hnuzhy/ssda-yolo);
  ConfMix (YOLOv5s, domain adaptation) — [arXiv 2210.11539](https://arxiv.org/pdf/2210.11539); SUD-YOLO (YOLOv8 + Mean Teacher,
  underwater) — [Applied Sciences 2025](https://www.mdpi.com/2076-3417/15/3/1065)

### Inferences
- Online teacher-student SSOD (EMA teacher, every iteration) consistently beats offline one-shot pseudo-labelling at the same labelled
  fraction. Unbiased Teacher beats STAC by +6.8 mAP at COCO 1% (20.75 vs 13.97) but only +2.9 at 10% (31.50 vs 28.64). The advantage of
  online methods shrinks as labelled data grows.
- On VOC the AP50 gains (+5 to +9) are much smaller than the AP50:95 gains. The coral detector is selected on recall and AP50 at IoU 0.5,
  so the expected benefit on the project's metrics is nearer the AP50 figures than the COCO mAP50:95 headlines.
- Practical cost for this project: every method above except SUD-YOLO needs a separate codebase (Detectron2/MMDetection, or the Efficient
  Teacher YOLOv5 fork), not Ultralytics 8.4.173. Adopting one means a new training recipe, new hyperparameters and re-validating the
  pipeline, at long schedules (several days on 8 GPUs in the original papers [ASSUMPTION, typical of these papers; not fetched]). On a
  limited Colab L4 budget that is the main obstacle.
- 150 labelled images and 1 class is below the smallest regime reported here (COCO k=1 is 80 images across 80 classes, about 1 image per
  class; k=10 is 800 images). There is no direct published evidence for the size of SSOD gains at this scale on a single-class, crowded,
  in-domain set.

### Gaps
- MixTeacher's exact COCO numbers were not fetched (table not retrieved). The SotaVerified leaderboard returned HTTP 429.
- No SSOD paper found that reports recall separately from mAP; all report mAP/AP50 only.
- I found no Ultralytics (v8/11) built-in semi-supervised trainer in the sources consulted. A Ultralytics docs or GitHub search would confirm
  whether one exists (it was not fetched).
- The Efficient Teacher repo vs paper baselines are not reconciled (28.45 vs 23.86 at 10%).

## Q2. Simple offline self-training with YOLO (train -> pseudo-label -> retrain): measured gains, ensemble/TTA teachers, soft vs hard labels, threshold choice, failure modes

### Takeaway
Offline self-training is the cheapest option and runs within Ultralytics (predict -> save labels -> retrain). The published gains are
real but modest: about +5 mAP50:95 (STAC) at COCO 1-10%, and +1.3 to +3.4 AP for self-training on COCO across data sizes. Iterating more
rounds tends to plateau or degrade without confidence handling. The threshold involves a direct recall trade-off: a high threshold keeps
labels clean but throws away exactly the low-confidence true positives that make up about 80% of this detector's misses.

### Cited Findings
- STAC (offline, one round, hard labels, high threshold) adds +4.92 / +5.55 / +5.91 / +4.78 mAP50:95 at COCO 1 / 2 / 5 / 10% over the same
  Faster R-CNN labelled-only baseline (13.97 vs 9.05 ... 28.64 vs 23.86; verified numbers) — [Consistent-Teacher Table 1 (ar5iv)](https://ar5iv.labs.arxiv.org/html/2209.01589);
  method — [STAC, arXiv 2005.04757](https://arxiv.org/abs/2005.04757)
- On VOC (5k labelled + 11.5k unlabelled), STAC adds +4.82 AP50 (77.45 vs 72.63) and +2.51 AP50:95 (verified) — [Consistent-Teacher Table 3 (ar5iv)](https://ar5iv.labs.arxiv.org/html/2209.01589)
- Self-training at scale: "Rethinking Pre-training and Self-training" reports that self-training gives +1.3 to +3.4 AP on COCO across all
  labelled-data sizes and stays useful even where ImageNet pre-training stops helping [VALIDATE: recalled from the abstract] — [Zoph et al., NeurIPS 2020, arXiv 2006.06882](https://arxiv.org/abs/2006.06882)
- Soft Teacher with full labelled COCO + 123k unlabelled: +3.6 mAP (40.9 -> 44.5; verified). So pseudo-labelling still helps when the
  labelled set is already large, but the absolute gain is smaller — [Soft Teacher, arXiv 2106.09018](https://arxiv.org/abs/2106.09018)
- Ensemble/TTA teacher: "Data Distillation" (omni-supervised learning) builds pseudo-labels by ensembling one model's predictions over
  multiple transforms (flips, scales) of each unlabelled image, i.e. a TTA teacher, and retrains a student on labelled + pseudo-labelled
  data [VALIDATE: no numbers fetched] — [Radosavovic et al., CVPR 2018, arXiv 1712.04440](https://arxiv.org/abs/1712.04440)
- Weighted Boxes Fusion (WBF) averages overlapping boxes from several models (rather than discarding them as NMS does). It is the standard
  way to merge seed ensembles or TTA outputs into one pseudo-label set [VALIDATE: no numbers fetched] — [Solovyev et al., arXiv 1910.13302](https://arxiv.org/abs/1910.13302)
- Soft vs hard pseudo-labels: Soft Teacher weights each pseudo-box's classification loss by the teacher score (verified) — [arXiv 2106.09018](https://arxiv.org/abs/2106.09018).
  Dense Teacher drops box thresholding altogether in favour of dense soft targets, and gains +13.03 at COCO 10% over RetinaNet labelled-only
  (verified numbers) — [Consistent-Teacher Table 1](https://ar5iv.labs.arxiv.org/html/2209.01589); [Dense Teacher, arXiv 2207.02541](https://arxiv.org/abs/2207.02541).
  Consistent-Teacher argues a fixed hard threshold is fragile and replaces it with a per-class GMM threshold (verified) — [ar5iv](https://ar5iv.labs.arxiv.org/html/2209.01589)
- Threshold trade-off: a high threshold gives cleaner pseudo-labels but rejects "potential true positives with lower confidence scores" —
  [Adaptive Self-Training for Object Detection, arXiv 2212.05911](https://arxiv.org/pdf/2212.05911). One self-training study found 0.3 better
  than stricter thresholds in its setting (detector unclear; do not transfer) — [Doubly Robust Self-Training, arXiv 2306.00265](https://arxiv.org/pdf/2306.00265)
- Iterations with YOLOv8 (weak evidence, student poster, TU Delft): without confidence scaling, mAP showed "a continuous decreasing trend"
  over iterations at low labelled fractions; with confidence scaling, mAP fell after the first iteration — [TU Delft CSE3000 poster](https://cse3000-research-project.github.io/static/0d3cc6a45728e510785c2d436152f8c4/poster.pdf)
- Pseudo-labelling does not help when the base model is weak or the unlabelled data differs from the training distribution (informal
  tutorial, no experiments; weak) — [theneuralbase tutorial](https://theneuralbase.com/yolo/learn/advanced/pseudo-labeling-with-existing-model/)
- General self-training survey: the standard loop is pseudo-label above a cutoff, retrain, repeat. It stresses dynamic thresholds and
  noise reduction as the levers that matter — [Self-Training: A Survey, arXiv 2202.12040](https://arxiv.org/html/2202.12040v6)
- Pseudo-label noise hits small objects and crowded multi-object scenes hardest. In sonar detection, pseudo-labels "provide very limited
  assistance for small objects and multi-object scenarios" while helping large objects and dominant classes — [RSOD, arXiv 2601.12715](https://arxiv.org/html/2601.12715v1)
- Agriculture (single-class, small labelled set, weak quantitative evidence): SSOD for sorghum panicles in UAV images reached performance
  "similar" to supervised with 10% of the training labels (no numbers in the abstract) — [Cai et al., arXiv 2305.09810](https://arxiv.org/abs/2305.09810)

### Inferences
**Practical recipe for Ultralytics YOLOv8 (offline, one round first; every step is standard Ultralytics or a small script)**
1. Unlabelled pool: CoralNet photos from the same sites/surveys, excluding EVERY quadrat (not just photo) that appears in det_test,
   det_val, For_Boxing val/test, or any later evaluation set. Also exclude near-duplicates of those photos. This is a hard project rule;
   leakage through same-quadrat photos would inflate validation.
2. Teacher: the 3 trained seeds + TTA (`augment=True`, i.e. flips/scales) at the training image size (1,280), fused with WBF. The
   project's ensemble already raises val recall 0.640 -> 0.675 and precision 0.660 -> 0.699, so the ensemble is a strictly better teacher
   than any one seed.
3. Pick thresholds on labelled validation data (det_val30, biologist boxes), not by eye. Sweep the fused score and measure pseudo-label
   precision and recall against the biologists' boxes. Choose a "positive" threshold where precision is high (STAC-style; e.g. at or above
   0.85-0.9 precision on val) and record how much recall is lost at that threshold.
4. Student: train on labelled (x3, as now) + pseudo-labelled images with the same frozen recipe. Ultralytics cannot use soft targets or
   per-box weights without a custom trainer/loss, so hard labels are the default. Soft weighting would need custom code.
5. Select on det_val30 only, with >= 3 seeds before any claim. One round first; a second round only if the first beats the baseline on
   the pre-registered rule.
6. Compute: one inference pass over N unlabelled photos (3 seeds x TTA) + one retrain. The retrain is the dominant cost and scales with
   the number of pseudo-labelled images added; start with a few hundred images, not thousands.

**Why this detector is a hard case for plain offline pseudo-labelling**
- About 80% of misses are low-confidence detections. A threshold high enough for clean labels will not include them, and they then sit in
  pseudo-labelled images as unlabelled colonies, i.e. as background. The student is trained to keep scoring them low: confirmation bias
  that pushes against recall (Q4).
- About 11% of misses are loose localisations. Hard pseudo-boxes copy the teacher's box errors (Consistent-Teacher's assignment noise
  point), which can hurt IoU-based matching.
- Expected effect size: the evidence supports single-digit AP gains at best. A recall gain of the size needed (0.65 -> clearly above)
  from offline pseudo-labels alone is not established for crowded single-class scenes. Treat it as an experiment with a pre-registered
  rule, not a sure win.
- "Multiply and make each copy different" is better served by pseudo-labelling new in-domain photos (new colonies, new quadrats) than by
  more augmented copies of the same 150. Pseudo-labelling adds new image content; augmentation only re-renders existing content.

### Gaps
- No peer-reviewed study found that measures offline self-training gains for YOLOv8/Ultralytics specifically, with a threshold sweep and
  iterations. The only YOLOv8 evidence is a student poster.
- No study found that reports the effect of an ensemble+WBF teacher versus a single-model teacher on student recall.
- Kaggle winning solutions that used pseudo-labelling (e.g. Global Wheat Detection) were not fetched; I cannot cite numbers from them.

## Q3. Pseudo-labelling under domain shift, and underwater / marine / ecological examples

### Takeaway
Cross-domain teacher-student methods (Adaptive Teacher, SSDA-YOLO, ConfMix) show large gains when a labelled source must be adapted to
an unlabelled target. In this project the target domain is already partly labelled (150 CoralNet photos), which makes it a semi-supervised
domain-adaptation setting. Underwater SSOD evidence exists (SUD-YOLO on DUO, +11 at 10% labelled), but it is thin, mostly single papers in
mid-tier venues, and coral-specific detection SSOD is nearly absent.

### Cited Findings
- Adaptive Teacher (Li et al., Meta/CMU; arXiv 2111.13216, CVPR 2022): teacher-student mutual learning + feature-level adversarial
  alignment in the student + weak-strong augmentation (teacher sees target, student sees both domains). Results (verified, abstract):
  Foggy Cityscapes 50.9% mAP and Clipart1K 49.3% mAP, +9.2 and +5.2 over the previous SOTA. It even exceeds the authors' "oracle" by
  +8.2 and +11.0 — [Adaptive Teacher, arXiv 2111.13216](https://arxiv.org/abs/2111.13216)
- Adaptive Teacher's motivation (verified): under domain shift, teacher-student pseudo-labelling produces many low-quality pseudo-labels,
  e.g. false positives, which is why plain self-training across domains degrades — [arXiv 2111.13216](https://arxiv.org/abs/2111.13216)
- SSDA-YOLO: YOLOv5 + Mean Teacher knowledge distillation + scene style transfer (cross-generated pseudo-images) + a cross-domain
  consistency loss; evaluated on VOC->Clipart1k and Cityscapes->Foggy Cityscapes. Numbers not retrieved — [arXiv 2211.02213](https://arxiv.org/abs/2211.02213); [code](https://github.com/hnuzhy/ssda-yolo)
- ConfMix (WACV 2023): YOLOv5s; mixes source and target images region by region based on the confidence of target pseudo-detections.
  Reported +1.7% on Sim10k->Cityscapes and +3.7% on KITTI->Cityscapes (search snippet; the comparison point was not confirmed) — [ConfMix, arXiv 2210.11539](https://arxiv.org/pdf/2210.11539)
- Underwater SSOD with YOLOv8 (SUD-YOLO, Xu, Wang, Sang, Applied Sciences 2025): Mean Teacher on YOLOv8; DUO dataset, 10% labelled: AP
  50.8. Claimed improvements: 11.0% over supervised YOLOv8, 11.3% over supervised YOLOv11, 9.3% over Efficient Teacher, 3.4% over
  Unbiased Teacher, at 20% of the compute. Whether "AP" is AP50 or AP50:95, and whether "%" means points, was not confirmed — [SUD-YOLO, MDPI](https://www.mdpi.com/2076-3417/15/3/1065)
- URPC2019 (context): 4,707 labelled underwater images, 4 classes (scallop, starfish, echinus, holothurian) — [SU-YOLO, arXiv 2503.24389](https://arxiv.org/pdf/2503.24389)
- Coral detection with pseudo-labels from video: Modasshir & Rekleitis (ICRA 2020) mine soft labels from unlabelled reef transect video by
  tracking detections forward and backward in time, then retrain RetinaNet with a constrained loss (abstract only; numbers not retrieved) —
  [ICRA 2020 paper PDF](https://afrl.cse.sc.edu/afrl/publications/public_html/papers/ICRA20_2542_FI.pdf)
- Coral/benthic segmentation (not detection): point-supervised coral segmentation with pseudo-labels from a latent class distribution, 50
  labelled points per image — [J. Mar. Sci. Eng. 2021, 9(2):157](https://www.mdpi.com/2077-1312/9/2/157); semi-supervised segmentation of corals,
  sea urchins, sea stars and seagrass in Pujada Bay, Philippines, with fewer labelled images than a U-Net baseline (Ecological Informatics 2023) —
  [AMiner record](https://www.aminer.org/pub/656dcd08939a5f4082f91d1c/an-efficient-segmentation-method-based-on-semi-supervised-learning-for-seafloor-monitoring)
- Reef restoration (GBR): CLIP-based patch pseudo-labelling expanded image-level expert labels on 3,185 images to 89,180 weakly labelled
  patches for a patch classifier — [arXiv 2509.01019](https://arxiv.org/html/2509.01019v1)
- Fish: semi-supervised (contrastive pre-training on unlabelled turbid video, fine-tune on 20% labelled) reached ~89% accuracy; a weakly
  supervised ensemble reached ~94% — [Jahanbakht, Rahimi Azghadi, Waltham (JCU)](https://portfolio.jcu.edu.au/Publications/JCU179898).
  Pseudo-labels from optical flow refined by self-supervision, no human labels — [Saleh et al., arXiv 2208.10662](https://arxiv.org/html/2208.10662v2).
  Semi-supervised pre-training then supervised fine-tuning worked best for long-tailed marine animal data — [Sharma & Cline, CVPRW 2024](https://openaccess.thecvf.com/content/CVPR2024W/FGVC11/papers/Sharma_Making_Use_of_Unlabeled_Data_Comparing_Strategies_for_Marine_Animal_CVPRW_2024_paper.pdf).
  An early report used YOLO trained on a small hand-labelled set to pseudo-label a larger fish set — [arXiv 2003.00836](https://arxiv.org/pdf/2003.00836)
- Reef detection with a recall-weighted metric: the Kaggle "Help Protect the Great Barrier Reef" (crown-of-thorns starfish) competition used
  F2 averaged over IoU 0.3-0.8 — [CSIRO COTS dataset paper, arXiv 2111.14311](https://ar5iv.labs.arxiv.org/html/2111.14311). One top solution
  tiled frames for YOLOv5 training, selected models on F2, and re-labelled the data because "many annotations were missing" — [lucaordronneau/gbr-starfish-kaggle](https://www.github.com/lucaordronneau/gbr-starfish-kaggle)

### Inferences
- The project's training mix (Roboflow out-of-domain + tinted copies + 150 in-domain) is effectively semi-supervised domain adaptation
  (SSDA): source labels, a few target labels and many unlabelled target photos. Methods built for that setting (Adaptive Teacher-style
  mutual learning, SSDA-YOLO) are the closest literature match, but neither runs in Ultralytics.
- Domain shift makes the teacher's pseudo-labels worse (Adaptive Teacher's point). Here the teacher is already trained with 150 in-domain
  photos, which should reduce but not remove this. Pseudo-label precision measured on CoralNet validation photos is the right check.
- The GBR/COTS solution that re-labelled missing annotations is a reminder that missing boxes in training data are a recall problem in
  reef imagery too.

### Gaps
- No peer-reviewed coral colony DETECTION study with pseudo-labels and reported numbers was found (only ICRA 2020 abstract and segmentation
  papers).
- SUD-YOLO's metric definition and other labelled ratios were not confirmed (full text not fetched).
- SSDA-YOLO and ConfMix Foggy Cityscapes numbers were not retrieved.
- No camera-trap DETECTION pseudo-labelling study with numbers was found in this session.

## Q4. How missing labels in pseudo-labelled images affect recall, and mitigations

### Takeaway
Unlabelled objects in a training image are treated as background, so the detector is actively trained to suppress them. This is the main
recall risk of pseudo-labelling a crowded scene with a conservative threshold. Mitigations with evidence: down-weight or ignore uncertain
background regions (Soft Sampling, Background Recalibration Loss), soft/dense targets (Soft Teacher, Dense Teacher), mining missing
positives (Co-mining), and human verification of the uncertain middle band.

### Cited Findings
- Soft Sampling (Wu et al.): down-weights background proposals by their overlap with labelled objects, so uncertain regions count less than
  true hard negatives. Beats standard baselines by more than 3% on OpenImagesV3, a dataset with real missing labels — [arXiv 1806.06986](https://arxiv.org/abs/1806.06986); [summary](https://api.deepai.org/publication/soft-sampling-for-robust-object-detection)
- Background Recalibration Loss: recalibrates the background loss signal using a pre-defined IoU threshold, for missing-annotation
  detection — [Zhang et al., arXiv 2002.05274](https://arxiv.org/pdf/2002.05274.pdf)
- Co-mining: two Siamese branches generate pseudo-labels online for each other, merged with the sparse labels. The authors argue sampling
  and reweighting "can at most alleviate" the damage from missing annotations, while mining recovers the missing positives — [arXiv 2012.01950](https://arxiv.org/pdf/2012.01950.pdf)
- Sampling methods reduce false-negative gradients but also discard informative true negatives (universal lesion detection paper) — [arXiv 2204.00183](https://arxiv.org/pdf/2204.00183v1.pdf)
- Dense scenes: ComplETR targets annotation cost in dense scenes and compares with the simple pseudo-labelling baseline ("generate pseudo
  labels using a detector trained on the annotated images and then re-train the detector") — [arXiv 2209.05654](https://arxiv.org/pdf/2209.05654)
- Consistent-Teacher: with a fixed threshold, the number of pseudo-boxes swings from too few (missing boxes -> background) to too many
  over training; a per-class GMM threshold stabilises it (verified) — [ar5iv 2209.01589](https://ar5iv.labs.arxiv.org/html/2209.01589)
- Soft Teacher weights pseudo-box classification by teacher confidence rather than a binary cut (verified) — [arXiv 2106.09018](https://arxiv.org/abs/2106.09018)
- Pseudo-labels help little for small objects and crowded multi-object scenes — [RSOD, arXiv 2601.12715](https://arxiv.org/html/2601.12715v1)
- Real reef data: a COTS solution re-labelled because many annotations were missing — [lucaordronneau/gbr-starfish-kaggle](https://www.github.com/lucaordronneau/gbr-starfish-kaggle)

### Inferences
**Mitigations ranked for this project (Ultralytics, limited GPU, biologists available but scarce)**
1. Two-threshold pseudo-labels + human check of the middle band (most direct for the 80% "low-confidence" misses): fused-score >= high
   threshold -> accept as a box; between low and high -> show to a biologist as accept/reject. This turns the hardest cases into verified
   labels at verification cost (Q5).
2. Ignore regions for the middle band: Ultralytics has no native ignore-region or per-box loss weight [ASSUMPTION, not confirmed in
   sources]. Options are a custom loss/trainer (code risk), or masking those regions in the image (neutral fill), which changes the image
   content and may teach artefacts. Either must be validated on det_val30.
3. Low positive threshold (recall-oriented teacher): accept more boxes at lower precision. This trades missing-box noise for false-positive
   noise; with one class and crowded scenes the false-positive cost may be lower, but it must be measured (pseudo-label precision/recall
   against the biologists' val boxes).
4. Prefer images where the teacher is confident overall (image-level filter) so fewer colonies are left unlabelled per image.
5. Soft/dense targets (Soft/Dense Teacher-style): strongest evidence, but needs a custom trainer or another codebase.

**Risk register**
- Confirmation bias: the student copies the teacher's misses as background -> recall can FALL. Check: recall on det_val30 must not drop
  versus the current model for any seed.
- Localisation drift: pseudo-boxes copy the teacher's box style, not the biologists' boxing convention. Check: IoU distribution of matched
  boxes on val.
- Selection bias: thresholds chosen on det_val30 then judged on det_val30. Pre-register the threshold rule and use seed-averaged results.
- Leakage: any photo from an evaluation quadrat in the unlabelled pool invalidates the comparison.

### Gaps
- No study found that quantifies how much recall drops per unit of missing-box rate in pseudo-labelled training images for YOLO.
- Exact numbers for Background Recalibration Loss and Co-mining were not fetched.
- Whether Ultralytics 8.4 supports per-box weights or ignore regions was not verified from Ultralytics documentation.

## Q5. Active learning / human-in-the-loop correction of pre-filled boxes: cost per image vs gain, and annotator bias from pre-filled boxes

### Takeaway
Verifying or correcting detector proposals is several times faster per box than drawing (6-9x total time reduction in one study; about
8.5 s per accepted box vs 25.5 s per drawn box in Open Images). The speed-up shrinks when the quality bar is high. Anchoring towards the
tool's output is documented in other annotation tasks, but I found no controlled study measuring anchoring on pre-drawn bounding boxes.
The safe use is pre-filling TRAINING images only, never validation/test references.

### Cited Findings
- "We don't need no bounding-boxes" (Papadopoulos et al., CVPR 2016): annotators only verify detector proposals; total annotation time on
  PASCAL VOC 2007 falls by a factor of 6-9 — [CVPR 2016 PDF](https://openaccess.thecvf.com/content_cvpr_2016/papers/Papadopoulos_We_Dont_Need_CVPR_2016_paper.pdf); [arXiv 1602.08405](https://www.arxiv.org/pdf/1602.08405)
- Open Images V4: about 8.5 s per accepted box from verification series (including failed series), against about 25.5 s to draw an ILSVRC
  box before its own verification — [Open Images V4, arXiv 1811.00982](https://arxiv.org/pdf/1811.00982)
- Verification is not always faster: when the required box quality is high, few proposals pass and verification series get long; an
  adaptive mix of verification and drawing beat either alone. Drawing with extreme clicking takes about 7 s per box — [Learning Intelligent Dialogs for Bounding Box Annotation, arXiv 1712.08087](https://ar5iv.labs.arxiv.org/html/1712.08087)
- Anchoring in annotation (syntax, EMNLP 2016): annotators are biased towards automatic tool output; the anchoring inflates parser
  performance estimates and lowers annotation quality compared with human-only annotation — [review of "Anchoring and Agreement in Syntactic Annotations"](https://liner.com/review/anchoring-and-agreement-in-syntactic-annotations)
- Bounding boxes, attention not anchoring (2026 RCT, 120 participants, 1,800 trials, driving images): uncertainty-coloured box borders moved
  attention to unreliable boxes; without guidance, reviewers may under-inspect subtly misplaced boxes (URL attribution from the search
  listing; verify) — [arXiv 2605.12303](https://arxiv.org/html/2605.12303v1)
- Counter-evidence (text): in a hate-speech study, model hints had little effect on agreement (kappa 0.59 with hints vs 0.57 without)
  (URL attribution from the search listing; verify) — [arXiv 2603.21298](https://arxiv.org/pdf/2603.21298)
- Protocol practice: a promptable-segmentation study hid the ground-truth mask from participants because showing it would cause anchoring
  bias — [BREPS, arXiv 2601.15123](https://arxiv.org/pdf/2601.15123)
- Reef example of costly fixes: re-labelling a reef detection dataset because of missing annotations — [lucaordronneau/gbr-starfish-kaggle](https://www.github.com/lucaordronneau/gbr-starfish-kaggle)

### Inferences
- For this project the most cost-effective "multiplication" is likely: ensemble+TTA pre-fill on new unlabelled CoralNet training photos
  -> biologist accept/reject/adjust (focused on the uncertain middle band and missed colonies) -> add as human-verified labels. That turns
  pseudo-labels into reference-quality labels at verification cost, and avoids the missing-box recall trap of Q4.
- Recall rose with every 50 in-domain labelled photos added (0 -> 50 -> 100 -> 150). Verification-speed evidence (3-9x faster per box)
  suggests the same biologist time could yield several times more labelled photos, if the pre-fill is decent and the quality bar moderate.
  [ASSUMPTION: the per-box speed-ups transfer to crowded coral quadrats; not measured here.]
- Anchoring risk: pre-filled boxes could make the biologists accept the detector's misses and box style. In this project the For_Boxing
  val/test boxes were already pre-filled and are recorded as favouring the detector (V2-0184, CLAUDE.md), so evaluation references should
  stay boxed from scratch. Pre-filling is defensible for training images only.
- Active-learning selection (which photos to send to the biologists): choose photos where the ensemble disagrees most or has many
  middle-band boxes. That targets the low-confidence misses directly. No detection-specific active-learning effect size was retrieved here.

### Gaps
- No controlled study found that measures anchoring on pre-drawn bounding boxes with IoU or miss-rate outcomes.
- No detection active-learning study with labels-vs-mAP curves was fetched (e.g. uncertainty or diversity sampling for YOLO); effect sizes
  for active selection versus random selection remain open.
- No camera-trap or marine human-in-the-loop detection study with cost-per-image numbers was retrieved in this session.
- The specific URL attribution of the 2026 bounding-box RCT and the hate-speech kappa study comes from a search listing and should be
  checked before citing.
