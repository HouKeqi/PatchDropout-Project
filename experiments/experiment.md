# Patch sampling on a 4 × 4 grid

Run `python experiments/experiment.py` from the repository root with Python 3.
The script uses only the standard library and writes [results.json](results.json) beside the script.

## Setup

IDs 1–16 label patches row by row after positional embeddings have been added.
Following [Section 3.1 and Figure 3](https://arxiv.org/pdf/2208.07220#page=3),
training samples uniformly without replacement. The script keeps the selected
IDs in their original order, as in the [reference implementation](https://github.com/yueliukth/PatchDropout/blob/main/scripts/patchdropout.py).
One `[CLS]` token always comes first and never enters the draw. Inference keeps all patches.

## Simulation results

One local random generator seeded with 42 produced the training samples in table order.
For a sequence of length L including `[CLS]`, one attention head has L × L score entries.

| Mode | Input keep rate | Patches kept | Sequence length | Score entries |
| --- | ---: | ---: | ---: | ---: |
| Training | 25% | 4 | 5 | 25 |
| Training | 50% | 8 | 9 | 81 |
| Training | 75% | 12 | 13 | 169 |
| Training | 100% | 16 | 17 | 289 |
| Inference | 50% | 16 | 17 | 289 |

At 50% during training, seed 42 kept IDs `2, 3, 4, 8, 9, 11, 12, 13`.
Repeating the sweep with seed 43 gave `2, 5, 6, 8, 10, 11, 12, 15`.
Both samples gave 9 tokens and 81 entries. Inference at the same input rate
kept all 17 tokens, giving 289 entries.

## Limits

This simulation only samples IDs and counts matrix entries. We did not train
or run a model. Matrix sizes alone cannot establish changes in speed, memory
use, or accuracy.
