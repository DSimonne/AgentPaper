"""Plotting functions for the figures of the paper.

Called from ``figures.ipynb`` (one cell per figure). Plotting only: every
number is read from the tables that the agent wrote in
``summary`` and ``eval`` folders of the experiment (read-only), from the
expert's and the agent's ``*_structural_properties.npz`` files, and from
``../data/supervision_log.csv``. The location of the data and the names of
the scans are read from ``data_paths.json`` in this folder, which is kept
local; ``data_paths.example.json`` shows its format. Figures are saved as
PDF and PNG in this folder and returned for display.
"""

import itertools
import json
import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

OUT = os.path.dirname(os.path.abspath(__file__))
# Local configuration: data location and scan names (not published).
with open(os.path.join(OUT, "data_paths.json")) as _handle:
    CONFIG = json.load(_handle)
EXP = CONFIG["experiment_dir"]
SUMMARY = os.path.join(EXP, "Claude", "summary")
EVAL = os.path.join(EXP, "Claude", "eval")
DATA = os.path.join(os.path.dirname(OUT), "data")

# One colour per particle, used in every figure.
PARTICLE_COLOURS = {
    "strong": "#1f77b4",
    "moderate": "#d62728",
    "twinned": "#2ca02c",
}
PARTICLE_NAMES = {
    "strong": "strongly strained",
    "moderate": "moderately strained",
    "twinned": "twinned",
}
PARTICLES = ("strong", "moderate", "twinned")
CATEGORY_COLOURS = {
    "physics": "#8c564b",
    "method": "#ff7f0e",
    "norms": "#7f7f7f",
    "reporting": "#17becf",
    "status": "#c7c7c7",
}

# Scans without a final reconstruction by the expert (his analysis was
# preliminary; one used a placeholder detector distance): not compared.
FLAGGED = {(folder, scan) for folder, scan in CONFIG["flagged"]}

plt.rcParams.update(
    {
        "font.size": 7,
        "font.family": "sans-serif",
        "axes.linewidth": 0.6,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "savefig.dpi": 300,
    }
)


def save(fig, name):
    """Save a figure as PDF and PNG in the figures folder.

    Parameters
    ----------
    fig : matplotlib.figure.Figure
        The figure to save.
    name : str
        File name without extension.

    Returns
    -------
    None
        The figure stays open so that the notebook can display it.
    """
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(OUT, f"{name}.{ext}"), bbox_inches="tight")


def load_comparison(version="current"):
    """Read the agent-versus-expert lab-frame comparison of every scan.

    Parameters
    ----------
    version : str
        ``"current"``: the agent's final versions as they stand now
        (``<particle>_vs_david_lab_current.csv``; the campaign table is used
        for a particle without one, whose finals did not change).
        ``"campaign"``: the final versions at the end of the BCDI campaign
        (``<particle>_vs_david_lab.csv``).

    Returns
    -------
    pandas.DataFrame
        One row per scan with columns particle, folder, scan, tag, dice,
        strain_corr, rms_me, rms_david and flagged.
    """
    frames = []
    for particle in PARTICLES:
        name = CONFIG["tables"][particle]
        campaign_path = os.path.join(SUMMARY, f"{name}_vs_david_lab.csv")
        current_path = os.path.join(
            SUMMARY, f"{name}_vs_david_lab_current.csv"
        )
        use_current = version == "current" and os.path.exists(current_path)
        path = current_path if use_current else campaign_path
        table = pd.read_csv(path)
        table["particle"] = particle
        frames.append(table)
    table = pd.concat(frames, ignore_index=True)
    table["flagged"] = [
        (folder, int(scan)) in FLAGGED
        for folder, scan in zip(table["folder"], table["scan"])
    ]
    return table


def replaced_versions():
    """Campaign and current comparison of the scans whose final changed.

    Returns
    -------
    pandas.DataFrame
        One row per scan whose final version was replaced after the
        campaign, with the columns of :func:`load_comparison` suffixed
        ``_campaign`` and ``_current``.
    """
    keys = ["particle", "folder", "scan"]
    merged = load_comparison("campaign").merge(
        load_comparison("current"),
        on=keys,
        suffixes=("_campaign", "_current"),
    )
    changed = merged["tag_campaign"] != merged["tag_current"]
    return merged[changed & ~merged["flagged_campaign"]]


def figure_comparison():
    """Agent versus expert: overlap, strain correlation and rms strain.

    The agent's current final versions are plotted in colour; for the scans
    whose final was replaced after the campaign, the campaign version is
    shown in grey.

    Returns
    -------
    tuple
        (matplotlib.figure.Figure, pandas.DataFrame): the figure and the
        comparison table of the current versions, for the numbers quoted in
        the text.
    """
    table = load_comparison("current")
    campaign = load_comparison("campaign").set_index(["folder", "scan"])
    replaced = replaced_versions()
    replaced_keys = set(zip(replaced["folder"], replaced["scan"]))
    grey = "0.65"
    fig, axes = plt.subplots(
        1, 3, figsize=(7.2, 2.3), gridspec_kw={"width_ratios": [2.2, 1, 1]}
    )

    # (a) Dice and strain correlation per scan, sorted within particles;
    # only the scans with a final reconstruction by the expert.
    ax = axes[0]
    position = 0
    ticks = []
    for particle in ("strong", "moderate", "twinned"):
        sub = table[(table["particle"] == particle) & ~table["flagged"]]
        sub = sub.sort_values("dice")
        for _, row in sub.iterrows():
            colour = PARTICLE_COLOURS[particle]
            key = (row["folder"], row["scan"])
            if key in replaced_keys:
                # campaign version of a replaced scan, small and grey
                old = campaign.loc[key]
                ax.plot(position, old["dice"], "o", color=grey, ms=2)
                ax.plot(
                    position,
                    old["strain_corr"],
                    "o",
                    color=grey,
                    ms=2,
                    mfc="none",
                )
            ax.plot(position, row["dice"], "o", color=colour, ms=3.5)
            ax.plot(
                position,
                row["strain_corr"],
                "o",
                color=colour,
                ms=3.5,
                mfc="none",
            )
            position += 1
        ticks.append(
            (
                position - len(sub) / 2 - 0.5,
                PARTICLE_NAMES[particle].replace(" ", "\n"),
            )
        )
        position += 1.5
    ax.set_xticks([t[0] for t in ticks])
    ax.set_xticklabels([t[1] for t in ticks])
    ax.set_ylim(0.6, 1.005)
    ax.axhline(0.85, color="0.6", lw=0.5, ls="--")
    ax.set_ylabel("agreement with expert")
    ax.plot([], [], "ko", ms=3.5, label="support overlap (Dice)")
    ax.plot([], [], "ko", ms=3.5, mfc="none", label="strain correlation")
    ax.plot([], [], "o", color=grey, ms=2, label="campaign version")
    ax.legend(frameon=False, loc="lower right", fontsize=6)
    ax.set_title("a", loc="left", fontweight="bold")

    # (b) rms heterogeneous strain, agent against expert (both in %).
    ax = axes[1]
    ax.plot(
        replaced["rms_david_campaign"],
        replaced["rms_me_campaign"],
        "o",
        ms=2,
        color=grey,
    )
    for particle, sub in table.groupby("particle"):
        good = sub[~sub["flagged"]]
        ax.plot(
            good["rms_david"],
            good["rms_me"],
            "o",
            ms=3,
            color=PARTICLE_COLOURS[particle],
            label=PARTICLE_NAMES[particle],
        )
    limits = [0.008, 0.03]
    ax.plot(limits, limits, color="0.5", lw=0.5)
    ax.set_xlim(limits)
    ax.set_ylim(limits)
    ax.set_xlabel("expert rms strain (%)")
    ax.set_ylabel("agent rms strain (%)")
    ax.legend(frameon=False, fontsize=6)
    ax.set_title("b", loc="left", fontweight="bold")

    # (c) distribution of the strain correlation, comparable scans only;
    # outline: all campaign versions.
    ax = axes[2]
    good = table[~table["flagged"]]
    bins = np.linspace(0.6, 1.0, 17)
    ax.hist(
        [good[good["particle"] == p]["strain_corr"] for p in PARTICLES],
        bins=bins,
        stacked=True,
        color=[PARTICLE_COLOURS[p] for p in PARTICLES],
    )
    old_good = campaign[~campaign["flagged"]]
    ax.hist(
        old_good["strain_corr"],
        bins=bins,
        histtype="step",
        color=grey,
        lw=0.8,
    )
    ax.set_xlabel("strain correlation")
    ax.set_ylabel("scans")
    ax.set_title("c", loc="left", fontweight="bold")
    fig.tight_layout()
    save(fig, "fig3_agent_vs_expert")
    return fig, table


def central_slice(path, key="het_strain"):
    """Central slice of a cdiutils structural-properties file.

    Parameters
    ----------
    path : str
        Path to ``S<scan>_structural_properties.npz``.
    key : str
        Array to slice (default heterogeneous strain, in %).

    Returns
    -------
    tuple
        (slice through the centre of mass along axis 0, extent in nm for
        imshow as (left, right, bottom, top)).
    """
    data = np.load(path)
    support = data["support"] > 0
    voxel = data["voxel_size"]
    # Centre of mass of the support along the first (CXI z) axis.
    index = int(round(np.argwhere(support)[:, 0].mean()))
    values = np.where(support[index], data[key][index], np.nan)
    rows, cols = values.shape
    extent = (0, cols * voxel[2], 0, rows * voxel[1])
    return values, extent


def figure_slices():
    """Central strain slices of three scans, agent against expert.

    Returns
    -------
    matplotlib.figure.Figure
        The figure, also saved in this folder.
    """
    cases = [
        (
            PARTICLE_NAMES[key],
            CONFIG["slice_cases"][key]["agent"],
            CONFIG["slice_cases"][key]["expert"],
            CONFIG["slice_cases"][key]["scan"],
        )
        for key in ("moderate", "strong", "twinned")
    ]
    fig, axes = plt.subplots(
        2, 3, figsize=(7.2, 5.0), gridspec_kw={"hspace": 0.55, "wspace": 0.35}
    )
    for column, (title, agent_dir, expert_dir, scan) in enumerate(cases):
        for row, (who, folder) in enumerate(
            (
                ("expert", os.path.join(EXP, expert_dir)),
                ("agent", os.path.join(EXP, agent_dir)),
            )
        ):
            path = os.path.join(folder, f"{scan}_structural_properties.npz")
            ax = axes[row, column]
            if not os.path.exists(path):
                ax.text(0.5, 0.5, "missing", ha="center")
                continue
            values, extent = central_slice(path)
            image = ax.imshow(
                values,
                origin="lower",
                extent=extent,
                cmap="RdBu_r",
                vmin=-0.05,
                vmax=0.05,
            )
            ax.set_title(f"{title}, {who}", fontsize=6.5)
            ax.set_xlabel("$y_{CXI}$ (nm)")
            ax.set_ylabel("$x_{CXI}$ (nm)")
    fig.colorbar(image, ax=axes, shrink=0.6, label="heterogeneous strain (%)")
    save(fig, "figS1_strain_slices")
    return fig


# Paths of the hard case: two states of the strongly strained particle.
CLAUDE = os.path.join(EXP, "Claude")
LOW_STATE = CONFIG["low_state"]
HIGH_STATE = CONFIG["high_state"]
# low: free support; collapsed: free support at high asymmetry; shared:
# convex hull of the low-asymmetry object kept fixed, 200 starts; expert.
HARD_CASE = {
    key: os.path.join(EXP, path) for key, path in CONFIG["hard_case"].items()
}


def load_object(path):
    """Load amplitude, support, strain and voxel size of a reconstruction.

    Parameters
    ----------
    path : str
        A cdiutils ``*_structural_properties.npz`` or
        ``*_postprocessed_data.cxi`` file.

    Returns
    -------
    dict
        Keys amplitude, support (bool), het_strain (%) and voxel_size
        (nm, three values).
    """
    if path.endswith(".npz"):
        data = np.load(path)
        return {
            "amplitude": data["amplitude"],
            "support": data["support"] > 0,
            "het_strain": data["het_strain"],
            "voxel_size": np.asarray(data["voxel_size"], float),
        }
    import h5py

    with h5py.File(path, "r") as handle:
        # cdiutils CXI layout: image_1 amplitude, image_2 support,
        # image_7 heterogeneous strain.
        return {
            "amplitude": handle["entry_1/image_1/data"][()],
            "support": handle["entry_1/image_2/data"][()] > 0,
            "het_strain": handle["entry_1/image_7/data"][()],
            "voxel_size": np.asarray(
                handle["entry_1/parameters_1/voxel_size"][()], float
            ),
        }


def amplitude_support(obj, level):
    """Support from an amplitude isosurface: largest blob, holes filled.

    Parameters
    ----------
    obj : dict
        Output of :func:`load_object`.
    level : float
        Isosurface level as a fraction of the maximum amplitude.

    Returns
    -------
    numpy.ndarray
        Boolean support.
    """
    from scipy import ndimage

    amplitude = obj["amplitude"] / obj["amplitude"][obj["support"]].max()
    support = ndimage.binary_fill_holes(amplitude > level)
    labels, _ = ndimage.label(support)
    return labels == np.bincount(labels.ravel())[1:].argmax() + 1


def show_object_slice(ax, obj, key, half_width=450.0, level=None):
    """Show a slice through the centre of mass, in nm, centred on it.

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        Target axes.
    obj : dict
        Output of :func:`load_object`.
    key : str
        "amplitude" (normalised, whole slice) or "het_strain" (inside the
        support only).
    half_width : float
        Half width of the field of view in nm, the same for every panel.
    level : float or None
        If given, the support is the amplitude isosurface at this fraction
        of the maximum instead of the stored support.

    Returns
    -------
    matplotlib.image.AxesImage
        The image, for a colour bar.
    """
    support = (
        obj["support"] if level is None else amplitude_support(obj, level)
    )
    voxel = obj["voxel_size"]
    centre = np.argwhere(support).mean(axis=0)
    index = int(round(centre[0]))
    if key == "amplitude":
        values = obj["amplitude"][index] / obj["amplitude"][support].max()
        style = {"cmap": "Greys_r", "vmin": 0, "vmax": 1}
    else:
        values = np.where(support[index], obj["het_strain"][index], np.nan)
        style = {"cmap": "RdBu_r", "vmin": -0.05, "vmax": 0.05}
    rows, cols = values.shape
    # Extent in nm with the centre of mass of the support at the origin.
    extent = (
        -centre[2] * voxel[2],
        (cols - centre[2]) * voxel[2],
        -centre[1] * voxel[1],
        (rows - centre[1]) * voxel[1],
    )
    image = ax.imshow(values, origin="lower", extent=extent, **style)
    ax.set_xlim(-half_width, half_width)
    ax.set_ylim(-half_width, half_width)
    ax.set_xticks([-400, 0, 400])
    ax.set_yticks([-400, 0, 400])
    return image


def show_peak(ax, folder, asymmetry, half_width=40):
    """Log intensity of a Bragg peak in the rocking-angle plane.

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        Target axes.
    folder : str
        Key of the state in ``CONFIG["peak_inputs"]`` ("low" or "high").
    asymmetry : float
        Peak asymmetry index of the scan, written on the panel.
    half_width : int
        Half width of the view in pixels around the maximum.

    Returns
    -------
    None
    """
    path = os.path.join(EXP, CONFIG["peak_inputs"][folder])
    intensity = np.load(path)["data"].astype(float)
    peak = np.unravel_index(np.argmax(intensity), intensity.shape)
    # Plane containing the rocking axis (axis 0) through the maximum.
    plane = intensity[:, peak[1], :]
    rock = slice(max(peak[0] - half_width, 0), peak[0] + half_width)
    cols = slice(max(peak[2] - half_width, 0), peak[2] + half_width)
    ax.imshow(
        np.log10(plane[rock, cols] + 1),
        origin="lower",
        cmap="turbo",
        aspect="auto",
    )
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_ylabel("rocking angle")
    ax.set_xlabel("detector")
    ax.text(
        0.04,
        0.92,
        f"$A$ = {asymmetry:.2f}",
        transform=ax.transAxes,
        color="w",
        fontsize=6,
    )


def figure_figures_of_merit():
    """Supplementary Fig. 2: the hard strained case and the figures of merit it led to.

    Row 1: the Bragg peak of the strongly strained particle in a low-
    and a high-asymmetry state, and the asymmetry index of every final
    scan. Rows 2 and 3: amplitude and strain slices of four
    reconstructions with the same field of view. Row 4: per-run free
    log-likelihood and support size against the distance to the
    expert's object.

    Returns
    -------
    matplotlib.figure.Figure
        The figure, also saved in this folder.
    """
    fig = plt.figure(figsize=(7.2, 8.6))
    grid = fig.add_gridspec(4, 12, hspace=0.6, wspace=1.4)
    top = [fig.add_subplot(grid[0, 4 * k : 4 * k + 4]) for k in range(3)]
    middle = [fig.add_subplot(grid[1, 3 * k : 3 * k + 3]) for k in range(4)]
    bottom = [fig.add_subplot(grid[2, 3 * k : 3 * k + 3]) for k in range(4)]
    last = [fig.add_subplot(grid[3, 6 * k : 6 * k + 5]) for k in range(2)]

    # (a, b) the Bragg peak loses its centrosymmetry with strain.
    show_peak(top[0], "low", 0.2454)
    show_peak(top[1], "high", 0.5927)
    top[0].set_title("a", loc="left", fontweight="bold")
    top[1].set_title("b", loc="left", fontweight="bold")

    runs = pd.read_csv(os.path.join(EVAL, "runs_vs_david.csv"))
    runs = runs[~runs["edge"]]
    selection = runs[runs["folder"].isin([LOW_STATE, HIGH_STATE])]
    styles = {
        LOW_STATE: ("o", "$A$ = 0.25"),
        HIGH_STATE: ("^", "$A$ = 0.55 and 0.59"),
    }

    # (l) free log-likelihood does not rank right and wrong runs.
    ax = last[0]
    labelled = set()
    for (folder, scan), sub in selection.groupby(["folder", "scan"]):
        marker, label = styles[folder]
        # Normalise by the median of each scan: LLK scales with the counts.
        ax.plot(
            sub["R_david"],
            sub["llkf"] / sub["llkf"].median(),
            marker,
            ms=1.8,
            alpha=0.7,
            color="C0" if folder == LOW_STATE else "C1",
            label=None if folder in labelled else label,
        )
        labelled.add(folder)
    ax.set_xlabel(r"distance $R$ to the expert object")
    ax.set_ylabel("free LLK / median")
    ax.set_yscale("log")
    ax.legend(
        frameon=True,
        framealpha=0.9,
        edgecolor="none",
        fontsize=5,
        loc="lower left",
        handletextpad=0.1,
    )
    ax.set_title("l", loc="left", fontweight="bold")

    # (m) support size does: every run below ~35k voxels is wrong.
    ax = last[1]
    for folder, sub in selection.groupby("folder"):
        marker, _ = styles[folder]
        ax.plot(sub["nsup"] / 1e3, sub["R_david"], marker, ms=1.8, alpha=0.7)
    ax.axvspan(55, 70, color="0.9", zorder=0)
    ax.set_xlabel("support size (10$^3$ voxels)")
    ax.set_ylabel(r"distance $R$ to the expert object")
    ax.set_xlim(0, 150)
    ax.set_title("m", loc="left", fontweight="bold")

    # (c) peak asymmetry index A of every final scan and its strategy.
    ax = top[2]
    free = CONFIG["free_support_scans"]
    free_strained = {
        tuple(x) for key in ("strong", "moderate") for x in free[key]
    }
    twinned_shared = {tuple(x) for x in free["twinned_except"]}
    for position, particle in enumerate(PARTICLES):
        name = CONFIG["tables"][particle]
        history = pd.read_csv(os.path.join(SUMMARY, f"{name}_history.csv"))
        for _, row in history.iterrows():
            scan = (row["folder"], int(row["scan"]))
            # Free support only for the reference scans of the strained
            # particles and for most scans of the twinned particle.
            if particle == "twinned":
                shared = scan in twinned_shared
            else:
                shared = scan not in free_strained
            jitter = 0.15 * np.sin(13.0 * row["A"] * 100)
            ax.plot(
                position + jitter,
                row["A"],
                "s" if shared else "o",
                ms=2.2,
                color=PARTICLE_COLOURS[particle],
                mfc="none" if shared else PARTICLE_COLOURS[particle],
            )
    ax.plot([], [], "ko", ms=2.5, label="free support")
    ax.plot([], [], "ks", ms=2.5, mfc="none", label="shared support")
    ax.set_xticks([0, 1, 2])
    ax.set_xticklabels(
        ["strongly\nstrained", "moderately\nstrained", "twinned"], fontsize=5.5
    )
    ax.set_ylabel("$A$", labelpad=1)
    ax.legend(frameon=False, fontsize=5, loc="upper left", handletextpad=0.1)
    ax.set_title("c", loc="left", fontweight="bold")

    # (d-k) four reconstructions, same field of view.
    titles = {
        "low": "$A$ = 0.25, free support",
        "collapsed": "$A$ = 0.59, free support",
        "shared": "$A$ = 0.59, shared support",
        "expert": "$A$ = 0.59, expert",
    }
    letters_amp = "defg"
    letters_strain = "hijk"
    for column, key in enumerate(("low", "collapsed", "shared", "expert")):
        obj = load_object(HARD_CASE[key])
        # The agent's objects are cut at 0.20 of the maximum amplitude, the
        # level at which the correct one has the expert's volume; the
        # automatic level (0.45) cut the weak, strained edge. The expert's
        # object keeps its own surface.
        level = None if key == "expert" else 0.20
        amp_image = show_object_slice(
            middle[column], obj, "amplitude", level=level
        )
        strain_image = show_object_slice(
            bottom[column], obj, "het_strain", level=level
        )
        middle[column].set_facecolor("black")
        middle[column].set_title(titles[key], fontsize=5, loc="right")
        middle[column].set_title(
            letters_amp[column], loc="left", fontweight="bold"
        )
        if column > 0:
            middle[column].set_yticklabels([])
            bottom[column].set_yticklabels([])
        bottom[column].set_title(
            letters_strain[column], loc="left", fontweight="bold"
        )
        bottom[column].set_xlabel("nm")
    middle[0].set_ylabel("amplitude\nnm")
    bottom[0].set_ylabel("strain\nnm")
    fig.colorbar(amp_image, ax=middle, shrink=0.8, pad=0.01, label="amplitude")
    fig.colorbar(
        strain_image, ax=bottom, shrink=0.8, pad=0.01, label="het. strain (%)"
    )
    save(fig, "figS2_figures_of_merit")
    return fig


# Steps of the BCDI campaign marked in Fig. 2 (UTC times from the session
# transcripts and LOG.md): what the agent found alone, and the expert's
# inputs it could not have found from the data.
CAMPAIGN_EVENTS = [
    ("2026-10-28T18:29", "agent", "modulus smoothing\noperator"),
    ("2026-10-28T19:09", "expert", "interface facet\nat the bottom"),
    ("2026-10-28T19:42", "agent", "placeholder detector\ndistance found"),
    ("2026-10-28T21:48", "expert", "own supports only"),
    ("2026-10-28T22:08", "expert", "convex supports"),
    ("2026-10-29T07:37", "agent", "solidity\ncriterion"),
    ("2026-10-29T08:43", "agent", "stacked sheets are\nan artefact"),
    ("2026-10-29T12:51", "expert", "box start; literature\non strong strain"),
    ("2026-10-29T14:21", "agent", "support shared\nalong a series"),
    ("2026-11-01T16:32", "expert", "neighbouring peak\nto remove"),
]
# Validated fractions recorded in LOG.md, with the time they were reached.
CAMPAIGN_MILESTONES = {
    "one fixed recipe": [("2026-10-28T20:37", 6 / 32)],
    "strained particles": [
        ("2026-10-29T17:40", 19 / 25),
        ("2026-11-01T18:36", 22 / 25),
    ],
    "twinned particle": [
        ("2026-10-28T20:45", 15 / 18),
        ("2026-11-01T18:36", 18 / 18),
    ],
}
# Pauses longer than this do not count as agent working time (s).
IDLE_CAP = 600
# Shade the stretches with at least this much agent work and no expert
# message (h).
AUTONOMOUS_MIN = 1.5


def agent_clock():
    """Agent working time from the per-minute activity of the transcripts.

    :return: (times, hours, jobs): numpy datetime64 times of each active
        minute, cumulative working hours at that minute (gaps longer than
        IDLE_CAP removed) and cumulative cluster submissions.
    """
    table = pd.read_csv(os.path.join(DATA, "agent_activity.csv"))
    times = pd.to_datetime(table["timestamp"]).to_numpy()
    gaps = np.diff(times).astype("timedelta64[s]").astype(float)
    steps = np.concatenate([[0.0], np.minimum(gaps, IDLE_CAP)])
    hours = np.cumsum(steps) / 3600
    jobs = np.cumsum(table["sbatch"].to_numpy())
    return times, hours, jobs


def to_agent_hours(stamps, times, hours):
    """Map timestamps (ISO strings, UTC) onto the agent working clock.

    :param stamps: list of ISO timestamps
    :param times: active minutes from :func:`agent_clock`
    :param hours: working hours at these minutes
    :return: numpy array of working hours, one per timestamp
    """
    values = pd.to_datetime(pd.Series(stamps)).to_numpy()
    index = np.searchsorted(times, values, side="right") - 1
    return hours[np.clip(index, 0, len(hours) - 1)]


def figure_learning_curve():
    """Supervision and validated scans on the agent's working clock.

    :return: (matplotlib.figure.Figure, dict): the figure, also saved in
        this folder, and the working hours of the milestones quoted in
        Methods.
    """
    times, hours, jobs = agent_clock()
    messages = pd.read_csv(os.path.join(DATA, "supervision_log.csv"))
    message_hours = to_agent_hours(list(messages["timestamp"]), times, hours)

    fig, axes = plt.subplots(
        2,
        1,
        figsize=(7.2, 3.9),
        sharex=True,
        gridspec_kw={"height_ratios": [1.6, 1]},
    )

    # (a) cumulative cluster submissions; expert messages as a rug on top;
    # shaded stretches of autonomous work; events by origin.
    ax = axes[0]
    ordered = np.sort(message_hours)
    bounds = np.concatenate([[0.0], ordered, [hours[-1]]])
    for left, right in itertools.pairwise(bounds):
        if right - left >= AUTONOMOUS_MIN:
            ax.axvspan(left, right, color="#e8eef6", lw=0, zorder=0)
    ax.plot(hours, jobs, color="0.35", lw=1.0, zorder=2)
    top = jobs[-1] * 1.32
    for category, colour in CATEGORY_COLOURS.items():
        chosen = message_hours[messages["category"] == category]
        ax.vlines(
            chosen, top * 0.92, top, color=colour, lw=0.8, label=category
        )
    event_hours = to_agent_hours([e[0] for e in CAMPAIGN_EVENTS], times, hours)
    # Numbered markers on the curve; the key lists them in the free area.
    key_lines = []
    for number, ((stamp, origin, label), x) in enumerate(
        zip(CAMPAIGN_EVENTS, event_hours), start=1
    ):
        y = np.interp(x, hours, jobs)
        expert = origin == "expert"
        colour = "#8c564b" if expert else "#1f77b4"
        ax.plot(
            x,
            y,
            "^" if expert else "o",
            ms=4,
            color=colour if expert else "white",
            mec=colour,
            mew=0.9,
            zorder=3,
        )
        ax.annotate(
            str(number),
            (x, y),
            xytext=(-2, 5 + 7 * (number % 2)),
            textcoords="offset points",
            fontsize=5.2,
            color=colour,
            ha="center",
        )
        key_lines.append((number, label.replace("\n", " "), colour))
    for row, (number, label, colour) in enumerate(key_lines):
        column, line = divmod(row, 5)
        ax.text(
            0.17 + 0.25 * column,
            0.84 - 0.075 * line,
            f"{number}  {label}",
            transform=ax.transAxes,
            fontsize=5.4,
            color=colour,
        )
    ax.plot(
        [],
        [],
        "o",
        ms=4,
        color="white",
        mec="#1f77b4",
        label="found by the agent",
    )
    ax.plot([], [], "^", ms=4, color="#8c564b", label="expert input")
    ax.set_ylim(0, top)
    ax.set_ylabel("cluster submissions")
    ax.legend(
        frameon=False,
        fontsize=5.3,
        ncol=4,
        loc="lower right",
        bbox_to_anchor=(1.0, 0.0),
    )
    ax.set_title("a", loc="left", fontweight="bold")

    # (b) validated fraction at the milestones recorded in LOG.md.
    ax = axes[1]
    for start, end in itertools.pairwise(bounds):
        if end - start >= AUTONOMOUS_MIN:
            ax.axvspan(start, end, color="#e8eef6", lw=0, zorder=0)
    colours = {
        "one fixed recipe": "0.3",
        "strained particles": PARTICLE_COLOURS["strong"],
        "twinned particle": PARTICLE_COLOURS["twinned"],
    }
    milestone_hours = {}
    for label, points in CAMPAIGN_MILESTONES.items():
        x = to_agent_hours([p[0] for p in points], times, hours)
        milestone_hours[label] = [round(float(v), 1) for v in x]
        values = [p[1] for p in points]
        if len(x) == 1:
            ax.plot(x, values, "D", color=colours[label], ms=3.2, label=label)
            continue
        # A fraction holds until the next milestone (step, not a ramp).
        ax.step(
            list(x) + [hours[-1]],
            values + [values[-1]],
            where="post",
            color=colours[label],
            lw=1.0,
            label=label,
        )
        ax.plot(x, values, "o", color=colours[label], ms=3.2)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("scans validated")
    ax.set_xlabel("agent working time (h)")
    ax.legend(frameon=False, fontsize=6, loc="lower right")
    ax.set_title("b", loc="left", fontweight="bold")
    ax.set_xlim(0, hours[-1])
    fig.tight_layout()
    save(fig, "fig2_learning_curve")
    return fig, milestone_hours


def box(ax, x, y, width, height, text, colour, size=6.0):
    """Draw a rounded box with centred text on a schematic.

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        Axes in data units 0-100 on both axes.
    x, y : float
        Lower-left corner.
    width, height : float
        Box size.
    text : str
        Text written in the box.
    colour : str
        Face colour.
    size : float
        Font size in points.

    Returns
    -------
    None
    """
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            width,
            height,
            boxstyle="round,pad=0.4,rounding_size=1.5",
            fc=colour,
            ec="0.3",
            lw=0.5,
        )
    )
    ax.text(
        x + width / 2,
        y + height / 2,
        text,
        ha="center",
        va="center",
        fontsize=size,
    )


def arrow(ax, start, end, text="", curved=0.0):
    """Draw an arrow between two points of a schematic.

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        Target axes.
    start, end : tuple of float
        Start and end points.
    text : str
        Optional label at the middle of the arrow.
    curved : float
        Curvature of the arrow (0 for straight).

    Returns
    -------
    None
    """
    ax.annotate(
        "",
        xy=end,
        xytext=start,
        arrowprops={
            "arrowstyle": "-|>",
            "lw": 0.6,
            "color": "0.25",
            "connectionstyle": f"arc3,rad={curved}",
        },
    )
    if text:
        ax.text(
            (start[0] + end[0]) / 2,
            (start[1] + end[1]) / 2 + 1.5,
            text,
            ha="center",
            fontsize=5.2,
            style="italic",
        )


def draw_schematic(ax):
    """Draw the packages, skills and supervised-loop schematic.

    Community code of the five kinds of analysis, the skills that wrap it
    (20, grouped by technique), the agent's loop on the cluster and the
    expert's review, whose rules are condensed into skills.

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        Axes that receive the schematic (data units 0-100 by 0-60).

    Returns
    -------
    None
    """
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 60)
    ax.axis("off")
    package_colour = "#dbe9f6"
    skill_colour = "#fde0c5"
    agent_colour = "#e2f0d9"
    expert_colour = "#eeeeee"

    ax.text(
        10,
        57,
        "community code",
        ha="center",
        fontsize=6.5,
        fontweight="bold",
        va="top",
    )
    packages = [
        "PyNX, cdiutils,\nalienclustering, ConvexAD",
        "PyNX (probe),\nin-house code",
        "sxdm, XSOCS,\nid01-core",
        "dfxm, darfix",
        "beamline control\n(run by the scientist)",
    ]
    # rows 7.9 units apart, 6 high, so that five fit above the logbook box
    for index, name in enumerate(packages):
        box(ax, 1, 43.5 - 7.9 * index, 18, 6, name, package_colour, size=5.2)

    ax.text(
        37,
        57,
        "skills (text read on demand)",
        ha="center",
        fontsize=6.5,
        fontweight="bold",
        va="top",
    )
    skills = [
        "BCDI: 5 skills",
        "Bragg ptychography: 4",
        "SXDM: 6",
        "DFXM: 4",
        "beamtime pilot: 1",
    ]
    for index, name in enumerate(skills):
        box(ax, 28, 43.5 - 7.9 * index, 18, 6, name, skill_colour)
        arrow(ax, (19.6, 46.5 - 7.9 * index), (27.4, 46.5 - 7.9 * index), "")
    ax.text(
        23.5, 50.5, "wrapped\nas", ha="center", fontsize=5.2, style="italic"
    )

    ax.text(
        70,
        57,
        "agent loop on the cluster",
        ha="center",
        fontsize=6.5,
        fontweight="bold",
        va="top",
    )
    steps = [
        "inventory and\ncalibration",
        "diagnose\nthe data",
        "analyse: several\nstrategies",
        "own figures\nof merit",
        "physical\nquantities",
        "notebooks and\nslides",
    ]
    positions = [(54, 44), (70, 44), (86, 44), (86, 30), (70, 30), (54, 30)]
    for (x, y), name in zip(positions, steps):
        box(ax, x - 6, y, 12, 6, name, agent_colour, size=5.6)
    for first, second in zip(positions[:-1], positions[1:]):
        start = (
            first[0]
            + (
                6.6
                if second[0] > first[0]
                else -6.6
                if second[0] < first[0]
                else 0
            ),
            first[1] + (3 if second[1] == first[1] else -0.6),
        )
        end = (
            second[0]
            + (
                -6.6
                if second[0] > first[0]
                else 6.6
                if second[0] < first[0]
                else 0
            ),
            second[1] + (3 if second[1] == first[1] else 6.6),
        )
        arrow(ax, start, end)
    arrow(ax, (82, 36.6), (86, 43.4), "", curved=0.5)
    ax.text(
        77.5,
        39.2,
        "fails: new\nstrategy",
        fontsize=5.2,
        style="italic",
        ha="center",
    )
    arrow(ax, (46.3, 46.2), (47.9, 46.2), "")
    ax.text(
        47.2,
        50.5,
        "read when\nthe task matches",
        ha="center",
        fontsize=5.2,
        style="italic",
    )

    box(
        ax,
        56,
        1,
        28,
        7,
        "expert reviews notebooks:\nphysics, norms, corrections",
        expert_colour,
    )
    box(ax, 28, 1, 18, 6.5, "logbooks, recipes,\nmemory, feedback", "#f3e5f5")
    arrow(ax, (62, 29.4), (68, 8.8), "")
    arrow(ax, (55.5, 4.5), (46.8, 4.5), "rules")
    arrow(ax, (37, 7.8), (37, 11.4), "")
    ax.text(
        51,
        9.6,
        "condensed\ninto skills",
        ha="center",
        fontsize=5.2,
        style="italic",
    )


def comparison_numbers(table):
    """Numbers quoted in the text about the agent-expert comparison.

    Parameters
    ----------
    table : pandas.DataFrame
        Output of :func:`load_comparison` (or of :func:`figure_comparison`).

    Returns
    -------
    pandas.Series
        Counts and medians over the comparable (not flagged) scans.
    """
    good = table[~table["flagged"]]
    rms_ratio = good["rms_me"] / good["rms_david"]
    return pd.Series(
        {
            "scans compared": len(table),
            "comparable scans": len(good),
            "Dice median": good["dice"].median(),
            "Dice min": good["dice"].min(),
            "Dice >= 0.85": int((good["dice"] >= 0.85).sum()),
            "strain corr median": good["strain_corr"].median(),
            "strain corr min": good["strain_corr"].min(),
            "rms ratio median": rms_ratio.median(),
            "rms ratio min": rms_ratio.min(),
            "rms ratio max": rms_ratio.max(),
        }
    )


# Scan whose Bragg peak is shown in Fig. 1: the low-asymmetry state of the
# strongly strained particle, and the agent's final reconstruction of it.
PATTERN_SCAN = os.path.join(EXP, CONFIG["pattern_scan"])
PATTERN_OBJECT = os.path.join(EXP, CONFIG["pattern_object"])


def load_reciprocal_space(path=PATTERN_SCAN):
    """Intensity gridded in reciprocal space, with q relative to the peak.

    Parameters
    ----------
    path : str
        cdiutils ``*_preprocessed_data.cxi`` file.

    Returns
    -------
    tuple
        (intensity, dqx, dqy, dqz): the 3D intensity (counts) and the three
        axes in nm^-1, measured from the maximum of the peak
        (xrayutilities frame: x along the beam, z vertical).
    """
    import h5py

    with h5py.File(path, "r") as handle:
        intensity = handle["entry_1/image_2/data"][()]
        axes = [handle[f"entry_1/result_2/q{a}_xu"][()] for a in "xyz"]
    peak = np.unravel_index(np.argmax(intensity), intensity.shape)
    # Angstrom^-1 to nm^-1, origin at the maximum.
    deltas = [10.0 * (axis - axis[index]) for axis, index in zip(axes, peak)]
    return (intensity, *deltas)


def shaded_colours(normals, colours, light=(0.4, -0.6, 0.7)):
    """Simple Lambert shading of face colours for 3D surfaces.

    Parameters
    ----------
    normals : numpy.ndarray
        (n, 3) face normals.
    colours : numpy.ndarray
        (n, 4) RGBA face colours.
    light : tuple of float
        Direction of the light.

    Returns
    -------
    numpy.ndarray
        Shaded (n, 4) RGBA colours.
    """
    light = np.asarray(light) / np.linalg.norm(light)
    norms = np.linalg.norm(normals, axis=1, keepdims=True)
    cosine = np.abs((normals / np.maximum(norms, 1e-12)) @ light)
    shaded = colours.copy()
    shaded[:, :3] *= (0.45 + 0.55 * cosine)[:, None]
    return shaded


def isosurface(volume, level, spacing):
    """Triangulated isosurface of a 3D array.

    Parameters
    ----------
    volume : numpy.ndarray
        3D array.
    level : float
        Isosurface level.
    spacing : tuple of float
        Voxel size along each axis, in the plotting units.

    Returns
    -------
    tuple
        (triangles as an (n, 3, 3) array of vertices, face normals (n, 3),
        face centres in voxel indices (n, 3)).
    """
    from skimage.measure import marching_cubes

    vertices, faces, _, _ = marching_cubes(volume, level, spacing=spacing)
    triangles = vertices[faces]
    normals = np.cross(
        triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0]
    )
    centres = triangles.mean(axis=1) / np.asarray(spacing)
    return triangles, normals, centres


def style_3d(ax):
    """Light, uncluttered style for a 3D axes.

    Parameters
    ----------
    ax : mpl_toolkits.mplot3d.axes3d.Axes3D
        Target axes.

    Returns
    -------
    None
    """
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.pane.set_facecolor((1, 1, 1, 0))
        axis.pane.set_edgecolor("0.85")
        axis.line.set_color("0.6")
        axis.label.set_size(6)
    ax.tick_params(labelsize=5, pad=0)
    ax.grid(False)


def draw_triad(ax, origin, length, labels):
    """Small labelled axis triad in a 3D axes drawn without axes.

    Parameters
    ----------
    ax : mpl_toolkits.mplot3d.axes3d.Axes3D
        Target axes.
    origin : tuple of float
        Position of the triad.
    length : float
        Length of each arrow, in data units.
    labels : tuple of str
        Labels of the x, y and z arrows.

    Returns
    -------
    None
    """
    for k, label in enumerate(labels):
        direction = np.zeros(3)
        direction[k] = length
        ax.quiver(
            *origin, *direction, color="0.2", lw=0.7, arrow_length_ratio=0.25
        )
        tip = np.asarray(origin) + 1.35 * direction
        ax.text(*tip, label, fontsize=6, ha="center", va="center")


def plot_bragg_peak_3d(ax, intensity, dqx, dqy, dqz, half_width=0.2, step=2):
    """Three orthogonal log-intensity planes through a Bragg peak, in 3D.

    Parameters
    ----------
    ax : mpl_toolkits.mplot3d.axes3d.Axes3D
        Target axes.
    intensity : numpy.ndarray
        3D intensity in reciprocal space.
    dqx, dqy, dqz : numpy.ndarray
        Axes in nm^-1 from the peak maximum.
    half_width : float
        Half width of the region drawn, in nm^-1.
    step : int
        Down-sampling of the planes, for drawing speed.

    Returns
    -------
    None
    """
    peak = np.unravel_index(np.argmax(intensity), intensity.shape)
    keep = [
        np.flatnonzero(np.abs(axis) <= half_width)[::step]
        for axis in (dqx, dqy, dqz)
    ]
    log_max = np.log10(intensity.max())
    norm = plt.Normalize(0.5, log_max)
    qx, qy, qz = (axis[k] for axis, k in zip((dqx, dqy, dqz), keep))
    # Plane through the peak normal to each axis, coloured by log intensity.
    planes = [
        (
            np.meshgrid(qy, qz, indexing="ij"),
            0,
            intensity[peak[0]][np.ix_(keep[1], keep[2])],
        ),
        (
            np.meshgrid(qx, qz, indexing="ij"),
            1,
            intensity[:, peak[1], :][np.ix_(keep[0], keep[2])],
        ),
        (
            np.meshgrid(qx, qy, indexing="ij"),
            2,
            intensity[:, :, peak[2]][np.ix_(keep[0], keep[1])],
        ),
    ]
    for (first, second), normal_axis, cut in planes:
        log_cut = np.log10(cut + 1.0)
        colours = plt.cm.magma(norm(log_cut))
        # Below about 30 counts the plane is transparent: only the signal
        # shows, without isolated noisy pixels.
        colours[..., 3] = np.clip(log_cut - 1.3, 0.0, 0.4) / 0.4
        flat = np.zeros_like(first)
        if normal_axis == 0:
            coordinates = (flat, first, second)
        elif normal_axis == 1:
            coordinates = (first, flat, second)
        else:
            coordinates = (first, second, flat)
        ax.plot_surface(
            *coordinates,
            facecolors=colours,
            rstride=1,
            cstride=1,
            shade=False,
            linewidth=0,
            antialiased=False,
            rasterized=True,
        )
    for setter in (ax.set_xlim, ax.set_ylim, ax.set_zlim):
        setter(-half_width, half_width)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=22, azim=-52)
    ax.set_xlabel(r"$\Delta q_x$", labelpad=-12, fontsize=6)
    ax.set_ylabel(r"$\Delta q_y$", labelpad=-12, fontsize=6)
    ax.set_zlabel(r"$\Delta q_z$", labelpad=-14, fontsize=6)
    for setter in (ax.set_xticks, ax.set_yticks, ax.set_zticks):
        setter([-0.2, 0, 0.2])
    ax.tick_params(labelsize=4.5, pad=-4)
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.pane.set_facecolor((1, 1, 1, 0))
        axis.pane.set_edgecolor("0.8")
    ax.grid(False)


def plot_bragg_cut(ax, intensity, axis_index, axes_q, labels, half_width=0.25):
    """Central cut of the log intensity through the peak maximum.

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        Target axes.
    intensity : numpy.ndarray
        3D intensity in reciprocal space.
    axis_index : int
        Axis held fixed at the maximum (0, 1 or 2).
    axes_q : tuple of numpy.ndarray
        The three q axes in nm^-1.
    labels : tuple of str
        Labels of the horizontal and vertical axes.
    half_width : float
        Half width of the view, in nm^-1.

    Returns
    -------
    matplotlib.image.AxesImage
        The image, for a colour bar.
    """
    peak = np.unravel_index(np.argmax(intensity), intensity.shape)
    cut = np.take(intensity, peak[axis_index], axis=axis_index)
    others = [k for k in range(3) if k != axis_index]
    vertical, horizontal = (axes_q[k] for k in others)
    image = ax.imshow(
        np.log10(cut + 1.0),
        origin="lower",
        cmap="magma",
        vmin=0,
        vmax=np.log10(intensity.max()),
        aspect="equal",
        extent=(horizontal[0], horizontal[-1], vertical[0], vertical[-1]),
        interpolation="bilinear",
    )
    ax.set_xlim(-half_width, half_width)
    ax.set_ylim(-half_width, half_width)
    ax.set_xlabel(labels[0], labelpad=1)
    ax.set_ylabel(labels[1], labelpad=1)
    ax.set_xticks([-0.2, 0, 0.2])
    ax.set_yticks([-0.2, 0, 0.2])
    ax.tick_params(labelsize=5)
    return image


def plot_particle_3d(ax, path=PATTERN_OBJECT, limit=0.03):
    """Surface of a reconstructed particle coloured by its strain.

    Parameters
    ----------
    ax : mpl_toolkits.mplot3d.axes3d.Axes3D
        Target axes.
    path : str
        cdiutils ``*_structural_properties.npz`` file.
    limit : float
        Colour range of the heterogeneous strain, in %.

    Returns
    -------
    matplotlib.cm.ScalarMappable
        Mappable for a colour bar.
    """
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    from scipy.ndimage import gaussian_filter

    obj = load_object(path)
    voxel = obj["voxel_size"]
    # Isosurface of the smoothed, normalised amplitude: smoother than the
    # binary support and at the same level (0.45 of the maximum).
    amplitude = obj["amplitude"] / obj["amplitude"][obj["support"]].max()
    smooth = gaussian_filter(amplitude, 0.8)
    triangles, normals, centres = isosurface(smooth, 0.45, tuple(voxel))
    # Strain at the surface: extend the field outwards from the nearest
    # voxel of the support, smooth lightly, interpolate at each face.
    from scipy.ndimage import distance_transform_edt, map_coordinates

    strain = np.nan_to_num(obj["het_strain"])
    _, nearest = distance_transform_edt(~obj["support"], return_indices=True)
    filled = strain[tuple(nearest)]
    filled = gaussian_filter(filled, 0.8)
    values = map_coordinates(filled, centres.T, order=1, mode="nearest")
    norm = plt.Normalize(-limit, limit)
    centre = triangles.reshape(-1, 3).mean(axis=0)
    # CXI arrays are (z, y, x) with y vertical: draw x, z, y so that the
    # vertical axis of the particle (substrate at the bottom) points up.
    triangles = (triangles - centre)[:, :, [2, 0, 1]]
    normals = normals[:, [2, 0, 1]]
    colours = shaded_colours(normals, plt.cm.RdBu_r(norm(values)))
    mesh = Poly3DCollection(
        triangles, facecolors=colours, edgecolors=colours, linewidths=0.2
    )
    # Raster inside the vector PDF: keeps the file small.
    mesh.set_rasterized(True)
    ax.add_collection3d(mesh)
    for setter in (ax.set_xlim, ax.set_ylim, ax.set_zlim):
        setter(-300, 300)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=18, azim=-55)
    ax.set_axis_off()
    # Scale bar of 200 nm along x, below the particle.
    ax.plot([-100, 100], [-290, -290], [-290, -290], color="k", lw=1)
    ax.text(0, -290, -375, "200 nm", ha="center", fontsize=5.5)
    return plt.cm.ScalarMappable(norm=norm, cmap="RdBu_r")


def figure_schematic():
    """Fig. 1: a measured Bragg peak, its reconstruction and the workflow.

    Top row: the Bragg peak of a particle in reciprocal space
    (nested isosurfaces and two central cuts) and the particle
    reconstructed from it by the agent, coloured by heterogeneous strain.
    Bottom: packages become skills, the agent loop and the expert's role.

    Returns
    -------
    matplotlib.figure.Figure
        The figure, also saved in this folder.
    """
    intensity, dqx, dqy, dqz = load_reciprocal_space()
    fig = plt.figure(figsize=(7.2, 6.3))
    grid = fig.add_gridspec(
        2,
        4,
        height_ratios=[1.0, 1.45],
        width_ratios=[1.35, 0.85, 0.85, 1.35],
        hspace=0.12,
        wspace=0.6,
    )
    ax_peak = fig.add_subplot(grid[0, 0], projection="3d")
    plot_bragg_peak_3d(ax_peak, intensity, dqx, dqy, dqz)
    ax_peak.set_title("a", loc="left", fontweight="bold")
    axes_q = (dqx, dqy, dqz)
    ax_cut1 = fig.add_subplot(grid[0, 1])
    plot_bragg_cut(
        ax_cut1,
        intensity,
        1,
        axes_q,
        (r"$\Delta q_z$ (nm$^{-1}$)", r"$\Delta q_x$ (nm$^{-1}$)"),
    )
    ax_cut1.set_title("b", loc="left", fontweight="bold")
    ax_cut2 = fig.add_subplot(grid[0, 2])
    image = plot_bragg_cut(
        ax_cut2,
        intensity,
        0,
        axes_q,
        (r"$\Delta q_z$ (nm$^{-1}$)", r"$\Delta q_y$ (nm$^{-1}$)"),
    )
    ax_cut2.set_title("c", loc="left", fontweight="bold")
    bar = fig.colorbar(
        image,
        ax=[ax_cut1, ax_cut2],
        orientation="horizontal",
        shrink=0.7,
        pad=0.2,
        aspect=30,
    )
    bar.set_label(r"log$_{10}$ intensity (counts)", fontsize=6)
    bar.ax.tick_params(labelsize=5)
    ax_object = fig.add_subplot(grid[0, 3], projection="3d")
    mappable = plot_particle_3d(ax_object)
    ax_object.set_title("d", loc="left", fontweight="bold")
    bar = fig.colorbar(
        mappable,
        ax=ax_object,
        orientation="horizontal",
        shrink=0.6,
        pad=0.02,
        aspect=20,
    )
    bar.set_label("heterogeneous strain (%)", fontsize=6)
    bar.ax.tick_params(labelsize=5)
    ax_scheme = fig.add_subplot(grid[1, :])
    draw_schematic(ax_scheme)
    ax_scheme.set_title("e", loc="left", fontweight="bold")
    save(fig, "fig1_schematic")
    return fig


# ------------------------------------------------------------------
# Bragg ptychography (Fig. 4) and deployment to users (Fig. 5)
# ------------------------------------------------------------------
PTYCHO_DATA = os.path.join(DATA, "ptycho")


def extract_ptycho_data(toolkit=None):
    """Write the small tables and slices behind Fig. 4 to ``data/ptycho``.

    Heavy (loads four 3D reconstructions, about 5 GB): run on a CPU node.
    Reads the agent's tables and reconstructions of the commissioning
    experiment (paths in ``data_paths.json``, key ``ptycho``) with the
    toolkit's ``ptycho`` module, and writes:
    ``overlap.csv`` (real overlap along the beam, scan command and
    Fourier-shell correlation against the reference dataset, one row per
    dataset of the first crystal at the shortest exposure),
    ``strategies.csv`` (sparse samplings by subsampling the measured frames: fraction of frames and
    correlation against an independent dataset of the same crystal) and
    ``slices.npz`` (central amplitude slices of four reconstructions).

    Parameters
    ----------
    toolkit : str or None
        Folder of the toolkit that holds the ``ptycho`` module; None reads
        it from the key ``toolkit`` of ``data_paths.json`` (local).

    Returns
    -------
    None
    """
    import sys

    sys.path.insert(0, toolkit or CONFIG["toolkit"])
    from ptycho import compare
    from ptycho import figures as ptycho_figures

    config = CONFIG["ptycho"]
    os.makedirs(PTYCHO_DATA, exist_ok=True)
    fwhm_h, fwhm_v = (value * 1e-9 for value in config["probe_fwhm_nm"])
    acquisition = ptycho_figures.acquisition_table(
        config["inventory"], fwhm_h, fwhm_v, config["bragg_angle_deg"]
    )
    metrics = ptycho_figures.metrics_table(
        config["summary"], config["comparison"], acquisition
    )
    crystal = [
        name
        for name in config["crystal1"]
        if name in metrics.index
        and name != config["reference"]
        and metrics.loc[name, "exposure_s"] < 0.05
    ]
    overlap = metrics.loc[
        crystal, ["kind", "overlap_pix", "fsc_band", "dice"]
    ].copy()
    overlap["failed_for_other_reason"] = (
        overlap.index == config["failed_dataset"]
    )
    overlap = overlap.reset_index(drop=True)
    overlap.to_csv(os.path.join(PTYCHO_DATA, "overlap.csv"), index=False)

    strategies = pd.read_csv(config["strategies"])
    keep = strategies["run"].str.match(r"s_(uni|mix)_\dx\d$|s_full$")
    strategies = strategies.loc[
        keep, ["run", "frame_fraction", "fsc_band_P19", "dice_P19"]
    ]
    strategies = strategies.rename(
        columns={"fsc_band_P19": "fsc_band", "dice_P19": "dice"}
    )
    strategies.to_csv(os.path.join(PTYCHO_DATA, "strategies.csv"), index=False)

    slices = {}
    for run, label in config["gallery_runs"]:
        result = compare.load_run(
            os.path.join(config["strategy_dataset"], run)
        )
        mask, _ = compare.crystal_mask(result["obj"])
        planes = ptycho_figures.central_slices(
            result["obj"], result["voxel"], mask, size=0.8e-6
        )
        peak = np.abs(result["obj"])[mask].max()
        for cut in (0, 2):
            amplitude, _, extent = planes[cut]
            slices[f"{run}_cut{cut}"] = amplitude / peak
            slices[f"{run}_cut{cut}_extent"] = np.asarray(extent)
        slices[f"{run}_label"] = np.asarray(label)
    np.savez_compressed(os.path.join(PTYCHO_DATA, "slices.npz"), **slices)


def figure_ptycho():
    """Fig. 4: acquisition choices for Bragg ptychography from data.

    a, central amplitude slices of one crystal reconstructed from all
    frames and from subsets of its measured frames (uniform and rolled grids)
    of the same dataset; b, quality against the real overlap along the
    beam for the two scan commands; c, quality against the fraction of
    frames kept, uniform against rolled sampling. Reads only the files
    written by :func:`extract_ptycho_data`.

    Returns
    -------
    matplotlib.figure.Figure
        The figure, also saved in this folder.
    """
    slices = np.load(os.path.join(PTYCHO_DATA, "slices.npz"))
    overlap = pd.read_csv(os.path.join(PTYCHO_DATA, "overlap.csv"))
    strategies = pd.read_csv(os.path.join(PTYCHO_DATA, "strategies.csv"))
    runs = [run for run, _ in CONFIG["ptycho"]["gallery_runs"]]

    fig = plt.figure(figsize=(7.2, 6.4))
    grid = fig.add_gridspec(2, 1, height_ratios=(1.75, 1.0), hspace=0.22)
    top = grid[0].subgridspec(2, len(runs), wspace=0.04, hspace=0.04)
    bottom = grid[1].subgridspec(1, 2, wspace=0.32)

    for column, run in enumerate(runs):
        for row, cut in enumerate((0, 2)):
            ax = fig.add_subplot(top[row, column])
            ax.imshow(
                slices[f"{run}_cut{cut}"],
                origin="lower",
                extent=slices[f"{run}_cut{cut}_extent"],
                cmap="viridis",
                vmin=0,
                vmax=1,
            )
            ax.set_xticks([])
            ax.set_yticks([])
            for spine in ax.spines.values():
                spine.set_visible(False)
            if row == 0:
                ax.set_title(str(slices[f"{run}_label"]), fontsize=7)
                if column == 0:
                    ax.set_title("a", loc="left", fontweight="bold")
            if row == 1 and column == 0:
                ax.plot([80, 280], [60, 60], color="white", lw=1.5)
                ax.text(
                    180, 95, "200 nm", color="white", ha="center", fontsize=6
                )

    ax = fig.add_subplot(bottom[0])
    for kind, marker, label in (
        ("amesh", "o", "standard step scan"),
        ("step_mesh", "s", "low-overhead step scan"),
    ):
        group = overlap[
            (overlap["kind"] == kind) & ~overlap["failed_for_other_reason"]
        ]
        ax.plot(
            group["overlap_pix"] * 100,
            group["fsc_band"],
            marker,
            ms=4,
            label=label,
        )
    failed = overlap[overlap["failed_for_other_reason"]]
    ax.plot(
        failed["overlap_pix"] * 100,
        failed["fsc_band"],
        "o",
        ms=4,
        mfc="none",
        mec="0.5",
    )
    ax.set_xlabel("real overlap along the beam (%)")
    ax.set_ylabel("FSC with the reference dataset")
    ax.legend(fontsize=6, frameon=False, loc="lower right")
    ax.set_title("b", loc="left", fontweight="bold")

    ax = fig.add_subplot(bottom[1])
    for prefix, marker, label in (
        ("s_uni_", "o", "uniform coarser grid"),
        ("s_mix_", "s", "rolled grid"),
    ):
        rows = strategies[strategies["run"].str.startswith(prefix)]
        rows = rows.sort_values("frame_fraction")
        ax.plot(
            rows["frame_fraction"],
            rows["fsc_band"],
            marker=marker,
            ms=4,
            lw=0.8,
            label=label,
        )
    full = strategies.loc[strategies["run"] == "s_full", "fsc_band"]
    ax.axhline(
        float(full.iloc[0]), color="0.4", ls="--", lw=0.7, label="all frames"
    )
    ax.set_xscale("log")
    ax.set_xticks([1 / 16, 1 / 8, 1 / 4, 1 / 2])
    ax.set_xticklabels(["1/16", "1/8", "1/4", "1/2"])
    ax.minorticks_off()
    ax.set_xlabel("fraction of frames kept (dose and time)")
    ax.set_ylabel("FSC with an independent dataset")
    ax.legend(fontsize=6, frameon=False, loc="lower right")
    ax.set_title("c", loc="left", fontweight="bold")
    save(fig, "fig4_ptycho")
    return fig


def figure_deployment():
    """Fig. 5: how the skills reach users and how their corrections return.

    Left, the maintained toolkit (master skills, experiment template,
    shared code) and its read-only release; centre, one experiment with a
    sandbox per user (own folders, own copy of the skills, parameter
    notebook, feedback file, logbook and results; reads raw data, submits
    cluster jobs); right, the review after the beamtime that folds
    general lessons back into the master skills. Drawn by hand: no data
    are read.

    Returns
    -------
    matplotlib.figure.Figure
        The figure, also saved in this folder.
    """
    from matplotlib.patches import FancyBboxPatch

    fig, ax = plt.subplots(figsize=(7.2, 3.9))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 60)
    ax.axis("off")
    skill_colour = "#fde0c5"
    code_colour = "#dbe9f6"
    user_colour = "#e2f0d9"
    review_colour = "#eeeeee"
    italic = {"fontsize": 5.4, "style": "italic", "ha": "center"}

    # Toolkit kept by the beamline staff
    ax.text(
        14,
        59,
        "beamline toolkit (version control)",
        ha="center",
        va="top",
        fontsize=6.8,
        fontweight="bold",
    )
    box(
        ax,
        2,
        45,
        24,
        7,
        "master skills\n(BCDI, ptychography, SXDM,\nDFXM, pilot)",
        skill_colour,
        size=5.6,
    )
    box(
        ax,
        2,
        33,
        24,
        7,
        "experiment template:\ninstructions, parameter notebook",
        code_colour,
        size=5.6,
    )
    box(
        ax,
        2,
        21,
        24,
        7,
        "shared code + community packages\n(regression test per detector)",
        code_colour,
        size=5.6,
    )
    box(
        ax,
        2,
        4,
        24,
        8,
        "read-only release\n+ environment module",
        code_colour,
        size=5.8,
    )
    arrow(ax, (14, 20.4), (14, 12.6))
    ax.text(19.5, 16, "released", **italic)

    # One experiment, one sandbox per user
    ax.text(
        55,
        59,
        "one experiment: a sandbox per user",
        ha="center",
        va="top",
        fontsize=6.8,
        fontweight="bold",
    )
    ax.add_patch(
        FancyBboxPatch(
            (37.5, 14.5),
            44,
            41,
            boxstyle="round,pad=0.4,rounding_size=2",
            fc="#f4f4f4",
            ec="0.55",
            lw=0.6,
            ls="--",
            zorder=0.2,
        )
    )
    ax.add_patch(
        FancyBboxPatch(
            (35, 12),
            44,
            41,
            boxstyle="round,pad=0.4,rounding_size=2",
            fc="white",
            ec="0.3",
            lw=0.7,
            ls="--",
            zorder=0.5,
        )
    )
    ax.text(81, 54.3, "user B", fontsize=5.4, color="0.4", ha="right")
    ax.text(
        37,
        51.6,
        "user A: own agent in a sandbox, writes only here",
        fontsize=5.6,
        style="italic",
        ha="left",
        va="top",
    )
    box(
        ax,
        38,
        38,
        18,
        8,
        "own copy of\nthe skills\n(may improve it)",
        skill_colour,
        size=5.4,
    )
    box(
        ax,
        59,
        38,
        18,
        8,
        "instructions,\nparameter notebook\n(source version)",
        user_colour,
        size=5.4,
    )
    box(
        ax,
        38,
        25,
        18,
        8,
        "feedback file:\ncorrections\nof the user",
        user_colour,
        size=5.4,
    )
    box(
        ax,
        59,
        25,
        18,
        8,
        "logbook, notebooks\nand results\n(code version)",
        user_colour,
        size=5.4,
    )
    ax.text(
        57,
        17.5,
        "reads raw data   |   submits cluster jobs   |   "
        "prepares\nbeamline commands, run by the scientist",
        fontsize=5.1,
        ha="center",
        va="center",
        color="0.25",
    )
    arrow(ax, (26.6, 8), (34.4, 14))
    ax.text(
        37,
        8.2,
        "one command sets up the user's folders and starts the agent",
        fontsize=5.4,
        style="italic",
        ha="left",
    )

    # Review after the beamtime
    ax.text(
        91,
        59,
        "after the beamtime",
        ha="center",
        va="top",
        fontsize=6.8,
        fontweight="bold",
    )
    box(
        ax,
        85,
        30,
        13.5,
        12,
        "collect every\nuser's feedback\nand skill "
        "changes\nagainst their\nrelease",
        review_colour,
        size=5.3,
    )
    box(
        ax,
        85,
        10,
        13.5,
        12,
        "review on a branch:\ngeneral rules\nto "
        "master skills;\nvalues stay in\nthe experiment",
        review_colour,
        size=5.3,
    )
    arrow(ax, (82.2, 36), (84.2, 36))
    arrow(ax, (91.2, 29.4), (91.2, 22.6))
    ax.plot(
        [91.2, 91.2, 0.6, 0.6], [9.4, 1.0, 1.0, 48.5], color="0.25", lw=0.6
    )
    arrow(ax, (0.6, 48.5), (1.5, 48.5))
    ax.text(
        55,
        2.0,
        "merged by the maintainer: the next release starts "
        "from the improved skills",
        **italic,
    )
    save(fig, "fig5_deployment")
    return fig
