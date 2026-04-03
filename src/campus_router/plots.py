"""Matplotlib summaries for routing statistics."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt


def plot_bucket_distribution(
    buckets: list[str],
    out_path: Path,
) -> None:
    counts = Counter(buckets)
    labels = sorted(counts.keys())
    values = [counts[k] for k in labels]

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(labels, values, color="#2c5282")
    ax.set_title("Synthetic routing batch: bucket counts")
    ax.set_ylabel("Tickets")
    ax.tick_params(axis="x", rotation=35)
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=120)
    plt.close(fig)
