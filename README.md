# PatchDropout Course Project

An independent deep learning course project about **PatchDropout: Economizing Vision Transformers Using Patch Dropout**. The English page brings together a local image sampler, a complexity calculator, a results video and three interactive charts. The team benchmarked training steps on synthetic inputs, trained a small ViT on a CIFAR-10 subset and simulated patch omission. The original paper’s findings are labeled separately.

**Yue Liu, Christos Matsoukas, Fredrik Strand, Hossein Azizpour, and Kevin Smith**
IEEE/CVF Winter Conference on Applications of Computer Vision (WACV), 2023

[Paper (PDF)](https://arxiv.org/pdf/2208.07220) · [Official code](https://github.com/yueliukth/PatchDropout)

## Workspace and roles

| Role | Directory | Responsibility |
| --- | --- | --- |
| Team lead | [docs/](docs/) and shared root files | Build the English page and integrate reviewed contributions. |
| Member 2 | [content/](content/) | Draft the English explanation and verify paper references. |
| Member 3 | [experiments/](experiments/) | Supply a runnable experiment, results, and analysis. |
| Member 4 | [interactive/](interactive/) | Build and test a standalone English demo. |
| Member 5 | [materials/](materials/) | Prepare the method diagram and course report draft. |

The page uses `docs/index.html`, `docs/style.css`, and `docs/script.js`. The [method diagram](docs/assets/method.svg), [embedded demo](docs/demo/demo.html) and [simulation results](docs/data/results.json) are included under `docs/`. All page assets use relative paths. The page is ready for static hosting from `main` → `/docs`.

## Team results

- [Training-step benchmark and CIFAR-10 pilot](experiments/v2/README.md) document the RTX 4060 Ti setup and single-seed limits.
- [Small-region simulation](content/miss.md) compares exact probabilities and observed frequencies.
- [Standalone demo](docs/demo/demo.html) processes images inside the browser. [Results video](docs/assets/results.mp4) includes English captions.

The charts use a bundled snapshot of the three JSON files in `docs/data/` for direct file previews. When updating data, refresh the snapshot in `docs/charts.js` as well.

## Reproducing the 4 × 4 sampling table

Run `python3 -B experiments/experiment.py` with Python 3 from the repository root. It regenerates `experiments/results.json` using only the standard library. To leave the original files untouched, run a copy of the script in a temporary directory. Compare the output with `docs/data/results.json`. The English page contains a static copy of the five rows for offline viewing. See [experiment notes](experiments/experiment.md) for the sampling order and seed comparison.

## Local preview

Open `docs/index.html` directly, or run the following from the repository root with Python 3.

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory docs
```

On Windows, replace `python3` with `py -3`. Visit [the local page](http://127.0.0.1:8000/) and press Ctrl+C to stop the server.

## Working together

Clone [HouKeqi/PatchDropout-Project](https://github.com/HouKeqi/PatchDropout-Project) and read [AGENTS.md](AGENTS.md). All five members work directly on `main`.

1. Check `git status` and the remote. With a clean working tree, run `git pull --ff-only origin main` before editing.
2. Edit only your assigned files. Keep a short, sanitized `notes.md` in your directory.
3. Stage explicit paths, review `git diff --cached`, and commit only your changes.
4. Run `git fetch origin` and inspect incoming commits. If needed, rebase unpublished commits onto `origin/main` with a clean working tree. Stop and report conflicts.
5. Run `git push origin main`. If another member pushed first, fetch and review again. Never force-push.
