# Three fixed ensembles: exploratory stored-crop test

Observed ranking on re-used test crops, not unbiased model selection. No detector recall claim, no auto adoption.

| Test F1 | S100 | RGB | Gray |
|---|---:|---:|---:|
| LC | 79.52% | 85.24% | 83.69% |
| PB | 58.61% | 74.93% | 73.58% |
| DC | 73.61% | 90.84% | 87.50% |
| DCA | 59.23% | 79.27% | 77.58% |
| Macro-F1 | 67.74% | 82.57% | 80.59% |

Ranking: RGB, Gray, S100

Same1025 eligible stored crops, 188 photos, thresholds fixed before inference. See result.json for paired intervals, per-part scores, recalls and confusions.

Paired photo bootstrap (2,000 draws, 188 photos): RGB-S100 +14.83 pp (95% CI +11.04 to +18.43); Gray-S100 +12.85 pp (+9.66 to +15.94); Gray-RGB -1.98 pp (-3.85 to +0.11). The RGB/Gray interval includes zero, so this comparison does not clearly separate those two.

Execution: Tesla T4, strict FP32; all 15 validation probes passed. Completed 15 models in 569.3 seconds after worker start. 52 scoring-critical handoff files passed SHA-256 checks; test labels remained local. Independent metric and bootstrap re-derivation matched to 1e-12.
