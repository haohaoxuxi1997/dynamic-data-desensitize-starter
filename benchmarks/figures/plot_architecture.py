from __future__ import annotations

from pathlib import Path

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from PIL import Image


mpl.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "DejaVu Sans", "Liberation Sans"],
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
        "font.size": 7,
    }
)

BLUE = "#0F4D92"
BLUE_LIGHT = "#DCEAF7"
TEAL = "#42949E"
TEAL_LIGHT = "#DCEEEF"
GOLD = "#C69026"
GOLD_LIGHT = "#F5E9C8"
GREY = "#676767"
GREY_LIGHT = "#EEEEEE"
BLACK = "#272727"
WHITE = "#FFFFFF"


def box(
    ax,
    xy: tuple[float, float],
    width: float,
    height: float,
    text: str,
    *,
    facecolor: str = WHITE,
    edgecolor: str = BLACK,
    linewidth: float = 0.9,
    fontsize: float = 6.5,
    textcolor: str = BLACK,
    radius: float = 0.02,
):
    patch = FancyBboxPatch(
        xy,
        width,
        height,
        boxstyle=f"round,pad=0.012,rounding_size={radius}",
        facecolor=facecolor,
        edgecolor=edgecolor,
        linewidth=linewidth,
    )
    ax.add_patch(patch)
    ax.text(
        xy[0] + width / 2,
        xy[1] + height / 2,
        text,
        ha="center",
        va="center",
        fontsize=fontsize,
        color=textcolor,
        linespacing=1.15,
    )
    return patch


def arrow(
    ax,
    start: tuple[float, float],
    end: tuple[float, float],
    *,
    color: str = GREY,
    linewidth: float = 1.0,
    style: str = "-|>",
    mutation_scale: float = 8,
    linestyle: str = "-",
):
    patch = FancyArrowPatch(
        start,
        end,
        arrowstyle=style,
        mutation_scale=mutation_scale,
        color=color,
        linewidth=linewidth,
        linestyle=linestyle,
        shrinkA=1,
        shrinkB=1,
    )
    ax.add_patch(patch)
    return patch


def panel_label(ax, label: str):
    ax.text(
        -0.03,
        1.02,
        label,
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=9,
        fontweight="bold",
        color=BLACK,
    )


def draw_pipeline(ax):
    # Preserve the rounded borders of the rightmost boxes in raster and vector
    # exports; FancyBboxPatch extends slightly beyond its nominal width.
    ax.set_xlim(0, 1.02)
    ax.set_ylim(0, 1)
    ax.axis("off")
    panel_label(ax, "a")
    ax.text(
        0,
        0.98,
        "Response-boundary enforcement",
        ha="left",
        va="top",
        fontsize=8,
        fontweight="bold",
    )

    y = 0.67
    h = 0.17
    items = [
        (0.02, 0.13, "HTTP request\nverified role", GREY_LIGHT, GREY),
        (0.21, 0.16, "Context filter\nopen scope", BLUE_LIGHT, BLUE),
        (0.44, 0.16, "Controller\nbusiness method", WHITE, GREY),
        (0.67, 0.16, "Around advice\nannotated fields", TEAL_LIGHT, TEAL),
        (0.89, 0.10, "Masked\nresponse", GREY_LIGHT, GREY),
    ]
    for x, width, label, face, edge in items:
        box(ax, (x, y), width, h, label, facecolor=face, edgecolor=edge)
    for x1, x2 in [(0.15, 0.21), (0.37, 0.44), (0.60, 0.67), (0.83, 0.89)]:
        arrow(ax, (x1, y + h / 2), (x2, y + h / 2), color=GREY)

    stage_y = 0.29
    stage_h = 0.17
    stages = [
        (0.56, "Role + field\n→ disclosure level", BLUE_LIGHT, BLUE),
        (0.72, "Field\n→ rule script", GOLD_LIGHT, GOLD),
        (0.88, "Rule execution\n+ mutation", TEAL_LIGHT, TEAL),
    ]
    for x, label, face, edge in stages:
        box(
            ax,
            (x, stage_y),
            0.13 if x < 0.88 else 0.11,
            stage_h,
            label,
            facecolor=face,
            edgecolor=edge,
            fontsize=6.0,
        )
    arrow(
        ax,
        (0.75, y),
        (0.625, stage_y + stage_h),
        color=TEAL,
        linewidth=1.1,
    )
    arrow(ax, (0.69, stage_y + stage_h / 2), (0.72, stage_y + stage_h / 2))
    arrow(ax, (0.85, stage_y + stage_h / 2), (0.88, stage_y + stage_h / 2))
    arrow(
        ax,
        (0.935, stage_y + stage_h),
        (0.78, y),
        color=TEAL,
        linewidth=1.1,
    )

    ax.text(
        0.01,
        0.14,
        "Typed DTOs retain application context; masking occurs after a successful return\n"
        "and before response serialization.",
        ha="left",
        va="center",
        color=GREY,
        fontsize=6.2,
    )


def draw_lifecycle(ax):
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    panel_label(ax, "b")
    ax.text(
        0,
        0.98,
        "Bounded worker-thread context",
        ha="left",
        va="top",
        fontsize=8,
        fontweight="bold",
    )
    y = 0.54
    xs = [0.05, 0.33, 0.67, 0.95]
    labels = ["empty", "role rᵢ", "close()", "empty"]
    colors = [GREY_LIGHT, BLUE_LIGHT, TEAL_LIGHT, GREY_LIGHT]
    edges = [GREY, BLUE, TEAL, GREY]
    for x, label, face, edge in zip(xs, labels, colors, edges):
        ax.scatter(
            [x],
            [y],
            s=340,
            marker="o",
            color=face,
            edgecolor=edge,
            linewidth=1.0,
            zorder=3,
        )
        ax.text(x, y, label, ha="center", va="center", fontsize=6.1, zorder=4)
    for start, end in zip(xs[:-1], xs[1:]):
        arrow(ax, (start + 0.075, y), (end - 0.075, y), color=GREY)
    ax.text(0.19, 0.66, "open(request i)", ha="center", va="bottom", fontsize=6)
    ax.text(0.50, 0.66, "normal or exception", ha="center", va="bottom", fontsize=6)
    ax.text(
        0.81,
        0.27,
        "ThreadLocal.remove()",
        ha="center",
        va="center",
        fontsize=6.2,
        color=TEAL,
    )
    ax.text(
        0.49,
        0.11,
        "The next request on the reused worker cannot inherit rᵢ.",
        ha="center",
        va="center",
        fontsize=5.9,
        color=GREY,
    )


def draw_variants(ax):
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    panel_label(ax, "c")
    ax.text(
        0,
        0.98,
        "Dynamic-path ablation",
        ha="left",
        va="top",
        fontsize=8,
        fontweight="bold",
    )
    columns = ["Variant", "Instruction", "Rule", "Role"]
    rows = [
        ("DBI", "query/compile", "DB", "DB"),
        ("DBIC", "cache", "DB", "DB"),
        ("RC", "cache", "cache", "DB"),
        ("FC", "cache", "cache", "cache"),
    ]
    x = [0.02, 0.28, 0.57, 0.78]
    widths = [0.24, 0.27, 0.19, 0.20]
    top = 0.74
    row_h = 0.135
    for xi, width, label in zip(x, widths, columns):
        box(
            ax,
            (xi, top),
            width,
            0.11,
            label,
            facecolor=GREY_LIGHT,
            edgecolor=GREY,
            fontsize=6.1,
            radius=0.005,
        )
    for row_index, row in enumerate(rows):
        y = top - (row_index + 1) * row_h
        for col_index, (xi, width, value) in enumerate(zip(x, widths, row)):
            is_cache = value == "cache"
            face = GOLD_LIGHT if is_cache else WHITE
            edge = GOLD if is_cache else GREY
            if col_index == 0:
                face, edge = BLUE_LIGHT, BLUE
            box(
                ax,
                (xi, y),
                width,
                0.11,
                value,
                facecolor=face,
                edgecolor=edge,
                fontsize=6.1,
                radius=0.005,
            )
    ax.text(
        0.5,
        0.08,
        "DBI → DBIC → RC → FC isolates one optimisation at each step.",
        ha="center",
        va="center",
        fontsize=6.2,
        color=GREY,
    )


def main():
    output_dir = Path(__file__).resolve().parent
    # 183 × 92 mm, a standard two-column journal width.
    fig = plt.figure(figsize=(7.2047, 3.6220), facecolor=WHITE)
    grid = fig.add_gridspec(
        2,
        2,
        width_ratios=[1.22, 0.78],
        height_ratios=[1.15, 0.85],
        left=0.035,
        right=0.985,
        bottom=0.055,
        top=0.95,
        wspace=0.12,
        hspace=0.18,
    )
    ax_a = fig.add_subplot(grid[0, :])
    ax_b = fig.add_subplot(grid[1, 0])
    ax_c = fig.add_subplot(grid[1, 1])
    draw_pipeline(ax_a)
    draw_lifecycle(ax_b)
    draw_variants(ax_c)

    base = output_dir / "figure1_architecture"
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


if __name__ == "__main__":
    main()
