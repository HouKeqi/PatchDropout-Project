# Member 2 Work Notes

- Representative prompt: Draft a 200–300-word English explanation of PatchDropout using the shared 16-patch example and verified paper references.
- Output: `content.md` with five requested sections, an explanation of training and inference, an illustrative attention matrix calculation, and source links.
- Checks: Reviewed Sections 3.1 and 3.2, Figure 3's caption and labels, and Table 1 of the paper. Checked the official implementation repository README. A Python check confirmed the five headings, body length (253 whitespace-delimited words), eight distinct patch IDs, sequence lengths (17 and 9), matrix entry counts (289 and 81), and reference URLs.
- Edits: Clarified that positional embeddings precede sampling, [CLS] is excluded from sampling, and inference uses all patches. Limited the example to attention matrix dimensions and attributed the CSAW findings to Table 1.
- Review status: AI source and arithmetic checks completed. No human review or model training was performed.

## Round 2 — Small-target omission experiment

- Representative prompt: Derive the probability of omitting all target patches and verify it using 10,000 uniform samples per configuration across 20 configurations.
- Outputs: `miss.py` implements the combinatorial formula and seeded standard-library simulation, `miss.json` stores all raw counts and probabilities, and `miss.md` explains the derivation, observed results, and limitations.
- Checks: Ran the simulation once with Python 3.13.15. All 20 configurations, full-retention zero-omission cases, the K=1/M=8 theoretical value of 0.5, and count/probability consistency assertions passed. At M=8, K=1 yielded 4,997 misses and K=4 yielded 363 misses.
- Edits: Kept [CLS] outside the patch population and described complete patch omission as a coverage event. Preserved the first-round notes. No model training or manual review was performed.
