---
name: bcdi-workflow
description: The standard BCDI analysis of an experiment folder, from raw data to strain, surface, depth, defects and facets, organised around notebooks that David reviews at fixed points. Use at the start of any BCDI analysis of a new experiment folder, to know which step comes next, or to resume an analysis.
---

# Standard BCDI analysis

Built on a reference BCDI analysis (2026). The lessons and history are in `SCRIPTS/Claude/RECIPE.md` and `PROCESSED_DATA/Claude/LOG.md` of the experiment; this skill is the procedure.

## Before starting
- Read the user's CLAUDE.md (citations at page level, one notebook = slide deck, render every slide), the BCDI knowledge file, and the experiment's `RECIPE.md` TO DO when resuming.
- Layout: results and `LOG.md` in `PROCESSED_DATA/Claude`; scripts, notebooks, `RECIPE.md` and `particles.json` in `SCRIPTS/Claude`. For a new experiment copy `scripts/` from the reference analysis: paths follow the script location (`tagdir.C`), `CLAUDE_ROOT` overrides.
- Never use someone else's supports, seeds or per-scan parameters; their results are for evaluation only.
- Cluster: GPUs only for phasing, within the user's GPU budget including their own sessions; everything else on `nice`; nothing heavy on the login node. In this shell `cd` can fail (`_esrf_cd`): use absolute paths, never `cd x && ...`.
- Package fixes go on a new, clearly named branch of the user's repo, merged into the development branch when done and tested; never pushed without asking.

## Where decisions live
`SCRIPTS/Claude/particles.json`, one entry per particle: sample and dose, reconstruction recipe, final tags and selection decisions, surface rule and who reviewed it, facet reference scan, target scans. Every decision taken with the user goes there with its date and source; scripts and notebooks read it.

## Steps and review points

| # | Step | How | The user reviews |
|---|---|---|---|
| 1 | Inventory, calibration | `jobs.csv` (folder; scan; particle; condition; overrides); lattice parameter of a pristine state against the bulk value | the scan list |
| 2 | Preprocessing | `run_scan.py --preprocess-only` (peak centred on all axes); a second peak or aliens → skill `bcdi-alien-clustering` | "Bragg peak well centred" slides |
| 3 | Diagnosis | peak asymmetry, oversampling against the particle size | diagnosis notebook |
| 4 | Phasing | `submit_campaign.sh` / `submit_refine.sh`: free support if mildly strained; hull of the nearest validated state of the same particle, fixed, about 200 runs, if strained or failing (`make_transfer_support.py`; `make_geom_support.py` across detector geometries); ConvexAD → skill `bcdi-convexad` | — |
| 5 | Selection, QC | `run_particle.sh <p> select` (`select_final.py` with the decisions of `particles.json`) | quality table, comparison, amplitude and strain slides |
| 6 | Surface | skill `bcdi-surface`, per particle | "Where is the surface?" and per-domain slides; record the verdict in `particles.json` |
| 7 | Strain, depth, history, defects | `run_particle.sh <p> evaluate` | evolution, depth (and its explanation slide), scan history, dislocation slides |
| 8 | Facets | skill `bcdi-facet-analysis`; `run_particle.sh <p> facets` | `P<p>_facets.ipynb` |
| 9 | Notebooks | `run_particle.sh <p> notebooks`, then `render_slides.py` on each and look at every slide | everything, in RISE (Alt+R) |

`run_particle.sh <p> all` chains 5, 7, 8 and 9 for a particle whose phasing is done.

## Analysis code
Analysis lives in David's packages, as functions or methods next to the existing ones (no standalone analysis modules): `cdiutils.analysis.get_depth_map` / `get_depth_profile` (depth below the top surface), `normalise_domains` (per-domain plateau for twinned particles), `cdiutils.analysis.dislocation.find_phase_vortices`, `cdiutils.facetanalysis.FacetDensityAnalyser`. Phasing methods live in `cdiutils.process.phaser.PyNXPhaser` (branch `phaser` until merged into `dev`): `coarse_to_fine_phasing` (E. Bellec's crop algorithm), `genetic_phasing(mode="complex", twin_align=True)` (Bellec's genetic scheme), params `obj_noise` (seeded runs), `support_ceiling` (bounded shrink-wrap), `homogenise` (modulus homogenisation), PSF arrays and `bandwidth_psf` (monochromator bandwidth). Whole clean packages (convexad, convexad_tf) stay separate. Keep methods even when they fail on one particle; record per particle what helped:
- Large, strongly strained particle (reference analysis): helped = fixed model hull (SEM), pair-common seed, homogenisation then uniform restart (known-answer strain corr 0.84-0.95); did not help = RL deconvolution (bandwidth PSF verdicts void because of a PSF centring bug, since fixed), ceiling shrink-wrap, bowl/bend starts (not general), coarse-to-fine (slight), genetic, ConvexAD starts.
New code goes on a clearly named topic branch with tests in `tests/`, merged into `dev` when done; experiment scripts only pick scans and save tables.

## Strain, kept straight
- `dspacing`, `lattice_parameter`: absolute, homogeneous + heterogeneous (2π/|G| from the peak position times 1 + local strain); depend on the detector calibration.
- `het_strain_from_dspacing`: local d-spacing relative to the scan mean (zero mean by construction).
- `het_strain`: displacement gradient with the phase ramp removed over the whole support; with a planar gap the ramp fit absorbs part of the phase jump and shifts the mean (twinned particle of the reference analysis), so compare means with the d-spacing quantities.
- Homogeneous change through the conditions: mean lattice parameter. Heterogeneous: maps, distributions, depth and facet values.

## Rules of thumb
- Flag, don't hide: a scan that fails QC stays in the tables, marked. A scan whose particle moved during the rocking scan (peak jump, `drift_check.py`) can be left out of the galleries, but then show its rocking curve, peak track and detector images before and after the move, and say how they show the motion.
- Orientation (twin image): the shape rule (bottom / top area ratio, wide interface facet at the bottom) decides only when it is clear (ratio >= 1.5 one way at level 0.3); near 1 it fails (three scans of a second dataset came out upside down). Otherwise orient against a validated scan of the same particle and environment, checking both orientations by support overlap; a reference whose twin boundary is cut out, or a scan phased in a shared support, makes that test unreliable.
- Solidity = support voxels / voxels inside the convex hull of the support (final support, laboratory frame, at the particle's surface level). Limit 0.85, 0.80 for twinned particles (a cut boundary lowers it). One-sided: low means wrong, high does not prove right.
- A rule calibrated on one particle is not a rule for another.
- Validate a detector or method on a known answer (synthetic, or a scan whose answer is known) before believing an empty or surprising result.
- Builders must fail loudly: `slides_finish.py` stops on cell errors; look at every rendered slide.
- Log every attempt and lesson in `LOG.md`; keep the TO DO at the top of `RECIPE.md` current.
