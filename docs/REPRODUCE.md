# Reproduction guide

## Two reproducibility paths

### Public aggregate checks
Anyone with Python 3.10+ can inspect the repository without a GPU, credentials, data download or private files:
```bash
python scripts/verify_release.py
python scripts/check_aggregates.py
python -m unittest discover -s tests -v
```
All checks are standard-library only. The release verifier checks file hashes and notebook provenance. The aggregate checker derives classification metrics from per-seed confusion counts, recalculates summaries and primary point contrast, cross-checks public calibration and coverage summaries, checks expected rows and validates stored bootstrap interval metadata. Group-level interval recomputation requires the private per-cell held-out predictions, which are not published. These checks are **not** a new full training run, model inference test, or external patient validation.

### Original historical experiment replay
Authorized researchers with the original private source data, exact archive files and private checkpoints can run the historical notebooks:

1. Get the repository, then download the relevant notebook and open it in Google Colab via File → Upload notebook.
2. **CPU stages:** Runtime → Change runtime type → hardware accelerator None. 01A–01C, 02A, 04 and 06.
3. **GPU stages:** choose T4 GPU (or compatible CUDA GPU subject to deterministic compatibility). 02B, 02C, 03A, 03B, 05. Do not use TPU. 02C and 03A use GPU for replay / synthetic preflight, not full training.
4. Mount your own Google Drive, recover the original private data/cache from authorized storage, and configure paths. The notebooks prompt for exact named upstream ZIP(s) when needed. Do not publish or paste credentials, image files, manifests or reviewer receipts.
5. Run in order and preserve each output ZIP, private processed images and checkpoints. When a notebook requires a matching source digest, missing or changed files are blockers.
6. Historical notebooks are SHA-bound to an already executed run. The full exact replay cannot be independently performed with this public repository alone. A new experiment on newly acquired data needs authorized data, new reviewer review, new provenance, and an independently preregistered split/protocol, not overwritten historical hashes. Do not retrain using these exposed external results and call it a fresh independent test.
7. The released Phase 01C finalization notebook has a public-privacy adaptation: supply the authentic historical authorization receipt via environment variable MORPHOTRUST_AUTHORIZATION_JSON. Do not create a substitute; the original digest is enforced. New users must follow a separate ethical review process.

See [phase guide](PHASES.md) for notebooks and milestones. Original ZIPs are not included. [historical archive inventory](../protocols/historical_archive_inventory.json) records available privately verified hashes, sizes, CRC checks, and internal flat ledgers verified where supported. Exact expected digests for the seven experimental archives and literature archive are in [Phase 06 reproducibility manifest](../results/reproducibility_manifest.json).

## Runtime and dependency record

The notebooks are self-contained source and include dependencies/configuration cells. The actual Phase 05 execution record:
- Python 3.13.18, torch 2.14.1+cu130, torchvision 0.29.1+cu130, Tesla T4 GPU.
- numpy 2.4.6, pandas 2.2.3, scipy 1.16.3.
- Phase 06 CPU: Python 3.12.16, numpy 2.3.5, pandas 2.2.3, scipy 1.17.0.
- Phase 02A Pillow 13.0.0, exact normalization and data scaling recorded in frozen protocol.

These versions describe the historical environment. Colab runtime and package availability can change. Do not claim a different environment is bit-for-bit identical. For standalone architecture inspection, install compatible PyTorch + torchvision + numpy + Pillow; model import does not download data or pretrained weights. For a synthetic forward pass, use:
```python
import torch
from src.morphotrust_model_v1 import MorphoTrustNet

model = MorphoTrustNet("full").eval()
with torch.no_grad():
    result = model(torch.zeros(1,3,224,224), torch.ones(1,1,224,224))
print(result["logits"].shape)  # [1, 2], untrained synthetic input
```
Random initialization is not a valid trained classifier. This demonstration generates no research result. No checkpoint files are bundled. Historical offline tests from actual Phase 05/06 are retained; the public release checks are separately identified.

## Safe artifact publication

Use scripts/verify_release.py before uploading. Keep SHA256SUMS.json with the exact release. A manifest mismatch means a file was changed; investigate and version any change rather than silently rewriting history. The public release adds documentation, source cleanup and aggregate verification; source training code and locked data results remain unchanged. MIT licence applies to project software, not third-party source datasets or pretrained weights.

The manuscript and submission materials are deliberately omitted: this is the experimental record preceding manuscript submission.
