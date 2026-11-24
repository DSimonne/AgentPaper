---
name: bp-workflow
description: Standard 3D Bragg ptychography analysis at ID01, inventory and probe to braggptycho reconstructions, metrics and summary notebook, plus what is known about overlap, exposure and scan mode. Use to start or resume a BP analysis, or to judge BP acquisition conditions.
---

# Bragg ptychography analysis

Skills: `bp-acquisition`, `bp-probe`, `bp-reconstruction`. Code: the toolkit's `ptycho` package.

## Before starting
- The experiment's parameters (notebook `00_experiment.ipynb`) need `experiment` `raw_sample_dir`, `detector` limits (`counter_depth`, `dead_time`) and the calibrated distance (never the h5 placeholder), and a `ptycho` section. A folder without `RAW_DATA`: `EXPERIMENT=<folder>`, `master_file` through a link.
- Never reuse someone else's probe, ROI, support or parameters.
- GPUs only for PyNX and braggptycho.
- Route (`compute.route`): `ptycho.probe` and `ptycho.reconstruct` submit with `sbatch` and braggptycho from a development checkout (*expert* route). On the *user* route check that braggptycho imports and jobs can be submitted; if not, say so and stop. Planning and read-back (`pilot.bragg_ptycho`, `ptycho.inventory`) run anywhere.

## Steps (the user reviews the right column)
| # | Step | Review |
|---|---|---|
| 0 | Before / during the beamtime: commands from `pilot.bragg_ptycho.BraggPtychoPlan` (`bp-acquisition`), dry run first | variants, time, warnings |
| 1 | `python -m ptycho.inventory`; `figures.acquisition_table` | grid, real overlap, cost, photons, overflow / dead-time flags, lost datasets |
| 2 | Match logbook labels with the inventory | corrected dataset list |
| 3 | Probe (`bp-probe`) | probe, caustic, focal distance |
| 4 | One dataset with recipe v1 (`bp-reconstruction`), then thickness, focal distance, upsampling, modes | misfit vs Poisson floor, slices, extent vs prior |
| 5 | `reconstruct.submit_series(datasets, run, chains=2)` | — |
| 6 | `python -m ptycho.campaign <run> <reference> <datasets>` (nice) | metrics per question |
| 7 | Crystal identity by shape (Dice, FSC) when labels are unclear | assignment |
| 8 | Summary notebook (`ptycho.figures`), every slide rendered | all |

## What is known (one commissioning: FZP probe ~170 nm, mildly strained ~0.6 µm crystal; rests on that crystal)
- **Overlap** along the beam: quality plateaus above ~48 % real overlap (FSC 0.66-0.79, Dice >= 0.97); 31 % gives stripes, 7 % holes, 38 % a cut side that longer reconstructions do not rescue. Aim at 60-70 % (agrees with Godard et al., PRB 84, 144109 (2011), pp. 7-8). Logbook overlap labels for step_mesh were wrong (counting): recompute.
- **Scan mode**: step_mesh equals amesh at equal real overlap and is ~2x cheaper per point; its pitfalls are acquisition ones (`bp-acquisition`).
- **Exposure**: 0.1-1 s (unattenuated, ~20 % dead-time loss) was not better than 0.03 s; misfit/floor grew (systematic errors dominate). Spend time on positions and angles; attenuate the peak below the dead-time limit (`bp-acquisition`).
- **Rocking step**: 0.01° was measured; with the real probe window Eq. 12 of Li et al. (2021) asks ~0.003°. Untested candidate for the internal bands of long datasets (tails alias, Li et al., p. 10); drift was measured and does not explain them.
- **Thickness prior and probe defocus** matter more than overlap above 50 %.
- **BCDI of the same crystal** matched shape, volume, thickness and validated the calibration: measure a BCDI rocking curve on every ptycho crystal (thickness prior, independent answer).
- A strained crystal with small field margins never reconstructed consistently; strain and margin were not separated.
- Drift 1-4 nm/min, not refined by the 3D model: keep datasets short. Per-angle refinement found ~50 nm along the beam over the bright angles (drift maps ~30 nm), misfit -0.05 %.
- The second exposure series turned out to be the first crystal again (same shape and rocking curve): check crystal identity before comparing.

## Rules
- Trust the inventory over the logbook (labels of overlap, saturation and crystal were wrong).
- Re-derive mask (Otsu per run), ROI and thickness per crystal.
- Compare misfits only at equal exposure; compare objects on one resampled grid.
- Failed or lost datasets stay in the tables, marked.
