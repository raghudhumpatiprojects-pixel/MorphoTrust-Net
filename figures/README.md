# MorphoTrust-Net experimental figures

All figures below are part of the verified experimental release. The architecture is a schematic of the frozen implementation; the other figures are aggregate experimental analyses, not fabricated or representative clinical cases. Every image also has a downloadable vector PDF. See the [full research description](../README.md) and [results and statistical interpretation](../docs/RESULTS.md).

## 1. Frozen architecture and input → model → output

![Frozen image-only MorphoTrust-Net architecture](architecture.png)

The proposed image-only model combines an EfficientNet-B0 visual representation and a fixed image-derivative branch, with a disagreement-controlled residual fusion. It does not use measured nucleus or cytoplasm morphology as input. [PDF](architecture.pdf)

## 2. Locked internal and cross-domain macro-F1

![Locked internal and external macro-F1 comparisons](figure_1_cross_domain_macro_f1.png)

Internal SIPaKMeD and external Herlev evaluations use the frozen cohorts and three training seeds. The full model's external mean macro-F1 is lower than that of the prespecified EfficientNet-B0 comparator. [PDF](figure_1_cross_domain_macro_f1.pdf)

## 3. Paired external bootstrap contrasts

![Paired exterior benchmark macro-F1 contrasts](figure_2_external_paired_bootstrap.png)

The primary full-minus-baseline difference is −10.81 percentage points (95% paired connected-group bootstrap interval −13.97 to −7.49). Other contrasts are exploratory. The interval is conditional on observed groups and trained models, not patient-level uncertainty. [PDF](figure_2_external_paired_bootstrap.pdf)

## 4. Internal reliability diagram

![Internal reliability diagram for SIPaKMeD](figure_reliability_internal_test.png)

Positive-class calibration on the locked internal test; temperature parameters are fitted on source validation only. [PDF](figure_reliability_internal_test.pdf)

## 5. External reliability diagram

![External reliability diagram for Herlev](figure_reliability_external_herlev.png)

Calibration is assessed under dataset shift with no external recalibration or threshold tuning. [PDF](figure_reliability_external_herlev.pdf)

## 6. Internal risk–coverage curves

![Risk–coverage curves for the internal SIPaKMeD test](figure_risk_coverage_internal_test.png)

Risk is the empirical error rate among retained benchmark predictions; coverage is the retained fraction. [PDF](figure_risk_coverage_internal_test.pdf)

## 7. External risk–coverage curves

![Risk–coverage curves for the external Herlev test](figure_risk_coverage_external_herlev.png)

Selective decisions under cross-domain shift are experimental, not a recommendation for clinical deployment. Model disagreement does not establish superiority. [PDF](figure_risk_coverage_external_herlev.pdf)

Read the [statistical tables and evidence](../results/) and [reproduction instructions](../docs/REPRODUCE.md) for definitions and caveats. This gallery is a supplemental navigation document added after verification of the original 106-file release; none of those files have been changed.
