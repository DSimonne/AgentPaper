---
name: dfxm-workflow
description: Master skill for dark-field X-ray microscopy (DFXM, ID03 and similar) - how BLISS DFXM data are organised (mosaicity, strain and layer series), which process skill to use, darfix pitfalls, review points and common rules. Use at the start of any DFXM analysis, when someone brings darfix outputs or ewoks/.ows workflows, or when comparing a sample across conditions (charging, annealing, loading).
---

# DFXM analysis

| Process | Skill | Code |
|---|---|---|
| per-pixel moments (COM, FWHM, skewness, kurtosis) of mosaicity or strain series, grain statistics, condition series | `dfxm-moments` | `dfxm.moments.DFXMSeries`, `dfxm.grain`, `dfxm.report` |
| strain from 2theta (obpitch) scans: geometric term, reference, limits | `dfxm-strain` | `dfxm.report.strain_maps`, `geometric_two_theta_slope` |
| line-beam layer stacks (samz layers), volumes | `dfxm-layers` | `dfxm/scripts/run_layer_stack.py`, `report.layer_sections` |

## How the data are organised (ID03, BLISS)
- One sample master file `<proposal>_<sample>.h5`; one *series* = one BLISS dataset whose scans are `<series>_<j>.1`: each scan an `fscan mu` (rocking) at one value of an outer motor: `chi` (mosaicity), `obpitch` (= 2theta; strain scans move obpitch, obx, obz3, ffz together), or a repeat. Layer macros make one dataset per layer (`<series>_<layer>`, scans `_1.1`, `_0002_1.1`, ...).
- Detector `pco_ff` (2048 x 2048, bitshuffle-LZ4: `import hdf5plugin`), positioners in `instrument/positioners`, per-frame mu in `measurement/mu`.
- Magnification from the objective (`obx`, `mainx`, 2theta) times the visible-light objective (2x, 10x): check it against the data (`dfxm-strain`), never assume the nominal ratio.
- Box beam (slits) = projection over the probed depth; line beam (condenser, small `s8vg`) = one layer, scanned with `samz`.
- Electrochemistry or other logs (PSTrace CSV: `dfxm.electrochemistry.read_pstrace_csv`) have their own clock: put them on one timeline with the scans actually used (`DFXMSeries.time_window`) and the beamtime logbook before tying a condition to a series.

## First checks on any series
1. Inventory: scans per series, frames per scan, outer-motor values. Aborted scans (no detector data, other frame counts, timescans, other 2theta inside a chi series) are skipped and listed (`DFXMSeries.skipped`).
2. **Did the outer motor move?** Compare positioners and frame sums across the scans: a macro can repeat the same angle (then the scans are repeats, not a chi axis).
3. Angular coverage: grain-integrated intensity at the first/last outer and inner steps (a few % at most); a cut peak biases COM and width.
4. Remounts between conditions change absolute mu, chi, 2theta: compare orientations and strain relative to the grain (median), never in absolute motor values.

## darfix outputs
- Check the orientation-distribution shape against the measured grid: a dimension tolerance can merge steps (fewer rows than measured angles), which flattens the COM along that motor.
- Without a noise threshold the moments include the background: FWHM near half the scan range and COM pulled to the range centre. Do not compare darfix widths between conditions without checking this; recompute with `dfxm-moments`.
- darfix defines background, moments and the Gaussian fit in Garriga Ferrer et al., J. Synchrotron Rad. 30, 527 (2023), pp. 530-532.

## Review points (the scientist decides)
1. Inventory and the condition attached to each series (logbook, clocks).
2. Grain mask of each dataset.
3. Moment maps of the reference condition vs darfix (if any).
4. Strain: geometric term checked against the fit.
5. Interpretation: long-range rotation vs local broadening (`dfxm-moments`), with caveats.

## Common rules
- Reading is the cost: stream frames on a CPU job (memory stays at a few frames; time scales with the number of frames), never the login node; never load a whole series in memory.
- Never carry a mask threshold from one dataset to another; say what it rests on.
- One summary deck per experiment (question, figure, interpretation, caveats); numbers typed in slides re-checked after any re-run.
- Expected effect sizes come from cited literature with pages (e.g. solute lattice expansion vs DFXM strain sensitivity) before a change of mean 2theta is called physical.
