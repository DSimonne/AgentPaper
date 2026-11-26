---
name: bcdi-workflow
description: Standard BCDI analysis of an experiment folder, raw data to strain, surface, depth, defects and facets, with fixed review points. Use to start, continue or resume a BCDI analysis.
---

# BCDI analysis

## Before starting
- Read the experiment's CLAUDE.md, the *State and TO DO* of `LOG.md` (`RECIPE.md` in older experiments), and the BCDI knowledge file.
- Decisions per particle go in `particles.json` of the Claude folder (`experiment.scripts_dir()`) (recipe, tags, surface rule and reviewer, facet reference, target scans), dated, with their source; scripts read it.
- Never seed with someone else's supports, modes or parameters.
- GPUs only for phasing; everything else on `nice`.

## Steps (the user reviews the right column)
| # | Step | Review |
|---|---|---|
| 1 | Inventory (`jobs.csv`: folder; scan; particle; condition; overrides); lattice parameter of a pristine state vs bulk | scan list |
| 2 | Preprocess (peak centred on all axes); second peak or aliens: `bcdi-alien-clustering` | centring slides |
| 3 | Diagnose: peak asymmetry, oversampling vs particle size | diagnosis |
| 4 | Phase: free support if mildly strained; strained or failing: fixed hull of the nearest validated state of the same particle, ~200 runs; `bcdi-convexad` | — |
| 5 | Select and QC with `particles.json` | quality table, amplitude, strain |
| 6 | Surface per particle: `bcdi-surface` | verdict into `particles.json` |
| 7 | Strain, depth, history, defects | evolution, depth, dislocations |
| 8 | Facets: `bcdi-facet-analysis` | facets notebook |
| 9 | Notebooks; render and look at every slide | all |

## Phasing: look, then decide
- Prefer a per-scan recipe built from what the object does over blind batches: keep one PyNX object on a GPU, run short operator chains and look at each (cuts, histogram, observed vs calculated, LLK / free LLK, modulus fill, CV, low-amplitude fraction). Trace a few random starts stage by stage, then run the recipe from many starts with a gate.
- LLK and free LLK do not separate a dense core in a weak halo from the right homogeneous object; rank and gate with modulus metrics as well.
- The outcome is usually set after the first HIO block: gate starts on the fill there, threshold from the scan's own traces.
- What helped: modulus smoothing inside the support in every HIO/RAAR cycle (strength per scan); the PSF in the second RAAR half and ER; a higher shrink-wrap threshold during HIO than afterwards when the HIO support runs away; longer chains for split or strongly strained peaks. Host-side homogenisation during HIO made it worse.
- Judge shapes in 3D (support Dice after alignment, principal extents, three cuts at fixed positions with both outlines), never on one self-centred cut.
- Detector gaps and bad pixels are always masked, also in methods whose loss has no mask (`bcdi-convexad`).
- Strong phase or low photon count with visible fringes: `bcdi-convexad` (masked loss, alpha per particle, known-answer check), then ER and modes. If no convex uniform object fits, the crystal has domains or faults: say so.

## Code
In the packages, next to existing methods: `cdiutils.analysis` (`get_depth_map`, `get_depth_profile`, `normalise_domains`, `dislocation.find_phase_vortices`, `pole_figure`), `cdiutils.facetanalysis.FacetDensityAnalyser`, `cdiutils.process.phaser.PyNXPhaser` (`coarse_to_fine_phasing`, `genetic_phasing`, `obj_noise`, `support_ceiling`, `homogenise`, PSF / `bandwidth_psf`). Keep methods that failed once; record per particle what helped. Large strained particles: a fixed model (SEM) hull and homogenisation helped; RL deconvolution, ceiling shrink-wrap, coarse-to-fine, genetic and ConvexAD starts (old package, unmasked, alpha not scanned) did not.

## Strain quantities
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
