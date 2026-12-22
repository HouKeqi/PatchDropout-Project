# Interactive Demo Notes

**Key prompt**

> Build a standalone English PatchDropout demo with an original 4×4 scene. After adding positional embeddings, sample patch tokens without replacement in training, always keep [CLS], and show how the single-head attention matrix size changes.

**Output and changes**

- Built `demo.html` with an inline SVG mountain scene, numbered patch overlays, and native controls. The input sequence displays exactly the retained patch IDs and [CLS]. Gray cells show the locations of dropped patches.
- Added a 100% inference view with the sampling controls disabled. Returning to training restores the previous rate and sample. The image panels stack on narrow screens.
- Checked the sampling, positional embeddings, [CLS], and inference behavior against [Section 3.1 and Figure 3 of the paper](https://arxiv.org/pdf/2208.07220).

**Checks performed**

- Automated Edge checks opened the local HTML file and verified kept patches, sequence length, and attention matrix entries at 25% (4, 5, 25), 50% (8, 9, 81), 75% (12, 13, 169), and 100% (16, 17, 289). The checks also verified that numbered cells, gray cells, and token IDs agreed.
- Resample changed the selected positions while keeping the same count. Inference restored all 16 patches and disabled both sampling controls. Switching back restored the training selection.
- Checked for horizontal overflow at 320, 375, and 768 CSS pixels, and checked interaction and layout in a local iframe at 375 CSS pixels. Standalone interactions ran with networking disabled. These were automated browser checks.
