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
        "font.size": 7,
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
    }
)

BLUE = "#15579A"
BLUE_LIGHT = "#DCEAF7"
TEAL = "#318A8D"
TEAL_LIGHT = "#DCEEEF"
GOLD = "#C88B17"
GOLD_LIGHT = "#F5E9C8"
GREY = "#666666"
GREY_LIGHT = "#EEEEEE"
BLACK = "#222222"
WHITE = "#FFFFFF"


def rounded_box(
    ax: plt.Axes,
    x: float,
    y: float,
    width: float,
    height: float,
    label: str,
    *,
    face: str = WHITE,
    edge: str = GREY,
    fontsize: float = 7,
) -> None:
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            width,
            height,
            boxstyle="round,pad=0.012,rounding_size=0.018",
            facecolor=face,
            edgecolor=edge,
            linewidth=1.0,
        )
    )
    ax.text(
        x + width / 2,
        y + height / 2,
        label,
        ha="center",
        va="center",
        fontsize=fontsize,
        color=BLACK,
        linespacing=1.15,
    )


def arrow(
    ax: plt.Axes,
    start: tuple[float, float],
    end: tuple[float, float],
    *,
    color: str = GREY,
    linewidth: float = 1.1,
) -> None:
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=9,
            color=color,
            linewidth=linewidth,
            shrinkA=1,
            shrinkB=1,
        )
    )


def main() -> None:
    output_dir = Path(__file__).resolve().parent
    fig, ax = plt.subplots(figsize=(7.2047, 2.5591))  # 183 × 65 mm
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    y = 0.55
    height = 0.23
    rounded_box(
        ax,
        0.025,
        y,
        0.13,
        height,
        "Authenticated\ncaller role",
        face=GREY_LIGHT,
    )
    rounded_box(
        ax,
        0.205,
        y,
        0.15,
        height,
        "Bounded request\ncontext",
        face=BLUE_LIGHT,
        edge=BLUE,
    )
    rounded_box(
        ax,
        0.405,
        y,
        0.14,
        height,
        "Business method\nreturns typed DTO",
    )
    rounded_box(
        ax,
        0.595,
        y,
        0.20,
        height,
        "Response-boundary\nmasking",
        face=TEAL_LIGHT,
        edge=TEAL,
        fontsize=7.3,
    )
    rounded_box(
        ax,
        0.845,
        y,
        0.13,
        height,
        "Masked\nresponse",
        face=GREY_LIGHT,
    )
    for start, end in [
        ((0.155, 0.665), (0.205, 0.665)),
        ((0.355, 0.665), (0.405, 0.665)),
        ((0.545, 0.665), (0.595, 0.665)),
        ((0.795, 0.665), (0.845, 0.665)),
    ]:
        arrow(ax, start, end)

    layer_y = 0.30
    layer_width = 0.105
    layer_height = 0.13
    layers = [
        (0.54, "Role + field\npolicy", BLUE_LIGHT, BLUE),
        (0.665, "Masking\nrule", GOLD_LIGHT, GOLD),
        (0.79, "Compiled\ninstruction", TEAL_LIGHT, TEAL),
    ]
    for x, label, face, edge in layers:
        rounded_box(
            ax,
            x,
            layer_y,
            layer_width,
            layer_height,
            label,
            face=face,
            edge=edge,
            fontsize=6.3,
        )
        arrow(
            ax,
            (x + layer_width / 2, layer_y + layer_height),
            (0.695, y),
            color=edge,
            linewidth=0.9,
        )

    ax.plot([0.205, 0.355], [0.18, 0.18], color=BLUE, linewidth=1.1)
    ax.plot([0.205, 0.205], [0.18, 0.48], color=BLUE, linewidth=1.1)
    arrow(ax, (0.355, 0.18), (0.42, 0.18), color=BLUE, linewidth=1.1)
    ax.text(
        0.43,
        0.18,
        "request end → ThreadLocal.remove() → empty worker state",
        ha="left",
        va="center",
        color=BLUE,
        fontsize=6.6,
    )
    ax.text(
        0.5,
        0.045,
        "Evidence: output matrix • exception cleanup • concurrent isolation • "
        "policy reload • paired cache ablation",
        ha="center",
        va="center",
        color=GREY,
        fontsize=6.4,
    )

    base = output_dir / "graphical_abstract"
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
