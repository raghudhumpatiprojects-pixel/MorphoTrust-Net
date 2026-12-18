# MorphoTrust-Net

**A leakage-aware experimental framework for cervical cytology image classification, cross-dataset transfer, uncertainty calibration, and selective decision-making**

Research experiment release • 18 December 2026 • MIT-licensed project software • **Not a clinical diagnostic device**

This repository documents the completed computational experiment before manuscript submission. It is a research code and aggregate-evidence release, not a claim of clinical validation, a completed systematic review, a trained model service, or demonstrated method superiority. The full proposed model performs strongly internally but substantially worse than the prespecified comparator on the held-out external benchmark.

- **6 major experimental phases (01–06)**, covering 11 named milestones (01A–C, 02A–C, 03A–B, 04, 05, 06).
- **23 historical Colab notebooks**, including targeted revisions, schema fixes, and a resumable literature retrieval variant. Phase 07 manuscript drafting and Phase 08 submission preparation are outside the experiment release.
- **16,500 original cell/annotation records**, 3,928 evaluated-protocol candidates and 1,259 connected leakage groups.
- **30 trained checkpoints**: five baseline architectures and five MorphoTrust-Net variants, three seeds each.
- **60 locked model–seed–domain evaluations**, generating 40,230 prediction rows over 1,341 distinct held-out benchmark cells.
- No raw microscopy data, cell-level identifiers or predictions, annotation overlays, private reviewer receipts, or weights are bundled.

## 1. Research purpose and questions

The central problem is whether an image-only cervical cytology classifier trained on one dataset maintains reliable discrimination and selective decision behavior when assessed on a different benchmark. Strong internal validation scores may hide dataset shift or dependence among crops. We therefore freeze the group-aware cohort, candidate architectures, comparator, model selection, calibration, and defer rules **before** opening the held-out cohorts.

**Primary question:** Does the full structural-fusion model improve external Herlev mean macro-F1 relative to the validation-selected EfficientNet-B0 comparator? The primary endpoint was specified before external test access.

**Secondary question:** What is the analogous full-minus-baseline difference on the internal SIPaKMeD held-out split?

**Exploratory questions:** Does the derivative representation add benefit compared with a masked RGB twin? Do a bounded uncertainty/disagreement gate and a support-weighted alignment loss improve transfer? Do validation-fitted temperatures or disagreement-adjusted confidence improve selective decision ordering and retention under shift?

This is a cell-level negative/benign-versus-abnormal **benchmark classification** task. A cell-level abnormal prediction does not diagnose cervical cancer, distinguish degrees of dysplasia, establish cancer risk, or recommend clinical treatment.

## 2. Input → model → output

| Element | Detailed specification |
|---|---|
| **Input** | RGB cell crop, aspect-ratio-preserving Lanczos resized and centered with black padding to 224 × 224. A binary geometric validity mask describes content versus padding, not biological segmentation. |
| **Visual representation** | Trainable ImageNet-initialized EfficientNet-B0, stages 3, 5, 8 (40, 112, 1280 channels); pooled per-stage projection to 64 dimensions, concatenated into a 192-dimensional vector. |
| **Structural representation** | Three fixed image-derived channels: luminance, normalized Sobel gradient magnitude and absolute four-neighbor Laplacian; valid-support masking. Four convolutional blocks (16/32/64/128), valid-area pooling, 64-dimensional embedding. No annotations or measured morphometrics are fed into the model. |
| **Fusion** | Independent visual and structural binary distributions; normalized Jensen–Shannon disagreement d; detached gate g = 1 − d; bounded residual correction δ = 2 tanh(h) learned from the concatenated embeddings. Fused margin = visual margin + gδ. |
| **Model output** | Binary logits and abnormal-class probability, two auxiliary logits, disagreement, gate, and correction. Label 0 = negative/benign; label 1 = abnormal benchmark appearance. |
| **Decision output** | Positive-class probability after validation-only scalar temperature scaling; predicted class at 0.5; calibrated standard confidence and exploratory JS-adjusted confidence; retain or defer based on frozen validation thresholds. |
| **Evaluation output** | Accuracy, macro-F1, sensitivity, specificity, ROC-AUC, average precision, Brier, NLL, ECE, AURC, class-specific coverage, retained risk, paired connected-group bootstrap contrasts and auditable aggregate tables. |

![Frozen architecture schematic](figures/architecture.png)

The name MorphoTrust-Net refers to this proposed image-derived structural representation. The experiment did **not** establish anatomical morphometry or trustworthy clinical decisions. See [detailed model and mathematics](docs/MODEL.md).

## 3. Datasets and leakage-controlled cohort

| Dataset | Original records | Modeling cohort | Research role |
|---|---:|---:|---|
| SIPaKMeD | 4,049 | 3,047 | Source-domain train, validation, internal test |
| Herlev | 917 | 881 | External-only test; no tuning |
| CRIC Cervix | 11,534 | 0 | Retained in inventory; coordinate and annotation readiness pending |
| **Total** | **16,500** | **3,928** | Image-only evaluation |

Original dataset sources: [SIPaKMeD](https://cs.uoi.gr/~marina/sipakmed.html), [DTU/Herlev institutional host](https://mde-lab.aegean.gr/index.php/downloads/), [CRIC Cervix collection](https://doi.org/10.6084/m9.figshare.c.4960286.v2). Obtain publisher data legally and honor each dataset's own terms. They are not redistributed under MIT.

| Split | Cells | Connected groups | Negative/benign | Abnormal |
|---|---:|---:|---:|---:|
| SIPaKMeD train | 2,127 | 522 | 1,176 | 951 |
| SIPaKMeD validation | 460 | 108 | 254 | 206 |
| SIPaKMeD internal test | 460 | 108 | 254 | 206 |
| Herlev external test | 881 | 521 | 238 | 643 |
| **Total** | **3,928** | **1,259** | **1,922** | **2,006** |

Conservative source, cluster and duplicate relationships were used to construct connected leakage groups. 694 near-duplicate candidate pairs were retained, including 37 cross-domain pairs. Three cross-domain components containing 1,283 cells were quarantined. These are *potential* leakage groups; no patient-level or slide-level independence was established. See [dataset and split audit](docs/DATA.md).

## 4. Experimental phases

The release groups all work into **six major phases**. Named subphases and revisions are not additional independent trials.

| Phase | Purpose | Input | Processing and output | Colab runtime |
|---|---|---|---|---|
| 01A | Literature retrieval and overlap audit | Search sources, cached metadata, prior audit ZIPs | 2,604 identified records; 551 duplicates; 2,053 candidates; 252 priority records; 40-item reviewer queue; targeted overlap evidence, PRISMA audit | CPU |
| 01B | Dataset acquisition | Official source URLs, prior literature audit, private Drive cache | Download/archive verification, label and annotation inventory, legal-use evidence, missing-file recovery | CPU |
| 01C | Integrity and morphology feasibility | Phase 01B audit, original images, contours, masks, coordinates | 16,500 preserved records; 7,249 verified/reused images; 16,198 annotation records; conservative duplicate groups; no measured morphology; 3,928 approved image-only candidates | CPU |
| 02A | Preprocessing and split freeze | Final 01C review ZIP, approved source images | 3,928 verified preprocessed images; 1,259 groups; training-only statistics; fixed train/val/internal/external partitions | CPU |
| 02B | Baseline training | 2,127 train + 460 validation inputs, frozen split | 15 training runs; five architectures × three seeds; validation-selected EfficientNet-B0, no held-out access | T4 GPU |
| 02C | Evaluation protocol lock | 02A and 02B results; validation predictions, 15 checkpoint files | Replay 15 validation runs; comparator and endpoint lock, temperature calibration and threshold preflight; no held-out access | T4 GPU |
| 03A | Proposed method freeze | 02A–02C results and verified original pretrained B0 weights | Exact source code, documented architecture, five planned variants, synthetic forward/backward smoke tests; no real-image fitting | T4 GPU |
| 03B | Proposed and ablation training | Frozen 03A architecture and development cohort | 15 runs (five variants × three seeds); 6,900 validation predictions; first run 14/15, completion resumed to 15/15 | T4 GPU |
| 04 | Uncertainty and selective decision lock | 30 validation checkpoints and predictions | 15 reused baseline + 15 fitted proposed temperatures; 60 standard / 24 exploratory thresholds; freeze before test | CPU |
| 05 | Locked internal and external evaluation | 30 checkpoints, 1,341 verified test images, final decision lock | 60 evaluations, 40,230 predictions; no training, calibration or threshold refit | T4 GPU |
| 06 | Statistical analysis | All verified prior experimental archives, locked predictions | Recomputed 60 metrics sets, 168 operating points, 18 paired contrasts; 419 inherited checksums verified, 109 output hashes checked for this release | CPU |

All revision-level notebook links, exact historical prerequisites, completion evidence, and differences between a revision and a new experiment are in [phase-by-phase execution guide](docs/PHASES.md).

## 5. Results (locked, three-seed mean)

| Model | Internal accuracy | Internal macro-F1 | External accuracy | External macro-F1 | External AUC |
|---|---:|---:|---:|---:|---:|
| Custom CNN | 92.90% | 92.86% | 56.41% | 48.30% | 0.4329 |
| ResNet-18 | 97.17% | 97.14% | 64.06% | 60.36% | 0.7193 |
| DenseNet-121 | 97.83% | 97.81% | 65.38% | 60.11% | 0.6566 |
| EfficientNet-B0 (primary comparator) | 98.12% | 98.09% | 73.02% | 61.92% | 0.6080 |
| MobileNetV3-Large | 96.74% | 96.71% | 64.89% | 54.78% | 0.5597 |
| **MorphoTrust-Net (full, predeclared)** | **97.83%** | **97.80%** | **60.20%** | **51.11%** | **0.5345** |
| Visual only | 97.39% | 97.36% | 65.42% | 56.88% | 0.5753 |
| RGB twin | 97.46% | 97.44% | 61.07% | 51.89% | 0.5311 |
| Ungated | 96.74% | 96.71% | 62.13% | 53.92% | 0.5523 |
| No alignment | 97.97% | 97.95% | 64.06% | 54.89% | 0.5669 |

![Internal and external locked macro-F1](figures/figure_1_cross_domain_macro_f1.png)

Primary external effect: **−10.81 percentage points**, full minus EfficientNet-B0, 95% paired connected-group bootstrap interval **[−13.97, −7.49]** (2,000 valid draws). The full model was inferior on this external benchmark. Secondary internal difference **−0.29 pp [−1.19, 0.57]** is inconclusive, not evidence of equivalence.

![Paired external bootstrap contrasts](figures/figure_2_external_paired_bootstrap.png)

The external full-model positive-class ECE decreased only from 0.3180 to 0.3083 with validation-only temperature scaling. External standard-confidence AURC was 0.3614, compared with 0.5103 for the JS-adjusted score (lower is better). At the nominal 90% validation coverage, the full standard-confidence score retained just 46.12% of external cells with 35.19% error on retained cells. This is not a recommended clinical decision threshold.

![External risk–coverage curves](figures/figure_risk_coverage_external_herlev.png)

Inspect [full results and definitions](docs/RESULTS.md) and the [aggregate evidence files](results/). Standard deviations, per-seed confusion matrices, per-run calibration, reliability bins, selective results and bootstrap contrasts are retained. No patient-level inference or superiority claim is supported.

## 6. Run the experiment or audit the published aggregates

**Public path (no data, no GPU, no credentials):** run the independent aggregate checks.

```bash
python scripts/verify_release.py
python scripts/check_aggregates.py
python -m unittest discover -s tests -v
```

These verify source/package hashes, notebook provenance, counts, classification metrics from released confusion matrices, paired point estimates, coverage counts, and selected calibration/decision summaries. They do not reconstruct patient-level records or recalculate the grouped bootstrap intervals from unavailable cell-level predictions.

**Full historical replay (authorized research environment):** follow [REPRODUCE.md](docs/REPRODUCE.md), open each notebook with Google Colab **File → Upload notebook**, select the stated CPU/T4 runtime, mount the researcher's Google Drive, and supply the exact preceding ZIPs and private files. Historical notebooks use SHA-256 guards tied to previously executed inputs. The published code is not a one-click fresh-data pipeline; new independent datasets/splits need a separate prespecified protocol and fresh approval. The private archives, checkpoints, images and receipts are intentionally not in GitHub. Do not change hash guards merely to force execution.

The software includes original model source [src/morphotrust_model_v1.py](src/morphotrust_model_v1.py), training and analysis notebooks, protocol JSON, and aggregate evidence. See [release checks](docs/REPRODUCE.md#public-aggregate-checks) and [data and licensing](docs/DATA.md#permissions-and-release-boundary).

## 7. Repository structure

```text
README.md
LICENSE
CITATION.cff
notebooks/      # 23 archival source notebooks by phase
src/            # exact SHA-256-bound frozen MorphoTrust-Net source
docs/           # detailed phase, dataset, model, results and reproducibility documentation
protocols/      # locks, archive digests, training normalization, source provenance
results/        # aggregate summaries, per-run confusion matrices, tests, readiness
figures/        # aggregate charts and vector architecture schematic
scripts/        # offline public-release and aggregate checks
tests/          # standard-library regression tests
SHA256SUMS.json
```

## 8. Responsible interpretation and citation

- Research use only. No verified patient identities or patient-level independent sampling.
- No anatomical segmentation or measured nucleus/cytoplasm morphology; CRIC remains pending and is not modeled.
- Literature retrieval is an unfinished screening audit: of 2,053 candidates, 40 shortlisted for review, zero formally adjudicated or independently Q1-verified. Related work includes direct overlap with structural fusion, uncertainty weighting and cross-dataset referral. See [literature status](docs/LITERATURE.md); no general novelty claim.
- Publication ethics, institutional determinations, contributor authorship and public data availability are distinct from project research-use decisions.
- No test-informed retuning to turn this negative result into a positive result. Future experimentation requires a new protocol and fresh independent evaluation cohort.

Use [CITATION.cff](CITATION.cff) to cite the research software; manuscript bibliographic details are unconfirmed and no DOI is invented. The software is released under [MIT](LICENSE); third-party data and pretrained weights retain their providers' terms. No manuscript submitted as part of this repository.

