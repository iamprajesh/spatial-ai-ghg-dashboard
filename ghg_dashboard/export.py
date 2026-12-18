# SPDX-License-Identifier: AGPL-3.0-or-later
"""One-page PNG / PDF brief of the current view (matplotlib only, no browser needed)."""
from __future__ import annotations

import io

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from textwrap import fill  # noqa: E402

TEAL, NAVY, SLATE, GOOD, BAD = "#087858", "#0F1B33", "#5B6B82", "#12A66B", "#E5484D"


def build_brief(title: str, big: str, delta_txt: str, delta_dir: str, summary: str, series: list[tuple[int, float]],
                rel_unc: float | None, bars: list[tuple[str, float]], focus: str | None, notes: list[str],
                source_line: str, fmt: str = "png") -> bytes:
    fig = plt.figure(figsize=(8.27, 11.69), dpi=150, facecolor="white")
    fig.text(.07, .95, "Spatial GHG Monitor", fontsize=11, color=TEAL, weight="bold")
    fig.text(.07, .915, title, fontsize=20, color=NAVY, weight="bold")
    fig.text(.07, .855, big, fontsize=38, color=NAVY, weight="bold")
    col = {"down": GOOD, "up": BAD}.get(delta_dir, SLATE)
    fig.text(.07, .83, delta_txt, fontsize=13, color=col, weight="bold")
    fig.text(.07, .79, fill(summary, 90), fontsize=10, color=SLATE, va="top")
    ax = fig.add_axes([.1, .52, .82, .2])
    if len(series) > 1:
        xs, ys = zip(*series)
        if rel_unc:
            ax.fill_between(xs, [v * (1 - rel_unc) for v in ys], [v * (1 + rel_unc) for v in ys], color=TEAL, alpha=.15, label="95% CI")
        ax.plot(xs, ys, color=TEAL, lw=2.5, marker="o", mfc="white")
        ax.set_xticks(list(xs))
    ax.set_title("Mean emission intensity (kg CO₂e/ha/yr)", loc="left", fontsize=10, color=NAVY)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax2 = fig.add_axes([.27, .17, .65, .27])
    if bars:
        bars = sorted(bars, key=lambda b: b[1])
        ax2.barh([b[0] for b in bars], [b[1] for b in bars], color=[NAVY if b[0] == focus else TEAL for b in bars])
    ax2.tick_params(labelsize=8)
    ax2.set_title("Regional intensity, selected year", loc="left", fontsize=10, color=NAVY)
    for sp in ("top", "right"):
        ax2.spines[sp].set_visible(False)
    fig.text(.07, .125, "\n".join("• " + fill(n, 100) for n in notes[:3]), fontsize=8.5, color=NAVY, va="top")
    fig.text(.07, .03, fill(source_line, 120), fontsize=7, color=SLATE)
    buf = io.BytesIO()
    fig.savefig(buf, format=fmt)
    plt.close(fig)
    return buf.getvalue()
