"""Build results.mp4 with Python 3.10+, Pillow, Chrome and FFmpeg on Windows.

Run python materials/video/build.py from any directory. Put ffmpeg on PATH
or set FFMPEG to its executable. Set CHROME if needed. This file includes
the English script, scene durations and all chart layouts. No training runs.
"""
import io
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BLUE = "#1558d4"
INK = "#102c50"
MUTED = "#46617d"
PALE = "#e5eefb"
TEAL = "#08766d"


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


benchmark = read("experiments/v2/benchmark.json")
classification = read("experiments/v2/cifar10.json")
omission = read("content/miss.json")
device = benchmark["meta"]["device"]
assert device == classification["meta"]["device"]
assert omission["N"] == 16 and omission["trials"] == 10000
assert all(row["epochs"] == 20 for row in classification["rows"])


def label(draw, x, y, string, size, color=INK, bold=False, anchor="lm"):
    font = ImageFont.truetype("segoeuib.ttf" if bold else "segoeui.ttf", size)
    left, top, right, bottom = draw.textbbox((x, y), string, font=font, anchor=anchor)
    if left < 36 or right > 1244 or top < 16 or bottom > 698:
        raise ValueError(f"Out of frame: {string}")
    draw.text((x, y), string, font=font, fill=color, anchor=anchor)


def scene(source, title, subtitle, caption):
    image = Image.new("RGB", (1280, 720), "white")
    draw = ImageDraw.Draw(image)
    label(draw, 64, 46, "PatchDropout", 27, BLUE, True)
    label(draw, 1216, 46, source, 23, MUTED, True, "rm")
    draw.line((64, 82, 1216, 82), PALE, 3)
    label(draw, 64, 134, title, 45, INK, True)
    label(draw, 64, 196, subtitle, 26, MUTED)
    draw.rectangle((0, 610, 1280, 720), INK)
    label(draw, 640, 661, caption, 29, "white", True, "mm")
    return image, draw


def comparison(draw, lines, columns):
    for i, row in enumerate(lines):
        y = 279 + i * 77
        if i == 0:
            draw.rectangle((64, y - 34, 1216, y + 34), PALE)
        else:
            draw.line((64, y + 37, 1216, y + 37), PALE, 2)
        for x, value in zip(columns, row):
            label(draw, x, y, value, 25 if i == 0 else 33,
                  BLUE if i == 0 else INK, True, "mm")


def method_image(folder):
    chrome = os.environ.get("CHROME", r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    path = folder / "method.png"
    subprocess.run([chrome, "--headless", "--disable-gpu", "--no-first-run",
                    f"--user-data-dir={folder / 'profile'}", "--window-size=1150,650",
                    "--force-device-scale-factor=1", f"--screenshot={path}",
                    (HERE.parent / "method.svg").as_uri()], check=True)
    with Image.open(path) as image:
        return image.crop((24, 72, 1096, 434)).resize((1152, 389), Image.Resampling.LANCZOS)


def timing(resolution):
    rows = [r for r in benchmark["rows"] if r["resolution"] == resolution]
    rows.sort(key=lambda r: -r["keep_rate"])
    assert len(rows) == 4 and all(r["batch"] == 32 for r in rows)
    title = "Shorter steps at 384 × 384" if resolution == 384 else "At 224 × 224, the trend changes"
    caption = ("At 25% retention, a training step was 3.05× faster than with all patches."
               if resolution == 384 else
               "Keeping 25% took slightly longer per step than keeping 50% in this run.")
    image, draw = scene("TEAM MEASUREMENTS   /   " + device, title,
                        "Synthetic images   ·   Batch 32   ·   5 warmup steps   ·   20 timed steps", caption)
    for x, text in [(64, "Keep"), (227, "Median step time (ms)"), (890, "Speedup"), (1056, "Peak MiB")]:
        label(draw, x, 264, text, 24, MUTED, True)
    for i, row in enumerate(rows):
        y = 326 + i * 70
        ms = row["step_ms"]
        color = BLUE if ms == min(r["step_ms"] for r in rows) else "#7b99be"
        label(draw, 64, y, f"{row['keep_rate']:.0%}", 30, INK, True)
        width = round(490 * ms / rows[0]["step_ms"])
        draw.rectangle((227, y - 17, 227 + width, y + 17), color)
        label(draw, 243 + width, y, f"{ms:.2f}", 28, INK, True)
        label(draw, 940, y, f"{row['speedup']:.2f}×", 29, INK, True, "mm")
        peak = row["peak_mib"]
        label(draw, 1110, y, "N/A" if peak is None else f"{peak:.1f}", 29, INK, False, "mm")
    return image


def scenes(folder):
    image, draw = scene("COURSE PROJECT   /   SMALL ViT", "How much of an image does training need?",
                        "We measured training time and test accuracy, then simulated target coverage.",
                        "A shorter sequence saves work, but which patches disappear?")
    for i in range(16):
        x, y = 114 + (i % 4) * 81, 256 + (i // 4) * 81
        keep = i + 1 in (1, 3, 6, 8, 9, 12, 14, 16)
        draw.rounded_rectangle((x, y, x + 72, y + 72), 8, BLUE if keep else PALE)
        label(draw, x + 36, y + 35, str(i + 1), 27, "white" if keep else MUTED, True, "mm")
    label(draw, 555, 325, "8 of 16 patches", 64, BLUE, True)
    label(draw, 557, 422, "One example at a 50% keep rate", 34)
    label(draw, 557, 498, "Blue patches enter the Transformer.", 28, MUTED)
    yield 8, image

    image, draw = scene("METHOD   /   LIU ET AL.   ·   WACV 2023", "Add position information before sampling",
                        "Training samples patch tokens uniformly without replacement.",
                        "The [CLS] token always stays. Inference restores all patches.")
    image.paste(method_image(folder), (64, 210))
    yield 10, image

    image, draw = scene("THEORY   /   ONE ATTENTION HEAD", "Half the patches, 81 scores",
                        "Each token attends to every token, including itself.",
                        "The matrix size alone cannot predict the time for a training step.")
    comparison(draw, [("Patches kept", "Tokens with [CLS]", "Score matrix", "Entries"),
                      ("16", "17", "17 × 17", "289"), ("8", "9", "9 × 9", "81")],
               [210, 515, 832, 1096])
    label(draw, 640, 536, "Sequence length = retained patches + 1", 32, BLUE, True, "mm")
    yield 7, image

    # Published measurements from Liu et al., Table 1, also cited in docs/index.html.
    image, draw = scene("PUBLISHED RESULTS   /   LIU ET AL.   ·   TABLE 1",
                        "What did the paper report?", "CSAW mammograms   ·   896 × 896 pixels",
                        "The authors reported similar AUC with lower compute at 25% retention.")
    comparison(draw, [("Training keep rate", "Compute (GFLOPs)", "AUC"),
                      ("100%", "449.98", "66.47%"), ("25%", "79.96", "66.63%")], [255, 644, 1030])
    label(draw, 640, 536, "Our course experiments use a different model and data.", 28, MUTED, False, "mm")
    yield 7, image

    yield 10, timing(384)
    yield 9, timing(224)

    image, draw = scene("TEAM MEASUREMENTS   /   " + device, "CIFAR-10 test accuracy after 20 epochs",
                        "10,000 training images   ·   10,000 test images   ·   All patches at test time",
                        "In this run, 50% retention beat full retention by 4.67 percentage points.")
    rows = sorted(classification["rows"], key=lambda r: -r["keep_rate"])
    for i, row in enumerate(rows):
        x = 227 + i * 275
        acc = row["test_acc_pct"]
        top = 523 - round(acc * 4)
        color = BLUE if acc == max(r["test_acc_pct"] for r in rows) else "#819fc6"
        draw.rectangle((x - 75, top, x + 75, 523), color)
        label(draw, x, top - 32, f"{acc:.2f}%", 32, INK, True, "mm")
        label(draw, x, 558, f"Keep {row['keep_rate']:.0%}", 26, MUTED, True, "mm")
    draw.line((87, 524, 1193, 524), INK, 2)
    yield 11, image

    image, draw = scene("THEORY   /   UNIFORM SAMPLING", "Can sampling miss a small target?",
                        "A miss means every patch containing the target was dropped.",
                        "For a one-patch target, keeping 8 of 16 patches gives a 50% miss rate.")
    label(draw, 640, 328, "P(miss) = C(16 − K, 8) / C(16, 8)", 50, BLUE, True, "mm")
    label(draw, 640, 435, "K patches contain the target. We draw 8 patches.", 31, INK, True, "mm")
    label(draw, 640, 510, "A miss draws all 8 from the other 16 − K patches.", 30, MUTED, False, "mm")
    yield 8, image

    image, draw = scene("TEAM SIMULATION   /   SEED 42", "Larger targets were missed less often",
                        "8 of 16 patches kept   ·   10,000 random draws per target size",
                        "These counts measure patch coverage. Detection accuracy needs its own test.")
    table = [("Target patches", "Theory", "Simulated misses", "Observed rate")]
    for row in omission["rows"]:
        if row["M"] == 8 and row["K"] in (1, 2, 4):
            table.append((str(row["K"]), f"{row['theory']:.2%}", f"{row['misses']:,}", f"{row['observed']:.2%}"))
    comparison(draw, table, [220, 473, 761, 1075])
    yield 8, image

    image, draw = scene("SCOPE   /   COURSE PROJECT", "Choosing a keep rate",
                        "These results come from a four-block ViT and a single GPU.",
                        "One short run per rate cannot establish an optimal keep rate.")
    for y, heading, detail in [
        (300, "Timing", "The fastest setting differed by image size."),
        (399, "Accuracy", "The 50% group led on this CIFAR-10 subset."),
        (498, "Coverage", "Small targets were easier to miss during sampling.")]:
        label(draw, 80, y, heading, 32, BLUE, True)
        label(draw, 329, y, detail, 31)
    yield 8, image


def main():
    ffmpeg = os.environ.get("FFMPEG", "ffmpeg")
    encoder = os.environ.get("H264_ENCODER", "libx264")
    with TemporaryDirectory() as temp:
        folder = Path(temp)
        frames = list(scenes(folder))
        command = [ffmpeg, "-v", "error", "-y", "-f", "image2pipe", "-framerate", "1",
                   "-c:v", "png", "-i", "pipe:0", "-an", "-vf", "fps=24", "-c:v", encoder,
                   "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                   str(HERE / "results.mp4")]
        with subprocess.Popen(command, stdin=subprocess.PIPE) as process:
            for seconds, frame in frames:
                buffer = io.BytesIO()
                frame.save(buffer, format="PNG")
                for _ in range(seconds):
                    process.stdin.write(buffer.getvalue())
            process.stdin.close()
            if process.wait():
                raise RuntimeError("FFmpeg encoding failed")


if __name__ == "__main__":
    main()
