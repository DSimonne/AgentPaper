"""Figures of the SXDM agent talk (in-house data only, no dataset names).

usage: python make_figures.py (an environment with the sxdm package; the
toolkit folder is read from the key "toolkit" of data_paths.json)
"""

import json
import os
import sys
import warnings

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
# local data paths, git-ignored: nothing in the repo names the experiment
with open(os.path.join(HERE, "data_paths.json")) as handle:
    PATHS = json.load(handle)
sys.path.insert(0, PATHS["toolkit"])  # toolkit folder (local path)
RAW = PATHS["raw"]
ACCENT, GREY, DARK = "#1f5f99", "#6b7280", "#111827"
plt.rcParams.update({"font.size": 13, "font.family": "DejaVu Sans"})
warnings.filterwarnings("ignore", message="The input coordinates to pcolormesh")


def box(ax, x, y, w, h, title, lines, color):
    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.03", fc="white", ec=color, lw=2.2
        )
    )
    ax.text(x + w / 2, y + h - 0.06, title, ha="center", va="top", fontsize=16, weight="bold", color=color)
    ax.text(
        x + 0.05,
        y + h - 0.2,
        "\n".join(lines),
        ha="left",
        va="top",
        fontsize=12.5,
        color=DARK,
        linespacing=1.5,
    )


def arrow(ax, a, b, text=""):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=20, lw=2, color=GREY))
    if text:
        ax.text((a[0] + b[0]) / 2, a[1] + 0.05, text, ha="center", va="bottom", fontsize=11, color=GREY)


def architecture():
    fig, ax = plt.subplots(figsize=(14, 3.9))
    ax.set_xlim(-0.06, 3.66)
    ax.set_ylim(-0.14, 0.76)
    ax.axis("off")
    w, h, y = 1.04, 0.64, 0.08
    xs = (0.0, 1.29, 2.58)
    box(
        ax,
        xs[0],
        y,
        w,
        h,
        "Experiment folder",
        [
            "CLAUDE.md: all values specific",
            "  to the experiment",
            "one notebook per process",
            "LOG.md, RECIPE.md",
            "results + code commits",
        ],
        ACCENT,
    )
    box(
        ax,
        xs[1],
        y,
        w,
        h,
        "ClaudeID01 (shared)",
        ["skills: the procedures", "notebook templates", "campaign steps, jobs", "experiment template, docs"],
        "#7c3aed",
    )
    box(
        ax,
        xs[2],
        y,
        w,
        h,
        "Packages",
        [
            "sxdm, id01lib, xsocs",
            "cdiutils, PyNX, braggptycho",
            "every computation",
            "  + tests on real data",
            "shared env + kernel",
        ],
        "#047857",
    )
    arrow(ax, (xs[1], 0.42), (xs[0] + w, 0.42), "parameters,\ntemplates")
    arrow(ax, (xs[2], 0.42), (xs[1] + w, 0.42), "functions")
    arrow(ax, (xs[0] + 0.5, -0.02), (xs[2] + 0.5, -0.02))
    ax.text(
        1.8,
        -0.1,
        "what each beamtime teaches is folded back into skills and packages",
        ha="center",
        fontsize=12,
        color=GREY,
        style="italic",
    )
    fig.savefig(f"{OUT}/architecture.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def mosaic():
    from sxdm.io.mosaic import Mosaic

    path = f"{RAW}/{PATHS['mosaic']}"
    m = Mosaic(path, PATHS["mosaic_scans"], counters=[PATHS["counter"]])
    values = m.values(PATHS["counter"])
    lo, hi = np.nanpercentile(np.concatenate([v.ravel() for v in values]), [1, 99])
    x0 = min(t["x"].min() for t in m.tiles)
    y0 = min(t["y"].min() for t in m.tiles)
    fig, ax = plt.subplots(figsize=(6, 5.4))
    for tile, value in zip(m.tiles, values):
        ax.pcolormesh(
            tile["x"] - x0, tile["y"] - y0, value, shading="nearest", vmin=lo, vmax=hi, cmap="inferno"
        )
        ax.add_patch(
            plt.Rectangle(
                (tile["x"].min() - x0, tile["y"].min() - y0),
                np.ptp(tile["x"]),
                np.ptp(tile["y"]),
                fill=False,
                ec="w",
                ls="--",
                lw=1,
            )
        )
    ax.set_aspect("equal")
    ax.set_xlabel("X (um)")
    ax.set_ylabel("Y (um)")
    ax.set_title("4 tiles, hexapod + piezo, as measured", fontsize=13)
    fig.savefig(f"{OUT}/mosaic.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def caustic_shift():
    from sxdm_campaign import caustic

    s = caustic.load_series(f"{RAW}/{PATHS['focus_series']}", counters=[PATHS["counter"]])
    t = caustic.caustic_table(s, PATHS["counter"])
    z = s["focus"] - s["focus"].min()
    fig, ax = plt.subplots(figsize=(6, 4.2))
    ax.plot(z, t["shift_x"], "o-", color=ACCENT, label="x")
    ax.plot(z, t["shift_y"], "s-", color="#d97706", label="y")
    slope = np.polyfit(z, t["shift_x"], 1)[0] * 100
    ax.set_xlabel("zone-plate position along the beam (motor units)")
    ax.set_ylabel("image shift (um)")
    slope_y = np.polyfit(z, t["shift_y"], 1)[0] * 100
    ax.set_title(f"image shift per 100 units: x {slope:+.2f} um, y {slope_y:+.2f} um", fontsize=12)
    ax.legend(frameon=False)
    ax.grid(alpha=0.3)
    fig.savefig(f"{OUT}/caustic_shift.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(
        "caustic slope x per 100:", round(slope, 3), "y:", round(np.polyfit(z, t["shift_y"], 1)[0] * 100, 3)
    )


def crop(source, name, box=None):
    """Copy a figure made elsewhere, cropped (fractions left, top, right, bottom) to drop titles naming data.

    :param source: path of the original PNG
    :param name: file name in figures/
    :param box: optional crop as fractions of the width and height
    :return: size of the saved image (pixels)
    """
    from PIL import Image

    image = Image.open(source).convert("RGB")
    if box:
        width, height = image.size
        image = image.crop((int(box[0] * width), int(box[1] * height), int(box[2] * width), int(box[3] * height)))
    image.save(f"{OUT}/{name}")
    return image.size


def borrowed():
    """Figures made elsewhere: the paper (BCDI), the commissioning logbook (BP), the in-house beamtime (SXDM)."""
    paper = os.path.join(HERE, "..", "..", "latex", "figures")
    bp = PATHS["bp_figures"]
    sxdm = PATHS["sxdm_figures"]
    print(crop(f"{paper}/figS1_strain_slices.png", "bcdi_strain_slices.png"))
    print(crop(f"{paper}/fig1_schematic.png", "bcdi_loop.png", (0.03, 0.40, 1, 1)))
    print(crop(f"{paper}/fig1_schematic.png", "bcdi_peak.png", (0, 0, 1, 0.385)))
    print(crop(f"{paper}/figS2_hierarchy.png", "record_hierarchy.png"))
    print(crop(f"{bp}/probe_caustic.png", "bp_probe_caustic.png"))
    print(crop(f"{bp}/gallery_crystal1_step.png", "bp_overlap_series.png"))
    print(crop(f"{sxdm}/{PATHS['sxdm_roi']}", "sxdm_roi.png", (0, 0.07, 1, 1)))
    print(crop(f"{sxdm}/{PATHS['sxdm_nmf']}", "sxdm_nmf.png"))
    print(crop(f"{sxdm}/{PATHS['sxdm_rsm']}", "sxdm_rsm.png", (0, 0.06, 0.74, 1)))


if __name__ == "__main__":
    architecture()
    mosaic()
    caustic_shift()
    borrowed()
    print(sorted(os.listdir(OUT)))
