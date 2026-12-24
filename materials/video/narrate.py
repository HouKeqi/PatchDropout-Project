"""Assemble the ten archived narration clips offline. See README.md."""
import argparse
from array import array
import json
from pathlib import Path
import subprocess
import sys
import wave

HERE = Path(__file__).resolve().parent
RATE = 48000
SECONDS = 86
LEAD = round(0.22 * RATE)
GUARD = round(0.04 * RATE)


def render(path, tempo):
    duration = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "csv=p=0", str(path)
    ], text=True)
    cmd = ["ffmpeg", "-nostdin", "-hide_banner", "-i", str(path)]
    speed = f"atempo={tempo}," if tempo != 1 else ""
    # Measure after tempo adjustment, then use constant gain within each line.
    stats = subprocess.run(cmd + [
        "-af", speed + "loudnorm=I=-18:TP=-2:LRA=11:print_format=json",
        "-f", "null", "-"
    ], stderr=subprocess.PIPE, check=True, text=True).stderr
    measured = json.loads(stats[stats.rindex("{"):stats.rindex("}") + 1])
    gain = -18 - float(measured["input_i"])
    filters = speed + f"volume={gain:.3f}dB,aresample={RATE},alimiter=limit=0.79:level=false:latency=true"
    pcm = subprocess.check_output(cmd + [
        "-v", "error", "-af", filters, "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"
    ])
    samples = array("h", pcm)
    if sys.byteorder != "little":
        samples.byteswap()
    # Locate speech at about -64 dBFS and retain a quiet margin at both ends.
    first = next(i for i, x in enumerate(samples) if abs(x) > 20)
    last = len(samples) - next(i for i, x in enumerate(reversed(samples)) if abs(x) > 20)
    left, right = max(0, first - GUARD), min(len(samples), last + GUARD)
    return float(duration), pcm[2*left:2*right], first - left, last - first


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=HERE / "results.mp4")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    target = out / "results.mp4"
    if target.resolve() in (args.source.resolve(), HERE / "results.mp4"):
        parser.error("Choose a separate output directory to protect the source video.")
    out.mkdir(parents=True, exist_ok=True)
    scenes = json.loads((HERE / "timeline.json").read_text())["scenes"]
    mix = bytearray(SECONDS * RATE * 2)
    previous = 0
    rows = ["Scene\tWindow (s)\tLength (s)\tMP3 (s)\tSpeech in (s)\tSpeech out (s)\tTail (s)"]
    for n, scene in enumerate(scenes, 1):
        start, end = scene["start"], scene["end"]
        if start != previous or not start < end <= SECONDS:
            raise ValueError(f"Invalid timeline at scene {n}")
        raw, clip, pad, speech = render(HERE / "clips" / f"{n:02}.mp3", scene.get("tempo", 1))
        onset = start * RATE + LEAD
        offset = onset - pad
        finish = onset + speech
        if offset < start * RATE or offset + len(clip)//2 > end * RATE or finish > (end - .20) * RATE:
            raise ValueError(f"Scene {n} needs more room. Speech ends at {finish/RATE:.3f}s")
        mix[2*offset:2*offset+len(clip)] = clip
        previous = end
        rows.append(f"{n:02}\t{start:02}-{end:02}\t{end-start}\t{raw:.3f}\t{onset/RATE:.3f}\t"
                    f"{finish/RATE:.3f}\t{end-finish/RATE:.3f}")
    if len(scenes) != 10 or previous != SECONDS:
        raise ValueError("Expected ten scenes covering 86 seconds")
    report = "\n".join(rows) + "\n"
    print(report, end="")
    (out / "timing.tsv").write_text(report, encoding="utf-8")
    with wave.open(str(out / "narration.wav"), "wb") as track:
        track.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        track.writeframes(mix)
    subprocess.run([
        "ffmpeg", "-v", "error", "-nostdin", "-y", "-i", str(args.source),
        "-i", str(out / "narration.wav"), "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-ar", str(RATE), "-b:a", "160k",
        "-metadata:s:a:0", "language=eng", "-movflags", "+faststart", str(target)
    ], check=True)


if __name__ == "__main__":
    main()
