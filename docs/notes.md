# Team lead notes for phase 02-B

- **Key prompt (abridged)** — Prepare the English page around “How does keeping half the patches change attention size?” Label the calculation as a worked example and leave space for the method figure, demo, and experiment table.
- **Output** — Responsive layout, section navigation, an inline decorative landscape, and a comparison of 17 × 17 and 9 × 9 attention score matrices. The three future resources are mentioned only in HTML comments.
- **Checks** — Compared the sampling description with Section 3.1 and Figure 3 of the paper. Both external destinations returned HTTP 200. Inspected local screenshots at 390 and 1366 CSS pixels. Automated Chrome checks covered eight widths from 320 to 1440 pixels, including a direct file preview. Checked section links, keyboard focus, mobile menu dismissal, table values, horizontal overflow, browser errors, and network requests. Only the page, stylesheet, and script loaded.
- **Revisions** — Loosened the title spacing and kept each author’s name together. Corrected the preview test to check the URL fragment for both local files and HTTP pages, then reran the checks successfully. No model experiment or performance measurement was performed.

## Phase 03 — Page integration and acceptance

- **Key prompt (abridged)** — Combine the English text, original method diagram, interactive sampler and verified five-row experiment. Distinguish the illustrative selection, live draws, seeded simulation and published benchmarks. Check the local file and a project subpath.
- **Output** — Integrated the four contributions under `docs/`, including a full-size SVG link, a responsive demo, a static results table and a JSON download. The references attribute the CSAW comparison to Table 1. Updated the root README.
- **Verification** — Ran a temporary copy of the Python script with Python 3.12.13. The output matched the submitted JSON byte for byte. Checked the seed 43 comparison against the seed 42 sweep at 50%. Both produced nine tokens and 81 entries. No model training or performance benchmarking was performed.
- **Issues and fixes** — The narrow table had crowded labels. Shortened the mobile headings and let the demo stack on small screens. Chrome rejected an iframe height message on direct file opening because local files have opaque origins. The page now checks the sending window, checks HTTP origins, and requests a fresh measurement on load and resize. The demo also reports content size changes.
- **Tests** — Chrome checks passed at 320, 390, 768, 1366 and 1440 CSS pixels in each of three contexts (file, local HTTP root and simulated project subpath). Checked navigation, the full SVG, all four rates, resampling, inference, restored training IDs, iframe bounds, English text, table values and browser errors. Captured screenshots outside the repository. Live hosting was outside this review.

## Round 2 — Final integration

- **Prompt (abridged)** — Present the team's existing measurements, omission simulation, demo and captioned video. Keep the first worked example and avoid rerunning experiments.
- **Output and edits** — Added linked findings, resolution comparisons, switchable learning curves, omission probabilities and the results player. Bundled the supplied rows for offline charts and adapted the image sampler and calculator to the resizing iframe. Updated the earlier simulation's scope and retained the slower 25% result at 224 px.
- **Integration check** — At 1440 and 390 CSS pixels on a local project subpath, switched the three chart controls, observed iframe resizing, played the video and checked resource loading. The 384 px, 25% row matched the supplied benchmark after rounding. Saved a results screenshot outside the repository. Reused the team's experimental and validation records.

## English narration

- **Prompt (abridged)** — Add ten synchronized English lines without altering the captions, visuals or runtime.
- **Edits** — Archived Andrew Neural takes, timing and offline assembly instructions. Adjusted pacing to fit the scenes, replaced both MP4 copies and updated the player description.
- **Check** — Both tracks run for 86 seconds. The H.264 stream hash matched the original. All ten lines fit their windows. Local speech recognition confirmed the numbers in scenes 5, 7 and 9. Chrome decoded audio on manual playback with controls enabled and autoplay off.
