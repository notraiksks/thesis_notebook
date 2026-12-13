# S100 versus RGB and background-gray ensembles

Same1245 reviewed val; D8 x3seeds; each filter calibrated by same95%-CORAL rule. Model-assisted validation, not test.

| Validation F1 | S100 | RGB | Gray |
|---|---:|---:|---:|
| LC | 83.07% | 83.97% | 82.92% |
| PB | 73.15% | 71.62% | 72.86% |
| DC | 83.33% | 82.78% | 81.46% |
| DCA | 76.32% | 77.96% | 76.01% |
| Macro-F1 | 78.97% | 79.08% | 78.31% |

Historical S100 score on the old1258 key: 0.728656220322887. That score is not directly compared to current-key scores.

S100 used old labels for early stopping; new models use reviewed labels and additional training data. Comparison does not isolate a causal training change. No automatic adoption.

Paired photo-bootstrap95% intervals:
- S100: [76.294, 81.408] percent/percentage points.
- RGB: [76.390, 81.498] percent/percentage points.
- Gray: [75.669, 80.870] percent/percentage points.
- RGB_minus_S100: [-1.810, 2.126] percent/percentage points.
- Gray_minus_S100: [-2.712, 1.424] percent/percentage points.
- Gray_minus_RGB: [-2.536, 1.016] percent/percentage points.

Runtime comparison: S100 L4 torch2.11.0+cu130/torchvision0.26.0+cu130; new models L4 torch2.14.1+cu130/torchvision0.29.1+cu130. Runtime differences and different early-stopping keys prevent attributing the small difference to Batch9 or preprocessing alone.

Recommendation: retain adopted S100. RGB gain is only +0.113 percentage points, gray -0.656; both paired intervals include zero. No freeze/adoption or test scoring performed.

Independent verification: raw sources reloaded without producer imports; all per-class F1/confusions/ensemble points and six bootstrap intervals agree (2,000 paired photo draws). See INDEPENDENT_VERIFICATION.json.
