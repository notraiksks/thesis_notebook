# Generative and synthetic data augmentation for object detection with very few labelled images (coral detector context)

Scope: diffusion, GAN, layout-to-image, inpainting/copy-paste, and rendered or procedural synthetic scenes used to train detectors, with measured effects on mAP/recall. Our case for comparison: YOLOv8m at 1,280 px, one class `coral`, COCO-pretrained, 150 in-domain CoralNet photos (crowded: mean 22, max 81 colonies, touching, irregular), recall ~0.65 at max-F1, most misses are low-confidence detections. A downstream colour-based health classifier means synthetic pixels must not be reused to teach coral appearance.

Evidence-quality legend used below: [STRONG] peer-reviewed, controlled ablation with real baseline; [MEDIUM] peer-reviewed or well-run preprint but narrow or figure-only numbers; [WEAK] no ablation, no seeds, inconsistent numbers, or only abstract or third-party numbers seen.

---

## Q1. Diffusion-based detection data generation (DiffusionEngine, GeoDiffusion, DetDiffusion, X-Paste, InstaGen, ODGEN, Gen2Det, DA-Fusion, ControlNet/layout/box-conditioned, inpainting): gains in low-data regimes and failure cases

### Takeaway
Purpose-built diffusion pipelines report +0.5 to +3 box AP on COCO/LVIS-scale benchmarks and larger gains (several to ~25 AP points absolute) when the real set is tiny (~200 images). The closest analogue to our data, a crowded underwater benthic set with up to 79 objects per image, gained only about +2.5 mAP@.50:.95 even with the best method. Generic layout-to-image models (ControlNet, GLIGEN, ReCo, GeoDiffusion) made that dataset worse. Most failures come from label misalignment in crowded or overlapping scenes and from domain mismatch.

### Cited Findings

**Effect-size table (as reported; "abs" = absolute AP points)**

| Method (venue) | Setting / real data | Detector | Reported gain | Evidence |
|---|---|---|---|---|
| ODGEN (NeurIPS 2024) | RF7 "Underwater" subset of Roboflow-100: 200 real + 5,000 synthetic, up to 79 objects/image | YOLOv5s / YOLOv7 | mAP@.50:.95 16.7 -> 19.2 / 19.4 -> 22.0 (abs +2.5 / +2.6) | [STRONG] |
| ODGEN | RF7 "Aquarium": 200 real + 5,000 synthetic, up to 56 objects/image | YOLOv5s / YOLOv7 | 30.0 -> 32.2 / 29.6 -> 38.5 | [STRONG] |
| ODGEN | RF7 "Cotton", 200 real | YOLOv5s | 16.7 -> 42.0 (abs +25.3, the "up to 25.3%" headline) | [STRONG] |
| ODGEN | Full COCO, 80k real + 20k synthetic | YOLOv5s / YOLOv7 | 32.6 -> 33.1 / 45.4 -> 45.9 (~+0.5) | [STRONG] |
| Gen2Det (arXiv 2023) | LVIS / low-data COCO / full COCO | Mask R-CNN (LVIS) | +2.13 / +2.27 / +0.45 box AP | [MEDIUM] |
| X-Paste (ICML 2023) | LVIS, Swin-L CenterNet2 | CenterNet2 | +2.6 box AP all classes; +6.8 box AP rare (long-tail) classes | [MEDIUM] |
| InstaGen (CVPR 2024) | open-vocab / data-sparse | various | +4.5 AP open-vocab; +1.2 to +5.2 AP data-sparse | [MEDIUM] (abstract only) |
| DiffusionEngine (arXiv 2023) | COCO / VOC / Clipart | DINO R50 | +3.1 / +7.6 / +11.5 mAP | [WEAK] (snippet-level, tables not checked) |
| Fang et al. (WACV 2024) | COCO 5/10/30-shot; full VOC | not checked | +18.0% / +15.6% / +15.9% mAP; +2.9% full VOC; +12.4% average on downstream sets (abs vs relative unclear) | [MEDIUM] |
| GeoDiffusion (ICLR 2024) | nuImages (60k train) | not checked | +1.4 mAP over real-only; rare classes +2.8 to +3.6 (third-party summary, not verified in paper) | [WEAK] |
| Trabucco, Wani, Pikus, Sharma (arXiv 2025) | 20 classes, 32-512 real examples, 3 seeds; SDXL + canny ControlNet; OWLv2 labels | YOLOv8 | +34% average relative mAP, up to +177%; +84% mAP50 at 32 examples/class | [MEDIUM] (preprint, relative gains on low baselines) |
| DA-Fusion (ICLR 2024) | few-shot classification (not detection) | classifier | up to +10 percentage points accuracy over standard augmentation | [MEDIUM] |

**ODGEN details (most relevant study)**
- RF7 = seven Roboflow-100 subsets including "Aquarium" (fish, jellyfish, penguin, puffin, shark, starfish, stingray) and "Underwater" (echinus, holothurian, scallop, starfish, waterweeds). Each uses its first 200 training images + 5,000 synthetic images — [ODGEN arXiv HTML v2](https://arxiv.org/html/2405.15199v2)
- On RF7 "Underwater" (YOLOv5s / YOLOv7, mAP@.50:.95) every competing generator scored below the real-only baseline: baseline 16.7/19.4; ReCo 13.7/15.8; GLIGEN 14.9/18.5; ControlNet 15.5/17.8; GeoDiffusion 13.8/17.2; ODGEN 19.2/22.0 — [ODGEN arXiv HTML v2](https://arxiv.org/html/2405.15199v2)
- Generic generators also fell below baseline on "Aquarium" with YOLOv5s (baseline 30.0; ReCo 23.8, GLIGEN 24.1, ControlNet 18.2, GeoDiffusion 21.6; ODGEN 32.2) — [ODGEN arXiv HTML v2](https://arxiv.org/html/2405.15199v2)
- The "up to 25.3%" headline is an absolute gain on Cotton with YOLOv5s (16.7 -> 42.0), not a relative one. A third-party review calls it mAP@0.5, which conflicts with the paper's mAP@.50:.95 — [ODGEN arXiv HTML v2](https://arxiv.org/html/2405.15199v2); [ODGEN search summary / Moonlight review](https://www.themoonlight.io/review/odgen-domain-specific-object-detection-data-generation-with-diffusion-models)
- Label-consistency machinery:
  - Object-wise conditioning: a separate CLIP text embedding and a synthesised image patch at each box location, to reduce occlusion merging and concept bleeding.
  - Foreground re-weighting (gamma = 25 for RF7). Setting gamma too high blurs backgrounds.
  - A ResNet50 "corrupted label" filter that removes pseudo-boxes containing no generated object (>99% classifier accuracy). It adds 0.6 to 1.5 mAP@.50:.95.
  — [ODGEN arXiv HTML v2](https://arxiv.org/html/2405.15199v2)
- Failure modes named: concept bleeding, merged occlusions, missing objects. Generating one category per image hurts. Synthetic-only training stays well below real (COCO: synthetic-only 9.7/14.2 vs real-only 15.8/26.3 mAP@.50:.95) — [ODGEN arXiv HTML v2](https://arxiv.org/html/2405.15199v2)
- ODGEN sets the conditioning capacity N to the maximum objects per image: 79 for Underwater, 56 for Aquarium, 93 for COCO. Crowded scenes can be represented but are expensive — [ODGEN arXiv HTML v2](https://arxiv.org/html/2405.15199v2)

**Other diffusion pipelines**
- Gen2Det generates whole scenes with grounded inpainting and uses image-level filtering, instance-level filtering and a training recipe that accounts for generation imperfections. Gains shrink from low-data COCO (+2.27 box AP) to full COCO (+0.45) — [Gen2Det arXiv abs](https://arxiv.org/abs/2312.04566)
- X-Paste generates object instances with Stable Diffusion (or crawls them), filters them with CLIP, and copy-pastes them onto real images. Most of the gain is on rare classes (+6.8 box AP vs +2.6 overall). Code is at yoctta/XPaste — [X-Paste search summary / ICML 2023](https://icml.cc/virtual/2023/poster/24134); [Microsoft Research page](https://www.microsoft.com/en-us/research/?p=946128)
- InstaGen adds a grounding head to a pretrained diffusion model, supervised by an off-the-shelf detector, with self-training for novel categories. Its boxes come from a detector, so any label errors are inherited from that detector — [InstaGen arXiv abs](https://arxiv.org/abs/2402.05937)
- DiffusionEngine pairs frozen Stable Diffusion v2 with a Detection-Adapter trained on COCO and released the COCO-DE/VOC-DE generated datasets. Numbers here come from search snippets, not the tables — [DiffusionEngine arXiv](https://arxiv.org/pdf/2309.03893); [project page](https://mettyz.github.io/DiffusionEngine)
- DetDiffusion (CVPR 2024) adds a perception-aware loss and perception-aware attributes. The only numbers I found are a supplementary ablation (full model 31.2 mAP / 40.2 AP50); no real-only vs augmented headline was retrieved — [DetDiffusion CVPR 2024 supplemental](https://openaccess.thecvf.com/content/CVPR2024/supplemental/Wang_DetDiffusion_Synergizing_Generative_CVPR_2024_supplemental.pdf); [arXiv 2403.13304](https://arxiv.org/abs/2403.13304)
- Fang et al. (WACV 2024) use controllable diffusion with box layouts plus category-calibrated CLIP scoring to filter samples — [WACV 2024 open access page](https://openaccess.thecvf.com/content/WACV2024/html/Fang_Data_Augmentation_for_Object_Detection_via_Controllable_Diffusion_Models_WACV_2024_paper.html)
- Lin et al. (CVPRW 2023, few-shot detection) generate novel-class instances with Stable Diffusion and copy-paste them into training images. About 20 synthetic images per class worked best in their ablations, and prompt format mattered — [Lin et al. arXiv 2303.13221](https://arxiv.org/pdf/2303.13221)
- Trabucco et al. 2025:
  - Prompt conditioning beats layout conditioning when only a few donor images exist. Layout conditioning wins as donors increase.
  - Performance improved up to a 10:1 synthetic:real ratio, with no diminishing returns reported.
  - The zero-shot labeller (OWLv2, 0.1 threshold) is named as the bottleneck. Exact mAP values appear only in figures; one detector (YOLOv8) and three seeds.
  — [arXiv 2507.02217](https://arxiv.org/html/2507.02217v1)
- DA-Fusion adapts the diffusion model with textual inversion (learned pseudo-tokens) to concepts it was not trained on, including a real-world weed-recognition task (leafy spurge). It is a classification method, not detection — [DA-Fusion arXiv](https://arxiv.org/html/2302.07944v3); [code](https://github.com/AIC-Teleflex/da-fusion)

**Failure cases in low-data and crowded settings**
- Paiano et al. (GLIGEN layout-to-image, OzFish underwater fish):
  - The generator struggles with small targets (boxes under 0.2% of image area were excluded) and with overlapping targets.
  - FID did not track detection mAP.
  - Copy-paste beat both image- and text-grounded generation.
  — [Paiano et al. arXiv 2402.06784](https://arxiv.org/html/2402.06784v1)
- Agriculture (D4, vineyard shoots, ControlNet): reports up to 28.65% mAP improvement for boxes (abs vs relative unclear in the abstract). A search summary also said low-quality generated images degraded results; I could not confirm that claim from the abstract — [D4 arXiv abs](https://arxiv.org/abs/2409.04060); [alphaxiv overview](https://www.alphaxiv.org/overview/2409.04060)

### Inferences
- Our photos (crowded, touching, irregular colonies, many instances) are structurally closest to ODGEN's "Underwater" and "Aquarium" subsets. There, off-the-shelf layout-to-image generation (ControlNet/GLIGEN/GeoDiffusion) reduced mAP. Only a purpose-built, filtered pipeline gave about +2.5 mAP@.50:.95 from 200 real + 5,000 synthetic images. A realistic expectation for us is a gain of a few AP points at best, and a loss if a generic generator is used.
- Large "%" headlines (+25.3, +28.65%, +34%, +177%, +84%) come from very low baselines or relative percentages. They should not be read as typical gains for a COCO-pretrained YOLOv8m that already reaches ~0.65 recall.
- Almost every pipeline that works adds a filtering stage (CLIP, ResNet "corrupted label" classifier, precision-recall filter). Without filtering, synthetic labels are noisy.

### Gaps
- No paper reports a diffusion pipeline on coral colony detection with a real-only ablation.
- Recall is rarely reported; almost all papers report mAP only.
- DiffusionEngine, GeoDiffusion and DetDiffusion headline numbers were not verified against their tables (snippet or third-party only).
- Whether Fang et al.'s +15.6 to +18.0% are absolute or relative AP was not confirmed (PDF blocked, HTTP 403).

---

## Q2. GAN-based augmentation for detection, including underwater (fish, coral, benthic), and evidence quality

### Takeaway
The GAN-for-underwater-detection literature found here is weak. The studies either have no real-only ablation, give no account of how GAN images received boxes, or report numbers that cannot be retrieved. Unconditional GANs (DCGAN, StyleGAN2/3) generate images without matching boxes, so they need a separate labelling step. For detection they are inferior in principle to box-conditioned diffusion or copy-paste.

### Cited Findings
- **Crown-of-thorns starfish, DCGAN + YOLOv6 (Frontiers in Marine Science 2025):**
  - Data: 2,437 real CSIRO images + 13,000 DCGAN images (WGAN-GP loss).
  - The paper does not say how synthetic images got boxes, and reports no ablation (no real-only vs real+GAN vs classic augmentation).
  - Inception Score is inconsistent (1152.07 vs 3.82); no seeds or significance tests.
  - Final hybrid models: YOLOv6 recall 0.903, mAP@50 0.938; Faster R-CNN recall 0.917.
  - Authors' stated limitation: possible overfitting to DCGAN artifacts; not tested at new reef locations.
  — [Jyothimurugan, Pavithra, Roselind 2025, Frontiers in Marine Science](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2025.1658205/full)
- **Deep-water coral *Desmophyllum pertusum*, StyleGAN2 + YOLOv4:**
  - Public dataset: 409 original ROV frames (720x576) + 2,266 labelled StyleGAN2 images (512x512), with two YOLOv4 models trained with and without the synthetic images.
  - The record does not say how the synthetic images were labelled, and gives no metrics.
  - The linked GigaScience paper ("A methodology to detect deepwater corals using Generative Adversarial Networks") is listed as a submitted manuscript; I could not confirm publication or numbers.
  — [SND/researchdata.se dataset 2022-98-1](https://researchdata.se/en/catalogue/dataset/2022-98-1); [SND record](https://snd.se/en/catalogue/dataset/2022-98-1)
- The method comes from a 2021 Gothenburg/Chalmers master's thesis (Al-Khateeb and Bodlak): StyleGAN2 + DiffAugment, then YOLOv4 — [GUPEA thesis record "Ocean Exploration with Artificial Intelligence"](https://gupea.ub.gu.se/handle/2077/69094)
- A 2026 E3S conference paper generates coral images with StyleGAN3 for coral segmentation (hard coral, soft coral, sponge, background) and filters low-quality samples with a segmentation model. The full text was blocked (HTTP 403), so I could not check for an ablation or numbers — [E3S Conf. 2026 (search result)](https://www.e3s-conferences.org/articles/e3sconf/pdf/2026/29/e3sconf_emer2026_01001.pdf)
- A 2019 IJCNN paper used a conditional GAN to translate reflectance into fluorescence images to improve coral classification. This is image translation, not detection augmentation. The claim comes from a search summary only, and I did not confirm that this link is the same paper — [Murdoch research portal](https://researchportal.murdoch.edu.au/esploro/outputs/conferencePaper/Coral-classification-using-DenseNet-and-Cross-modality/991005541053107891)
- Syn2Real (side-scan sonar mines) compared DCGAN with DDPM/DDIM diffusion for synthetic underwater targets. It is sonar, not optical coral — [arXiv 2410.12953](https://arxiv.org/html/2410.12953v1)

### Inferences
- No GAN study found gives a controlled effect size for underwater or coral detection. GAN evidence should be cited only as "has been tried", not as "improves detection".
- Training a StyleGAN on 150 photos is itself a low-data problem (DiffAugment exists for this reason). Unconditional samples also need boxes from somewhere, either a detector (self-training risk) or manual work. Pretrained diffusion models avoid the first problem, and box-conditioning avoids the second.

### Gaps
- Exact YOLOv4 results with and without StyleGAN2 images for *D. pertusum* could not be retrieved (manuscript status unclear).
- No study found compares GAN and diffusion augmentation head to head for optical underwater detection.

---

## Q3. Synthetic rendered scenes, 3D reef models, procedural generation; sim-to-real gaps

### Takeaway
Rendered benthic scenes (Blender/Infinigen, game engines) give free, exact boxes. Detectors trained only on them still trail real-label training by roughly 9 to 34 AP50 points unless domain adaptation is used. Used as augmentation, they help mostly when labelled real images are scarce: in one benthic study, gains appeared only below about 200 labelled real images. No study found renders hard-coral colonies for detection; this would require 3D coral morphology assets.

### Cited Findings
- **Doig, Pizarro, Williams 2025 (Frontiers in Marine Science), sea urchin, Blender 3.6 + Infinigen benthic scenes:**
  - Simulated AUV camera, lighting, lens distortion, noise, motion blur, and randomised water absorption/scattering.
  - 2,406 synthetic training images with 23,248 automatic boxes; Faster R-CNN R50-FPN.
  - AP50, UDD / IMOS AUV:
    - synthetic-only, weak augmentation: 16.0 / 55.3
    - synthetic-only, strong augmentation + EMA: 53.0 / 83.0
    - synthetic + unlabelled real, Mean Teacher: 75.0 / 84.3
    - real-labelled oracle: 86.9 / 92.3
  - As augmentation of labelled real data: helped on UDD; on IMOS AUV it helped only when fewer than about 200 labelled real images were available (3 runs, figure-only values).
  — [Doig et al. 2025](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2025.1581778/full)
- **Oyster detection, Blender + Stable Diffusion/ControlNet (Lin et al., arXiv 2409.07003, no venue listed):**
  - Pipeline: 10 scanned oysters, Blender depth/mask renders, SD+ControlNet with 4 real reference images. 4,000 synthetic images; training used 30% of 2,025 real images.
  - YOLOv10-L: mAP50 0.657 vs 0.638 real-only, but mAP50-95 0.430 vs 0.478. Every model size showed higher mAP50 and lower mAP50-95; the authors attribute this to synthetic noise.
  — [arXiv 2409.07003v3](https://arxiv.org/html/2409.07003v3)
- OysterNet rendered 4,800 Blender images of oysters on the seabed and made them more realistic with CUT image translation; validated on about 29,925 hand-labelled real images — [OysterNet arXiv 2209.08176](https://arxiv.org/pdf/2209.08176)
- Mai et al. 2025 (Frontiers in Robotics and AI) trained DeepLabV3+ on two rendered marine-growth datasets (>1,000 images each). Results were highly accurate on synthetic test images but mixed on real images — [Frontiers in Robotics and AI 2024.1459570](https://www.frontiersin.org/articles/10.3389/frobt.2024.1459570/full); [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11751705/)
- **Beery et al. 2020 (WACV), camera traps:**
  - Real segmented deer pasted onto empty real backgrounds, plus game-engine renders.
  - Synthetic data "considerably" reduced error on rare classes; accuracy rose with more simulated data; high variation in simulation helped.
  - A 2021 follow-up (Lanzini and Beery) found synthetic samples are still perceived as semantically distant from real ones.
  — [Beery et al. arXiv 1904.05916](https://arxiv.org/pdf/1904.05916); [Microsoft Research page](https://www.microsoft.com/en-us/research/publication/synthetic-examples-improve-generalization-for-rare-classes/)
- A YOLOv8 reef-fish detector trained on about 10 DALL-E/Stable Diffusion object images composited onto object-free backgrounds reached F1 = 0.6 on real coral-reef images, without seeing a real image of the target (ROSUS 2024, Slovenia) — [Dominguez, ROSUS 2024](https://rosus.feri.um.si/rosus2024/files/Dominguez-Zaznavanje.pdf)

### Inferences
- The "helps only below ~200 labelled real images" result (Doig et al.) is the closest quantitative hint for our regime of 150 in-domain photos. It is one study, one species, figure-only, so it is weak.
- Procedural or rendered hard coral would need 3D colony models covering many growth forms and touching colonies, plus water-colour matching to CoralNet's blue-green cast. This is a large engineering effort with an unknown sim-to-real gap.
- The oyster result (mAP50 up, mAP50-95 down) warns that synthetic data can improve loose detection while making boxes less precise. This matters if box quality feeds Stage 2 crops.

### Gaps
- No rendered or procedural hard-coral detection study was found.
- No rendering-time costs were reported (Doig et al. omit them).

---

## Q4. Comparative evidence: generative vs classic augmentation vs more real labels; synthetic:real exchange rate; diminishing returns; effect on recall

### Takeaway
Real images, even retrieved or copy-pasted real pixels, beat generated pixels wherever both were compared. Exchange rates range from about 6 generated images per real image (cars, in-vocabulary) to "not equivalent at all" (synthetic-only far below real). For COCO-pretrained YOLO models, adding diffusion images changes mAP50 by only about ±1 to 2 points with no clear trend. Gains shrink as real data grows. I found no paper that isolates an effect on recall.

### Cited Findings
- **Paiano et al. 2024 (GLIGEN, Faster R-CNN):**
  - NuImages cars: 300 real + 9,000 filtered generated matched 4,500 real; 300 real + 750 filtered generated beat 1,500 real; 9,000 generated alone matched about 1,500 real (about 6 generated images per real image).
  - OzFish: 300 real + 9,000 generated approached a COCO-pretrained reference fine-tuned on all 1,500 real images. Copy-paste using DeepFish masks was the best method; text-grounding trailed it by about 0.05 mAP.
  — [arXiv 2402.06784](https://arxiv.org/html/2402.06784v1)
- **Ghiasi et al. 2021 (CVPR), Simple Copy-Paste:** +10 box AP when using only 10% of COCO training data. With large-scale jitter it is up to about 2x more data-efficient than standard augmentation. Random placement without context modelling was enough. It needs instance masks — [Ghiasi et al. CVPR 2021](https://openaccess.thecvf.com/content/CVPR2021/papers/Ghiasi_Simple_Copy-Paste_Is_a_Strong_Data_Augmentation_Method_for_Instance_CVPR_2021_paper.pdf); [ar5iv](https://ar5iv.labs.arxiv.org/html/2012.07177)
- **Geng et al. 2024 (NeurIPS), "The Unmet Promise of Synthetic Training Images":** real images retrieved from the generator's own training set (LAION-2B) matched or beat Stable Diffusion synthetic images on every benchmark tested. The causes are generator artifacts (blur) and distorted class-specific details. Retrieval is proposed as the baseline any synthetic method must beat — [arXiv 2406.05184](https://arxiv.org/abs/2406.05184); [NeurIPS 2024](https://proceedings.neurips.cc/paper_files/paper/2024/hash/0f25eb6e9dc26c933a5d7516abf1eb8c-Abstract.html)
- **Fan et al. 2024 (CVPR), scaling laws of synthetic images:** for supervised classifiers, synthetic images scale worse than real ones, mainly because generators cannot produce certain concepts. Synthetic data helps most when real images are limited, under out-of-distribution evaluation, and when mixed with real data — [CVPR 2024 open access](https://openaccess.thecvf.com/content/CVPR2024/html/Fan_Scaling_Laws_of_Synthetic_Images_for_Model_Training_..._for_CVPR_2024_paper.html); [Google Research](https://research.google/pubs/the-scaling-law-of-synthetic-images-for-model-training-for-now/)
- **Modak and Stein 2024 (arXiv; CVPPA@ECCV submission), weed detection, 2,074 real images:**
  - Setup: Stable Diffusion 1.5 fine-tuned; synthetic images labelled by a YOLOv8x model trained on real images; synthetic share varied from 10% to 200%.
  - COCO-pretrained YOLOv8n, mAP50: 0.872 at 0%, 0.884 at 10%, 0.888 at 50%, 0.873 at 100%, 0.888 at 200%. This is about ±2 points with no clear trend; YOLOv10-N (COCO) fell to 0.808 at 10%.
  - From-scratch YOLOv8n: 0.608 -> 0.801 at 10%. The large gains appear only without pretraining.
  - No seeds or variance reported; synthetic labels not validated; precision and recall not reported. Some classic augmentations (copy-paste, HSV) also lowered mAP50 for YOLOv10-N.
  — [arXiv 2411.18513v2](https://arxiv.org/html/2411.18513v2)
- **SPIE 2024, weed detection, YOLOv8l:** ControlNet-added Stable Diffusion images gave consistent +1.2 to +1.4 mAP@50:95 over real-only training — [SPIE DCS 2024 13035-25](https://spie.org/defense-commercial-sensing/presentation/Weed-Image-Augmentation-by-ControlNet-Added-Stable-Diffusion/13035-25)
- **Diminishing returns as real data grows:**
  - Gen2Det: +2.27 box AP in low-data COCO vs +0.45 on full COCO — [Gen2Det](https://arxiv.org/abs/2312.04566)
  - ODGEN: +2.5 to +25.3 abs on 200-image RF7 sets vs +0.5 on full COCO — [ODGEN](https://arxiv.org/html/2405.15199v2)
  - Doig et al.: synthetic help on IMOS AUV vanished above about 200 labelled real images — [Doig et al. 2025](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2025.1581778/full)
- **Synthetic volume.** Trabucco et al. 2025 report steady improvement up to 10:1 synthetic:real with no saturation — [arXiv 2507.02217](https://arxiv.org/html/2507.02217v1). Modak and Stein found non-monotonic, noisy curves for pretrained models — [arXiv 2411.18513v2](https://arxiv.org/html/2411.18513v2).
- **Rare classes.** X-Paste gains concentrate on rare classes (+6.8 vs +2.6 box AP) — [X-Paste ICML 2023](https://icml.cc/virtual/2023/poster/24134). Beery et al. 2020 likewise found gains mainly for rare classes — [Beery et al.](https://arxiv.org/pdf/1904.05916).

### Inferences
- **Which evidence best predicts our case.** We have one class, which is not rare, and a COCO-pretrained YOLOv8m. Generative augmentation tends to help rare classes and from-scratch training, so the most predictive evidence is the pretrained-model results: small, noisy ±1 to 2 mAP changes (Modak and Stein) and +2.5 AP on crowded underwater scenes with a specialised pipeline (ODGEN).
- **Seeds.** Effects of 1 to 3 AP are close to typical seed-to-seed variation for small validation sets. Testing any generative arm credibly would need ≥3 seeds and image-clustered intervals.
- **Recall.** No study isolates a recall effect. Our misses are mostly low-confidence true colonies. Synthetic images that add more in-domain-looking colonies could raise confidence on such cases, but this is unsupported by direct evidence [ASSUMPTION].
- **Cheaper baselines first.** Copy-paste of real colony pixels and more real boxed photos both have stronger evidence than generated pixels (Paiano, Ghiasi, Geng). The owner's observed trend (recall rose with each +50 real photos) is consistent with this.

### Gaps
- No detection paper reports how many synthetic images equal one real image for a single-class, crowded, out-of-vocabulary object such as coral.
- No recall-specific effect sizes were found.
- No study compared generative augmentation against stronger classic augmentation (e.g., large-scale jitter, copy-paste) on the same small benthic dataset with seeds.

---

## Q5. Marine and coral-specific uses of generative models (coral image synthesis, benthic generation, SD fine-tuned on reef imagery), theses and dissertations

### Takeaway
Coral-specific generative work is sparse and mostly weak: one EAAI 2025 coral detector that includes a diffusion data module but no isolated ablation, a StyleGAN2 deep-water coral dataset with unpublished results, and a StyleGAN3 coral segmentation conference paper. No peer-reviewed study was found that fine-tunes Stable Diffusion on reef imagery and measures a detection gain on hard-coral colonies with a real-only ablation.

### Cited Findings
- **MambaCoral-DiffDet** (Engineering Applications of Artificial Intelligence, vol. 159, 111414, 2025):
  - "Diffusion Model-Driven Data Generation Module" provided as a ComfyUI workflow, on SCoralDet (6 coral taxa, Hainan breeding centre, aquarium-like setting).
  - Augmented set totals 1,204 images, described as an "86% increase" while using "only 18% of the original images".
  - Reports mAP50 0.843 / mAP50-95 0.566 for the full model vs RT-DETR 0.816 / 0.546.
  - The repo shows no ablation isolating the diffusion module, and neither the generator nor the labelling method is named.
  — [GitHub RDXiaoLu/MambaCoral-DiffDet](https://github.com/RDXiaoLu/MambaCoral-DiffDet)
- The *Desmophyllum pertusum* StyleGAN2 + YOLOv4 dataset and 2021 Gothenburg master's thesis (details in Q2) — [SND dataset](https://researchdata.se/en/catalogue/dataset/2022-98-1); [GUPEA thesis](https://gupea.ub.gu.se/handle/2077/69094)
- StyleGAN3 coral image generation for segmentation (E3S Conf. 2026), with segmentation-based filtering of synthetic samples. Unverified beyond the search snippet — [E3S 2026](https://www.e3s-conferences.org/articles/e3sconf/pdf/2026/29/e3sconf_emer2026_01001.pdf)
- Atlantis (CVPR 2024) used Stable Diffusion + a Depth2Underwater ControlNet to synthesise underwater images for depth estimation, showing SD can be conditioned to produce underwater-looking scenes. It is not coral detection — [Atlantis CVPR 2024](https://openaccess.thecvf.com/content/CVPR2024/html/Zhang_Atlantis_Enabling_Underwater_Depth_Estimation_with_Stable_Diffusion_CVPR_2024_paper.html)
- Underwater garbage detection (Research Square preprint): Stable Diffusion 1.5 + LoRA + ControlNet conditioned on YOLO boxes ("bounding-box hint maps") for YOLOv8s training. It is a direct template for box-conditioned generation in YOLO format, but not peer-reviewed — [Research Square rs-10718072](https://www.researchsquare.com/article/rs-10718072)
- FishAI 2.0 used Stable Diffusion 2 to generate marine fish images for few-shot classification — [arXiv 2509.22930](https://arxiv.org/pdf/2509.22930)
- CoralSCOP (CVPR 2024) is a coral segmentation foundation model trained on 41,297 real images with 330,144 masks. It is not generative, but it is relevant as a possible mask source for copy-paste of real colonies — [CoralSCOP CVPR 2024](https://openaccess.thecvf.com/content/CVPR2024/papers/Zheng_CoralSCOP_Segment_any_COral_Image_on_this_Planet_CVPR_2024_paper.pdf)
- The Lin et al. oyster SD+ControlNet pipeline and the Doig et al. Infinigen benthic pipeline (Q3) are the closest benthic templates — [arXiv 2409.07003](https://arxiv.org/html/2409.07003v3); [Doig et al. 2025](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2025.1581778/full)

### Inferences
- A coral generative-augmentation experiment with a clean real-only ablation, seeds and recall reporting would be novel. It also has no tested recipe to copy, which raises risk.
- **Colour risk.** Text-to-image models fine-tuned or prompted for "coral" may render healthy, saturated colours or bleaching cues that are not in the source image. Synthetic pixels should therefore be confined to detector training and never enter Stage 2 health-classifier training or evaluation, given the colour-based downstream classifier [ASSUMPTION based on Geng et al.'s "distorted class-specific details" finding](https://arxiv.org/abs/2406.05184).

### Gaps
- No peer-reviewed SD/LoRA/DreamBooth fine-tune on reef or CoralNet imagery with detection results was found.
- No dissertation was found that evaluates diffusion augmentation for coral detection.
- The GigaScience deep-water coral paper's status and numbers remain unverified.

---

## Q6. Practical cost on a single 24 GB GPU and tooling that outputs YOLO-format boxes; practicality for our case

### Takeaway
Fine-tuning a box-conditioned diffusion model is feasible on one GPU (ODGEN fine-tuned on one V100 with batch 4). Generation costs about 10 to 37 seconds per image, so the 5,000 to 9,000 images used in the literature cost roughly 14 to 90 GPU-hours. Retraining the 1,280 px detector on the enlarged set adds more. Ultralytics' built-in copy_paste does nothing for box-only labels.

### Cited Findings
- **ODGEN compute:**
  - RF7 conditioning trained on one V100, batch 4, 200 epochs; diffusion fine-tuned for 3k iterations; base Stable Diffusion v2.1 (a v1.5 variant gives similar results).
  - Generation about 10 s per image with 6 boxes on a V100 (ControlNet 8 s, InstanceDiffusion 30 s).
  - About 1.23B trainable parameters.
  — [ODGEN arXiv HTML v2](https://arxiv.org/html/2405.15199v2)
- Paiano et al. report about 21 to 37 s per generated image (GLIGEN) on their two servers, and a precision-recall filter that discarded about 56% of generated images at threshold 1 — [arXiv 2402.06784](https://arxiv.org/html/2402.06784v1)
- Trabucco et al. used SDXL + canny ControlNet at 1024 px, 20 sampling steps, CFG 7.5. Boxes came from OWLv2 zero-shot labelling at 0.1 threshold, which they name as the bottleneck. Compute was not reported beyond "minutes rather than weeks" — [arXiv 2507.02217](https://arxiv.org/html/2507.02217v1)
- Ultralytics `copy_paste` (default 0.0) "Requires polygon labels, so it applies to segment and OBB tasks". It does not apply to box-only detection labels. `copy_paste_mode` is 'flip' (same image) or 'mixup' (between images) — [Ultralytics augmentation guide](https://docs.ultralytics.com/guides/yolo-data-augmentation/)
- Copy-paste with random placement is effective without context modelling ([Ghiasi et al. 2021](https://openaccess.thecvf.com/content/CVPR2021/papers/Ghiasi_Simple_Copy-Paste_Is_a_Strong_Data_Augmentation_Method_for_Instance_CVPR_2021_paper.pdf)), but needs instance masks. The Paiano copy-paste baseline relied on costly segmentation masks — [arXiv 2402.06784](https://arxiv.org/html/2402.06784v1)
- Tooling with public code:
  - X-Paste (yoctta/XPaste) — [X-Paste](https://icml.cc/virtual/2023/poster/24134)
  - DA-Fusion (a search summary names github.com/brandontrabucco/da-fusion; the linked result was a fork) — [da-fusion repo](https://github.com/AIC-Teleflex/da-fusion)
  - DiffusionEngine generated datasets — [project page](https://mettyz.github.io/DiffusionEngine)
  - Atlantis code and dataset — [Atlantis](https://openaccess.thecvf.com/content/CVPR2024/html/Zhang_Atlantis_Enabling_Underwater_Depth_Estimation_with_Stable_Diffusion_CVPR_2024_paper.html)
  - Geng et al. released code and >1 TB of generated images — [unmet-promise](https://github.com/scottgeng00/unmet-promise)
  - MambaCoral's ComfyUI workflow JSON — [MambaCoral-DiffDet](https://github.com/RDXiaoLu/MambaCoral-DiffDet)
- In the weed study, model-guided labels (a detector trained on real data labels the synthetic images) were used without validation — [arXiv 2411.18513v2](https://arxiv.org/html/2411.18513v2)

### Inferences
- **Generation time (back-of-envelope, [ASSUMPTION] L4 ≈ V100 throughput for SD fp16 inference):**
  - 5,000 images x 10 s ≈ 14 GPU-hours, at only 6 boxes per image.
  - Our 22-81 boxes per image at 1,280 px would likely be several times slower.
  - Paiano's 21 to 37 s/image gives about 52 to 92 h for 9,000 images.
  - On top of this, a diffusion fine-tune on 150 photos is needed, plus detector retraining on a much larger set at 1,280 px with ≥3 seeds.
  - This likely exceeds a "limited" Colab budget for an uncertain gain of a few AP.
- **Label correctness for our data:**
  - Layout-preserving generation (reuse each real photo's boxes as the layout; ControlNet or GLIGEN-style) keeps boxes "true by construction" only if every colony is rendered inside its box and none outside. The literature reports missing objects, merged occlusions and concept bleeding precisely in crowded or overlapping scenes (ODGEN, Paiano).
  - Our colonies touch, so merged or missing colonies are likely. Unboxed generated colonies would teach the detector to suppress real colonies, which hurts recall.
  - Labelling generated images with our own detector (model-guided labels) would feed the current misses back as background, which reinforces the recall problem [ASSUMPTION].
  - OWLv2-style zero-shot labelling of coral colonies is untested [ASSUMPTION: likely poor].
- **A cheaper "multiply the 150 photos, each copy different" route with stronger evidence:**
  - (a) Box-to-mask with SAM or CoralSCOP, then copy-paste of real colony pixels within and across the 150 CoralNet training photos, implemented offline (Ultralytics copy_paste needs polygons). Labels stay correct when pasted colonies are added as new boxes and occluded originals are re-clipped.
  - (b) Large-scale jitter and multi-scale crops of the 150 photos.
  - (c) Only then a layout-preserving, low-strength diffusion variant (img2img/SDEdit-style), whose boxes stay valid but which can shift coral colour. It should be restricted to detector training and its colour shift measured.
  - All three need a pre-registered comparison on validation data only, never the test sets.
- **Box precision risk.** If generated images loosen boxes (oyster study: mAP50 up, mAP50-95 down), Stage 2 crops built from detector boxes could degrade. Box-level IoU should be checked, not just recall.

### Gaps
- No published wall-clock numbers were found for diffusion fine-tuning or generation on an NVIDIA L4 specifically.
- No benchmark was found of layout-to-image models with more than about 50 boxes per image at 1,280 px resolution.
- Whether ODGEN's code and weights are publicly released was not verified in this session.
