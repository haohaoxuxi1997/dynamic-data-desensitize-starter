from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image


mpl.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "DejaVu Sans", "Liberation Sans"],
        "font.size": 7,
        "axes.labelsize": 7,
        "axes.titlesize": 8,
        "legend.fontsize": 6.5,
        "xtick.labelsize": 6.5,
        "ytick.labelsize": 6.5,
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
    }
)

BLUE = "#15579A"
SKY = "#62A7C7"
TEAL = "#318A8D"
GOLD = "#C88B17"
ORANGE = "#D66535"
GREY = "#666666"
BLACK = "#222222"
LIGHT_GREY = "#D9D9D9"

VARIANT_ORDER = [
    "plain",
    "db-interpreted",
    "db-instruction-cache",
    "rule-cache",
    "full-cache",
    "hardcoded",
]
VARIANT_LABELS = {
    "plain": "Plain",
    "db-interpreted": "DBI",
    "db-instruction-cache": "DBIC",
    "rule-cache": "RC",
    "full-cache": "FC",
    "hardcoded": "Hard-coded",
}
VARIANT_COLORS = {
    "plain": GREY,
    "db-interpreted": ORANGE,
    "db-instruction-cache": GOLD,
    "rule-cache": SKY,
    "full-cache": BLUE,
    "hardcoded": TEAL,
}
VARIANT_MARKERS = {
    "plain": "o",
    "db-interpreted": "v",
    "db-instruction-cache": "s",
    "rule-cache": "D",
    "full-cache": "^",
    "hardcoded": "P",
}

CONTRIBUTION_ORDER = [
    "instruction-cache contribution",
    "rule-cache contribution",
    "role-cache contribution",
]
CONTRIBUTION_LABELS = {
    "instruction-cache contribution": "Instruction cache\nDBI → DBIC",
    "rule-cache contribution": "Rule cache\nDBIC → RC",
    "role-cache contribution": "Role cache\nRC → FC",
}
THREAD_COLORS = {1: GREY, 8: SKY, 32: GOLD, 64: BLUE}
THREAD_MARKERS = {1: "o", 8: "s", 32: "D", 64: "^"}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def save_bundle(fig: plt.Figure, base: Path) -> None:
    fig.savefig(base.with_suffix(".svg"), bbox_inches="tight")
    fig.savefig(base.with_suffix(".pdf"), bbox_inches="tight")
    raw_tiff_path = base.with_name(f"{base.name}-rgba-raw").with_suffix(".tiff")
    fig.savefig(raw_tiff_path, dpi=600, bbox_inches="tight")
    fig.savefig(base.with_suffix(".png"), dpi=300, bbox_inches="tight")
    plt.close(fig)
    with Image.open(raw_tiff_path) as tiff:
        rgb_tiff = tiff.convert("RGB")
    rgb_tiff.save(
        base.with_name(f"{base.name}_600dpi").with_suffix(".tiff"),
        compression="tiff_lzw",
        dpi=(600, 600),
    )


def panel_label(ax: plt.Axes, label: str) -> None:
    ax.text(
        -0.14,
        1.05,
        label,
        transform=ax.transAxes,
        fontsize=9,
        fontweight="bold",
        ha="left",
        va="bottom",
        color=BLACK,
    )


def style_axis(ax: plt.Axes) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(GREY)
    ax.spines["bottom"].set_color(GREY)
    ax.tick_params(colors=BLACK, width=0.7, length=3)
    ax.grid(axis="y", color=LIGHT_GREY, linewidth=0.55, alpha=0.7)
    ax.set_axisbelow(True)


def plot_scaling(rows: list[dict[str, str]], output_dir: Path) -> None:
    fig, axes = plt.subplots(
        1,
        2,
        figsize=(7.2047, 3.75),  # 183 × 95 mm
        gridspec_kw={"wspace": 0.28},
    )
    metrics = [
        ("throughput_rps_mean", "throughput_rps_ci95", r"Throughput (requests s$^{-1}$)"),
        ("p95_ms_mean", "p95_ms_ci95", "p95 latency (ms)"),
    ]
    by_variant: dict[str, list[dict[str, str]]] = {
        variant: sorted(
            (row for row in rows if row["variant"] == variant),
            key=lambda row: int(row["threads"]),
        )
        for variant in VARIANT_ORDER
    }
    for ax, (metric, interval, ylabel), panel in zip(axes, metrics, ("a", "b")):
        for variant in VARIANT_ORDER:
            variant_rows = by_variant[variant]
            if not variant_rows:
                continue
            x = [int(row["threads"]) for row in variant_rows]
            y = [float(row[metric]) for row in variant_rows]
            yerr = [float(row[interval]) for row in variant_rows]
            ax.errorbar(
                x,
                y,
                yerr=yerr,
                label=VARIANT_LABELS[variant],
                color=VARIANT_COLORS[variant],
                marker=VARIANT_MARKERS[variant],
                markersize=4.0,
                linewidth=1.15,
                capsize=2.2,
                capthick=0.8,
                elinewidth=0.8,
            )
        style_axis(ax)
        panel_label(ax, panel)
        ax.set_xlabel("Concurrent client threads")
        ax.set_ylabel(ylabel)
        ax.set_xticks([1, 8, 32, 64])
        ax.set_xlim(-1, 68)
        ax.set_ylim(bottom=0)

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 1.015),
        frameon=False,
        ncol=6,
        handlelength=1.6,
        columnspacing=1.2,
    )
    fig.subplots_adjust(left=0.095, right=0.985, bottom=0.15, top=0.86)
    save_bundle(fig, output_dir / "figure2_scaling")


def plot_contributions(rows: list[dict[str, str]], output_dir: Path) -> None:
    selected = [row for row in rows if row["comparison"] in CONTRIBUTION_ORDER]
    threads = sorted({int(row["threads"]) for row in selected})
    fig, axes = plt.subplots(
        1,
        2,
        figsize=(7.2047, 3.35),  # 183 × 85 mm
        gridspec_kw={"width_ratios": [1.05, 1.45], "wspace": 0.42},
    )
    offsets = {thread: offset for thread, offset in zip(threads, (-0.18, -0.06, 0.06, 0.18))}

    panel_comparisons = [
        ["instruction-cache contribution"],
        ["rule-cache contribution", "role-cache contribution"],
    ]
    for panel_index, (ax, comparisons) in enumerate(zip(axes, panel_comparisons)):
        for thread in threads:
            thread_rows = {
                row["comparison"]: row
                for row in selected
                if int(row["threads"]) == thread
            }
            for base_y, comparison in enumerate(comparisons):
                row = thread_rows.get(comparison)
                if row is None:
                    continue
                estimate = float(row["throughput_change_pct_mean"])
                interval = float(row["throughput_change_pct_ci95"])
                ax.errorbar(
                    estimate,
                    base_y + offsets[thread],
                    xerr=interval,
                    color=THREAD_COLORS[thread],
                    marker=THREAD_MARKERS[thread],
                    markersize=4.4,
                    linewidth=0,
                    elinewidth=1.0,
                    capsize=2.5,
                    label=f"{thread} thread{'s' if thread != 1 else ''}"
                    if panel_index == 0 and base_y == 0
                    else None,
                )
        ax.set_yticks(range(len(comparisons)))
        ax.set_yticklabels([CONTRIBUTION_LABELS[item] for item in comparisons])
        ax.set_ylim(-0.48, len(comparisons) - 0.52)
        ax.invert_yaxis()
        ax.set_xlabel("Paired throughput change (%)")
        ax.grid(axis="x", color=LIGHT_GREY, linewidth=0.55, alpha=0.75)
        ax.set_axisbelow(True)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="y", length=0, pad=8)
        ax.tick_params(axis="x", width=0.7, length=3)
        panel_label(ax, "a" if panel_index == 0 else "b")
    axes[0].set_xlim(385, 450)
    axes[1].axvline(0, color=BLACK, linewidth=0.8, linestyle="--")
    axes[1].set_xlim(-2, 32)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 1.02),
        frameon=False,
        ncol=4,
        handletextpad=0.4,
        columnspacing=1.4,
    )
    fig.subplots_adjust(left=0.17, right=0.985, bottom=0.19, top=0.82)
    save_bundle(fig, output_dir / "figure3_cache_contributions")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--result-dir",
        type=Path,
        default=Path(
            r"D:\dynamic-data-desensitize-starter"
            r"\benchmark-results\formal-h2-publication-clean"
        ),
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).resolve().parent,
    )
    arguments = parser.parse_args()
    arguments.output_dir.mkdir(parents=True, exist_ok=True)

    aggregate_path = arguments.result_dir / "aggregate-summary.csv"
    comparisons_path = arguments.result_dir / "paired-comparisons.csv"
    if not aggregate_path.exists() or not comparisons_path.exists():
        raise SystemExit(
            "Run benchmarks/summarize-results.py before plotting; required CSV files are missing."
        )

    plot_scaling(read_csv(aggregate_path), arguments.output_dir)
    plot_contributions(read_csv(comparisons_path), arguments.output_dir)


if __name__ == "__main__":
    main()
