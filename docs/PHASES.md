# Phase-by-phase experimental protocol

## Overview and dependency order

Six major phases 01–06 are implemented through 11 named milestones and 23 archival notebooks. Revision notebooks document repair or targeted review of the same data, not independent tests. Phase 07 is manuscript writing, not another experimental run. Phase 08 is submission readiness and is not part of this release.

```mermaid
flowchart TD
    A[01A Literature audit] --> B[01B Acquire datasets]
    B --> C[01C Integrity, semantic review, eligibility]
    C --> D[02A Preprocess and freeze groups]
    D --> E[02B Baseline development]
    E --> F[02C Validation replay and protocol lock]
    F --> G[03A Architecture and ablation freeze]
    G --> H[03B Proposed training]
    H --> I[04 Validation-only calibration and decision lock]
    I --> J[05 Locked internal and external evaluation]
    J --> K[06 Recompute statistics and aggregate evidence]
    L[Herlev external: sealed] --> J
```

Each notebook documents exact inputs, automatically downloads its results ZIP where appropriate, and provides audit/test functions. CPU refers to Colab hardware accelerator None; use T4 GPU for only the GPU stages. Refer to [reproduction guide](REPRODUCE.md) before running, especially because historical notebooks require exact private upstream ZIPs and Drive caches.

## Major Phase 01 — literature, acquisition, integrity

### 01A: Literature retrieval and research positioning (CPU)
**Purpose:** establish the landscape and identify overlapping methods without falsely asserting novelty or publication eligibility.

**Input:** bounded queries to bibliographic sources, existing metadata, legal open-access links, prior audit ZIPs. **Processing:** retain source provenance; remove/flag duplicates; repair metadata; cache requests and bounded retries; rank relevance; inspect retrieved excerpt evidence; build reviewer worksheets; keep indexing/quartile evidence distinct from eligibility. **Output:** 2,604 original records, 551 duplicate removals, 2,053 retained candidates, 252 high priority, 40-item queue; 527 successful inherited API requests, 81 failed, 44 XML and 544 excerpts, targeted overlap, BibTeX and retrieval audit. Screening and true quartile evidence remain pending.

| Revision | Intent | Notebook |
|---|---|---|
| Initial | Bounded retrieval and deduplication | [Literature Audit](../notebooks/01A-literature/MorphoTrust_Net_Phase01A_Literature_Audit.ipynb) |
| R1 | Checksum, repair and prioritize; reviewer worksheets | [R1](../notebooks/01A-literature/MorphoTrust_Net_Phase01A_R1.ipynb) |
| R2 | Bounded requests, publication verification, legal text evidence | [R2](../notebooks/01A-literature/MorphoTrust_Net_Phase01A_R2.ipynb) |
| R2 optimized | Alternative performance/resume implementation (not the historical R2 output used for R3) | [R2 optimized](../notebooks/01A-literature/MorphoTrust_Net_Phase01A_R2_Optimized.ipynb) |
| R3 | Reuse prior successful requests; selectively retry failures; candidate gap matrix, 40-item shortlist, pending review | [R3](../notebooks/01A-literature/MorphoTrust_Net_Phase01A_R3.ipynb) |

Completed historical 01A-R3 output: MorphoTrust_R3_20261215T131746021863Z.zip. It is private. See [PRISMA audit](prisma_retrieval_audit.json).

### 01B: Dataset acquisition (CPU)
**Purpose:** obtain datasets from legal source links, validate actual downloaded files, identify acquisition defects. **Input:** R3 research baseline, SIPaKMeD/Herlev/CRIC publisher/institutional archives and annotations, existing Drive cache. **Processing:** legal-source discovery, checksum verification, image inspection, extraction, inventory, label compatibility, source identifier visibility, quarantine duplicate risks. **Output:** private raw data cache, audit metadata, source/annotation inventories, missing-file report; not training-ready by itself.

- [Initial 01B](../notebooks/01B-acquisition/MorphoTrust_Net_Phase01B_Dataset_Acquisition.ipynb): legal source acquisition, resume and manual fallback.
- [01B-R1](../notebooks/01B-acquisition/MorphoTrust_Net_Phase01B_R1.ipynb): reuses Herlev, fixes Windows-style SIPaKMeD URL paths / 7z extraction, Figshare download_url parsing and publisher-MD5 CSV/JSON retrieval; 917 image/annotation candidates paired.

Historical named inputs: MorphoTrust_01B_20261215T134259Z.zip → MorphoTrust_01B_R1_20261215T144956Z.zip.

### 01C: Integrity, morphology and protocol eligibility (CPU)
**Purpose:** qualify actual records, not invent missing data, segmentation semantics or patient identifiers. **Input:** 01B-R1 inventory, raw images, annotations, publisher documentation and real reviewer decisions. **Processing:** check image–annotation joins; parse contour geometry, semantic masks and nested CRIC schema; verify coordinate origin alternatives; generate private overlays; investigate near-duplicates with SSIM; conservative graph components; human review and label/licence gates. **Output:** all 16,500 records retained; 7,249 images and 16,198 annotations verified/reused; 16,196 contour records; 917 Herlev pairs; CRIC CSV/JSON matches 11,534; 694 near-duplicate pairs (37 cross-domain), 1,283 quarantine. **No** morphology measurements. Only 3,928 nonquarantined image-only candidates proceeded. Other cells are retained with pending/withheld reasons.

| Revision | Purpose / key issue | Notebook |
|---|---|---|
| Initial | Recover missing CRIC files, reconstruct clusters, coordinate joins/annotations, duplicate review | [01C](../notebooks/01C-integrity/MorphoTrust_Net_Phase01C_Integrity_and_Morphology.ipynb) |
| R1 | Contour semantics, Herlev palette, SSIM evidence and visual inspection | [R1](../notebooks/01C-integrity/MorphoTrust_Net_Phase01C_R1_Morphology_Validation.ipynb) |
| R2 | Correct comma-separated contour parsing and geometry; reuse SSIM evidence | [R2](../notebooks/01C-integrity/MorphoTrust_Net_Phase01C_R2_Final_Morphology_Validation.ipynb) |
| R2.1 | Targeted nested CRIC schema fix, same R1 input; historical repair source | [R2.1](../notebooks/01C-integrity/MorphoTrust_Net_Phase01C_R2_1_Cric_Schema_Fix.ipynb) |
| R3 | Actual nested fields image_id/image_doi/image_name/classifications/cell_id/bethesda_system/nucleus_x/nucleus_y; CSV/JSON equivalence and optional approvals | [R3](../notebooks/01C-integrity/MorphoTrust_Net_Phase01C_R3_Semantic_Approval_and_Finalization.ipynb) |
| R4 | Targeted recheck 104 flagged contours; evidence-based review and conservative graph | [R4](../notebooks/01C-integrity/MorphoTrust_Net_Phase01C_R4_Evidence_Based_Morphology.ipynb) |
| R5 | Reuse 164 private panels and verified documentation, conditional extraction only after actual approval | [R5](../notebooks/01C-integrity/MorphoTrust_Net_Phase01C_R5_Targeted_Evidence_and_Approval.ipynb) |
| R5 final | Real scope and 18 label mappings confirmed; unresolved anatomical semantics and CRIC retained pending; explicitly distinguish N/C area ratio and nuclear area fraction | [Reviewer finalization](../notebooks/01C-integrity/MorphoTrust_Net_Phase01C_R5_Reviewer_Finalization.ipynb) |

The public finalization notebook is intentionally adapted to require the authentic original private authorization receipt, not embedded personal text. It cannot generate a replacement or claim new researcher approval. All other notebook cell sources are preserved with outputs/metadata stripped. The exact original notebook remains private with the researcher. [Notebook source provenance](../protocols/notebook_provenance.json) records original and public hashes.
The final reviewed private output is MorphoTrust_01C_R5_Final_Review_20261217T014802684432Z.zip. 01C does not train.

## Major Phase 02 — protocol and baseline

### 02A: Preprocess and freeze (CPU)
[Notebook](../notebooks/02-development/MorphoTrust_Net_Phase02A_Preprocessing_and_Leakage_Aware_Splits.ipynb)

**Purpose:** produce a reproducible image-only model cohort with no test leakage. **Inputs:** exact 01C final-review ZIP, 129 ledger entries, 3,928 eligible source images and inherited conservative component IDs. **Model:** no ML fitting. **Process:** verify each source image and label/group membership; deterministic group-stratified source partition with a fixed seed; reserve eligible Herlev entirely external; resize/pad; training-only normalization. **Output:** 3,928 verified processed images, 1,259 groups, frozen split manifest, training-only RGB statistics, complete leakage audit. 8/8 offline checks. 02A result: MorphoTrust_02A_20261217T023216798262Z.zip.

### 02B: Train baseline models (T4 GPU)
[Notebook](../notebooks/02-development/MorphoTrust_Net_Phase02B_Baseline_Training.ipynb)

**Purpose:** establish validation-selected reference performance before testing. **Inputs:** exact 02A ZIP and private processed development images; verified pretrained weights. **Model:** custom CNN, ResNet-18, DenseNet-121, EfficientNet-B0, MobileNetV3-Large. **Process:** three seeds, identical development protocol; validation checkpoint selection, no held-out image forwards. **Output:** 15/15 training runs completed, 15 private selected checkpoints, validation metrics, immutable comparator selection. EfficientNet-B0 validation macro-F1 mean 0.980213. 6/6 offline checks. 02B result: MorphoTrust_02B_20261217T114235711318Z.zip.

### 02C: Freeze evaluation and replay baseline validation (T4 GPU)
[Notebook](../notebooks/02-development/MorphoTrust_Net_Phase02C_Locked_Evaluation.ipynb)

**Purpose:** prevent post-hoc endpoint changes. **Inputs:** exact 02A and 02B ZIPs, 460 validation images, 15 baseline checkpoints and predictions. **Process:** verify 6,900 validation prediction rows and metrics; re-evaluate 15 checkpoint validation runs; lock primary comparator/endpoints; baseline validation-only scalar temperatures and thresholds. **Output:** evaluation specification and baseline decision preflight; 15 validation replays; 5/5 offline checks; no test release. 02C result: MorphoTrust_02C_20261217T120502102418Z.zip.

## Major Phase 03 — proposed model development

### 03A: Architecture and methodological freeze (T4 GPU)
[Notebook](../notebooks/03-model/MorphoTrust_Net_Phase03A_Proposed_Architecture_and_Methodological_Freeze.ipynb)

**Purpose:** specify model and controls before outcome access. **Inputs:** exact 02A–02C archives, original verified pretrained B0 state, literature overlap evidence. **Model:** full visual/structural fusion plus visual-only, RGB-twin, ungated, no-alignment. **Processing:** shape, gradient, mask and synthetic numerical tests; freeze source hash, hyperparameters, objective and variants; complexity estimate. **Output:** model source and design lock, five synthetic complexity records, 15 planned proposed runs, 6/6 offline tests, zero real images opened. 03A result: MorphoTrust_03A_20261217T123210242654Z.zip.

### 03B: Train variants and ablations (T4 GPU)
[Notebook](../notebooks/03-model/MorphoTrust_Net_Phase03B_Proposed_Model_Training_and_Ablation.ipynb)

**Purpose:** isolate contributions without selecting a favorable test result. **Inputs:** exact 02A–03A archives, verified development images and B0 initialization. **Model:** all five frozen variants. **Processing:** persistent checkpoint recovery, deterministic same seeds, validation-only model selection. **Outputs:** first 03B run 14/15 complete, 6,440 validation predictions; resumed final run 15/15 complete, 6,900 predictions, 171 recorded proposed epochs and 15 selected private checkpoints. No test access. The partial archive MorphoTrust_03B_20261217T150902707755Z.zip is historical only; final archive MorphoTrust_03B_20261217T170212576870Z.zip feeds Phase 04.

## Major Phase 04 — uncertainty and selective decision making (CPU)
[Notebook](../notebooks/04-calibration/MorphoTrust_Net_Phase04_Uncertainty_Calibration_and_Selective_Decision_Making.ipynb)

**Purpose:** freeze all probability calibration and decision scores using development-only evidence. **Inputs:** 02A–03B verified archives, 15+15 checkpoints and validation predictions. **Model/algorithm:** temperature minimization of unweighted NLL in [0.05,20], standard confidence and exploratory JS-adjusted confidence (two-branch models only). **Outputs:** 13,800 calibrated validation predictions; 15 reused baseline and 15 newly fitted proposed temperatures; 60 standard thresholds, 24 exploratory thresholds; 8/8 offline checks. No test release or recalibration. Final decision lock frozen. 04 archive: MorphoTrust_04_20261217T171515201695Z.zip.

## Major Phase 05 — locked internal and external evaluation (T4 GPU)
[Notebook](../notebooks/05-evaluation/MorphoTrust_Net_Phase05_Locked_Internal_and_External_Evaluation.ipynb)

**Purpose:** execute the prespecified endpoint once all readiness checks pass. **Inputs:** exact six completed experimental ZIPs 02A–04, 30 verified checkpoints, frozen split, 460 internal and 881 external images. **Processing:** strict checkpoint/model preflight, source/preprocessed image verification, 30 models-by-seed on each of two domains; fixed thresholds and temperature scaling; no new model training, no refitting. **Output:** 60/60 evaluations, 40,230 predictions, aggregate confusion/metrics, selective outputs, 13/13 offline checks, bootstrap records and readiness. No clinical referral validation. 05 archive: MorphoTrust_05_20261218T011349013443Z.zip.

## Major Phase 06 — statistical analysis and evidence (CPU)
[Notebook](../notebooks/06-analysis/MorphoTrust_Net_Phase06_Statistical_Analysis_and_Manuscript_Evidence.ipynb)

**Purpose:** independently recompute reported statistics and preserve negative as well as positive findings. **Inputs:** exact seven completed experiment ZIPs plus 01A-R3 literature archive; 40,230 held-out predictions and frozen locks. **Processing:** validate 419 inherited checksum entries, classification (60), calibration (60), selective points (168), reliability bins (1,800), AURC (144), bootstrap contrasts (18); 2,000 paired group draws per domain; verify consistency. **Outputs:** six original aggregate plots, aggregate CSVs, primary effect, claim matrix, reproducibility metadata and six passed offline checks. No model training, new inference or refitting. 06 archive: MorphoTrust_06_20261218T012705613645Z.zip. All 109 output checksums were verified again during this release. The primary external result is unfavorable to full MorphoTrust-Net; retain that result.

## Milestone counts and execution order

The chronological dependencies are preserved by the notebooks' declared baseline names, not by sorting filenames alone. Early name suffixes “(1)” were removed for repository names. If the source ZIP or a private file is missing or does not match, stop; do not bypass integrity guards.
