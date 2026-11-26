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
- **Overlap** along the beam: datasets measured at >= 48 % real overlap gave FSC 0.66-0.79, Dice >= 0.97; measured ones at 7-45 % failed (holes, stripes, cut side), but grids of 38/40 % cut out of a dense dataset reconstructed well: those failures were dataset problems (field, positions), not overlap alone. Aim at 50-70 % (Godard et al., PRB 84, 144109 (2011), pp. 7-8). Logbook overlap labels for step_mesh were wrong (counting): recompute.
- **Fewer frames**: a sparse grid rolled by one step per angle (Li et al., Optica 13, 2408 (2026)) stayed close to full quality down to 1/8 of the frames in emulation on two datasets and kept the crystal at 1/16; a coarser grid of the same dose was worse every time (`bp-acquisition`).
- **Fly scanning**: ID01 continuous maps cost ms per point instead of 0.1-0.2 s; emulated blur of 0.4 footprint per frame was recovered with 3 probe modes (streamed ML), 0.2 footprint cost ~0.1 in FSC band. Not measured in Bragg geometry yet.
- **Scan mode**: step_mesh equals amesh at equal real overlap and is 1.5-1.8x cheaper per point; its pitfalls are acquisition ones (`bp-acquisition`).
- **Exposure**: 0.1-1 s (with a 0.38 filter, ~20 % dead-time loss) was not better than 0.03 s without filter; misfit/floor grew (systematic errors dominate). Spend time on positions and angles; attenuate the peak below the dead-time limit (`bp-acquisition`).
- **Rocking step**: 0.01° was measured; with the real probe window Eq. 12 of Li et al. (2021) asks ~0.003°. Untested candidate for the internal bands of long datasets (tails alias, Li et al., p. 10); drift was measured and does not explain them.
- **Thickness prior and probe defocus** matter more than overlap above 50 %.
- **BCDI of the same crystal** matched shape, volume, thickness and validated the calibration: measure a BCDI rocking curve on every ptycho crystal (thickness prior, independent answer).
- A strained crystal with small field margins never reconstructed consistently; strain and margin were not separated.
- Drift 1-4 nm/min, not refined by the 3D model: keep datasets short.
- Maxipix dead-time correction (up to ~34 % loss at the brightest pixels) did not change the object measurably; Poisson ML was worse than the amplitude term (ringing).
- Internal bands: amplitude variation inside the crystal was higher in each amesh dataset than in its step_mesh partner (0.099-0.113 vs 0.088-0.097) and lower with every 3rd line along the beam: nominal amesh positions (errors not recorded) or the longer amesh time (drift); not separated. Prefer encoder-recorded scans. Per-angle refinement found ~50 nm along the beam over the bright angles (drift maps ~30 nm), misfit -0.05 %.
- The second exposure series turned out to be the first crystal again (same shape and rocking curve): check crystal identity before comparing.

## Rules
- Trust the inventory over the logbook (labels of overlap, saturation and crystal were wrong).
- Re-derive mask (Otsu per run), ROI and thickness per crystal.
- Compare misfits only at equal exposure; compare objects on one resampled grid.
- Failed or lost datasets stay in the tables, marked.
