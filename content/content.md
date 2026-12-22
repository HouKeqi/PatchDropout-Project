## Overview

A Vision Transformer (ViT) divides an image into patches and represents each patch as a token. At a fixed patch size, higher resolution produces more tokens. Because global self-attention compares each token with every other token, the attention score matrix grows quadratically with sequence length. PatchDropout reduces the sequence length during training by exploiting redundancy in visual information.

## Method

First, convert the patches into embeddings and add their original positional embeddings. During training, randomly select a subset of patch tokens uniformly without replacement before the first Transformer block. Adding positional information before selection allows each surviving token to retain its original spatial location. If a classification token ([CLS]) is present, always keep it outside the sampling process. At inference, every patch token is used. Figure 3 and Section 3.1 illustrate this workflow.

## Worked Example

Consider a 4 × 4 grid of 16 patches numbered from 1 to 16 in row-major order. A 50% keep rate retains eight patches, such as 2, 4, 5, 7, 10, 12, 13 and 15. With [CLS], the full sequence has 17 tokens and the training example has nine. For a single attention head, the score matrix shrinks from 17 × 17 = 289 entries to 9 × 9 = 81 entries. Inference uses all 17 tokens.

## Limitations

This calculation describes matrix size alone. Actual runtime, memory use and predictive accuracy require measurement. In their CSAW experiments, the authors found that retaining 25% of patches at 896 × 896 resolution yielded higher AUC and lower computational cost than retaining every patch (Table 1).

## References

- [Paper (WACV 2023)](https://arxiv.org/pdf/2208.07220)
- [Official implementation](https://github.com/yueliukth/PatchDropout)
