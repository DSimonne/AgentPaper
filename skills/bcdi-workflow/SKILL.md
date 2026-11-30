---
name: bcdi-workflow
description: Standard BCDI analysis of an experiment folder, raw data to strain, surface, depth, defects and facets, with fixed review points. Use to start, continue or resume a BCDI analysis.
---

# BCDI analysis

## Before starting
- Read the experiment's CLAUDE.md, the *State and TO DO* of `LOG.md` (`RECIPE.md` in older experiments).
- Detector geometry: the values BLISS writes in each scan, unless the notebook overrides them; `<detector>/calibration_date` is the Lima detector calibration, not the geometry.
- Decisions per particle go in `particles.json` of the Claude folder (`experiment.scripts_dir()`) (recipe, tags, surface rule and reviewer, facet reference, target scans), dated, with their source; scripts read it.
- Never seed with someone else's supports, modes or parameters.
- GPUs only for phasing; everything else on `nice`.
- Route (`compute.route`, `experiment.route()`): *user* = released environment, jobs through AiDA: `python bcdi/scan_job.py <pre|phase|phase-x86|post> <folder> <scan> [<particle>]` (toolkit folder) prints the arguments of `submit_job`; chain the stages with `dependency="afterok:<id>"`. *expert* = cdiutils development branches and the scientist's environments: `bcdi/submit_campaign.sh`, `run_particle.sh`, `run_with_devel.sh`.

## Steps (the user reviews the right column)
| # | Step | Review |
|---|---|---|
| 1 | Inventory (`jobs.csv`: folder; scan; particle; condition; overrides; particle: empty = sample name (results in `<sample>/<folder>/S<scan>`), a name only if the user groups scans); lattice parameter of a pristine state vs bulk | scan list |
| 2 | Preprocess (peak centred on all axes); second peak or aliens: `bcdi-alien-clustering` | centring slides |
| 3 | Diagnose: peak asymmetry, oversampling vs particle size | diagnosis |
| 4 | Phase (pynx-cdi-id01): `phase` on p9gpu (pynx module); if p9gpu jobs fail or wait long, `phase-x86` (jupyter-gpu, toolkit env); free support if mildly strained; strained or failing: fixed hull of the nearest validated state of the same particle, ~200 runs; `bcdi-convexad` | look at the result: fine, go on; bad, show it and ask |
| 5 | Select and QC with `particles.json`; modes from the 3 best, then delete the other runs (list them first) | quality table, amplitude, strain |
| 6 | Surface per particle: `bcdi-surface` | verdict into `particles.json` |
| 7 | Strain, depth, history, defects | evolution, depth, dislocations |
| 8 | Facets: `bcdi-facet-analysis` | facets notebook |
| 9 | Notebooks; render and look at every slide | all |

## Phasing: look, then decide
- Prefer a per-scan recipe built from what the object does over blind batches: on a few random starts, apply the operator chain in short blocks (e.g. 100 cycles) and look after each block at the object (amplitude and phase cuts, amplitude histogram, observed vs calculated intensity) and its numbers (LLK, free LLK, support size, modulus fill = voxels above 0.3 of the maximum / support, CV of the amplitude inside the object). Then run the recipe from many random starts, keeping only those that pass the gate below. Use a toolkit helper for this if the environment provides one; otherwise PyNX operators directly.
- LLK and free LLK do not separate a dense core in a weak halo from the right homogeneous object (close values; the lowest free LLK can be the wrong one). Rank and gate with modulus metrics (fill, CV) as well as LLK.
- The outcome is usually set after the first HIO block: gate starts on the fill there, threshold from the scan's own traces, never carried to another scan.
- What helped: smoothing the modulus inside the support in every HIO/RAAR cycle (PyNX `SmoothModulus`, if the PyNX in use provides it), strength set per scan; the PSF in the second RAAR half and ER (without it the object fakes partial coherence); a higher shrink-wrap threshold during HIO than afterwards when the HIO support runs away (large plates); longer chains and a lower threshold after HIO for split or strongly strained peaks. Host-side homogenisation during HIO made it worse.
- Judge shapes in 3D (support Dice after shift/twin alignment, principal extents, three cuts at fixed positions with both outlines), never on one cut centred on each object.
- Detector gaps and bad pixels: always masked, including in any method whose loss has no mask (`bcdi-convexad`).
- With a PSF, `LLK() * cdi` is wrong in PyNX <= 2026.2 (FFT scale missing in the PSF convolution): use the LLK printed during the cycles unless the PyNX in use has the fix.

## Bad reconstruction
1. Binning: bin the peak 1-4x and look at the fringes (central slices). Use the largest binning that still shows them, minus one.
2. Fringes visible but the object is bad: strong phase or low photon count. Run `bcdi-convexad` (masked loss, alpha scanned per particle, checked on a known answer), then ER and modes, rather than trying PyNX parameters at random.
3. If no convex uniform object fits (MAE flat over alpha, or its best object contradicts the fringe spacing), the crystal has domains or faults: neither free-support PyNX nor ConvexAD will do; say so.

## 2D BCDI (rare)
When the crystal is larger than the beam along one direction (wire, film, beam smaller than the particle), there is no finite 3D support: the extent along that direction comes from the beam (the peak profile along it can reflect the beam's angular spread rather than the crystal). Say so before phasing, reduce to 2D and phase in 2D:
- Rows along the extended direction: each is a coherent slice of the 3D pattern; the central one (through the peak) is the Fourier transform of the projection along that direction, a coherent 2D problem. Summing rows gives more counts but adds the patterns of the object's slices along that direction incoherently: it equals the cross-section's pattern only if the cross-section is uniform over the illuminated length (uniform nanowire: quasi-2D signal = 2D FT of the cross-section, Favre-Nicolin et al., New J. Phys. 12, 035013 (2010), p. 5).
- Check on the data before summing: normalise each row and compare its fringes with the central row's (fringe positions, correlation). Sum the rows that match (more signal, same pattern); if they differ, keep the central row or only the matching rows and tell the user. This check follows from the slice argument above; it is not a published test.
- Oversampling of the two remaining axes (fringe period in pixels = oversampling per axis): uniqueness needs a 2D ratio > 2, i.e. > √2 px per fringe per axis, and reconstructions succeeded from 2.6 (Miao, Sayre, Chapman, JOSA A 15, 1662 (1998), pp. 1663, 1667). Below ~2 px per fringe, stop and tell the user.

## Code
Where new code goes is set by the experiment's CLAUDE.md. Existing methods (several only on cdiutils development branches, expert route; on the user route check they import, else say so and stop): `cdiutils.analysis` (`get_depth_map`, `get_depth_profile`, `normalise_domains`, `dislocation.find_phase_vortices`, `pole_figure`), `cdiutils.facetanalysis.FacetDensityAnalyser`, `cdiutils.process.phaser.PyNXPhaser` (`coarse_to_fine_phasing`, `genetic_phasing`, `obj_noise`, `support_ceiling`, `homogenise`, PSF / `bandwidth_psf`). Keep methods that failed once; record per particle what helped. Large strained particles: a fixed model (SEM) hull and homogenisation helped; RL deconvolution, ceiling shrink-wrap, coarse-to-fine, genetic and ConvexAD starts (old TF package, unmasked, alpha not scanned) did not.

## Strain quantities
- Each scan has two postprocessings (`surface_post.py`): main `S<scan>_*` for bulk strain (`postprocessing.apodize_strain`), `surface_<window>/` for surfaces and facets (`postprocessing.apodize_surface`); judge both summary plots.
- `dspacing`, `lattice_parameter`: absolute (peak position x (1 + local strain)); depend on the detector calibration.
- `het_strain_from_dspacing`: relative to the scan mean.
- `het_strain`: phase-ramp-removed gradient; a planar gap biases the ramp and the mean, so compare means with d-spacing quantities.
- Homogeneous change: mean lattice parameter; heterogeneous: maps, distributions, depth, facets.

## Rules
- Flag, don't hide: failed scans stay in tables, marked. A particle that moved during the scan may leave the galleries only with its rocking curve, peak track and frames shown.
- Twin image: the shape rule (bottom/top area ratio >= 1.5 at level 0.3) decides only when clear; otherwise orient against a validated scan of the same particle by support overlap (unreliable if the reference lost its twin boundary or shared a support).
- Solidity (support / convex hull, final support, surface level): < 0.85 (0.80 twinned) means wrong; high proves nothing.
- Validate a method on a known answer before believing an empty or surprising result.
- Builders fail loudly on cell errors.
- Diffraction figures: projections (sums) with `LogNorm` in photons, masked voxels filled per ray with the mean of the unmasked ones; large fonts.
