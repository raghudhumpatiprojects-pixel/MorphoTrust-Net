# Data, provenance, inclusion and leakage controls

## Research target

The target is a two-class cell-picture benchmark label. Native labels are harmonized for the experiment; this is not clinical diagnosis, HPV status, cancer risk, CIN grade, patient outcome or histology.

| Dataset | Negative/benign (0) | Abnormal (1) |
|---|---|---|
| SIPaKMeD | superficial, parabasal, metaplastic | koilocytotic, dyskeratotic |
| Herlev | normal superficial (native normal_superficiel), normal intermediate, normal columnar | light dysplastic, moderate dysplastic, severe dysplastic, carcinoma in situ |
| CRIC (retained, excluded from modeling) | negative for intraepithelial lesion | ASC-US, ASC-H, LSIL, HSIL, SCC |

Exactly 18 native label mappings and three research scopes were explicitly confirmed in the original project. No independent clinical expertise, ethics approval, legal adjudication or permission to redistribute is implied. The private signed-context receipt is not included.

## Acquisition provenance

- SIPaKMeD: official dataset [University of Ioannina](https://cs.uoi.gr/~marina/sipakmed.html). Original citation: Plissiti et al., ICIP 2018, [DOI](https://doi.org/10.1109/ICIP.2018.8451588). Five native classes; 4,049 original cell records. Phase 01B-R1 repaired Windows-like URL fragments and 7z extraction; later phases associated cell crops with their original cluster images.
- Herlev: [MDE-Lab download page](https://mde-lab.aegean.gr/index.php/downloads/) hosting DTU/Herlev resources; cite [Jantzen et al. (2005)](https://orbit.dtu.dk/en/publications/pap-smear-benchmark-data-for-pattern-classification/). 917 original cell/annotation candidate pairs. RGB palette semantics remained unconfirmed, so no anatomical measurement.
- CRIC Cervix: [publisher collection](https://doi.org/10.6084/m9.figshare.c.4960286.v2), [dataset article](https://doi.org/10.1038/s41597-021-00933-8). 400 original smear fields and 11,534 annotated cells in CSV/JSON. The first acquisitions addressed download URL parsing and missing images. Later audit matched 11,534 CSV/JSON records and verified publisher MD5. Both 0-based and 1-based coordinate hypotheses were in bounds for all 11,534 rows, but the README dimension discrepancy and mapping convention remained unresolved. Four repeated-center groups (8 records) were held. CRIC has zero modeled cells.

## Cohort flow (all original records preserved privately)

| Category | SIPaKMeD | Herlev | CRIC | Total |
|---|---:|---:|---:|---:|
| Original | 4,049 | 917 | 11,534 | 16,500 |
| Cross-domain quarantine | 1,002 | 36 | 245 | 1,283 |
| Coordinate-origin hold (CRIC after quarantine) | 0 | 0 | 11,281 | 11,281 |
| Repeated-center hold (CRIC after quarantine) | 0 | 0 | 8 | 8 |
| Image-only eligible | 3,047 | 881 | 0 | 3,928 |

Private integrity audit reused 7,249 verified/stat-cached image files and 16,198 annotation records. SIPaKMeD had 16,196 parsed contour records after parser repairs, 104 flagged rechecks (including 72 invalid polygons). 917 Herlev segmentation candidates were paired. No semantic approval was inferred from the palette or filename. No morphological features were extracted.

### Connections versus identity

The leakage controls combine available source/cluster relations and perceptual-hash / SSIM duplicate evidence. There are 694 retained candidate pairs, including 37 cross-domain pairs. Candidate duplicates are not automatically adjudicated as the same cell. The Phase 01C-R4 conservative graph has 1,658 components; three cross-domain components are quarantined. The original largest component had 1,256 cells. After eligibility, the 3,928 candidates have 1,259 groups. Groups are observation-level conservative units; no verified patient identifiers were discovered.

### Frozen splits and transformation

Deterministic joint group-stratification, seed 20261217, nominal 70/15/15 for SIPaKMeD. No group spans any split; Herlev is never a training or calibration domain. See [cohort_flow.csv](../results/cohort_flow.csv) and [withheld_record_counts.csv](../results/withheld_record_counts.csv). Postprocessing audit checked all 3,928 actual source SHA-256, processed-file SHA-256 and processed-pixel SHA-256 keys with zero cross-split violations under those checks. This does not guarantee no biological or patient overlap.

Convert to RGB, use Lanczos interpolation, nearest-half-up dimension rounding, preserve aspect ratio and center with zero padding. The geometric validity mask is the unpadded rectangle transformed in synchrony with augmentations. It is NOT a nucleus/cytoplasm mask. Train-only per-channel population means and SD (pixels divided by 255; padding included):
- mean: [0.4476360885, 0.4306793190, 0.5087993457]
- std: [0.2834463430, 0.2747151643, 0.3090298769]

The exact [normalization record](../protocols/training_normalization.json) and [frozen split policy](../protocols/frozen_protocol.json) are published, not the row-level manifests.

## Permissions and release boundary

MIT applies to project software and original accompanying documentation. It does not cover dataset files, third-party code or model weights with their own terms. SIPaKMeD and Herlev academic/research benchmarking sources were reviewed in the project; public redistribution permission was not established. CRIC publisher collection is CC BY 4.0; this project nevertheless does not redistribute raw records. Independent researchers must consult the current source terms and obtain any needed institutional approvals. Researcher confirmation is not certification or medical approval.

The repository omits raw/preprocessed images, annotations and crop coordinates, original source archives, row-level manifests, private inspection panels, DOI/XML cache text, per-cell predictions, actual reviewer statements/receipts, checkpoints, and user-specific Drive content. [Archive digests](../protocols/historical_archive_inventory.json) identify privately retained exact inputs. No patient identity reconstruction is attempted.
