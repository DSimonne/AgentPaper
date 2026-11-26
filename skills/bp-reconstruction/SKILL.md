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
- GPU memory: braggptycho `Solver(release_inactive_engines=True)` (set by `ptycho.reconstruct`) keeps one engine on the device; without it >= 140 positions ran out of 48 GB. ML on 310 positions x 101 angles x 256² needs ~54 GB: an 80 GB GPU (A100), 48 GB cards (A40, L40S) run out at the ML stage. With buffered ML 3 probe modes on >= 155 positions exceed 80 GB. `ml_stream_wavefronts` (braggptycho ML `stream_wavefronts`) computes the waves per position instead: identical result, ran on a 48 GB A40 (2.6x slower than buffered on an A100) and with 3 modes on 279 positions.
- Series always as dependency chains (`submit_series`); a resubmission without a dependency started six GPU jobs at once.
- One probe mode for campaigns (memory, same model for all); test modes on one dataset.

## Recipe v1
0. Angle stack from the inventory: the longest consecutive block of complete angle scans of one kind and grid (aborted angles, alignment re-checks and calibration scans dropped). Check photons per angle against the monitor: a detector that stops recording mid-dataset gives ~0 photons with a normal monitor; drop those angles (`angle_threshold`).
1. `ID01Loader.load_all(remake_grid=False, correct_backnforth=<step_mesh>)`; set `metadata["detector_distance"]` to the calibrated value (the h5 may store a placeholder until the detector calibration).
2. ROI 256² on the brightest pixel of the summed frames (`peak_roi`), never the centre of mass (a neighbouring peak pulls it).
3. Own probe (`bp-probe`), first mode, `focal_distance` from the caustic.
4. `BPSetup(..., is3d=True, upsampling=1, mask=<loader mask>)`, `init_r_obj(thickness=...)`, `init_probe(...)`.
5. ePIE 100 (`beta_o = beta_p = 0.5`, `na_mask = 0.025`, `beta_bg = 0`, probe from it. 10) -> shrink-wrap (σ 2, 0.25) -> ePIE 100 -> shrink-wrap (σ 1, 0.25) -> ML 100 (`cg_restart = 0`).

## The two parameters that matter most
- **Thickness prior** (`object_thickness`): take the thickness from BCDI or SEM, never another crystal; ~10-20 % above it worked (too small collapses to a slab, too large degrades). If the extent along the slab normal reaches the prior, it is too small. Scan it (L-curve) on a crystal that reconstructs consistently.
- **Probe defocus** (`focal_distance`): see `bp-probe`.
- Upsampling 2 lowered the misfit without better FSC; 3 modes and longer chains changed nothing.
- Recipe options (`ptycho.reconstruct`): `sampling` {"mode": "uniform" | "mixed", "factors": [s_fast, s_slow]} emulates sparse acquisitions from dense data, and sparse measured data use braggptycho `BPSetup(frame_weights=...)` (1 = measured; unmeasured frames left free); `fly_emulation`; `dead_time_correction` (no measurable gain once); `ml_noise_model = "poisson"` (Wu et al., Optica 11, 821 (2024), Eq. 3; worse than amplitude once: ringing); `ml_tv_ratio` (total variation with a dynamic weight, Wu et al. Eq. 6: not reliable on Bragg data, 0.05-0.2 blurred and lowered agreement, 0.001-0.005 erratic; complex TV also penalises phase ramps); `n_probe_modes` above the probe file's adds weak modes (5 % power each); `compare.interior_variation` measures internal bands.
- On a strained crystal the thickness scan had no L-curve corner (run-to-run scatter of misfit/floor ~0.4) and the extent stopped following the prior: repeat runs before reading a corner; no prior gave consistent datasets.

## Reading the criterion
- It is the normalised amplitude misfit **plus an unnormalised penalty outside the support**: it jumps after shrink-wrap under ePIE. Never compare raw criteria; use `result.json["final_data_misfit"]` (`support_penalty` removed).
- Compare with `poisson_floor` (lower bound), only at equal exposure.
- ePIE leaves the misfit near 1; ML does the fitting (to ~2x the floor on good data).
- Loader mask: 1 = pixel used (inverted from CXI).

## Judging
`ptycho.campaign` (CPU): Otsu mask per run, extent, volume, edge width 10-90 % (`compare.edge_width`); against a reference of the same crystal: amplitude correlation, Dice, phase rms, FSC with the 1/2-bit threshold (van Heel & Schatz, J. Struct. Biol. 151, 250 (2005), Eq. 17, p. 253). `compare_runs` resamples onto one grid. FSC between runs that share probe and recipe measures consistency, not an independent resolution.
- BCDI of the same crystal: thickness along Q equals the thickness normal to the substrate only in symmetric geometry (η = δ/2); the BP extent along the slab normal is the axis that follows the thickness prior. The BCDI lattice parameter against bulk checks the detector calibration.

## Partial coherence (PSF) and drift
- PSF (`psf` recipe key, braggptycho `BPSetup.init_psf`, as PyNX: Gaussian / Lorentzian / pseudo-Voigt convolving the calculated intensity, optional Richardson-Lucy update in ML): start with a Gaussian. A pseudo-Voigt start is mostly Lorentzian tail on 3D frames and wrecked the result (FSC band 0.70 -> -0.07). A 1 px Gaussian, fixed or updated, changed nothing on Maxipix data (as a learned PSF in an AD pipeline on the same data: sigma ~0.4 px, no gain). Try it only when the data show partial coherence.
- Linear drift (per-angle phases with `drift: "fit"`, braggptycho `set_drift` / `fit_drift`: sub-pixel probe shift u x (a - centre) per angle, probe fixed): with 1-4 nm/min of drift it found ~1 px across the bright angles, lowered the misfit by < 0.3 % and did not change the object. Fit it when drift maps show hundreds of nm within the bright angles; a learned drift beat the drift from SXDM maps in an AD pipeline.
- Known model limits of braggptycho (comparison with a detector-frame model): window starts rounded to whole voxels, and the sheared frame wraps the beam periodically within the angle window (same object: criterion 0.091 in braggptycho's model, 0.102 in a non-periodic detector-frame model). A detector-frame (B-matrix) model also handles off-specular reflections.

## Drift and angles
- 3D mode = one position set, uniform angles. Per-angle mode (`is3d=False`, Calvo-Almazan et al., Sci. Rep. 9, 6386 (2019), eq. 1, p. 3) refines positions/angles (`refine_*`): start from a 3D result (`init_from`), refine every ~5 iterations, only on angles with signal (tails run off); keep the object frozen after refinement (it diverged).
- The per-angle criterion is not on the 3D criterion's scale for the same object: compare within one model only. `run_phases` stops a diverging phase and restores object, probe and offsets.
- `beta_bg = 1` diverged. A crystal that rocked out of the Bragg condition cannot be fixed in software.

## Pitfalls
- `crop_rocking_angle(data, indices)` takes the indices to **remove**; with `remake_grid=True` it needs braggptycho >= `7f96a96`.
- Datasets without recorded encoder positions cannot be loaded (`positions_complete`).
