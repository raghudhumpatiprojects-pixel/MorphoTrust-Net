# Results and statistical interpretation

All numerical data in this release derive from the checksum-verified Phase 06 archive; no synthetic performance results are included. Every model and seed was evaluated on the same fixed internal and external cohorts. The result files contain aggregate metrics and per-run summaries only, not per-cell predictions.

## Primary outcome

External mean raw macro-F1 (threshold 0.5), full minus prespecified EfficientNet-B0: −0.1080977620 (−10.81 percentage points), 95% paired connected-group percentile interval [−0.1396942779, −0.0749244543]. All 2,000 draws valid. Negative result. The secondary internal contrast is −0.0028816613 with interval [−0.0119360523, 0.0057312381]. Internally no clear difference; not equivalence.

Bootstrap units were connected leakage groups (108 internal, 521 external); draw groups uniformly with replacement within domain and include all cells in each selected group. Reuse draws for all models and seeds, compute seed-specific macro-F1 then arithmetic mean of paired differences; 2,000 draws seed 20261220. Percentile limits 2.5/97.5%. These are conditional on observed connected groups and trained models, not uncertainty of patient-level or new training splits. Other comparisons are exploratory; no multiplicity-adjusted inferential claims.

Full internal accuracy 97.8261%, macro-F1 97.8046%, AUC 0.998235. External 60.1967%, 51.1062%, AUC 0.534539. Baseline comparator external macro-F1 61.9160%, AUC 0.608020. Full external abnormal sensitivity 70.24%, specificity 33.05%. External abnormal prevalence 643/881 = 72.99%, so accuracy alone is misleading. The majority-only reference is post-hoc descriptive context, not the primary comparator.

## Calibration

| Domain | Model | ECE raw → scaled | Brier raw → scaled | NLL raw → scaled |
|---|---|---|---|---|
| Internal | EfficientNet-B0 | 0.0159 → 0.0181 | 0.0140 → 0.0138 | 0.0458 → 0.0457 |
| Internal | Full | 0.0163 → 0.0172 | 0.0183 → 0.0180 | 0.0655 → 0.0625 |
| External | EfficientNet-B0 | 0.2119 → 0.2037 | 0.2279 → 0.2244 | 1.3686 → 1.1316 |
| External | Full | 0.3180 → 0.3083 | 0.3315 → 0.3255 | 1.3012 → 1.2125 |

Positive-class ECE: equal-width 15 bins, sum bin-size weights × abs(mean abnormal probability − fraction abnormal). This is not predicted-class confidence ECE. Brier is mean squared probability error, NLL unweighted negative log-likelihood with probability clipping 1e−12. Temperature parameters are fitted only on source development validation, and validation calibration is not independent test evidence.

![External reliability](../figures/figure_reliability_external_herlev.png)

## Selective output

| Model score | Nominal validation target | External realized coverage | External error among retained |
|---|---:|---:|---:|
| EfficientNet-B0 standard | 90% | 51.80% | 22.01% |
| EfficientNet-B0 standard | 80% | 31.59% | 23.03% |
| MorphoTrust-Net standard | 90% | 46.12% | 35.19% |
| MorphoTrust-Net standard | 80% | 19.71% | 33.69% |
| MorphoTrust-Net JS-adjusted | 90% | 91.60% | 40.90% |
| MorphoTrust-Net JS-adjusted | 80% | 73.06% | 44.64% |

Values are seed means. Do not compare error at these operating points as matched coverage. Internal standard-score AURC full 0.0010 versus JS 0.0102; external 0.3614 versus 0.5103; comparator external standard 0.2480. AURC ties handled as equal-score blocks, right endpoint step integration. Lower is better. Improved retained coverage is not sufficient evidence of reliable selective decisions. No actual expert correction or clinical workflow evaluation occurred.

## Ablations

External macro-F1 full 51.11%; visual-only 56.88%, RGB twin 51.89%, ungated 53.92%, no alignment 54.89%. Full-minus-visual control −5.78 pp, 95% exploratory interval [−8.49, −3.15]. Full-minus-RGB interval includes zero. These results do not demonstrate a derivative-based structural-fusion advantage on Herlev. The exact architecture and primary endpoint were not replaced after seeing this unfavorable comparison.

## What can be verified publicly

- [classification_per_run.csv](../results/classification_per_run.csv): family, model, seed, domain, n, groups, checkpoint digest, accuracy, macro-F1, sensitivity, specificity, AUC and confusion counts. No record IDs.
- [classification_summary.csv](../results/classification_summary.csv): means/sample SD across three seeds, 20 rows.
- [calibration_per_run.csv](../results/calibration_per_run.csv): raw and calibrated ECE/Brier/NLL/AURC.
- [selective_decisions_per_run.csv](../results/selective_decisions_per_run.csv): 168 score/threshold aggregate rows; coverage, risk, retained/deferred counts, class coverage, deferred abnormal.
- [recomputed_reliability_bins.csv](../results/recomputed_reliability_bins.csv): 1,800 fixed bins.
- [paired_macro_f1_contrasts.csv](../results/paired_macro_f1_contrasts.csv): 18 frozen intervals; public aggregates permit checking point deltas, not independently resampling private groups.
- [epoch_history.csv](../results/epoch_history.csv): 171 proposed-model epochs; baseline and proposed validation summaries.
- [independent_metric_verification.csv](../results/independent_metric_verification.csv): Phase 06 task-level independent recomputations with max absolute discrepancy.
- [complexity_measurements.csv](../results/complexity_measurements.csv): synthetic forward MAC and timing estimates, not throughput or deployment latency.

Classification definitions: accuracy = (TP+TN)/N; macro-F1 = average of per-class F1. Sensitivity = TP/(TP+FN), specificity = TN/(TN+FP), positive precision = TP/(TP+FP). Average precision and AUC require scores, not just counts. Coverage = n_retained/N; selective risk = retained errors/n_retained, undefined if zero retained. Class-specific coverage and deferred abnormal counts are preserved. Seed SD describes optimization variability only.
