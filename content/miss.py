"""Estimate the probability that uniformly sampled patches miss an entire target."""

import json
import random
from math import comb
from pathlib import Path


def main():
    n = 16
    seed = 42
    trials = 10_000
    target_sizes = (1, 2, 3, 4, 8)
    keep_counts = (4, 8, 12, 16)
    patches = range(1, n + 1)
    rng = random.Random(seed)
    rows = []

    for k in target_sizes:
        target = set(range(1, k + 1))
        for m in keep_counts:
            misses = sum(
                target.isdisjoint(rng.sample(patches, m))
                for _ in range(trials)
            )
            theory = comb(n - k, m) / comb(n, m) if m <= n - k else 0.0
            rows.append({
                "K": k,
                "M": m,
                "misses": misses,
                "theory": theory,
                "observed": misses / trials,
            })

    assert len(rows) == 20
    assert all(
        row["misses"] == 0 and row["theory"] == row["observed"] == 0.0
        for row in rows if row["M"] == n
    )
    assert next(
        row["theory"] for row in rows if row["K"] == 1 and row["M"] == 8
    ) == 0.5
    assert all(
        0 <= row["misses"] <= trials
        and 0.0 <= row["theory"] <= 1.0
        and row["observed"] == row["misses"] / trials
        and (row["theory"] > 0.0 or row["misses"] == 0)
        for row in rows
    )

    results = {"N": n, "seed": seed, "trials": trials, "rows": rows}
    output = Path(__file__).with_name("miss.json")
    output.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")

    print(f"PASS: {len(rows)} groups, {trials:,} trials per group.")
    print("Full-retention, K=1/M=8 theory, probability and count checks passed.")
    for row in rows:
        if row["M"] == 8 and row["K"] in (1, 4):
            print(
                f"K={row['K']}, M=8: {row['misses']} misses, "
                f"theory={row['theory']:.8f}, observed={row['observed']:.8f}"
            )
    print(f"Results written to {output.name}.")


if __name__ == "__main__":
    main()
