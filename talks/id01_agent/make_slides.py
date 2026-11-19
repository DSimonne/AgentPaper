"""Talk: an AI agent in the ID01 analysis loop (BCDI, Bragg ptychography, SXDM).

For the ID01 scientific staff and ESRF Data Science. 16:9 .pptx.
usage: /gpfs/easy/data/id01/inhouse/david/rnice.cdiutils/bin/python3 make_slides.py
Run make_figures.py first. Numbers and their sources: NUMBERS.md.
"""

import os

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")

# palette: deep navy (beamline hutch) dominates, amber (the X-ray beam) accents
NAVY = RGBColor(0x14, 0x21, 0x3D)
AMBER = RGBColor(0xE0, 0x8A, 0x1E)
INK = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x6B, 0x72, 0x80)
TINT = RGBColor(0xEE, 0xF1, 0xF6)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
SOFT = RGBColor(0xC9, 0xD3, 0xE3)
FONT = "Arial"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SLIDE_NUMBER = [0]


def text(slide, x, y, w, h, lines, size=18, color=INK, bold=False, anchor=MSO_ANCHOR.TOP, space=6):
    """Text box; lines is a string or a list of str / (text, size, color, bold)."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    if isinstance(lines, str):
        lines = [lines]
    for i, line in enumerate(lines):
        if isinstance(line, str):
            line = (line, size, color, bold)
        words, line_size, line_color, line_bold = line
        paragraph = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        paragraph.space_after = Pt(space)
        run = paragraph.add_run()
        run.text = words
        run.font.size = Pt(line_size)
        run.font.color.rgb = line_color
        run.font.bold = line_bold
        run.font.name = FONT
    return box


def rect(slide, x, y, w, h, fill, rounded=True):
    """Filled shape without outline."""
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        shape.adjustments[0] = 0.06
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()
    shape.shadow.inherit = False
    return shape


def content(title, notes, kicker=None):
    """Light content slide: title, optional kicker line, page number."""
    slide = prs.slides.add_slide(BLANK)
    SLIDE_NUMBER[0] += 1
    text(slide, 0.6, 0.38, 12.1, 0.8, title, size=32, color=NAVY, bold=True)
    if kicker:
        text(slide, 0.6, 1.15, 12.1, 0.5, kicker, size=18, color=MUTED)
    text(slide, 12.2, 6.95, 0.6, 0.35, str(SLIDE_NUMBER[0]), size=11, color=MUTED)
    slide.notes_slide.notes_text_frame.text = notes
    return slide


def dark(notes):
    """Dark slide (title and closing)."""
    slide = prs.slides.add_slide(BLANK)
    SLIDE_NUMBER[0] += 1
    rect(slide, 0, 0, 13.333, 7.5, NAVY, rounded=False)
    slide.notes_slide.notes_text_frame.text = notes
    return slide


def stat(slide, x, y, w, h, number, label):
    """Big number on a tinted card."""
    rect(slide, x, y, w, h, TINT)
    text(slide, x + 0.25, y + 0.2, w - 0.5, 0.9, number, size=40, color=AMBER, bold=True)
    text(slide, x + 0.25, y + 1.1, w - 0.5, h - 1.2, label, size=16, color=INK)


def table(slide, x, y, rows, widths, size=16, row_height=0.5):
    """Table with a navy header and tinted alternate rows."""
    shape = slide.shapes.add_table(
        len(rows),
        len(rows[0]),
        Inches(x),
        Inches(y),
        Inches(sum(widths)),
        Inches(row_height * len(rows)),
    )
    grid = shape.table
    for j, width in enumerate(widths):
        grid.columns[j].width = Inches(width)
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            cell = grid.cell(i, j)
            cell.text = value
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY if i == 0 else (TINT if i % 2 == 0 else WHITE)
            cell.margin_left = Inches(0.12)
            cell.margin_top = Inches(0.06)
            cell.margin_bottom = Inches(0.06)
            for paragraph in cell.text_frame.paragraphs:
                for run in paragraph.runs:
                    run.font.size = Pt(size)
                    run.font.name = FONT
                    run.font.bold = i == 0
                    run.font.color.rgb = WHITE if i == 0 else INK
    return shape


def picture(slide, name, x, y, w=None, h=None):
    """Figure from figures/, sized by width or height."""
    size = {}
    if w:
        size["width"] = Inches(w)
    if h:
        size["height"] = Inches(h)
    return slide.shapes.add_picture(os.path.join(FIG, name), Inches(x), Inches(y), **size)


def points(slide, x, y, w, h, items, size=18):
    """Short statements, each with an amber marker."""
    for k, item in enumerate(items):
        top = y + k * h
        rect(slide, x, top + 0.12, 0.16, 0.16, AMBER)
        text(slide, x + 0.35, top, w - 0.35, h, item, size=size)


# 1 title -----------------------------------------------------------------
slide = dark(
    "Work with an AI coding agent at ID01: a BCDI campaign measured against the expert, tests "
    "on data nobody had analysed, one shared layout for BCDI, Bragg ptychography and SXDM, and what it would "
    "need to become a service. Everything shown was checked against logs, git and the data."
)
text(slide, 0.9, 1.5, 11.5, 0.6, "ID01  |  20 November 2026", size=18, color=AMBER, bold=True)
text(slide, 0.9, 2.1, 11.5, 1.6, "An AI agent in the ID01 analysis loop", size=42, color=WHITE, bold=True)
text(
    slide,
    0.9,
    3.2,
    11.5,
    1.0,
    "What it did on BCDI, Bragg ptychography and SXDM, how we checked it, and what it costs",
    size=24,
    color=SOFT,
)
text(
    slide,
    0.9,
    5.3,
    11.5,
    1.2,
    [
        ("David Simonne, ID01", 20, WHITE, True),
        ("with Claude Code (Anthropic) as a supervised co-worker", 16, SOFT, False),
    ],
)

# 2 the question and the threads -------------------------------------------
slide = content(
    "Can a supervised agent do real beamline analysis?",
    "Not a demo: real data, real packages (PyNX, cdiutils, xrayutilities, the ID01 SXDM stack), the scientist "
    "reviewing at fixed points. Four threads, in the order they happened. The BCDI campaign is written up as a "
    "paper (in preparation, with S. Leake).",
    kicker="real data, the beamline's own packages, a scientist reviewing at fixed points",
)
threads = [
    ("BCDI campaign", "18 days, 43 scans, three particles", "compared with the expert, scan by scan"),
    ("Held-out tests", "two datasets from another beamline", "no expert results available"),
    ("Bragg ptychography", "2025 commissioning data", "acquisition and reconstruction rules"),
    ("SXDM", "one day, then a live beamtime", "three code routes into one package"),
]
for k, (name, what, how) in enumerate(threads):
    x = 0.6 + k * 3.07
    rect(slide, x, 1.95, 2.85, 2.45, TINT)
    text(slide, x + 0.22, 2.1, 2.45, 0.9, name, size=21, color=NAVY, bold=True)
    text(slide, x + 0.22, 3.0, 2.45, 1.9, [(what, 17, INK, False), (how, 16, MUTED, False)])
text(
    slide,
    0.6,
    4.8,
    12.1,
    1.2,
    "Plus a beamtime pilot (alignment commands written and tested on a mock session, run by the scientist) "
    "and a twice-weekly literature watch.",
    size=18,
    color=MUTED,
)

# 3 BCDI result -------------------------------------------------------------
slide = content(
    "BCDI: the agent agrees with the expert",
    "43 scans of a twinned, a moderately strained and a strongly strained particle, phased from raw frames with "
    "PyNX and post-processed with cdiutils. The expert's results were never used as input, only for comparison "
    "afterwards. The figure shows central slices of the heterogeneous strain, expert on top, agent below, one "
    "scan per particle (paper, Supp. Fig. 1). Medians over the 40 comparable scans; the agreement holds on the "
    "most asymmetric peaks (Dice 0.89 and 0.91). It also caught a detector-distance error in the expert's "
    "analysis. Not blind: the expert's results were the feedback while the methods were developed.",
    kicker="43 scans, three particles, from raw frames; top: expert, bottom: agent",
)
stats = [
    ("0.97", "median support overlap (Dice)"),
    ("0.96", "median strain correlation"),
    ("1.03", "median rms-strain ratio"),
]
for k, (number, label) in enumerate(stats):
    rect(slide, 0.6, 1.85 + k * 1.35, 3.3, 1.2, TINT)
    text(slide, 0.8, 1.9 + k * 1.35, 3.0, 0.7, number, size=32, color=AMBER, bold=True)
    text(slide, 0.8, 2.55 + k * 1.35, 3.0, 0.5, label, size=15)
text(
    slide,
    0.6,
    5.95,
    3.4,
    0.9,
    "caught a detector-distance error in the expert's analysis",
    size=15,
    color=MUTED,
)
picture(slide, "bcdi_strain_slices.png", 4.3, 1.75, h=5.2)

# 4 apprenticeship --------------------------------------------------------
slide = content(
    "The expertise was taught, not written in advance",
    "The first lessons were about conduct: it seeded phasing with the expert's supports, filled the shared GPU "
    "partition and ran analyses on the login node within hours. Each was corrected once, logged with its reason, "
    "and not repeated. The physics decisions came from the expert; without them the agent would have reported "
    "well-scoring objects four times too small.",
    kicker="each correction → a logged rule, tested on the data → condensed into skills",
)
rect(slide, 0.6, 1.85, 5.9, 3.9, TINT)
text(
    slide,
    0.85,
    2.0,
    5.4,
    4.4,
    [
        ("Conduct, corrected once each", 21, NAVY, True),
        ("seeded phasing with the expert's supports", 17, INK, False),
        ("filled the shared GPU partition", 17, INK, False),
        ("ran analyses on the login node", 17, INK, False),
        ("", 8, INK, False),
        ("First-evening rule", 21, NAVY, True),
        (
            "expert results may inspire, never enter the workflow: it is meant for data nobody has analysed",
            17,
            INK,
            False,
        ),
    ],
)
rect(slide, 6.8, 1.85, 5.9, 3.9, TINT)
text(
    slide,
    7.05,
    2.0,
    5.4,
    4.4,
    [
        ("Physics, from the expert", 21, NAVY, True),
        ("the analysis must be independent", 17, INK, False),
        ("a twin gap is physical: never bridge it", 17, INK, False),
        ("faceted particles have convex supports", 17, INK, False),
        ("", 8, INK, False),
        ("Without these", 21, AMBER, True),
        ("well-scoring objects four times too small", 17, INK, False),
    ],
)

# 5 held-out ----------------------------------------------------------------
slide = content(
    "Held-out test: data nobody had analysed",
    "Day 20: one message, data from another synchrotron beamline (other diffractometer, detector and file "
    "format), no expert results. The agent wrote the loader and calibration, phased every scan and delivered a "
    "deck. Four short review rounds raised the validated scans from 9 to 14. Day 21: a second dataset alone "
    "overnight; it found three scans attributed to the wrong crystal. Not yet compared with the expert.",
    kicker="another beamline, another diffractometer, detector and file format, no expert results",
)
table(
    slide,
    0.6,
    1.85,
    [
        ["", "Dataset 1", "Dataset 2"],
        ["Scans", "25 (three particles)", "72 (five particles)"],
        ["Wall time", "3 h to a first deck", "about 19 h overnight"],
        ["GPU time", "9 GPU-hours (177 jobs)", "20 GPU-hours"],
        ["Validated", "9 → 14 after 4 review rounds", "16 of 70"],
    ],
    [2.6, 4.0, 3.6],
    size=18,
    row_height=0.62,
)
text(
    slide,
    0.6,
    5.3,
    12.1,
    1.3,
    [
        (
            "For scale: the expert phased three scans of dataset 1 during the beamtime, 8 to 14 min each.",
            18,
            INK,
            False,
        ),
        (
            "The review remarks (upside-down slices, moving particles, bridged twins) each became a check on every scan.",
            17,
            MUTED,
            False,
        ),
    ],
)

# 6 Bragg ptychography ----------------------------------------------------------
slide = content(
    "Bragg ptychography: what the commissioning data say",
    "2025 commissioning data re-analysed with PyNX (probe) and braggptycho (3D Bragg ptychography). Left: the "
    "probe reconstructed from a Siemens-star scan, its width along the propagation; the focus sits 340 um from "
    "the star. Right: one crystal at increasing real overlap along the beam (label in the logbook / real): "
    "below about 48 % the reconstruction shows stripes, holes and cut sides; above, quality plateaus "
    "(FSC 0.66-0.79 against the reference, Dice >= 0.97). The step_mesh labels were wrong because it counts "
    "points, not intervals. These rules are in the bp-acquisition and bp-reconstruction skills.",
    kicker="probe from a Siemens star (PyNX)  ·  one crystal at increasing real overlap (braggptycho)",
)
picture(slide, "bp_probe_caustic.png", 0.6, 1.8, w=4.6)
picture(slide, "bp_overlap_series.png", 5.5, 1.8, w=7.2)
points(
    slide,
    0.6,
    5.0,
    4.7,
    0.62,
    [
        "probe 170 × 163 nm, focus 340 µm from the star",
        "quality plateaus above ~48 % real overlap",
        "logbook overlap labels wrong for step_mesh (40 % → 7 %)",
    ],
    size=15,
)
text(
    slide,
    5.5,
    5.45,
    7.2,
    1.2,
    "titles: scan, overlap written in the logbook / real overlap along the beam",
    size=14,
    color=MUTED,
)

# 7 organisation -----------------------------------------------------------------
slide = content(
    "How the work is organised",
    "Three levels. Every session reads the scientist's instruction file (rules of conduct: where to write, no "
    "beamline control, cluster etiquette, citation standard) and memory files (facts and state of each project). "
    "Each experiment has its own instruction file with every parameter, plus a logbook and recipe; results "
    "record the code version. Code lives once, in a shared repository that matures into the community packages. "
    "Skills are copied into each experiment so users' sessions have them; what users change is compared at the "
    "end and folded back.",
    kicker="every session · one experiment · shared code",
)
picture(slide, "record_hierarchy.png", 0.6, 1.75, h=4.4)
points(
    slide,
    9.3,
    1.9,
    3.5,
    1.05,
    [
        "rules in one file, read by every session",
        "parameters in the experiment, never in the code",
        "code in one copy, with a regression test per detector",
        "skills copied out, lessons folded back",
    ],
    size=16,
)
text(
    slide,
    0.6,
    6.3,
    12.1,
    0.6,
    "Same layout for BCDI, Bragg ptychography and SXDM: what one beamtime teaches reaches the next.",
    size=17,
    color=MUTED,
)

# 8 repository ---------------------------------------------------------------------
slide = content(
    "The shared repository",
    "ClaudeID01 (private GitHub repository) is the transition area: every Python file not yet in a package, in "
    "one copy shared by all experiments, organised by technique. Notebooks stay in the experiment folders and "
    "import from it. When a module is stable it moves into the right package (cdiutils, sxdm, braggptycho) on a "
    "branch and is deleted here. The docs (Sphinx) explain all of this to users.",
    kicker="one copy of the code for all experiments; stable modules move into the packages",
)
tree = [
    ("ClaudeID01/", 16, NAVY, True),
    ("  experiment.py        reads the experiment's CLAUDE.md", 14, INK, False),
    ("  experiment_template/ CLAUDE.md for a new experiment", 14, INK, False),
    ("  skills/              16 master skills", 14, INK, False),
    ("  bcdi/                BCDI steps, PyNX job templates", 14, INK, False),
    ("  ptycho/              probe, reconstruct, compare", 14, INK, False),
    ("  sxdm_campaign/       SXDM steps, 9 notebook templates", 14, INK, False),
    ("  pilot/               maps, alignment, BLISS helpers", 14, INK, False),
    ("  tests/regression.py  one stored scan per detector", 14, INK, False),
    ("  docs/                Sphinx documentation for users", 14, INK, False),
]
rect(slide, 0.6, 1.85, 8.3, 3.6, TINT)
box = text(slide, 0.85, 2.0, 7.9, 4.4, tree, space=4)
for paragraph in box.text_frame.paragraphs:
    for run in paragraph.runs:
        run.font.name = "Courier New"
text(
    slide,
    9.3,
    1.85,
    3.4,
    4.6,
    [
        ("Rules", 20, NAVY, True),
        ("one branch per change, tested, merged into the development branch", 16, INK, False),
        ("push only to forks; the scientist opens merge requests", 16, INK, False),
        ("ruff on every file, notebooks included", 16, INK, False),
        ("docs updated in the same commit", 16, INK, False),
    ],
    space=10,
)

# 9 what a skill is ------------------------------------------------------------------
slide = content(
    "What a skill is",
    "A skill is a Markdown file with a short description. The agent sees only the descriptions; when a task "
    "matches one, it reads the whole file. Each skill has the steps with the command or notebook for each, what "
    "the user reviews at each step, and the rules that came from real data, each with its reason. Here, an "
    "excerpt of the SXDM one-reflection skill.",
    kicker="a Markdown file: description (always visible) + procedure (read when the task matches)",
)
excerpt = [
    ("name: sxdm-5d-reflection", 14, AMBER, True),
    ("description: Analysis of one reflection of a 5D-SXDM series ...", 14, AMBER, False),
    ("", 6, INK, False),
    ("## Steps and review points", 15, NAVY, True),
    ("1 Inventory   ...reflection <name> inventory", 13, INK, False),
    ("2 Counter     candidate fluorescence counters", 13, INK, False),
    ("3 Drift       shifts against scan, residuals", 13, INK, False),
    ("4 Peak        summed frames, grown 3D peak", 13, INK, False),
    ("5 q map       |q|, strain, tilt; valid area", 13, INK, False),
    ("", 6, INK, False),
    ("## Rules that came from real data", 15, NAVY, True),
    ("- The fluorescence scans may map another", 13, INK, False),
    ("  area than the diffraction scans ...", 13, INK, False),
]
rect(slide, 0.6, 1.85, 6.4, 4.1, TINT)
box = text(slide, 0.85, 2.0, 6.0, 4.7, excerpt, space=2)
for paragraph in box.text_frame.paragraphs:
    for run in paragraph.runs:
        run.font.name = "Courier New"
text(
    slide,
    7.4,
    1.85,
    5.3,
    4.9,
    [
        ("Description", 19, NAVY, True),
        ("always in context: decides when the skill is used", 16, INK, False),
        ("Steps and review points", 19, NAVY, True),
        ("the command or notebook, and what the scientist checks", 16, INK, False),
        ("Rules from real data", 19, NAVY, True),
        ("each traceable to a correction or a failure", 16, INK, False),
        ("Plain text", 19, NAVY, True),
        ("readable and editable by any user; version-controlled", 16, INK, False),
    ],
    space=6,
)

# 10 skills in the loop --------------------------------------------------------------
slide = content(
    "Skills wrap the community codes",
    "From the paper (Fig. 1e): the community codes are wrapped by skills, read when the task matches; the agent "
    "loop runs on the cluster; the expert reviews notebooks; corrections become rules in memory, the recipe and "
    "the logbook, condensed into skills afterwards. Skills alone are not new; what is new here is how they were "
    "obtained, every rule traceable to a correction and a test on data.",
    kicker="community code → skills read on demand → agent loop → expert review → rules → skills",
)
picture(slide, "bcdi_loop.png", 0.6, 1.8, w=8.2)
table(
    slide,
    9.1,
    1.85,
    [
        ["Technique", "Skills"],
        ["BCDI", "5 + pilot"],
        ["Bragg ptycho", "4"],
        ["SXDM", "6"],
    ],
    [2.2, 1.4],
    size=17,
    row_height=0.6,
)
text(
    slide,
    9.1,
    4.6,
    3.6,
    2.0,
    "Written from the logged rules after each campaign; a master skill per technique says which step comes next.",
    size=15,
    color=MUTED,
)

# 11 SXDM ------------------------------------------------------------------------
slide = content(
    "SXDM: three code routes into one package",
    "Three routes coexisted for the same data, the most used being 4,600 lines of helper scripts copied into "
    "user folders, with a strain sign opposite to the literature definition (Chahine et al., J. Appl. Cryst. 47, "
    "762 (2014), eqs 2-3, p. 767). In one day: merged into the sxdm package with tests, validated against the "
    "beamline analysis of a user 5D dataset, both repositories pushed.",
    kicker="helper scripts copied into user folders → tested package, notebooks per process, skills",
)
tiles = [
    ("28", "commits in 2 repositories, pushed after checks"),
    ("40 → 60", "tests in the sxdm package, on real example files"),
    ("0.92–0.97", "strain-map correlation with the beamline's 5D analysis"),
]
for k, (number, label) in enumerate(tiles):
    stat(slide, 0.6 + k * 4.1, 1.85, 3.85, 2.1, number, label)
points(
    slide,
    0.6,
    4.35,
    12.1,
    0.62,
    [
        "Strain sign fixed to the literature definition, |q_ref|/|q| − 1 (Chahine et al. 2014, eq. 2)",
        "Drift applied while reading: no shifted copy of the frames on disk",
        "Real data broke the naive methods: the brightest detector region was not the peak; box centre of mass biased by 0.05–0.25°",
    ],
    size=18,
)

# 12 live --------------------------------------------------------------------------
slide = content(
    "Used live during an in-house beamtime",
    "Nine notebooks, one per process, whose defaults follow the newest finished data. The mosaic draws four tiles "
    "at their measured hexapod and piezo positions. In the focus series the image moves sideways as the zone "
    "plate moves along the beam, so the optics axis is tilted from the beam; with 1 um map steps the focus "
    "itself is not resolved, which sets the next measurement. Live data also taught: aborted scans, scans still "
    "being written, detector counters removed mid-dataset.",
    kicker="inspect · mosaic · detector ROIs · rocking series · RSM · focus · 5D · tensor · planning",
)
picture(slide, "mosaic.png", 0.6, 1.8, h=4.9)
picture(slide, "caustic_shift.png", 6.6, 1.8, h=4.15)
text(
    slide,
    6.6,
    6.2,
    6.1,
    0.8,
    "Focus series: the image moves 0.3–0.4 µm per 100 motor units: the optics axis is tilted from the beam",
    size=16,
)

# 13 SXDM detector features -------------------------------------------------------------
slide = content(
    "SXDM: what is on the detector, and where",
    "Live-beamtime tools. Left: four detector regions read in one pass, coloured by the dominant one at each "
    "point. Middle: NMF of the region maps. Right: a reciprocal-space map from a rocking scan, with cuts. Here "
    "the four regions share the map (22 to 30 % each) with no clear domains, and the NMF components look like "
    "noise: the tools say so rather than inventing a phase map. The skill sxdm-detector-rois carries this check.",
    kicker="detector-region maps · NMF · reciprocal-space map, all from the live data",
)
picture(slide, "sxdm_roi.png", 0.6, 1.8, h=4.1)
picture(slide, "sxdm_rsm.png", 5.6, 1.8, w=7.1)
picture(slide, "sxdm_nmf.png", 5.6, 4.3, w=7.1)
text(
    slide,
    0.6,
    6.0,
    4.8,
    0.9,
    "Four regions, 22-30 % of the map each, no clear domains: reported as such, not as a phase map",
    size=15,
)

# 14 errors -----------------------------------------------------------------------
slide = content(
    "Where the agent was wrong",
    "The agent makes plausible mistakes. The scientist caught the design and judgement errors; tests and checks on "
    "real data caught the silent ones. So the review points stay with the scientist, and the agent has to show "
    "its checks.",
    kicker="judgement errors: the scientist  ·  silent errors: tests and checks on real data",
)
table(
    slide,
    0.6,
    1.85,
    [
        ["Error", "Caught by", "Now"],
        ["BCDI: phasing seeded with the expert's supports", "scientist", "results used for comparison only"],
        [
            "BCDI: well-scoring objects four times too small",
            "scientist",
            "convex supports for faceted particles",
        ],
        ["SXDM: mosaic tool put into the BCDI particle finder", "scientist", "moved to the SXDM package"],
        [
            "SXDM: author of a code credited under a wrong name",
            "agent, before the push",
            "corrected everywhere",
        ],
        ["SXDM: edge widths stuck at the fit bound read as measurements", "agent", "reported as unresolved"],
    ],
    [6.1, 2.7, 3.3],
    size=16,
    row_height=0.7,
)

# 15 cost and needs ---------------------------------------------------------------
slide = content(
    "What it costs, and what it needs",
    "The volume is the main cost: more code than the expert could read and, after clean-up, about nine times his "
    "volume of results (2.1 TB in total, 1.8 TB of tests on one particle; 0.39 TB for the rest against his 42 GB). "
    "To turn one person's setup into a service: pinned environments with a deployment path, CI on real example "
    "data, a common provenance stamp, data-access rules enforced by tools, and reviewers for upstream merge requests.",
    kicker="for the beamline and for the data-science group",
)
needs = [
    ("Data volume", "about 9× the expert's results after clean-up; code faster than anyone can review"),
    ("Environments", "7 Python environments on one account, 2 to remove; one pinned release per beamtime"),
    ("CI on real data", "a few MB of files per detector, run on every merge request"),
    ("Provenance", "results already record code commits: make the stamp a common standard"),
    ("Data access", "read-only on user data is a written rule today; it should be enforced by tools"),
]
for k, (name, what) in enumerate(needs):
    y = 1.8 + k * 0.98
    rect(slide, 0.6, y, 12.1, 0.85, TINT)
    text(slide, 0.85, y + 0.05, 3.0, 0.75, name, size=19, color=NAVY, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    text(slide, 3.9, y + 0.05, 8.6, 0.75, what, size=17, anchor=MSO_ANCHOR.MIDDLE)

# 16 outlook: MCP and BLISS -----------------------------------------------------------------
slide = content(
    "Outlook: MCP and BLISS",
    "Today the agent reads the HDF5 files BLISS writes and prepares BLISS commands as tested functions; the "
    "scientist runs them; the agent never drives the beamline. MCP (Model Context Protocol) is an open standard "
    "to give AI applications tools and data through a server. A beamline MCP server would make the safety rules "
    "part of the tool instead of the prompt: read-only access first, then proposals that the scientist approves "
    "one by one, with limits and an audit log in the server. Facility services (data catalogue, cluster "
    "queue, packages) could be MCP servers shared by every beamline, which is where the data-science group "
    "comes in. This is a proposal, not something that exists.",
    kicker="potential, not built: the rules move from the prompt into the tool",
)
steps = [
    ("Today", "reads BLISS files; writes BLISS commands as tested functions; the scientist runs them"),
    ("1. Read-only", "an MCP server for scan list, live data, motor positions and the logbook"),
    ("2. Propose", "the agent proposes a macro; BLISS shows it; the scientist approves each action"),
    ("3. Limits", "motor ranges, attenuators and count rates checked in the server; every call logged"),
    ("Facility", "data catalogue, cluster queue and packages as shared MCP servers for all beamlines"),
]
for k, (name, what) in enumerate(steps):
    y = 1.8 + k * 0.98
    rect(slide, 0.6, y, 12.1, 0.85, NAVY if k == 0 else TINT)
    colour = WHITE if k == 0 else NAVY
    text(slide, 0.85, y + 0.05, 2.6, 0.75, name, size=19, color=colour, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    text(
        slide,
        3.5,
        y + 0.05,
        9.0,
        0.75,
        what,
        size=17,
        color=WHITE if k == 0 else INK,
        anchor=MSO_ANCHOR.MIDDLE,
    )


# 17 take-home --------------------------------------------------------------------
slide = dark("Two sentences to remember, then the next steps.")
text(slide, 0.9, 0.9, 11.5, 0.6, "Take-home", size=20, color=AMBER, bold=True)
text(
    slide,
    0.9,
    1.6,
    11.5,
    2.4,
    [
        ("The agent does the plumbing and finds the traps in real data.", 32, WHITE, True),
        ("The scientist chooses the question, reviews, and notices when a result is wrong.", 32, WHITE, True),
    ],
    space=14,
)
text(
    slide,
    0.9,
    4.35,
    11.5,
    2.6,
    [
        ("Next", 20, AMBER, True),
        ("Compare the held-out reconstructions with the expert's; submit the BCDI paper", 20, SOFT, False),
        ("A pinned SXDM release for the next user beamtime; users running the notebooks", 20, SOFT, False),
        ("Merge requests upstream; a reference test on a simulated crystal owned by people", 20, SOFT, False),
    ],
)

out = os.path.join(HERE, "id01_agent_talk.pptx")
prs.save(out)
print(out, len(prs.slides), "slides")
