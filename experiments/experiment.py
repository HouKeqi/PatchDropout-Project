"""Simulate PatchDropout with position IDs and count attention score entries."""

import json
import random
from pathlib import Path


SEED = 42
GRID_SIZE = 4
PATCH_IDS = list(range(1, GRID_SIZE**2 + 1))
KEEP_RATES = (0.25, 0.5, 0.75, 1.0)


def simulate(rng, mode, keep_rate):
    # IDs stand for patch tokens after positional embeddings have been added.
    if mode == "training":
        count = int(len(PATCH_IDS) * keep_rate)
        kept_ids = sorted(rng.sample(PATCH_IDS, count))
    else:
        kept_ids = PATCH_IDS.copy()

    sequence = ["[CLS]", *kept_ids]
    assert sequence.count("[CLS]") == 1
    assert len(set(kept_ids)) == len(kept_ids)
    assert all(i in PATCH_IDS for i in kept_ids)
    if mode == "inference":
        assert kept_ids == PATCH_IDS

    length = len(sequence)
    return {
        "mode": mode,
        "keep_rate": keep_rate,
        "kept_ids": kept_ids,
        "kept_patches": len(kept_ids),
        "sequence_length": length,
        "attention_entries": length**2,
    }


def training_runs(seed):
    rng = random.Random(seed)
    return [simulate(rng, "training", rate) for rate in KEEP_RATES]


def main():
    runs = training_runs(SEED)
    assert [r["sequence_length"] for r in runs] == [5, 9, 13, 17]
    assert [r["attention_entries"] for r in runs] == [25, 81, 169, 289]

    half = runs[1]
    other_half = training_runs(43)[1]
    assert set(half["kept_ids"]) != set(other_half["kept_ids"])
    for key in ("kept_patches", "sequence_length", "attention_entries"):
        assert half[key] == other_half[key]

    runs.append(simulate(random.Random(SEED), "inference", 0.5))
    results = {"seed": SEED, "grid_size": GRID_SIZE, "runs": runs}
    output = Path(__file__).with_name("results.json")
    output.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
