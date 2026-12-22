"""Small ViT training-step benchmark and CIFAR-10 experiment."""

import argparse
import json
import math
import statistics
import time
from pathlib import Path

import torch
import torchvision
from torch import nn
from torch.nn import functional as F


ROOT = Path(__file__).resolve().parent
CACHE = Path.home() / ".cache" / "patchdropout-v2"
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
BF16 = DEVICE == "cuda" and torch.cuda.is_bf16_supported()
SEED = 42
RATES = (1.0, 0.75, 0.5, 0.25)
WIDTH, DEPTH, HEADS = 192, 4, 3
BENCH_BATCH, TRAIN_BATCH = 32, 256
LR = 0.0005


class ViT(nn.Module):
    def __init__(self, size, patch):
        super().__init__()
        self.embed = nn.Conv2d(3, WIDTH, patch, stride=patch)
        self.cls = nn.Parameter(torch.zeros(1, 1, WIDTH))
        self.pos = nn.Parameter(torch.randn(1, (size // patch)**2 + 1, WIDTH) * 0.02)
        self.blocks = nn.Sequential(*[
            nn.TransformerEncoderLayer(
                WIDTH, HEADS, 4 * WIDTH, dropout=0, activation="gelu",
                batch_first=True, norm_first=True,
            ) for _ in range(DEPTH)
        ])
        self.head = nn.Sequential(nn.LayerNorm(WIDTH), nn.Linear(WIDTH, 10))

    def forward(self, images, rate, rng):
        x = self.embed(images).flatten(2).transpose(1, 2)
        b, n, d = x.shape
        x = torch.cat((self.cls.expand(b, -1, -1), x), dim=1) + self.pos
        if self.training and rate < 1:
            # Independent random permutations, then restore spatial order.
            scores = torch.rand(b, n, generator=rng, device=x.device)
            ids = scores.argsort(dim=1)[:, :int(rate * n)].sort(dim=1).values + 1
            kept = x.gather(1, ids.unsqueeze(-1).expand(-1, -1, d))
            x = torch.cat((x[:, :1], kept), dim=1)
        return self.head(self.blocks(x)[:, 0])


def setup(size, patch):
    torch.manual_seed(SEED)
    model = ViT(size, patch).to(DEVICE)
    opt = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=0.05)
    rng = torch.Generator(device=DEVICE).manual_seed(SEED + 1)
    return model, opt, rng


def step(model, opt, rng, images, labels, rate):
    opt.zero_grad(set_to_none=True)
    with torch.autocast(DEVICE, dtype=torch.bfloat16, enabled=BF16):
        loss = F.cross_entropy(model(images, rate, rng), labels)
    loss.backward()
    opt.step()
    return loss.detach()


def sync():
    if DEVICE == "cuda":
        torch.cuda.synchronize()


def synthetic(size, batch):
    gen = torch.Generator(device=DEVICE).manual_seed(SEED)
    x = torch.randn(batch, 3, size, size, device=DEVICE, generator=gen)
    y = torch.randint(10, (batch,), device=DEVICE, generator=gen)
    return x, y


def pilot():
    for size, patch, batch in [(384, 16, BENCH_BATCH), (32, 4, TRAIN_BATCH)]:
        model, opt, rng = setup(size, patch)
        x, y = synthetic(size, batch)
        lengths = []
        hook = model.blocks.register_forward_pre_hook(
            lambda _, args: lengths.append(args[0].shape[1]))
        with torch.no_grad():
            for rate in RATES:
                model(x[:4], rate, rng)
            model.eval()(x[:4], 0.25, rng)
        hook.remove()
        n = (size // patch)**2
        assert lengths == [1 + int(n * r) for r in RATES] + [1 + n]
        model.train()
        for _ in range(3):
            step(model, opt, rng, x, y, 1.0)
        sync()
        start = time.perf_counter()
        for _ in range(10):
            loss = step(model, opt, rng, x, y, 1.0)
        sync()
        seconds = (time.perf_counter() - start) / 10
        assert math.isfinite(loss.item())
        print(size, lengths, round(seconds * 1000, 2), "ms/step")
        if size == 32:
            print("20 epochs x 4 at full length, training only:",
                  round(seconds * math.ceil(10000 / batch) * 80), "s")


def metadata(patch, batch):
    return dict(
        model=dict(name="ViT", width=WIDTH, depth=DEPTH, heads=HEADS,
                   mlp_ratio=4, classes=10, dropout=0, norm="pre", activation="GELU"),
        device=torch.cuda.get_device_name() if DEVICE == "cuda" else "CPU",
        torch=str(torch.__version__), torchvision=str(torchvision.__version__),
        precision="BF16 autocast, FP32 parameters" if BF16 else "FP32",
        patch_size=patch, batch=batch, seed=SEED, patch_seed=SEED + 1,
        keep_rates=list(RATES), kept_patches="floor(rate * patches)",
        optimizer="AdamW", lr=LR, weight_decay=0.05, loss="cross entropy",
    )


def load_results(path, meta):
    if path.exists():
        data = json.loads(path.read_text(encoding="utf-8"))
        if data["meta"] != meta:
            raise ValueError("Configuration changed. Choose a fresh --out directory.")
        return data
    return {"meta": meta, "rows": []}


def save(path, data):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temp.replace(path)


def benchmark_group(size, rate):
    model, opt, rng = setup(size, 16)
    x, y = synthetic(size, BENCH_BATCH)
    for _ in range(5):
        step(model, opt, rng, x, y, rate)
    sync()
    if DEVICE == "cuda":
        torch.cuda.reset_peak_memory_stats()
    times = []
    for _ in range(20):
        start = time.perf_counter()
        loss = step(model, opt, rng, x, y, rate)
        sync()
        times.append((time.perf_counter() - start) * 1000)
    peak = torch.cuda.max_memory_allocated() / 2**20 if DEVICE == "cuda" else None
    ms = statistics.median(times)
    assert math.isfinite(loss.item()) and ms > 0 and (peak is None or peak > 0)
    return ms, peak


def benchmark(out):
    path = out / "benchmark.json"
    meta = metadata(16, BENCH_BATCH)
    meta.update(resolutions=[224, 384], warmup_steps=5, timed_steps=20,
                input="Fixed device-resident Gaussian images and random labels",
                timing="Median synchronized wall time per full training step",
                peak_mib="CUDA peak allocated after warmup", schedule="constant")
    data = load_results(path, meta)
    for size in meta["resolutions"]:
        for rate in RATES:
            if any(r["resolution"] == size and r["keep_rate"] == rate for r in data["rows"]):
                continue
            ms, peak = benchmark_group(size, rate)
            base = ms if rate == 1 else next(
                r["step_ms"] for r in data["rows"]
                if r["resolution"] == size and r["keep_rate"] == 1)
            row = dict(resolution=size, keep_rate=rate, batch=BENCH_BATCH,
                       step_ms=ms, images_s=BENCH_BATCH * 1000 / ms,
                       peak_mib=peak, speedup=base / ms)
            data["rows"].append(row)
            save(path, data)
            print(size, rate, round(ms, 2), "ms", flush=True)


MEAN = [0.4914, 0.4822, 0.4465]
STD = [0.2470, 0.2435, 0.2616]


def cifar_data():
    dataset = torchvision.datasets.CIFAR10
    train = dataset(CACHE, train=True, download=True)
    test = dataset(CACHE, train=False)
    labels = torch.tensor(train.targets)
    split = torch.Generator().manual_seed(SEED)
    groups = []
    for c in range(10):
        ids = torch.where(labels == c)[0]
        groups.append(ids[torch.randperm(len(ids), generator=split)[:1200]])
    groups = torch.stack(groups)

    def prepare(ds, ids):
        x = torch.from_numpy(ds.data)[ids].permute(0, 3, 1, 2).contiguous()
        y = torch.tensor(ds.targets)[ids]
        x = torchvision.transforms.functional.normalize(x.to(DEVICE).float() / 255, MEAN, STD)
        return x, y.to(DEVICE)

    return (prepare(train, groups[:, :1000].flatten()),
            prepare(train, groups[:, 1000:].flatten()), prepare(test, slice(None)))


@torch.no_grad()
def accuracy(model, data, rate):
    model.eval()
    x, y = data
    with torch.autocast(DEVICE, dtype=torch.bfloat16, enabled=BF16):
        pred = torch.cat([model(b, rate, None).argmax(1) for b in x.split(TRAIN_BATCH)])
    return (pred == y).sum().item() * 100 / len(y)


def train_group(meta, rate, datasets, checkpoint):
    (x, y), val, test = datasets
    model, opt, patch_rng = setup(32, 4)
    order_rng = torch.Generator().manual_seed(SEED)
    epochs = meta["epochs"]
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=epochs)
    history, train_s = [], 0.0
    if checkpoint.exists():
        state = torch.load(checkpoint, map_location="cpu", weights_only=True)
        if state["meta"] != meta or state["rate"] != rate:
            raise ValueError("Incompatible checkpoint. Choose a fresh --out directory.")
        model.load_state_dict(state["model"])
        opt.load_state_dict(state["optimizer"])
        schedule.load_state_dict(state["schedule"])
        history, train_s = state["history"], state["train_s"]
        order_rng.set_state(state["order_rng"])
        patch_rng.set_state(state["patch_rng"])
        torch.set_rng_state(state["cpu_rng"])
        if DEVICE == "cuda":
            torch.cuda.set_rng_state(state["cuda_rng"])
        del state

    for epoch in range(len(history) + 1, epochs + 1):
        model.train()
        sync()
        start = time.perf_counter()
        order = torch.randperm(len(y), generator=order_rng).to(DEVICE)
        total = torch.zeros((), device=DEVICE)
        for ids in order.split(TRAIN_BATCH):
            loss = step(model, opt, patch_rng, x[ids], y[ids], rate)
            total += loss * len(ids)
        schedule.step()
        sync()
        train_s += time.perf_counter() - start
        mean_loss = total.item() / len(y)
        val_pct = accuracy(model, val, rate)
        assert math.isfinite(mean_loss) and 0 <= val_pct <= 100
        history.append(dict(epoch=epoch, train_loss=mean_loss, val_acc_pct=val_pct))
        temp = checkpoint.with_suffix(".tmp")
        torch.save(dict(
            meta=meta, rate=rate, model=model.state_dict(), optimizer=opt.state_dict(),
            schedule=schedule.state_dict(), history=history, train_s=train_s,
            order_rng=order_rng.get_state(), patch_rng=patch_rng.get_state(),
            cpu_rng=torch.get_rng_state(),
            cuda_rng=torch.cuda.get_rng_state() if DEVICE == "cuda" else None,
        ), temp)
        temp.replace(checkpoint)
        line = f"keep={rate} epoch={epoch}/{epochs} loss={mean_loss:.4f} val={val_pct:.2f}%"
        with checkpoint.with_suffix(".log").open("a", encoding="utf-8") as log:
            print(line, file=log)
        print(line, flush=True)

    test_pct = accuracy(model, test, rate)
    assert train_s > 0 and 0 <= test_pct <= 100
    return dict(keep_rate=rate, epochs=epochs, train_s=train_s,
                test_acc_pct=test_pct, history=history)


def classify(out, epochs):
    import hashlib

    meta = metadata(4, TRAIN_BATCH)
    meta.update(dataset="CIFAR-10", resolution=32, epochs=epochs,
                train=10000, validation=2000, test=10000,
                split="Shuffled per class, first 1000 train and next 200 validation",
                batch_order="Independent CPU generator seeded with 42, reshuffle each epoch",
                normalization=dict(mean=MEAN, std=STD), augmentation="none",
                schedule="Cosine to zero, one update per epoch",
                evaluation="Full patches, validation each epoch, official test after last epoch",
                train_s="Synchronized training time excluding evaluation and checkpoints")
    path = out / "cifar10.json"
    data = load_results(path, meta)
    if not path.exists():
        save(path, data)
    key = hashlib.sha256(str(out).encode()).hexdigest()[:16]
    folder = CACHE / "checkpoints" / key
    folder.mkdir(parents=True, exist_ok=True)
    datasets = None
    for rate in RATES:
        if any(r["keep_rate"] == rate for r in data["rows"]):
            continue
        if datasets is None:
            datasets = cifar_data()
        checkpoint = folder / f"keep-{int(100 * rate)}.pt"
        row = train_group(meta, rate, datasets, checkpoint)
        data["rows"].append(row)
        save(path, data)
        print(rate, "final test accuracy", row["test_acc_pct"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=["pilot", "benchmark", "cifar10", "all"],
                        nargs="?", default="all")
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--out", type=Path, default=CACHE / "results")
    args = parser.parse_args()
    if args.epochs < 1:
        parser.error("--epochs must be positive")
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    if args.task == "pilot":
        pilot()
    if args.task in ("benchmark", "all"):
        benchmark(out)
    if args.task in ("cifar10", "all"):
        classify(out, args.epochs)
