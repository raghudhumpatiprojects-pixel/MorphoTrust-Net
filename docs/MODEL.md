# Model specification and training

The exact frozen implementation is [morphotrust_model_v1.py](../src/morphotrust_model_v1.py) (SHA-256 1ddb28d29603ddb14dcba4ee61283a31cef3b83ccdc3ea4b87ea723e0a3f891d). See [design lock](../protocols/proposed_design_lock.json) and [training lock](../protocols/proposed_training_protocol_lock.json). The graph uses one trainable B0 visual backbone and one short structural encoder with fixed operators rather than a segmentation foundation model or actual morphometric features.

## Inputs and streams

An input batch is RGB tensor of shape [B,3,224,224] with values in [0,1], plus geometric mask [B,1,224,224]. The visual encoder normalizes RGB by training-only means and SD. EfficientNet-B0 initialized from verified torchvision IMAGENET1K_V1 weights; stages 3, 5, 8 are pooled spatially, linearly projected with GELU and LayerNorm individually to 64 dimensions and concatenated (192-D).

The second representation is constructed from the same RGB image:
- Luminance L = 0.299R + 0.587G + 0.114B.
- Sobel x and y kernels divided by 8; gradient magnitude = clip(sqrt(dx²+dy²+1e−12)−1e−6,0,1).
- Absolute four-neighbor Laplacian divided by 4 and clipped to [0,1].
- Luminance masked on geometric support; derivative channels require full valid 3×3 support, zero elsewhere. This avoids synthetic padding edges.

The small encoder uses 3×3 stride-two convolution, padding 1, bias-free, batch normalization, SiLU, 16/32/64/128 channels. Validity-weighted pooling divides by valid area (clamped 1e−6) and projects to 64-D with linear/GELU/LayerNorm.

## Disagreement and bounded fusion

Each branch has an auxiliary two-class linear head (dropout 0.2). For branch probabilities P_v and P_s, Q = (P_v + P_s)/2. The normalized Jensen–Shannon divergence is:

d = [KL(P_v || Q) + KL(P_s || Q)] / (2 ln 2).

It is numerically clipped into [0,1]. The fusion MLP processes the 192+64=256 dimensional concatenated embedding with a 64-D GELU layer, dropout 0.2 and one scalar h. δ = 2 tanh(h). Gate g = 1 − detach(d). Visual margin a_v = visual abnormal logit minus negative logit. Fused margin a_f = a_v + gδ; fused logits = [−a_f/2, a_f/2]. The correction is bounded by two logit units. The gate is agreement between views of the same image, not an identified decomposition of uncertainty.

Training loss for full model:

L = CE_w(fused,y) + 0.25 CE_w(visual,y) + 0.25 CE_w(structure,y) + 0.05 mean(detach(P_v(y)P_s(y)) d).

Class weights = (0.9043367347, 1.1182965300), derived from 2,127 training images. Alignment encourages agreement when both branches support the observed target; it does not guarantee correctness.

## Experimental controls

| Condition | Visual branch | Other branch | Disagreement gate | Alignment |
|---|---|---|---|---|
| full (primary) | B0 multiscale | fixed derivatives | detached 1−d | 0.05 |
| visual_only | B0 multiscale | absent | absent | absent |
| rgb_twin | B0 multiscale | masked RGB, matched encoder | detached 1−d | 0.05 |
| ungated | B0 multiscale | fixed derivatives | 1 | 0.05 |
| no_alignment | B0 multiscale | fixed derivatives | detached 1−d | 0 |

Visual-only uses weighted CE alone, unlike the two-branch objective. Separately trained baseline models: Custom CNN (no pretrained weights), ResNet-18, DenseNet-121, EfficientNet-B0, MobileNetV3-Large. EfficientNet-B0 was chosen on validation macro-F1 as fixed primary comparator, not chosen after test.

## Training setup

- Splits: 2,127 source train and 460 source validation; test images withheld.
- Three seeds: 20261217, 20261218, 20261219; 15 baseline + 15 proposed runs.
- AdamW, learning rate 3e−4, weight decay 1e−4, FP32 batch size 32, no scheduler; 20 epochs maximum, patience 5.
- Training-only independent horizontal/vertical flips (p=0.5 each); uniformly sampled rotation ±10°, RGB bilinear, geometric mask nearest; zero fill.
- Trainable backbones, prescribed ImageNet weights freshly loaded, not the fine-tuned comparator. Deterministic algorithms enabled; TF32 off. Proposed per-epoch RNG seed = seed + 100003×epoch. Validation without random augmentation.
- Checkpoint selection: highest validation macro-F1, then lowest globally weighted CE; earliest exact tie.
- Development-only training on Tesla T4. No held-out image forwards during 02B, 02C, 03A, 03B or 04.
- Full model 4,222,865 trainable parameters, estimated conv/linear MACs 435,228,960; visual-only 4,100,158 / 384,626,784. Synthetic timing excludes data loading and is not operational latency.

## Inference output and selective decision

The model returns fused and auxiliary logits, normalized disagreement, detached gate and correction. Calibrated probability p = sigmoid(a_f/T). T is fitted on validation unweighted NLL within [0.05,20] with bounded log-temperature optimization; positive T preserves sign and fixed 0.5 classifications. Standard score c = max(p,1−p); exploratory score c_JS = c(1−d).

For each seed and score, use the kth descending validation score at k=ceil(q×460) for q=0.9 or 0.8, retaining ties. Freeze the thresholds, evaluate realized coverage in each held-out cohort, and defer those below threshold. No external recalibration. A referral/defer flag is a computational output, not a clinical action recommendation.

The actual results require caution: the full architecture did not improve the primary external benchmark. Model design and evaluation are transparent; the word “Trust” is a project name, not a performance certificate.
