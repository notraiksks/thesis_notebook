# Evaluation methods for a CV-for-ecology thesis: peer-reviewed sources (2026-11-06)

Verification legend used below:
- **[V-meta]** = DOI resolved on Crossref and/or OpenAlex (authors, title, venue, year, volume, pages confirmed; checked 2026-11-06).
- **[V-text]** = the specific claim was read on the publisher, PMC or arXiv page during this session.
- **[V-sec]** = claim confirmed only through a secondary source that quotes it; check the original page before quoting.
- **[KNOWN, not page-checked]** = standard content of a verified source, reported from background knowledge; the source itself is verified but the exact wording or page was not opened in this session. Check before quoting.
- **UNVERIFIED** = could not confirm.
The blog sources in the current chapter (V7 Labs, Roboflow blog, Machine Learning Mastery) can be replaced by the sources in sections 1 and 2.

## 1. Data leakage and grouped / spatial / blocked splitting

### Takeaway
Peer-reviewed work from ecology (Roberts et al. 2017), ML-based science (Kapoor & Narayanan 2023; Kaufman et al. 2012), computer vision (Barz & Denzler 2020) and camera-trap ecology (Beery et al. 2018; Schneider et al. 2020) all show that when training and test data are not independent (near-duplicates, same site or location, same individual), test scores come out too high. This supports both of the thesis's split rules: duplicate-group splitting for the detector data and whole-image/quadrat splitting for CoralNet patches.

### Cited Findings
- **Roberts, D. R., Bahn, V., Ciuti, S., Boyce, M. S., Elith, J., Guillera-Arroita, G., Hauenstein, S., Lahoz-Monfort, J. J., Schröder, B., Thuiller, W., Warton, D. I., Wintle, B. A., Hartig, F., & Dormann, C. F. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography*, 40(8), 913–929. https://doi.org/10.1111/ecog.02881** [V-meta]. Claims from the abstract, as reported through a search summary because the Wiley page returned 403, so this is [V-sec]: random cross-validation can badly underestimate prediction error when data are structured; block cross-validation is "nearly universally more appropriate than random cross-validation if the goal is predicting to new data or predictor space"; but blocking can itself force extrapolation by restricting predictor ranges. — [Wiley DOI](https://doi.org/10.1111/ecog.02881); [search record incl. abstract, Regensburg repository](https://pred.uni-regensburg.de/id/eprint/1455/); data on [Dryad](https://datadryad.org/dataset/doi:10.5061/dryad.737gk)
  - Use for: "an image (or quadrat) is a block; patches from one image must not be on both sides of the split."
  - **Licence: NOT open.** OpenAlex lists it as `oa_status: closed`, no licence. Its figures (including the blocking-strategy diagram) **cannot** be reused without permission from Wiley. Redraw the idea yourself and cite it ("adapted from Roberts et al., 2017"). — [OpenAlex record](https://api.openalex.org/works/https://doi.org/10.1111/ecog.02881)
- **Kapoor, S., & Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based science. *Patterns*, 4(9), 100804. https://doi.org/10.1016/j.patter.2023.100804** [V-meta, V-text; CC BY].
  - Their survey found leakage reported in "22 papers across 17 fields ... collectively affecting 294 papers"; the authors call this a lower bound. — [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC10499856/)
  - "Data leakage is a flaw in machine learning that leads to overoptimistic results." — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10499856/)
  - Taxonomy: L1 incomplete train–test separation (incl. 1.4 **duplicates in both training and test sets**; 1.2 preprocessing before splitting); L2 illegitimate features; L3 test set not matching the claim (incl. 3.2 **non-independence between training and test samples**, e.g., repeated observations of the same patient; 3.1 temporal leakage). — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10499856/)
  - Proposes "model info sheets" (21 questions) for arguing that no leakage occurred. This is a model for the thesis's documented split rules. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10499856/)
  - Licence: CC BY (stated in the article; OpenAlex `cc-by`), so its figures can be reused with attribution. Figure numbers were not checked.
- **Kaufman, S., Rosset, S., Perlich, C., & Stitelman, O. (2012). Leakage in data mining: Formulation, detection, and avoidance. *ACM Transactions on Knowledge Discovery from Data*, 6(4), Article 15, 1–21. https://doi.org/10.1145/2382577.2382579** [V-meta]. Classic definition of leakage as information in training or evaluation data that would not be available legitimately at prediction time [KNOWN, not page-checked]. — [ACM DOI](https://doi.org/10.1145/2382577.2382579)
- **Barz, B., & Denzler, J. (2020). Do we train on test data? Purging CIFAR of near-duplicates. *Journal of Imaging*, 6(6), 41. https://doi.org/10.3390/jimaging6060041** [V-meta, V-text via arXiv abstract; CC BY 4.0 per Crossref].
  - 3.3% of CIFAR-10 test images and 10% of CIFAR-100 test images have near-duplicates in the training set. — [arXiv 1902.00423](https://arxiv.org/abs/1902.00423)
  - On the duplicate-free test sets (ciFAIR), models showed "a significant drop in classification accuracy of between 9% and 14%" relative to their original performance. **Caution:** this wording comes from an AI summary of the abstract; the actual abstract may say the drop is in accuracy *on the duplicates*, or relative to the gap. Read the exact sentence before quoting. — [arXiv](https://arxiv.org/abs/1902.00423)
  - Use for: why the detector data were de-duplicated with a perceptual (difference) hash before an 80/10/10 split by duplicate group.
  - Figures: CC BY 4.0, so reusable with attribution, but the MDPI page was blocked (403), so figure numbers were NOT checked.
- **Beery, S., Van Horn, G., & Perona, P. (2018). Recognition in Terra Incognita. In *Computer Vision – ECCV 2018* (LNCS 11220, pp. 472–489). Springer. https://doi.org/10.1007/978-3-030-01270-0_28** [V-meta via OpenAlex; page range and LNCS volume KNOWN, not page-checked]. "State-of-the-art algorithms show excellent performance when tested at the same location where they were trained," but "generalization to new locations is poor, especially for classification systems" (20 camera traps). — [arXiv 1807.04975](https://arxiv.org/abs/1807.04975)
- **Schneider, S., Greenberg, S., Taylor, G. W., & Kremer, S. C. (2020). Three critical factors affecting automated image species recognition performance for camera traps. *Ecology and Evolution*, 10(7), 3503–3517. https://doi.org/10.1002/ece3.6147** [V-meta, V-text; CC BY 4.0]. 47,279 images, 36 locations, 55 classes; DenseNet201 reached 95.6% top-1 accuracy on *trained* locations but only 68.7% on *untrained* locations; classes with <500 images had low, highly variable recall (0.750 ± 0.329) and classes with >1,000 images had high, stable recall (0.971 ± 0.0137). — [Europe PMC abstract](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:10.1002/ece3.6147&resultType=core&format=json); [Wiley DOI](https://doi.org/10.1002/ece3.6147)

### Inferences
- Schneider et al. (95.6% vs 68.7%) and Barz & Denzler give concrete numbers a BS reader can follow for "leakage inflates scores." Roberts et al. supplies the ecological principle (blocking), and Kapoor & Narayanan supplies the general ML-science framing and taxonomy. The thesis's two rules map onto Kapoor's L1.4 (duplicates) and L3.2 (non-independence: patches from one image).
- The detector's CoralNet test (different site and source from Roboflow) is a "new location" test in Beery's sense, so a drop from quadrat-val to CoralNet scores is expected and is not by itself a failure.

### Gaps
- The exact Roberts et al. abstract wording and figure numbers were not read on the publisher page (403); the quote is reported from a search summary.
- Barz & Denzler and Padilla et al. figure numbers were not checked (MDPI blocked automated access).
- No coral- or benthic-specific paper showing leakage from random patch splits was found in this session (not searched in depth).

## 2. Train / validation / test roles, test used once, selection on validation

### Takeaway
Textbooks (Hastie et al. 2009; Kuhn & Johnson 2013) and Raschka (2018, preprint) separate model selection (validation) from final assessment (test). Hastie et al. explicitly warn that reusing the test set to pick a model makes the test error underestimate the true error.

### Cited Findings
- **Hastie, T., Tibshirani, R., & Friedman, J. (2009). *The Elements of Statistical Learning* (2nd ed.). Springer. https://doi.org/10.1007/978-0-387-84858-7** [V-meta]. Section 7.2 [KNOWN; exact wording V-sec]: "Ideally, the test set should be kept in a 'vault,' and be brought out only at the end of the data analysis. Suppose instead that we use the test-set repeatedly, choosing the model with smallest test-set error. Then the test set error of the final chosen model will underestimate the true test error, sometimes substantially." The same section describes the three roles: training to fit, validation to estimate prediction error for model selection, test to assess the final chosen model. — quoted in [Hardt & Recht, *Patterns, Predictions, and Actions* (arXiv 2102.05242)](https://arxiv.org/pdf/2102.05242). Page (p. 222 in the 2nd ed. print) is VALIDATE.
- **Kuhn, M., & Johnson, K. (2013). *Applied Predictive Modeling*. Springer. https://doi.org/10.1007/978-1-4614-6849-3** [V-meta]. Chapter 4 ("Over-Fitting and Model Tuning") covers data splitting and resampling for tuning and warns that a small single test set gives an imprecise estimate. [KNOWN, not page-checked; check the chapter before quoting.] — [Springer DOI](https://doi.org/10.1007/978-1-4614-6849-3)
- **Raschka, S. (2018). Model evaluation, model selection, and algorithm selection in machine learning. arXiv:1811.12808 (v3, 2020). PREPRINT, not peer-reviewed.** [V-text]. The abstract says the holdout method is "not recommended when working with small datasets" and recommends nested cross-validation (and the combined 5x2cv F-test) for comparing algorithms on small datasets. The body discusses the three-way holdout (train/validation/test) [KNOWN, not page-checked]. — [arXiv](https://arxiv.org/abs/1811.12808)

### Inferences
- The thesis rule "selection only on validation (quadrat val, det_val); each test used once" is exactly the Hastie et al. "vault" principle. Cite Hastie et al. as the primary authority and Raschka as a readable (preprint) tutorial.
- Raschka's small-dataset caution is relevant: det_val and the Stage 2 test are small, which is why bootstrap intervals (section 5) matter.

### Gaps
- Hastie et al. wording confirmed only through a secondary quotation; page number not seen.
- Cawley & Talbot (2010, *JMLR* 11, 2079–2107, "On over-fitting in model selection and subsequent selection bias in performance evaluation") would be a strong peer-reviewed source on selection bias, but it was NOT verified in this session (UNVERIFIED).

## 3. Inter-rater agreement and label noise

### Takeaway
Cohen's kappa (Cohen 1960) corrects agreement for chance. Landis & Koch (1977) give the common verbal bands, and McHugh (2012) argues these bands are too lenient. In coral images, experts themselves disagree (Beijbom et al. 2015), and benchmark test sets contain label errors that can change which model looks best (Northcutt et al. 2021). This puts the thesis's moderate first-pass kappa (~0.42–0.79) in context and justifies the expert review step.

### Cited Findings
- **Cohen, J. (1960). A coefficient of agreement for nominal scales. *Educational and Psychological Measurement*, 20(1), 37–46. https://doi.org/10.1177/001316446002000104** [V-meta]. Defines κ = (p_o − p_e)/(1 − p_e), observed agreement corrected for chance agreement [KNOWN].
- **Landis, J. R., & Koch, G. G. (1977). The measurement of observer agreement for categorical data. *Biometrics*, 33(1), 159–174. https://doi.org/10.2307/2529310** [V-meta]. Bands [KNOWN, not page-checked]: <0 poor; 0.00–0.20 slight; 0.21–0.40 fair; 0.41–0.60 moderate; 0.61–0.80 substantial; 0.81–1.00 almost perfect. The authors described these as arbitrary benchmarks.
- **McHugh, M. L. (2012). Interrater reliability: the kappa statistic. *Biochemia Medica*, 22(3), 276–282. https://doi.org/10.11613/BM.2012.031** [V-meta; CC BY per OpenAlex; diamond OA]. Argues the Landis–Koch bands are too generous for health research and proposes stricter ones (0.40–0.59 weak, 0.60–0.79 moderate, 0.80–0.90 strong, >0.90 almost perfect) [KNOWN, not page-checked]. Reports percent agreement next to kappa. — [PDF](https://www.biochemia-medica.com/assets/images/upload/xml_tif/McHugh_ML_Interrater_reliability.pdf)
- **Beijbom, O., Edmunds, P. J., Roelfsema, C., Smith, J., Kline, D. I., Neal, B. P., Dunlap, M. J., Moriarty, V., Fan, T.-Y., Tan, C.-J., Chan, S., Treibitz, T., Gamst, A., Mitchell, B. G., & Kriegman, D. (2015). Towards automated annotation of benthic survey images: Variability of human experts and operational modes of automation. *PLOS ONE*, 10(7), e0130312. https://doi.org/10.1371/journal.pone.0130312** [V-meta, V-text; **CC0 public domain**]. This is the coral annotator-disagreement source (it is the CoralNet group's own paper). Coral-vs-other kappa: intra-annotator (hosts re-annotating) 89.7 ± 1.2%; inter-annotator (visitors) 84.0 ± 1.0%; at **coral genus level** hosts 79.4 ± 4.2% and visitors 58.6 ± 2.9%; the automated annotator was 63.5 ± 4.3%. — [PLOS ONE](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0130312). (Author list beyond the first four is KNOWN, not page-checked.)
  - CC0, so any figure can be reused freely (attribution still good practice). Figure numbers not checked.
- **Northcutt, C. G., Athalye, A., & Mueller, J. (2021). Pervasive label errors in test sets destabilize machine learning benchmarks. *NeurIPS 2021, Track on Datasets and Benchmarks*. arXiv:2103.14749** [V-text]. "An average of at least 3.3% errors across the 10 datasets"; at least 6% of the ImageNet validation set is mislabelled; with corrected labels, lower-capacity models can rank higher (ResNet-18 beats ResNet-50 on ImageNet if the share of mislabelled test examples rises by just 6%; VGG-11 beats VGG-19 on CIFAR-10 at 5%). — [arXiv](https://arxiv.org/abs/2103.14749)

### Inferences
- The thesis's fine-grained health classes (LC/PB/DC/DCA) are closer to Beijbom's *genus-level* task (kappa ~0.59–0.79) than to coral-vs-other (~0.84–0.90). So a moderate first-pass kappa of 0.42–0.79 is plausible for expert work and should be read as a property of the task, not only as annotator error.
- Northcutt et al. justifies cleaning or reviewing the *test* labels before scoring: small label-error rates can reorder models.

### Gaps
- No peer-reviewed paper specifically on agreement for coral *bleaching or health* categories was found in this session.
- The McHugh band values and the Landis–Koch bands were not read on the page; check the tables before quoting.

## 4. Detection and classification metrics

### Takeaway
AP at IoU ≥ 0.50 comes from PASCAL VOC (Everingham et al. 2010, 2015). Padilla et al. (2021, CC BY) compare how toolkits compute AP and are the best open source for an IoU figure. Macro-averaged F1 is defined in Sokolova & Lapalme (2009), and balanced accuracy (mean per-class recall) in Brodersen et al. (2010).

### Cited Findings
- **Everingham, M., Van Gool, L., Williams, C. K. I., Winn, J., & Zisserman, A. (2010). The PASCAL Visual Object Classes (VOC) Challenge. *International Journal of Computer Vision*, 88(2), 303–338. https://doi.org/10.1007/s11263-009-0275-4** [V-meta]. A detection counts as correct when the overlap ratio (IoU) between the predicted and ground-truth box exceeds 0.5; duplicate detections of the same object count as false positives; AP summarises the precision–recall curve (11-point interpolation in VOC2007) [KNOWN, not page-checked].
- **Everingham, M., Eslami, S. M. A., Van Gool, L., Williams, C. K. I., Winn, J., & Zisserman, A. (2015). The PASCAL Visual Object Classes Challenge: A retrospective. *IJCV*, 111(1), 98–136. https://doi.org/10.1007/s11263-014-0733-5** [V-meta; online 2014, issue 2015]. Describes the later change from 11-point to all-point AP (VOC2010 onward) [KNOWN, not page-checked].
- **Padilla, R., Passos, W. L., Dias, T. L. B., Netto, S. L., & da Silva, E. A. B. (2021). A comparative analysis of object detection metrics with a companion open-source toolkit. *Electronics*, 10(3), 279. https://doi.org/10.3390/electronics10030279** [V-meta; **CC BY 4.0**]. Compares IoU, precision/recall, VOC and COCO AP variants and shows that toolkits differ in how they compute AP [KNOWN, not page-checked]. Contains an IoU illustration [KNOWN]; **the figure number is UNVERIFIED** (MDPI page blocked). Reusable with attribution under CC BY 4.0. — [PDF](https://www.mdpi.com/2079-9292/10/3/279/pdf?version=1611566795)
- **Padilla, R., Netto, S. L., & da Silva, E. A. B. (2020). A survey on performance metrics for object-detection algorithms. *2020 IWSSIP*, 237–242. https://doi.org/10.1109/IWSSIP48289.2020.9145130** [V-meta]. Earlier conference version; IEEE copyright, so do not reuse its figures.
- **Sokolova, M., & Lapalme, G. (2009). A systematic analysis of performance measures for classification tasks. *Information Processing & Management*, 45(4), 427–437. https://doi.org/10.1016/j.ipm.2009.03.002** [V-meta]. Defines micro- vs macro-averaged precision, recall and F-score for multi-class tasks; macro-averaging treats all classes equally, while micro-averaging favours large classes [KNOWN, not page-checked].
- **Brodersen, K. H., Ong, C. S., Stephan, K. E., & Buhmann, J. M. (2010). The balanced accuracy and its posterior distribution. *20th ICPR*, 3121–3124. https://doi.org/10.1109/ICPR.2010.764** [V-meta]. Balanced accuracy is the mean of per-class recall. It avoids the inflated accuracy that imbalanced test sets produce [KNOWN, not page-checked].

### Inferences
- Report the IoU threshold (0.50) and the AP interpolation used by the toolkit (Ultralytics computes AP differently from VOC2007's 11-point method). Padilla et al. 2021 is the citation for why this matters.
- Macro-F1 plus per-class recall (equal to balanced accuracy when averaged) is the right pair for the imbalanced LC/PB/DC/DCA classes.

### Gaps
- Ultralytics' exact AP interpolation was not checked against Padilla et al. here; check the code or documentation.

## 5. Uncertainty: bootstrap, image-clustered bootstrap, multiple seeds

### Takeaway
Efron & Tibshirani is the standard bootstrap reference. Field & Welsh (2007, peer-reviewed) is the reference for resampling whole clusters (here, images) when observations within a cluster are correlated. Bouthillier et al. (2021, MLSys, peer-reviewed) show that seed, data-sampling and hyperparameter variance change benchmark conclusions, and Picard (2021, preprint) shows that a single lucky seed can mislead.

### Cited Findings
- **Efron, B., & Tibshirani, R. J. (1993). *An Introduction to the Bootstrap*. Chapman & Hall/CRC.** [V-meta: Crossref holds the CRC record https://doi.org/10.1201/9780429246593 with issue date 1994; the original print year is 1993.] Percentile and BCa bootstrap confidence intervals [KNOWN].
- **Field, C. A., & Welsh, A. H. (2007). Bootstrapping clustered data. *Journal of the Royal Statistical Society: Series B*, 69(3), 369–390. https://doi.org/10.1111/j.1467-9868.2007.00593.x** [V-meta]. Compares resampling clusters, resampling units within clusters, and two-stage schemes, and shows that the right scheme depends on the correlation structure; resampling whole clusters keeps within-cluster correlation [KNOWN, not page-checked].
- **Bouthillier, X., Delaunay, P., Bronzi, M., Trofimov, A., Nichyporuk, B., Szeto, J., Mohammadi Sepahvand, N., Raff, E., Madan, K., Voleti, V., Ebrahimi Kahou, S., Michalski, V., Arbel, T., Pal, C., Varoquaux, G., & Vincent, P. (2021). Accounting for variance in machine learning benchmarks. *Proceedings of Machine Learning and Systems 3 (MLSys 2021)*.** [V-text, peer-reviewed proceedings]. Variance from data sampling, parameter initialisation and hyperparameter choice "impact[s] markedly the results"; randomising more sources of variation gives a better estimator at 51× lower compute cost than the ideal one; the paper ends with recommendations for comparisons. — [MLSys proceedings](https://proceedings.mlsys.org/paper_files/paper/2021/hash/0184b0cd3cfb185989f858a1d9f5c1eb-Abstract.html); [arXiv 2103.03098](https://arxiv.org/abs/2103.03098)
- **Picard, D. (2021). Torch.manual_seed(3407) is all you need: On the influence of random seeds in deep learning architectures for computer vision. arXiv:2109.08203. PREPRINT, not peer-reviewed.** [V-text]. Scanned up to 10^4 seeds on CIFAR-10 (fewer on ImageNet). Variance is modest overall, but "it is surprisingly easy to find an outlier that performs much better or much worse than the average." — [arXiv](https://arxiv.org/abs/2109.08203)

### Inferences
- Objects (boxes, patches) from one image share lighting, site and annotator, so they are correlated. Resampling whole images (a cluster bootstrap in the Field & Welsh sense) gives honest, wider intervals than resampling objects. This is the same logic as blocked splitting (section 1).
- Three seeds plus reporting the spread follows Bouthillier et al. Picard supports not picking the best seed.

### Gaps
- No peer-reviewed source was found that applies an image-level cluster bootstrap specifically to object-detection AP or recall. The thesis should present it as a direct application of Field & Welsh / Davison & Hinkley. Davison & Hinkley (1997, *Bootstrap Methods and their Application*, Cambridge UP, sec. 3.8 on hierarchical data) is a likely textbook source but was NOT verified here (UNVERIFIED).
- Bouthillier et al.'s specific recommendations (e.g., number of runs) were not read in the full paper.

## 6. Pre-registration: fixing analysis rules before seeing results

### Takeaway
Nosek et al. (2018, PNAS) define pre-registration as committing to the analysis plan before observing outcomes, which separates confirmatory from exploratory analysis. Parker, Fraser & Nakagawa (2019) and Fraser et al. (2018) bring the argument to ecology and conservation. ML has had a dedicated NeurIPS 2020 pre-registration workshop (PMLR vol. 148).

### Cited Findings
- **Nosek, B. A., Ebersole, C. R., DeHaven, A. C., & Mellor, D. T. (2018). The preregistration revolution. *PNAS*, 115(11), 2600–2606. https://doi.org/10.1073/pnas.1708274114** [V-meta]. Pre-registration distinguishes prediction (confirmatory) from postdiction (exploratory) and stops results from shaping the analysis; deviations should be reported transparently [KNOWN, not page-checked]. This matches the thesis's preregistration file and logged amendments.
- **Parker, T. H., Fraser, H., & Nakagawa, S. (2019). Making conservation science more reliable with preregistration and registered reports. *Conservation Biology*, 33(4), 747–750. https://doi.org/10.1111/cobi.13342** [V-meta]. Argues for pre-registration in conservation and ecology [KNOWN, not page-checked].
- **Fraser, H., Parker, T., Nakagawa, S., Barnett, A., & Fidler, F. (2018). Questionable research practices in ecology and evolution. *PLOS ONE*, 13(7), e0200303. https://doi.org/10.1371/journal.pone.0200303** [V-meta; CC BY 4.0]. A survey of ecologists and evolutionary biologists reporting how common practices such as selective reporting and HARKing are [KNOWN; exact percentages not checked].
- **NeurIPS 2020 Workshop on Pre-registration in Machine Learning, *Proceedings of Machine Learning Research*, vol. 148 (11 Dec 2020).** [V-text: volume title confirmed]. Shows that pre-registration is an accepted ML practice. — [PMLR v148](https://proceedings.mlr.press/v148/)

### Inferences
- The thesis's frozen `preregistration_v2.json`, agreed with the adviser, plus logged amendments is a lightweight form of what Nosek et al. describe. The amendments should be presented as transparent deviations, which Nosek et al. treat as acceptable when they are reported.
- The test re-uses (detector A8, the Stage 2 A16 redo) should be reported as such. This is consistent with both pre-registration norms and the Hastie "vault" principle.

### Gaps
- The PMLR v148 preface was not read for a quotable rationale.
- Exact survey percentages in Fraser et al. 2018 were not checked.

## Openly licensed figures (summary)
| Source | Licence (verified) | Figure | Status |
|---|---|---|---|
| Padilla et al. 2021, *Electronics* | CC BY 4.0 (Crossref, OpenAlex) | IoU illustration, PR/AP diagrams | Figure number UNVERIFIED (page blocked); open the [PDF](https://www.mdpi.com/2079-9292/10/3/279/pdf?version=1611566795) |
| Barz & Denzler 2020, *J. Imaging* | CC BY 4.0 (Crossref) | Example near-duplicate pairs | Figure number UNVERIFIED |
| Beijbom et al. 2015, *PLOS ONE* | CC0 (Crossref, page) | Annotator variability plots | Figure numbers not checked |
| Kapoor & Narayanan 2023, *Patterns* | CC BY (article, OpenAlex) | Leakage taxonomy / survey figure | Figure numbers not checked |
| Schneider et al. 2020, *Ecol. Evol.* | CC BY 4.0 (Crossref) | Trained vs untrained location results | Figure numbers not checked |
| Fraser et al. 2018, *PLOS ONE* | CC BY 4.0 (Crossref) | QRP prevalence | Not checked |
| Roberts et al. 2017, *Ecography* | **Closed** (OpenAlex) | Blocking diagram | **Do not reuse**; redraw and cite "adapted from" |
| Everingham 2010/2015, Sokolova 2009, Field & Welsh 2007 | Publisher copyright | none | Do not reuse |
