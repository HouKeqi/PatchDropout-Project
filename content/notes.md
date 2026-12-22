# Member 2 Work Notes

- Representative prompt: Draft a 200–300-word English explanation of PatchDropout using the shared 16-patch example and verified paper references.
- Output: `content.md` with five requested sections, an explanation of training and inference, an illustrative attention matrix calculation, and source links.
- Checks: Reviewed Sections 3.1 and 3.2, Figure 3's caption and labels, and Table 1 of the paper. Checked the official implementation repository README. A Python check confirmed the five headings, body length (253 whitespace-delimited words), eight distinct patch IDs, sequence lengths (17 and 9), matrix entry counts (289 and 81), and reference URLs.
- Edits: Clarified that positional embeddings precede sampling, [CLS] is excluded from sampling, and inference uses all patches. Limited the example to attention matrix dimensions and attributed the CSAW findings to Table 1.
- Review status: AI source and arithmetic checks completed. No human review or model training was performed.
