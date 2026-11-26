---
name: sxdm-workflow
description: Master skill for SXDM / 5D-SXDM at ID01 - how an experiment is organised, which process skill and notebook to use when, review points and common rules. Use at the start of any SXDM work (piloting, live inspection, analysis) or when someone brings U. Oji's runner, tutorial helpers or XSOCS files.
---

# SXDM at ID01

| Process | Skill | Notebook |
|---|---|---|
| plan: angles, step vs beam, time, drift marker, mosaic; focus series; read back | `sxdm-acquisition` | `sxdm_planning`, `sxdm_caustic` |
| live look: scans, counters, map <-> detector, mosaics, rocking series, RSM | `sxdm-live-inspection` | `sxdm_inspect`, `sxdm_mosaic`, `sxdm_rocking_series`, `sxdm_rsm` |
| several detector features: ROI maps, dominant ROI, NMF | `sxdm-detector-rois` | `sxdm_detector_rois` |
| one 5D reflection: drift, peak, q map, strain, tilt | `sxdm-5d-reflection` | `sxdm_5d_one_reflection` |
| >= 3 reflections: strain tensor, rotation | `sxdm-strain-tensor` | `sxdm_5d_three_reflections` |

## Organisation
- Parameters in the user's experiment notebook `SCRIPTS/<user>/Claude/00_experiment.ipynb` (older layouts: CLAUDE.md toml): `sxdm`, with `reflections` and `tensor`.
- Notebooks: one per process, installed with `python -m sxdm.campaign.templates <experiment>`; one parameter cell, defaults follow the newest data. For several reflections, one executed copy per reflection.
- Code: computations in the `sxdm` package (development branch on the expert route, release on the user route: check `sxdm.campaign` imports, else say so and stop); `sxdm.campaign` (same package) chooses parameters, runs CPU jobs (`python -m sxdm.campaign.jobs`), saves with code versions, draws figures. New methods go into the package.
- Environment: the SXDM Python of the experiment (`compute.sxdm_python`, Jupyter kernel `sxdm`). A 5D reflection can be tens of GB: frame reading on CPU jobs, never the login node.

## Review points (the user decides)
1. Counter that shows the sample (drift), which scans hold it.
2. Drift (shifts, residual, overlay).
3. Bragg peak object (all angles, nothing else).
4. Maps (valid area; relative or absolute).
5. Tensor: alignment of reflections, handedness, mean cell.

## Common rules
- Never run BLISS; print commands (`sxdm_planning`).
- Never seed from someone else's results (runner `.npz`, shifts, offsets, boxes, ROIs).
- User experiments are confidential: tests in a private folder outside the experiment (named in the experiment's CLAUDE.md); nothing from them in packages, docs or skills.
- Strain along q = `|q_ref|/|q| - 1` (Chahine et al., J. Appl. Cryst. 47, 762 (2014), eq. 2, p. 767); some tutorials use the opposite sign: say so when comparing.
- Without angle offsets from a reference peak, strain and tilt are relative: say it on every figure.
- Draw maps at measured positions (`pcolormesh`).
- Viewers create artists once and update them.
- Close h5py objects before another reader opens the file with a different `locking`.
- Interactive apps: `sxdm.widgets.fived` (U. Oji: `ShiftApp`, `SXDMApp`, `StrainApp`), `sxdm.widgets.bliss` (E. Zatterin); the saved steps are the reference.
