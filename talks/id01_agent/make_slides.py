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
    "afterwards. Medians over the 40 comparable scans; the agreement holds on the most asymmetric peaks "
    "(Dice 0.89 and 0.91). Not blind: the expert's results were the feedback while methods were developed.",
    kicker="43 scans, three particles, reconstructed from raw frames, compared scan by scan",
)
stats = [
    ("0.97", "median support overlap (Dice), min 0.84"),
    ("0.96", "median strain correlation, min 0.77"),
    ("1.03", "median rms-strain ratio (0.82 to 1.20)"),
]
for k, (number, label) in enumerate(stats):
    stat(slide, 0.6 + k * 4.1, 1.85, 3.85, 2.1, number, label)
points(
    slide,
    0.6,
    4.35,
    12.1,
    0.62,
    [
        "It caught a calibration error in the expert's analysis (detector distance)",
        "Where log-likelihood could not tell right from wrong objects, it wrote its own figures of merit",
        "Not a blind test: the expert's results were the feedback while the methods were developed",
    ],
    size=18,
)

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

# 6 layout --------------------------------------------------------------------
slide = content(
    "One layout for every technique",
    "Experiment-specific values live in one file per experiment; procedures in skills; computations in the "
    "beamline packages with tests; a shared transition area for code not yet in a package. The same layout now "
    "serves BCDI, Bragg ptychography and SXDM, so what one beamtime teaches reaches the next.",
    kicker="experiment folder · shared toolkit · the beamline's packages",
)
picture(slide, "architecture.png", 0.6, 1.8, w=12.1)
points(
    slide,
    0.6,
    5.55,
    12.1,
    0.6,
    [
        "Nothing experiment-specific in the code; every result records the code commits that produced it",
        "Package changes: branch → tests → development branch → merge request upstream, from forks only",
    ],
    size=18,
)

# 7 skills ----------------------------------------------------------------------
slide = content(
    "Skills: the procedures, written down",
    "A skill is a short text the agent reads when the situation matches: when to use it, the steps, what the "
    "scientist reviews, the rules learnt on real data, and the notebook. They were written from the logged rules, "
    "after the campaigns. Experiments get a copy; corrections made there are folded back into the master copy.",
    kicker="when to use · steps · review points · rules learnt on real data · notebook",
)
table(
    slide,
    0.6,
    1.85,
    [
        ["Technique", "Skills", "Written from"],
        ["BCDI", "5 + beamtime pilot", "the 18-day campaign"],
        ["Bragg ptychography", "4", "2025 commissioning data"],
        ["SXDM", "6", "one day of work + live beamtime"],
    ],
    [2.5, 2.1, 3.3],
    size=18,
    row_height=0.65,
)
points(
    slide,
    8.9,
    1.85,
    3.9,
    0.7,
    [
        "a master skill per technique",
        "one skill per process",
        "a copy in every experiment",
        "corrections flow back",
    ],
    size=17,
)
text(
    slide,
    0.6,
    4.9,
    12.1,
    1.4,
    "Skills alone are not new. What is new here is how they were obtained: a supervised apprenticeship, "
    "every rule traceable to a correction and a test on data.",
    size=18,
    color=MUTED,
)

# 8 SXDM ------------------------------------------------------------------------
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

# 9 live --------------------------------------------------------------------------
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

# 10 errors -----------------------------------------------------------------------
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

# 11 cost and needs ---------------------------------------------------------------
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

# 12 take-home --------------------------------------------------------------------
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
