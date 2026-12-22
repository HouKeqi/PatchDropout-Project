# Sampling experiment notes

- Key prompt — Simulate PatchDropout on 16 position IDs using Python's standard library. Keep one `[CLS]` and check whether a second seed changes the sample at 50% while preserving its size.
- Work — Added the sampling script, saved five seed-42 runs in JSON, and documented the results. Kept seed 43 as a separate check and labeled the counts as matrix sizes only.
- Checks — Reviewed Section 3.1, Figure 3, and the reference code. Ran Python 3.12.0 from the repository root and the experiment directory. Both runs passed the ID, `[CLS]`, inference, and size assertions and produced byte-identical JSON. Seed 43 changed the 50% sample while preserving 9 tokens and 81 entries. A separate check verified the JSON fields, all five table rows, and that sampling left the global random state unchanged.
