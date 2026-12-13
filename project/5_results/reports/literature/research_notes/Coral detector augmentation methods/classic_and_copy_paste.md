# Classic geometric/photometric and copy-paste augmentation for small-data, crowded-scene YOLO detection (recall focus)

Scope note: web research only, 2026-11-02, 22 tool calls. Numbers below come from the primary paper page (arXiv abs, arXiv HTML or ar5iv HTML) unless a line says "search summary only", meaning the number came from a search-result summary and was not opened on the source page (treat it as [VALIDATE]). Most papers report AP/mAP, not recall at a fixed threshold; recall is given wherever a source reports it. Almost all results are single runs with no seed variance.

## Q1. Comparative / ablation studies of classic augmentation for YOLO-family and other detectors on small datasets: what helped or hurt, effect sizes

### Takeaway
No controlled study was found that ablates mosaic, mixup, copy-paste, rotation, shear, perspective, scale range, erasing and blur one by one for YOLOv5/v8/v11 on a dataset of a few hundred images with recall as the outcome. The best controlled evidence is from larger benchmarks with subsampled data. Learned geometric + colour + box-level policies give +2.2 to +3.5 mAP at 5k-23k COCO images, and the relative gain is larger with less data (Zoph et al.). Mosaic+MixUp gives +2.4 AP on COCO, but strong mixing HURTS small-capacity models (YOLOX). Gains are model-size and data-size dependent, so each augmentation must be tested on the project's own validation data.

### Cited Findings
**Learned detection augmentation policy (Zoph et al. 2019, RetinaNet R-50, COCO subsets, trained from scratch, 150 epochs)**
- Full COCO: baseline (flip + scale) 36.7 mAP -> 39.0 with the learned policy (+2.3). Group ablation: colour ops only 37.5 (+0.8); + geometric ops 38.6 (+1.9); + bbox-only ops 39.0 (+2.3). DropBlock alone was 38.4 (+1.7) — [Zoph et al., ar5iv 1906.11172](https://ar5iv.labs.arxiv.org/html/1906.11172)
- Small training sets (table values): 5,000 images 6.5 -> 8.7 mAP (+2.2, ~34% rel.); 9,000 images 11.8 -> 15.1 (+3.3, ~28%); 14,000 images 16.4 -> 19.9 (+3.5, ~21%); 23,000 images 22.6 -> 25.3 (+2.7, ~12%). The relative gain shrinks steadily as data grows; the absolute gain does not. Caveat: the paper's text claims ">70% relative" at 5k images, which does not match its own table — [Zoph et al.](https://ar5iv.labs.arxiv.org/html/1906.11172)
- Small objects (AP_S): 1.9 -> 3.2 (5k), 4.3 -> 7.1 (9k), 6.8 -> 9.5 (14k), 10.0 -> 11.9 (23k). With the policy, 9k images beat the 14k-image baseline on AP_S. Relative gains were larger at AP75 than AP50 at every size, so the policy improved localisation, not only detection — [Zoph et al.](https://ar5iv.labs.arxiv.org/html/1906.11172)
- Rotate was the most often selected operation in good policies, but the paper notes that rotation enlarges boxes. The final policy contains TranslateX, ShearY, Rotate, Equalize, Color, Cutout and BBox_Only_TranslateY. No ablation of each operation alone was reported — [Zoph et al.](https://ar5iv.labs.arxiv.org/html/1906.11172)
- The policy transferred unchanged to PASCAL VOC (Faster R-CNN R-101: 76.0 -> 78.7 mAP50, +2.7) — [Zoph et al.](https://ar5iv.labs.arxiv.org/html/1906.11172)

**YOLOX (Ge et al. 2021): mosaic, mixup, copy-paste and closing strong augmentation**
- On COCO, "+strong augmentation" (Mosaic + MixUp) took AP from 39.6 to 42.0 (+2.4). Mosaic and MixUp are switched off for the last 15 epochs (the origin of Ultralytics' `close_mosaic`). With strong augmentation, ImageNet pre-training was "no more beneficial" (at 118k-image COCO scale) — [YOLOX, ar5iv 2107.08430](https://ar5iv.labs.arxiv.org/html/2107.08430)
- Model-size dependence (Table 5): YOLOX-Nano with scale jitter [0.5, 1.5] and no MixUp reached 25.3 AP. Scale jitter [0.1, 2.0] + MixUp reached 24.0 AP (-1.3). YOLOX-L (scale jitter [0.1, 2.0]): 48.6 AP; + MixUp 49.5 (+0.9); + copy-paste 49.4 (+0.8). The authors note that copy-paste needs instance masks and MixUp does not — [YOLOX](https://ar5iv.labs.arxiv.org/html/2107.08430)

**Small-dataset YOLO evidence (weak)**
- A two-stage detector trained on a small dataset showed only a marginal mosaic gain (AP 30.0 -> 30.1); search summary only — [arXiv 2309.05652](https://arxiv.org/pdf/2309.05652)
- Practitioner advice (blog, no controlled experiment): heavy augmentation early, less mosaic later, minimal at the end; mosaic can create unrealistic context; >= 3 seeds for key comparisons — [Medium blog](https://sodevelopment.medium.com/fine-tuning-yolo-models-with-an-automated-data-labeling-pipeline-3704b6472aa1)

**Exact Ultralytics behaviour (docs + source; the source is the `main` branch read on 2026-11-02, not necessarily 8.4.173)**
- Defaults: hsv_h 0.015, hsv_s 0.7, hsv_v 0.4, degrees 0, translate 0.1, scale 0.5 (also accepts a `(min, max)` tuple for detection), shear 0, perspective 0 (range 0-0.001), flipud 0, fliplr 0.5, bgr 0, mosaic 1, mixup 0, cutmix 0, copy_paste 0, copy_paste_mode 'flip'. `erasing` (0.4) and `auto_augment` (randaugment) apply to classification only — [Ultralytics augmentation guide](https://docs.ultralytics.com/guides/yolo-data-augmentation/)
- `close_mosaic` turns mosaic off for the last N epochs. "Closing the mosaic also disables copy_paste, mixup, and cutmix at the same epoch." MixUp's blend ratio is drawn from Beta(32, 32), so the two images are mixed almost 50/50. CutMix pastes a rectangle "only if it does not overlap with any existing bounding box" — [Ultralytics guide](https://docs.ultralytics.com/guides/yolo-data-augmentation/)
- Setting all these arguments to zero does NOT disable the built-in Albumentations set (Blur, MedianBlur, ToGray, CLAHE, each p=0.01) when the albumentations package is installed — [Ultralytics guide](https://docs.ultralytics.com/guides/yolo-data-augmentation/); confirmed in [augment.py](https://raw.githubusercontent.com/ultralytics/ultralytics/main/ultralytics/data/augment.py)
- RandomPerspective with box-only labels re-derives each box as the min/max of its 4 warped corners. After rotation or shear, a box therefore becomes the axis-aligned hull of a rotated rectangle, which is looser than the object. Boxes are dropped after the transform if they keep < 10% of their area (`area_thr=0.10` for boxes, 0.01 with segments), are narrower than 2 px (`wh_thr=2`) or have aspect ratio > 100 — [Ultralytics augment.py](https://raw.githubusercontent.com/ultralytics/ultralytics/main/ultralytics/data/augment.py)

### Inferences
- For a 1-class, top-down, crowded dataset, the evidence ranks the classic levers as: (a) scale jitter and translate (already on); (b) photometric (already on; the colour group gave +0.8 mAP in Zoph); (c) orientation changes; (d) mosaic (helps at scale, marginal or harmful for small models and tiny data); (e) mixup (hurt a small model in YOLOX; with Beta(32,32) in Ultralytics it makes ghosted 50/50 overlays, unrealistic for crowded benthos). [ASSUMPTION about transfer to coral; VALIDATE on det_val]
- Box-inflation risk: `degrees > 0` with box-only labels loosens target boxes. Loose localisation already causes ~11% of the misses (IoU 0.3-0.5), so free-angle rotation could make this worse. Rotations by exact multiples of 90 degrees keep axis-aligned boxes exact. Top-down quadrat photos have no canonical "up", so rot90/rot270 (plus the flipud and fliplr already on) give label-exact new views. Ultralytics has no rot90 switch; it would need an offline step or a custom transform. [EVIDENCE for the box mechanics: augment.py; inference for the effect on recall]
- Small `shear` / `perspective` values have the same box-hull problem (milder). No source measured them alone.
- The p=0.01 built-in blur/CLAHE is a hidden extra that should be recorded in the run configs for reproducibility. [VALIDATE that albumentations is installed in the shared venv]
- Hyperparameter mapping: scale range -> `scale` (float s means a [1-s, 1+s] gain [VALIDATE in 8.4.173 source] or a tuple); YOLOX's [0.1, 2.0] vs [0.5, 1.5] result suggests trying a wider range only if model capacity is adequate (YOLOv8m sits between Nano and L).

### Gaps
- No YOLOv5/v8/v11 ablation on a few-hundred-image dataset isolating degrees, shear, perspective, mixup, mosaic and close_mosaic, with recall at a fixed threshold, was found in this pass.
- YOLOv4's original mosaic / CutMix ablation table and any "Mosaic-9" numbers were not retrieved.
- Ultralytics `multi_scale` training was not researched (no source opened).
- The exact parsing of `scale` (float -> [1-s, 1+s]) and support for the tuple form in 8.4.173 were not verified against the installed version.

## Q2. Simple Copy-Paste and instance-level copy-paste for box-only detection: evidence, realism/context, Ultralytics behaviour, alternatives

### Takeaway
Copy-paste gives its largest gains in the low-data regime: +6.9 box AP over standard jitter and +4.8 over large-scale jitter at 10% of COCO (Simple Copy-Paste). Random placement works on large, multi-class COCO, but on small or single-category VOC training sets it can HURT (-1.1 AP), while context-aware placement helped (+4.0 to +8.8 AP; Dvornik et al.). Pasting onto existing objects and blurring paste edges both reduced small-object AP (Kisantal et al.). Ultralytics `copy_paste` is a silent no-op for box-only labels. Box-only data needs masks (e.g. SAM prompted with the existing boxes) or a box-rectangle paste.

### Cited Findings
**Simple Copy-Paste (Ghiasi et al., CVPR 2021)**
- COCO: 49.1 mask AP / 57.3 box AP, +0.6 mask AP and +1.5 box AP over the previous state of the art; LVIS rare categories +3.6 mask AP over the 2020 challenge winner — [arXiv 2012.07177](https://arxiv.org/abs/2012.07177)
- Data efficiency: at 10% of COCO, copy-paste gives +6.9 box AP over standard scale jittering (SSJ) and +4.8 box AP over large-scale jittering (LSJ). 75% of COCO with copy-paste + LSJ matches 100% with LSJ alone. (The Figure 1 caption claims about +10 AP at 10%, which the text does not reconcile with these numbers) — [ar5iv 2012.07177](https://ar5iv.labs.arxiv.org/html/2012.07177)
- Copy-paste adds to both SSJ and LSJ, with a bigger boost on top of SSJ. Mixup did not help when combined with LSJ (shown only qualitatively). Most of the LSJ benefit comes from the jitter applied to the main image: LSJ main + SSJ pasted is 49.7 vs 50.0 box AP for LSJ+LSJ, while SSJ main + LSJ pasted is 47.7 — [ar5iv 2012.07177](https://ar5iv.labs.arxiv.org/html/2012.07177)
- Blending: Gaussian-smoothed vs plain paste gave the same 50.0 box / 43.7 mask AP, so blending is "not an important step". Which objects to paste: one random object 49.1, all objects 49.7, a random subset 50.0 box AP — [ar5iv 2012.07177](https://ar5iv.labs.arxiv.org/html/2012.07177)
- Gains by object size (box AP, small/medium/large): Res-50 FPN +0.4/+1.4/+1.8; Eff-B7 FPN +1.0/+1.7/+2.3. The largest per-class gains were on classes with low baseline AP. Pasted regions come from ground-truth masks; pasting without masks was not tested — [ar5iv 2012.07177](https://ar5iv.labs.arxiv.org/html/2012.07177)

**Context matters on small training sets (Dvornik et al., ECCV 2018, VOC)**
- Single-category detectors (VOC07 test, mean AP): standard augmentation 58.0; random copy-paste 56.9 (-1.1, "indeed hurts the performance on average"); context-model placement 62.0 (+4.0). Per class, random placement hurt boat (47.8 -> 41.9) and table (61.0 -> 45.3) but helped bird (48.8 -> 55.1) — [ar5iv 1807.07428](https://ar5iv.labs.arxiv.org/html/1807.07428)
- 5-category ablation: base 48.7, random 48.3, context 57.5 (+8.8). Pasting positives randomly without the original scene context dropped to 33.9. At 50% of the data: base 42.2 vs context 48.8; at 25%: 32.5 vs 38.3. Multi-category detector: 64.6 -> 65.9 (+1.3). Note: the per-class values in the paper's Table 3 do not average exactly to the listed means — [ar5iv 1807.07428](https://ar5iv.labs.arxiv.org/html/1807.07428)
- Blending was chosen at random per instance (Gaussian/linear edge blur, motion blur, or none); Poisson blending was excluded for speed; instances were rescaled by 0.5-1.5 (0.5-2 for single-category) — [ar5iv 1807.07428](https://ar5iv.labs.arxiv.org/html/1807.07428)

**Cut, Paste and Learn (Dwibedi et al., ICCV 2017)**
- Cutting instances and pasting them on backgrounds, combined with real images, improved performance by more than 21% relative on benchmark datasets. Synthetic data + only 10% of the real data beat all real data in the cross-domain setting. Naive pasting creates pixel artifacts; their blending variety teaches the detector to ignore them — [arXiv 1708.01642](https://arxiv.org/abs/1708.01642)

**Small-object copy-paste (Kisantal et al. 2019, Mask R-CNN, COCO; baseline AP_small: detection 0.167, segmentation 0.113)**
- Oversampling images that contain small objects: 2x -> det AP_small 0.173 (+3.6% rel.); 3x -> 0.177 (+6.0%); 4x -> 0.174 (+4.2%). Large-object detection AP fell as the ratio rose (-1.5%, -2.8%, -4.8%) — [ar5iv 1902.07296](https://ar5iv.labs.arxiv.org/html/1902.07296)
- Copy-paste: keeping the original plus the augmented image (p=0.5) gave det AP_small 0.179 (+7.2%) and seg 0.124 (+9.7%). Using ONLY augmented copies HURT (det 0.161, -3.6%). Pasting all small objects 3 times removed the gain entirely (0.167) and lowered overall AP — [ar5iv 1902.07296](https://ar5iv.labs.arxiv.org/html/1902.07296)
- Pasting that overlaps existing objects: det AP_small -3.4% rel. vs the non-overlapping version. Gaussian blur of paste edges: -5.0% (3 px) / -3.4% (5 px). The authors advise avoiding overlap and not blurring. Single runs, no variance — [ar5iv 1902.07296](https://ar5iv.labs.arxiv.org/html/1902.07296)

**Ultralytics behaviour**
- `copy_paste` "Requires polygon labels, so it applies to segment and OBB tasks". In 'flip' mode objects come from the same image, mirrored; in 'mixup' mode they come from another image, and the value also sets the probability that copy-paste runs — [Ultralytics guide](https://docs.ultralytics.com/guides/yolo-data-augmentation/)
- Source: `if len(labels["instances"].segments) == 0 or self.p == 0: return labels`. With box-only labels, copy-paste does nothing and raises no warning. Number pasted = `round(self.p * len(indexes))` — [Ultralytics augment.py](https://raw.githubusercontent.com/ultralytics/ultralytics/main/ultralytics/data/augment.py)
- `cutmix` (box-compatible) pastes a rectangle only where it does not overlap any existing box. A pasted box must keep >= 10% of its area for detection labels — [Ultralytics guide](https://docs.ultralytics.com/guides/yolo-data-augmentation/)

**Box-only alternatives and tooling**
- In-place box-region copy-paste (objects from other frames of the same fixed camera, pasted at their original positions, only where they do not overlap, day/night matched): on Fisheye8K (450-image small set, YOLOv7-E6E, 1280 px), recall 0.5104 -> 0.5234 and mAP50 0.4798 -> 0.4931 at 10x, but 3x and 20x were worse than no augmentation (details in Q3) — [arXiv 2404.11226](https://arxiv.org/html/2404.11226)
- Few-shot copy-paste: a 20-image set expanded to 120 images with 100 copy-paste synthetic images reportedly beat training on a large original dataset; credited to new occlusion relationships. Search summary only — [arXiv 2206.05730](https://arxiv.org/pdf/2206.05730)
- SAM masks: an automotive study found SAM masks on generated objects worked slightly worse at low resolution but caused a large drop at full resolution (suspected distribution mismatch). Search summary only — [arXiv 2504.17076](https://arxiv.org/pdf/2504.17076)
- Albumentations-compatible copy-paste implementation (expects masks, recomputes boxes after occlusion) — [conradry/copy-paste-aug](https://github.com/conradry/copy-paste-aug)
- Generative alternative X-Paste (Stable Diffusion + off-the-shelf segmentation); flawed masks often leave many bad images even after filtering. Search summary only — [Gen-n-Val, arXiv 2506.04676](https://arxiv.org/pdf/2506.04676)
- Copy-Reduce-Paste for small targets (STDA-YOLOv8) reports mAP gains on VisDrone and VOC (not small datasets). Search summary only — [STDA-YOLOv8, PMC12074386](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12074386/)

### Inferences
- The low-data regime is where copy-paste helped most (Ghiasi; Kisantal), which matches this project (150 in-domain photos). But the single-category, small-set result of Dvornik (random placement -1.1 AP, context placement +4.0) is the closest analogue to a 1-class coral detector. Placement realism should therefore be part of the design: paste colonies on reef substrate inside the quadrat area, at plausible scales, not onto other colonies, not floating in water or on the quadrat frame. [ASSUMPTION]
- Pasting onto existing colonies would create the very splits/merges that cause loose localisation; Kisantal's overlap penalty (-3.4%) supports a no-overlap rule (also built into Ultralytics `cutmix`). Edge blurring is unnecessary (Ghiasi) or harmful (Kisantal).
- Box-only route options: (1) SAM/SAM2 prompted with the biologists' boxes -> polygon labels -> Ultralytics `copy_paste` ('mixup' mode for cross-image pastes) trains a segment-format dataset; whether the detect task accepts polygon labels and uses them for copy-paste in 8.4.173 must be checked [VALIDATE]. (2) Offline rectangle paste (as in arXiv 2404.11226) carries the box background with it, a "context patch" that is realistic only on similar substrate. (3) `cutmix` > 0 is the zero-code box-compatible option, but it pastes random rectangles, not colonies.
- Sources of pasted colonies and backgrounds must come only from training photos (never det_val, det_test or other held-out photos); a pasted colony must not appear in two splits. [project rule]
- Mask quality matters: a bad SAM mask pastes a piece of substrate as "coral" and adds label noise. A small visual audit of the masks is warranted. [ASSUMPTION]

### Gaps
- No paper found that ablates SAM-box-prompted copy-paste for box-only detection on a small single-class dataset with recall reported.
- Context-aware placement results are from VOC with a learned context model; no benthic/quadrat placement study was found.
- Not verified whether Ultralytics' detect task uses polygon labels for copy-paste (or only the segment/OBB tasks).

## Q3. Offline multiplication (N different copies per photo) vs online augmentation and oversampling; training longer with stronger augmentation

### Takeaway
No controlled detection study was found that compares offline-augmented copies with online augmentation at a matched number of training samples. The closest evidence: (a) offline multiplication of a 450-image set was non-monotonic, with 3x and 20x worse than no multiplication, 10x slightly better, and precision falling steadily as the multiplier rose; (b) replacing originals with augmented copies hurt, while original + augmented helped (Kisantal); (c) several different augmented samples of the same image in one batch help at a fixed number of updates (classification, Fort et al.). Copy-paste gains grow with longer schedules, and LSJ + copy-paste was trained 6x longer than the baseline.

### Cited Findings
- Fisheye8K small set (450 images, YOLOv7-E6E, COCO weights, 1280 px; box-region in-place copy-paste; online augmentation and epochs not reported): P / R / mAP50 / mAP50-95 = no aug 0.8132 / 0.5104 / 0.4798 / 0.290; 3x 0.8028 / 0.4806 / 0.4651 / 0.3054; 10x 0.7551 / 0.5234 / 0.4931 / 0.2966; 20x 0.7037 / 0.4672 / 0.4339 / 0.2713. Precision falls steadily with the multiplier; 20x is the worst on every metric — [arXiv 2404.11226](https://arxiv.org/html/2404.11226)
- UA-DETRAC small set (7,140 images): blurred 3x vs 10x nearly tied (mAP50 0.7141 vs 0.7149); 20x declined to 0.6113. The baseline comparison is confounded by a change of validation set — [arXiv 2404.11226](https://arxiv.org/html/2404.11226)
- Replacing originals with augmented copies only: det AP_small 0.161 (-3.6%); augmented copies oversampled 2x: 0.168 (+0.6%); originals + augmented (p=0.5): 0.179 (+7.2%) — [Kisantal et al., ar5iv 1902.07296](https://ar5iv.labs.arxiv.org/html/1902.07296)
- Drawing multiple augmentation samples per image in a batch consistently improved test accuracy for deep ResNets, even when different multiplicities performed the same number of parameter updates; NFNet-F5 reached 86.8% ImageNet top-1 without extra data (classification, not detection) — [Fort et al. 2021, arXiv 2105.13343](https://arxiv.org/abs/2105.13343)
- Training length: copy-paste helps at 2x and 3x schedules and its gain grows with longer training (shown only qualitatively). LSJ + copy-paste models were trained 576 epochs vs 96 for SSJ — [Simple Copy-Paste, ar5iv 2012.07177](https://ar5iv.labs.arxiv.org/html/2012.07177)
- Zoph's learned policy raised training loss and lowered weight L2 norm, which the authors read as regularisation (models trained 150 epochs; no longer-schedule experiment) — [Zoph et al.](https://ar5iv.labs.arxiv.org/html/1906.11172)
- Offline augmentation is typical for expensive generators (GAN/diffusion: build an extended dataset first); no detection study at a matched sample count was found. Search summary only — [search results incl. arXiv 2007.09271](https://arxiv.org/html/2007.09271v2); anecdote (no controls): [fast.ai forum](https://forums.fast.ai/t/offline-augmentation-vs-online-augmentation-significant-difference-in-performance/104212)

### Inferences
- Ultralytics already draws a new random transform for every image each time it is loaded. Offline copies made with the SAME transform families (HSV, flip, scale, translate) are close to equivalent to the current x3 oversampling. They mainly lengthen the epoch, which changes how `patience=20`, `close_mosaic=10` and the LR schedule map onto the number of updates. They should not be expected to add much. [ASSUMPTION; consistent with Fort et al. that multiplicity helps mainly through more distinct samples per update]
- Offline multiplication adds information only through transforms the online pipeline cannot do: exact rot90/rot270; copy-paste of masked colonies onto other in-domain training backgrounds (new colony/background/neighbour combinations); physically motivated colour/turbidity changes; native-resolution tiles (Q4). This is how to honour "make each copy different" without merely duplicating. [Inference]
- Keep the originals in the training set (Kisantal: augmented-only hurt). Do not push multiplicity very high without checking validation (Fisheye8K: 20x worst, precision eroded). A comparison at a matched number of gradient updates (e.g. same total images seen) is needed to separate "more distinct data" from "more training". [Inference]
- With stronger augmentation, early stopping at patience 20 may stop before the regularised model catches up (training loss is higher under strong augmentation; Zoph, Ghiasi). If an arm adds strong augmentation, give it a longer epoch budget or patience, and compare at matched updates. [ASSUMPTION; VALIDATE]

### Gaps
- No detection paper found with a matched-sample comparison of offline copies vs online augmentation vs plain oversampling.
- The Fisheye8K/UA-DETRAC study reports single runs and does not state whether YOLOv7's own online augmentation was on.
- No source found on the "more epochs + stronger augmentation" interaction specifically for YOLOv8 on hundreds of images.

## Q4. Augmentations for small objects and crowded scenes (tiling, scale-aware, mosaic variants) and anything that targets low-confidence true positives

### Takeaway
The strongest evidence for small objects is training and inference on slices/tiles. SAHI reports +6.8/+5.1/+5.3 AP from slicing at inference alone and +12.7/+13.4/+14.5 AP cumulatively when slicing-aided fine-tuning is added (VisDrone, xView). Oversampling images with small objects (+6.0% AP_small at 3x) and pasting small objects (+7.2%) help small objects at a small cost on large ones. Feedback-driven scale training (DST/Stitcher, +2% AP on COCO) adapts the data to the model's weak scales. No augmentation study was found that targets confidence calibration or recall at a fixed threshold directly.

### Cited Findings
- SAHI: slicing-aided hyper inference alone +6.8% (FCOS), +5.1% (VFNet), +5.3% (TOOD) AP; with slicing-aided fine-tuning, cumulative +12.7%, +13.4%, +14.5% AP on VisDrone and xView (aerial, many tiny objects) — [Akyon et al. 2022, arXiv 2202.06934](https://arxiv.org/abs/2202.06934)
- Oversampling images with small objects 3x: det AP_small +6.0% rel., large-object AP -2.8%. Copy-pasting multiple different small objects 3-4 times: det AP_small 0.178-0.179 (+6.6 to +7.2%); large-object det AP -1.5% — [Kisantal et al.](https://ar5iv.labs.arxiv.org/html/1902.07296)
- Learned policies raise AP_S strongly in small-data regimes (e.g. 4.3 -> 7.1 at 9k images) and help AP75 more than AP50 — [Zoph et al.](https://ar5iv.labs.arxiv.org/html/1906.11172)
- Dynamic Scale Training (the published name of the "Stitcher" code) uses feedback from the optimisation process to guide data preparation for scale variation: 2%+ AP on COCO, no inference overhead, fast convergence — [arXiv 2004.12432](https://arxiv.org/abs/2004.12432)
- Select-Mosaic (fine-grained region selection for dense small-object aerial scenes) vs standard Mosaic on YOLOv5: +2.17% AP50 on AI-TOD, +0.37% on VisDrone2019 (mAP 18.06 -> 18.32). Precision and recall moved in opposite directions across settings. Search summary only; the abstract gives no numbers — [arXiv 2406.05412](https://arxiv.org/abs/2406.05412)
- Mosaic is reported to raise the share of small targets in training (floating-debris YOLOv5 study). Search summary only — [PMC8465247](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8465247/)
- Copy-paste box AP gains are smallest for small objects (+0.4 to +1.0) and largest for large objects (+1.8 to +2.3) on COCO — [Simple Copy-Paste, ar5iv](https://ar5iv.labs.arxiv.org/html/2012.07177)

### Inferences
- In this project the images are already trained at 1,280 px and the misses are mostly low-confidence detections, not tiny invisible objects, so tiling is a candidate mainly for the small-colony recall gap. A tile-training arm (offline crops of the 150 in-domain photos at native resolution, e.g. 2x2 overlapping tiles, upscaled to 1,280) is the training-side analogue of SAHI's fine-tuning. If tiles are used in training, inference must match (SAHI is already installed: sahi 0.12.8) or the model sees a scale it is never tested on. [Inference; VALIDATE on det_val]
- Copy-paste is weakest on small objects at COCO scale, so for small colonies, oversampling small-colony-rich photos (Kisantal) or tiling is better supported than generic copy-paste. Pasting small colonies specifically (Kisantal-style, several different objects 1-3 times, no overlap) is the targeted variant.
- Low-confidence true positives (~80% of misses): augmentation can raise confidence on in-domain colonies only by showing more in-domain positive instances per update, in more contexts (copy-paste on in-domain backgrounds, rot90 views, tiles). Augmentations that make training images look unlike test images (mixup ghosting, heavy shear) may lower confidence on clean test images; `close_mosaic` exists to re-align the final epochs with the test distribution (YOLOX). Because the decision threshold is chosen at max-F1, any comparison should report recall at the frozen threshold AND the full PR curve. [Inference]
- Ultralytics mosaic at 1,280 px: whether its output down-scales colonies relative to full-frame inference depends on the mosaic + RandomPerspective border logic (2s canvas cropped to s). This should be checked in code before claiming mosaic shrinks small colonies. [VALIDATE]

### Gaps
- No Mosaic-9 effect sizes were retrieved.
- The DST/Stitcher mechanism (loss-ratio feedback triggering collage batches) and its AP_small numbers were not confirmed from the abstract page.
- "The Power of Tiling for Small Object Detection" (Unel et al. 2019) was not retrieved.
- No augmentation paper found that measures recall at a fixed confidence threshold or confidence calibration as the outcome.

## Q5. Underwater / marine detection papers (fish, coral, sea urchin, benthic, URPC, Brackish, DUO) that ablate classic augmentation or copy-paste

### Takeaway
Underwater evidence is thin and mostly weak. One YOLOv12 paper ablates flip, blur, HSV and random erasing cumulatively on Brackish (89.3 -> 98.3 mAP50, no recall, single run, highly redundant video frames). One fish copy-paste paper (PSADA, YOLOv10, DeepFish masks) roughly doubled the fish found on a 50-frame out-of-domain test set, but had no standard copy-paste or mosaic baseline. Coral papers hold augmentation fixed (mosaic + mixup) and ablate architecture. No coral paper ablating classic augmentations was found.

### Cited Findings
- Brackish (14,518 frames, 25,613 boxes, 6 classes; YOLOv12 variant, <= 100 epochs, early stop at 10): cumulative mAP50 / mAP50-95 — none 89.3 / 65.2; + horizontal flip 91.7 / 68.5; + controlled blurring 93.2 / 70.8; + HSV 95.1 / 72.9; + random erasing 98.3 / 74.1. No component hurt; rotation, mosaic and mixup were not tested; precision/recall not reported; the text says random erasing adds 1.1 points, the table shows +3.2 — [arXiv 2506.23505](https://arxiv.org/html/2506.23505)
- PSADA (pseudo-simulated-annealing copy-paste for dense fish): fish cut with DeepFish segmentation masks; groups of pasted fish around Poisson(lambda=3) centres; YOLOv10 at 640 px; trained on DeepFish + 500 augmented images. On 50 Florida Keys live-stream frames the baseline found under a quarter of the ground-truth fish, PSADA nearly half. Higher IoU distribution. Still fails in the most crowded areas. Weaknesses: different epochs (50 vs 28), no comparison with standard copy-paste/mosaic, internal inconsistency on whether annealing is used — [arXiv 2604.21198](https://arxiv.org/html/2604.21198)
- Coral-YOLO (Sensors 2025): 50.3% AP on its CR-Mix dataset (+1.8 over YOLOv12-m), largest gains on small objects; an augmentation control concluded the gains come from the architecture, not the augmentation pipeline. Search summary only — [Coral-YOLO, Sensors 25(23):7284](https://doi.org/10.3390/s25237284)
- Coral morphology detection with YOLOv12 (Scientific Reports 2026): geometric + photometric + Mosaic + MixUp, held fixed across ablations (no augmentation ablation). Search summary only — [Nature Sci Rep](https://www.nature.com/articles/s41598-026-42591-z)
- Automatic coral detection with YOLOv5: 400 original images expanded to 580 by augmentation (small-data coral study; no augmentation ablation seen). Search summary only — [arXiv 2405.14879](https://arxiv.org/pdf/2405.14879)
- Lightweight YOLOv5 for marine organisms on URPC used mosaic to offset class imbalance. Search summary only — [Frontiers in Marine Science 2023](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2023.1219155/full)
- Dynamic YOLO on DUO uses cached mosaic + MixUp as strong augmentation. Search summary only — [Artificial Intelligence Review 2024](https://link.springer.com/article/10.1007/s10462-024-10788-1)
- SCoralDet (soft coral, YOLO, Ecological Informatics 2024) was found but not opened — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S1574954124004795)

### Inferences
- The Brackish result supports photometric (HSV, blur) and flip augmentation underwater. Its absolute numbers are not transferable: video frames are near-duplicates, so validation is probably close to training, and no seeds were reported. [Inference]
- PSADA is the only underwater copy-paste evidence and points the same way as the general literature: dense, grouped pastes help recall in crowded scenes, but realism (crowding level, species/appearance) limits it. It used masks, not boxes. [Inference]
- The coral literature does not answer "which classic augmentation raises coral recall". A pre-registered ablation on det_val (>= 3 seeds) would be a contribution rather than a replication. [Inference]

### Gaps
- No coral, sea-urchin or benthic-quadrat paper found that ablates mosaic, mixup, copy-paste, rotation or scale range with recall reported.
- URPC/DUO augmentation ablations (e.g. RoIMix) were not retrieved in this pass.
- Coral-YOLO's augmentation-control numbers were not opened at the source.
