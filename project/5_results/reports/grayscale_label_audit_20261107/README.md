# What the grayscale pilot says about ambiguous labels

The existing evidence supports label inconsistency as one possible contributor to errors. It does not identify label ambiguity as the cause of the small grayscale improvement.

Earlier blind repeat labelling by Matthew covered 357 old holdout patches: 355 usable repeat labels, 263 unchanged from the earlier key (74.1%). This measures repeatability, not a verified error rate or an accuracy ceiling.

In the current validation set, 353 used patches overlap that repeat exercise. The earlier repeat label differs from the current S100 reference on 85; it agrees on 268. The RGB model makes 36/85 errors on disagreement patches versus 72/268 on agreement patches (42.4% vs 26.9%). Background grayscale makes 44/85 versus 68/268 errors (51.8% vs 25.4%). The overlap is an older cohort, not a representative audit of all 1,258 current validation patches. Neither human label is established as correct. These are descriptive associations, not estimates of a causal effect or of total label-error prevalence.

Examples needing interpretation, not automatic correction:
- GOPR5573_2024-08_012: current DCA, earlier blind repeat LC, both models predict LC.
- GOPR5372_2024-08_037: current DC, earlier blind repeat PB, both models predict PB.
- GOPR3639_2024-07_033: current OTHERS, earlier blind repeat PB, both models predict PB.

Model agreement with a repeat label does not establish biological truth. No labels were changed. All example rows here are validation data; no test key was read.

The two models both disagree with the current reference on 302 validation patches. Grayscale fixes 89 RGB errors but introduces 83 errors on patches RGB got right: net six more correct. This explains the small net change descriptively; macro-F1, not net correct count, remains the experiment's decision metric. The unchanged filter rejects 54/1,090 actual coral patches and passes 81/168 OTHERS patches. The health model cannot undo rejected coral; gray background does not address that stage. Blur, mixed colonies, genuine visual overlap, mask quality and seed variation remain possible contributors that this audit does not quantify.

## Adviser illustration

background_treatments_same_patches.png and .pdf show exactly the four training-patch IDs used in the earlier background_versions.png: LC GOPR3836_2024-07_001; PB GOPR2995_2024-07_009; DC GOPR4664_2024-08_013; DCA GOPR4682_2024-08_002. All retain the same current and earlier class labels.

Columns: original colour / background removed / background grayscale. Both treatment columns use the same saved R2 pilot SAM mask for each patch; foreground RGB is preserved exactly before display scaling. Removal is newly rendered with the established fill colour (123,116,103), not claimed to be the exact old JPEG/SAM output. No performance scores appear in the figure because old removal and current grayscale experiments used different data/model comparisons. These training illustrations are separate from the validation label-disagreement cases.

Original crops remain untouched; EXIF is retained in individual PNG examples. Source/mask hashes are in figure_provenance.csv. Detailed diagnostic rows and the selected repeat-disagreement examples are exported as CSV files.
