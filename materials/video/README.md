# Rebuilding the narrated video

The ten MP3 files in `clips/` are the original speech takes, in scene order.
Each line of `timeline.json` was synthesized separately with Microsoft Edge TTS
using the US English voice Andrew Neural and default speech settings. The text
uses phonetic spelling for CIFAR-10 and spells out numbers for speech.
The optional `tempo` multiplier applies only during offline assembly.

From the repository root, use Python 3, FFmpeg and ffprobe on your PATH.
No speech service or Python packages are needed to reuse the takes.

```sh
python3 materials/video/narrate.py --out ../video-export
```

The script takes only the video stream from the current MP4, so rerunning it
cannot layer voices. It measures each take, normalizes loudness and places
speech 220 ms after each absolute scene start. It rejects lines that would
leave less than 200 ms at the end. The output directory receives
`timing.tsv`, `narration.wav` and a fast-start `results.mp4` with AAC audio.
The script replaces those exports on subsequent runs.

**Do not run `build.py` in the working copy.** It produces a silent MP4 and
would overwrite the narrated version. If the visuals ever need rebuilding,
run it in a separate project copy first. Pass that silent MP4 to
`narrate.py` with `--source path/to/results.mp4` and a separate `--out`
directory. After checking the export, copy the same narrated MP4 to
`materials/video/results.mp4` and `docs/assets/results.mp4`.
