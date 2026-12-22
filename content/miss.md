# Small-Target Patch Omission

## Probability model

PatchDropout selects a uniform subset of patch tokens after adding positional embeddings during training (paper Section 3.1 and Figure 3). Consider an image with N = 16 patches, of which K contain a target. There are C(N, M) equally likely ways to retain M patches. Complete omission occurs when every retained patch comes from the N − K patches outside the target. Therefore,

**P(miss) = C(N − K, M) / C(N, M)**

when M ≤ N − K, and zero otherwise. The always-retained [CLS] token is excluded from N.

## Simulation and results

From the repository root, run `python3 content/miss.py`. The standard-library simulation uses seed 42 and 10,000 trials per configuration across 20 combinations. Results are saved to `content/miss.json`.

At M = 8, a target covering one patch has a theoretical omission probability of 50%, with 4,997 observed misses (49.97%). For K = 4, the theory predicts approximately 3.85%, and 363 misses were observed (3.63%). Smaller regions have fewer opportunities to survive sampling. With all 16 patches retained, every tested target survives.

## Limitations

Finite simulations can produce zero misses even when the theoretical probability is positive. This experiment measures patch coverage under uniform sampling. Classification and detection performance require separate model experiments. During inference, PatchDropout restores all patch tokens.
