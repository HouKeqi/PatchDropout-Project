# PatchDropout Course Project

An independent deep learning course project about **PatchDropout: Economizing Vision Transformers Using Patch Dropout**. We plan to explain the method through an English project page, an interactive demo, and a small reproducible experiment. The initial page contains the paper details and section headings.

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

The page uses `docs/index.html`, `docs/style.css`, and `docs/script.js`. The lead will place approved graphics in `docs/assets/`, the integrated demo in `docs/demo/`, and display data in `docs/data/`.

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
