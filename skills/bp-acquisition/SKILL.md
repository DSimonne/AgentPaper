---
name: bp-acquisition
description: Plan and check 3D Bragg ptychography acquisitions at ID01 and propose their BLISS commands (grid and real overlap, amesh vs step_mesh counting, footprint, field and margins, rocking range and step, exposure vs Maxipix limits and attenuation, drift maps, dry run, probe scan), and read back what was measured. Use before or during a BP beamtime, when writing a BP macro or suggesting optimal commands for a crystal, or before reconstructing a BP dataset.
---

# Bragg ptychography acquisition

Never run BLISS: print the commands, the user checks and runs them.

## Proposing the commands
`pilot.bragg_ptycho.BraggPtychoPlan` (or `.from_experiment(...)`, energy and Maxipix limits from the parameters) turns measured inputs into grid, rocking scan, time, warnings and the BLISS block (`bliss_commands(dry_run=True)` first, then the dataset). Derive every input for this crystal, never from another crystal:
| Input | From |
|---|---|
| `probe_fwhm_h`, `probe_fwhm_v` | the probe reconstruction (`bp-probe`) |
| `probe_window` | `probe_window(modes[:1], pixel, 0.9)` of the same probe |
| `crystal_along` (pix), `crystal_across` (piy), `thickness` | a BCDI rocking curve of the crystal (or SEM, or an earlier BP result) |
| `eta`, `bragg_angle` | the aligned peak; θB = η only in symmetric geometry |
| `rocking_range`, `eta_offset` | `rocking_range_from_curve(eta, photons, 1e-2)` of a fine rocking curve; offset = range centre - aligned eta |
| `peak_rate` | brightest pixel of a `ct` at the peak with the ptychography slits and the planned filters (counts/s), measured that day |
| `overhead` | time per point of the dry run minus the exposure |
Give the user two or three variants (time vs angular sampling vs photons) with the trade-off, and say which inputs are measured and which assumed.

## Grid and overlap
- Real overlap per direction = 1 - step / footprint; footprint along the beam (pix) FWHM_v / sin η, across (piy) FWHM_h. It is a FWHM measure: an FZP probe keeps much of its power in the tails.
- `dmesh_3D` / `amesh` take n **intervals** (step = range/n); `step_mesh_3D` takes n **points** (step = range/(n-1)). Same arguments give a coarser step_mesh grid: compute overlaps from the step, never from a label. Both take eta as (range, intervals) centred on the current eta: n + 1 angles.
- Aim at 60-70 % real overlap along the beam; below ~45 % artefacts appeared (stripes at the scan period, holes, cut sides). Agrees with Godard et al., PRB 84, 144109 (2011), pp. 7-8 (failures at smaller overlap); Chamard et al., Sci. Rep. 5, 9827 (2015) used 78 % (p. 7).
- Field = crystal + margin per side. A ~0.6 µm crystal reconstructed with 0.20-0.27 µm per side along the beam and ~0.22 µm across; 0.08-0.16 µm on a strained crystal did not (strain and margin not separated). Raster edges reconstruct worse (Li et al., Nat. Commun. 12, 7059 (2021), p. 5).
- Fewer points at the same overlap is the main time saving: a field sized on the crystal halves the points of a generous one.

## step_mesh_3D (low overhead, use it)
- Same quality as amesh at equal real overlap, ~2x cheaper per point (0.11-0.21 vs 0.20-0.31 s at 0.03 s); the gain shrinks on small grids (per-line overhead).
- `ct()` before the first `step_mesh_3D`, otherwise frames are empty.
- With `backnforth=True` an **even number of piy points**: an odd number stopped the macro.
- No accumulation: the brightest pixel must stay below the counter depth per frame.
- Positions are encoder readings (`pix_raw`, `piy_raw`): constant start offset of tens of nm, nm scatter; use the recorded positions. At >= 0.25 s they were not recorded (`positions_complete` in the inventory): such a dataset cannot be reconstructed.
- Two consecutive step_meshes failed once (acquisition chain / shutter trigger not reset): read back each dataset before the next.
- Dry-run 3 angles at the planned exposure: positions recorded, frames not empty, time per point.

## Rocking range and step
- Range: the rocking curve down to ~1 % of its peak (tails + side peaks), centred on the curve, not on the aligned eta. Only 10-15 of 101 angles over 1° held > 10 % of the photons on a ~0.6 µm crystal.
- Step: Li et al. 2021, Eq. 12 (p. 11): Δθ <= λ / (2 cos θB [T cos 2θB + W cos θB]), T the thickness, **W the window that holds the probe with its tails** (p. 10: W ~1.7 µm for their 0.005° step; tails beyond it alias). With the FWHM as W the bound is several times too loose. A coarser step needs braggptycho `upsampling` (virtual angles, p. 11); upsampling 2 on a 0.01° scan lowered the misfit without a better FSC.

## Exposure, detector, attenuation (Maxipix, Ponchut et al., JINST 6, C01069 (2011))
- 11810 counts per pixel and frame without accumulation (sec. 3.5, p. 6); dead time 1.2 µs, non-paralysable, loss = N x 1.2e-6 at N counts/s (sec. 3.3, p. 5): 10 % loss at ~83 kcts/s. Put `counter_depth`, `dead_time`, `max_dead_time_loss` in `detector`.
- The peak pixel reached 2-3e5 counts/s with a focused FZP beam (24-34 % loss, visibly non-linear): add filters until a `ct` at the peak is below the limit, then raise the exposure to recover the photons (keep step_mesh frames below 11810 counts). Filters change the photons per frame by their transmission: compare datasets only with it known.
- Each scan records its attenuators (`instrument/filt*/position`, 1 = in, and `transmission` at the scan energy); the inventory reports `transmission` and `filters` per dataset. A filter put in mid-beamtime stays in for the later datasets unless removed: read it back, never assume. The same crystal and grid once gave the same peak rate with and without a 0.38 filter on another day (incident flux changed): measure the rate, never scale it.
- Longer exposure (0.1-1 s unattenuated) did not give better objects than 0.03 s: systematic errors (probe, positions, dead time, drift over long scans) dominate before photon noise. Prefer more positions or angles, and short datasets.
- Compare exposures at equal total scattered photons and equal attenuation.

## Drift and crystal
- Drift maps (`dsxdm`, open slits, 100 nm steps) at the aligned eta before and after each dataset; `CDI_align` before the first one. Measure drift by the footprint centre of mass, not phase correlation. 1-4 nm/min was typical; the 3D model does not refine it.
- A dataset with an empty after-map, a flat rocking curve or ~1 % of the usual photons lost the crystal: drop it. Re-centre eta between datasets if it moved by a sizeable fraction of the rocking width.
- Take a BCDI rocking curve of every BP crystal (size, thickness prior, lattice check of the calibration). Identify a crystal by eta **and** detector position (nu, peak pixel), not eta alone.

## Optics and probe
- Ptychography and drift maps use different s6 gaps (coherent vs flux); record both and read them back from the angle scans (`s6hg`), not from an alignment scan.
- Check the central stop / OSA in use; redo the Siemens-star probe (`bp-probe`) after any change of FZP, OSA or slits, right before the Bragg scans.
- Detector distance: the h5 value before a calibration is a placeholder; calibrate (`detcalib`) at the start.

## Read back
`EXPERIMENT=<folder> python -m ptycho.inventory` (scalar counters only, fast): grid, steps, encoder offset and scatter, cost per point, photons per angle, overflow / dead-time flags, slits, filters and transmission, optics; `ptycho.figures.acquisition_table` for real overlaps. Before any reconstruction or trusting a label.
