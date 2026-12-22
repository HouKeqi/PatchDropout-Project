# PatchDropout on a small ViT

These are course project measurements on one NVIDIA GeForce RTX 4060 Ti.
Both experiments use a ViT with width 192, four pre-norm blocks, three heads,
an MLP ratio of four and a ten-class head. Each group starts from scratch.

## Run or resume

Use Python with a compatible PyTorch and torchvision pair. We used PyTorch
2.7.1 and torchvision 0.22.1 with CUDA 11.8. No pretrained weights are needed.
From the repository root, run

```sh
python -B experiments/v2/run.py
```

The default runs both experiments and writes JSON to
`~/.cache/patchdropout-v2/results/`. The dataset, progress logs and latest
checkpoint per rate stay under `~/.cache/patchdropout-v2/`. Rerun the same
command to skip completed groups and resume at the last saved epoch.
Use a new `--out` directory for a fresh run. The optional tasks are
`pilot`, `benchmark` and `cifar10`. The pilot checks lengths and estimates time.

Torchvision downloads CIFAR-10 on first use. If the official download fails,
place [this mirror archive](https://dataset.bj.bcebos.com/cifar/cifar-10-python.tar.gz)
in the cache root as `cifar-10-python.tar.gz`. We used that mirror and verified
the archive against torchvision's checksum before extraction.

## Method

Following [Section 3.1 and Figure 3](https://arxiv.org/pdf/2208.07220#page=3),
we add positional embeddings first. During training each image gets a uniform
sample of floor(rate × patch count) distinct patches, kept in spatial order.
The encoder sees only these tokens plus the first token, `[CLS]`. The 100%
path and all evaluations bypass sampling. Both experiments use BF16 autocast
with FP32 parameters, cross-entropy and AdamW (learning rate 0.0005, weight
decay 0.05). The script falls back to FP32 without BF16 support.

## A. Training steps

We reused synthetic inputs and labels on the GPU with batch 32 and patch
size 16. After five warmup steps, we timed 20 synchronized steps at a
constant learning rate. Each step clears gradients, runs the forward pass,
computes loss, backpropagates and updates weights.

| Image side | Keep | Median ms | Images/s | Peak MiB | Speedup |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 224 | 100% | 11.04 | 2898 | 272.6 | 1.00× |
| 224 | 75% | 9.04 | 3538 | 240.2 | 1.22× |
| 224 | 50% | 7.90 | 4052 | 183.4 | 1.40× |
| 224 | 25% | 8.06 | 3969 | 131.7 | 1.37× |
| 384 | 100% | 36.31 | 881 | 716.9 | 1.00× |
| 384 | 75% | 25.95 | 1233 | 582.0 | 1.40× |
| 384 | 50% | 17.68 | 1810 | 435.2 | 2.05× |
| 384 | 25% | 11.91 | 2687 | 293.7 | 3.05× |

[Benchmark data](benchmark.json) use batch × 1000 / median ms for throughput
and the same-resolution full-length median divided by each median for speedup.
Peak means CUDA memory allocated by PyTorch after resetting the peak counter
after warmup. It is null on CPU. At 224, 25% was slightly slower than 50%
in this run. Timing includes sampling overhead and can vary with system load.
Attention matrix dimensions alone cannot predict these timings.

## B. CIFAR-10 classification

We kept the original 32 × 32 images and used 4 × 4 patches. Per class, we
randomly selected 1,000 training and 200 validation images from the training
split. All groups shared the same initialization, split and batch order
(seed 42). An independent generator (seed 43) sampled patches. We normalized
RGB channels identically without augmentation and used batch 256 for 20 epochs
with cosine decay. Validation used all 64 patches each epoch. Each group used
the official 10,000-image test set once after epoch 20.

| Keep | Training seconds | Final validation | Final test |
| ---: | ---: | ---: | ---: |
| 100% | 19.22 | 53.25% | 52.02% |
| 75% | 12.99 | 56.85% | 55.16% |
| 50% | 13.04 | 56.95% | 56.69% |
| 25% | 12.95 | 56.35% | 53.63% |

[Classification data](cifar10.json) include every epoch's mean training loss
and validation accuracy. Training time excludes data preparation, evaluation
and checkpoint writes. The 50% group finished 4.67 percentage points above
the full-length group on the test set. One seed and a small training subset
cannot establish statistical significance or an optimal keep rate.
