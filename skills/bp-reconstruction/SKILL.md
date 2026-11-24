---
name: bp-reconstruction
description: Reconstruct 3D Bragg ptychography data from ID01 with braggptycho (loading, ROI, probe, BPSetup, ePIE/shrink-wrap/ML on a GPU job, reading the criterion) and judge the result (misfit vs Poisson floor, edge width, FSC). Use for any braggptycho reconstruction or when one diverges or looks wrong.
---

# braggptycho reconstruction

Code: braggptycho (development branch, EasyBragg tutorials), driven by the toolkit's `ptycho.reconstruct`.

## Running
- `ptycho.reconstruct.submit(dataset, run, **recipe)`; series: `submit_series(datasets, run, chains=2)` (two GPUs; count the user's other sessions). Target `x86long` (>= 48 GB GPUs, 24 h); cvmfs PyNX 2026.1 Python, braggptycho from `PYTHONPATH`.
- Outputs: `params.json`, `result.json` (ROI, angles, misfit, Poisson floor, timing), `object.npz`, `reconstruction.cxi/.npz`, `diag_*.png`. Record the braggptycho `git log -1` printed by the job.
- Cost ~1.1-1.5 s per iteration for 40-65 positions x 101 angles (A40). ML memory = positions x angles x 256² x modes x 8 B; upsampling 2 doubles the angles.

## Recipe v1
1. `ID01Loader.load_all(remake_grid=False, correct_backnforth=<step_mesh>)`; set `metadata["detector_distance"]` to the calibrated value.
2. ROI 256² on the brightest pixel of the summed frames (`peak_roi`), never the centre of mass (a neighbouring peak pulls it).
3. Own probe (`bp-probe`), first mode, `focal_distance` from the caustic.
4. `BPSetup(..., is3d=True, upsampling=1, mask=<loader mask>)`, `init_r_obj(thickness=...)`, `init_probe(...)`.
5. ePIE 100 (`beta_o = beta_p = 0.5`, `na_mask = 0.025`, `beta_bg = 0`, probe from it. 10) -> shrink-wrap (σ 2, 0.25) -> ePIE 100 -> shrink-wrap (σ 1, 0.25) -> ML 100 (`cg_restart = 0`).

## The two parameters that matter most
- **Thickness prior** (`object_thickness`): take the thickness from BCDI or SEM, never another crystal; ~10-20 % above it worked (too small collapses to a slab, too large degrades). If the extent along the slab normal reaches the prior, it is too small. Scan it (L-curve) on a crystal that reconstructs consistently.
- **Probe defocus** (`focal_distance`): see `bp-probe`.
- Upsampling 2 lowered the misfit without better FSC; 3 modes and longer chains changed nothing.

## Reading the criterion
- It is the normalised amplitude misfit **plus an unnormalised penalty outside the support**: it jumps after shrink-wrap under ePIE. Never compare raw criteria; use `result.json["final_data_misfit"]` (`support_penalty` removed).
- Compare with `poisson_floor` (lower bound), only at equal exposure.
- Loader mask: 1 = pixel used (inverted from CXI).

## Judging
`ptycho.campaign` (CPU): Otsu mask per run, extent, volume, edge width 10-90 % (`compare.edge_width`); against a reference of the same crystal: amplitude correlation, Dice, phase rms, FSC with the 1/2-bit threshold (van Heel & Schatz, J. Struct. Biol. 151, 250 (2005), Eq. 17, p. 253). `compare_runs` resamples onto one grid.

## Drift and angles
- 3D mode = one position set, uniform angles. Per-angle mode (`is3d=False`, Calvo-Almazan et al., Sci. Rep. 9, 6386 (2019), eq. 1, p. 3) refines positions/angles (`refine_*`): start from a 3D result (`init_from`), refine every ~5 iterations, only on angles with signal (tails run off); keep the object frozen after refinement (it diverged).
- `beta_bg = 1` diverged. A crystal that rocked out of the Bragg condition cannot be fixed in software.

## Pitfalls
- `crop_rocking_angle(data, indices)` takes the indices to **remove**; with `remake_grid=True` it needs braggptycho >= `7f96a96`.
- Datasets without recorded encoder positions cannot be loaded (`positions_complete`).
