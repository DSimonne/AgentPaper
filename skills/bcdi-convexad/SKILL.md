---
name: bcdi-convexad
description: Phase retrieval of BCDI data with ConvexAD (convexad_tf, automatic differentiation with a convex polyhedral support), as a size/shape estimate, a starting object for PyNX, or a cross-check. Use when a support is hard to find from the data, when PyNX results disagree in size, or when the user asks for ConvexAD.
---

# ConvexAD for BCDI

Package: `convexad_tf` (TensorFlow port; the JAX version is matteomasto/convexad). The official model `convex_ad.PhaseRetrievalModel` parametrises the support as a convex polyhedron (N facets) and recomputes the uniform amplitude from the support at each step.

## Run
`sbatch --export=NONE --job-name=<name> SCRIPTS/Claude/scripts/ad_official.slurm <scan_dir> <scan> <out_prefix> [--batch 4] [--steps 5000] [--n-facets 64] [--eps 0.8] [--size-factor 4] [--metric mae]`
- x86 `gpu` partition (TensorFlow), counts in the GPU budget like PyNX.
- Input: the PyNX input of the scan (`pynx_phasing/S<scan>_pynx_input_data.npz`, mask applied as zeros, since the official loss has no mask).
- Output: `<out>_obj.npz` (best start, padded to the data shape), `<out>_support.npz`, `<out>.json` (losses, support size per start, history).
- Use the package's own model and `train_step`; a hand-written wrapper once froze the global scale (a variable that is not in `trainable_variables`), so the size could not change. Check that the support size moves during the run.

## When it fits
ConvexAD models a convex particle of uniform amplitude. It works well on particles that are not too strained (expert's experience). Twinned particles are a problem: a twin boundary is a low-amplitude plane with a phase jump, which the convex uniform-amplitude model cannot represent. Check for twin boundaries first (bcdi-surface step 3), and treat a ConvexAD support of a twinned particle as an outline only.

## Initial guess first
The result depends on the starting polyhedron more than on anything else: scan it before judging the method (the expert has seen ConvexAD work well where it was given a good start). The start is a sphere of radius min(grid) / `--size-factor` (grid = half the data shape) with N random facet normals; `--eps` is the softness of the edges.
- Scan at least `--size-factor` {3, 5} x `--eps` {0.4, 0.8, 1.5} with 4 starts each (`ad_scan.slurm` + a list), on a scan whose answer is known and on the target.
- Keep the setting whose starts agree with each other and with the known answer; a start larger than the particle tends to stay too large with a higher loss.
- Softer edges (larger eps) lower the loss and shrink the hard (> 0.5) support: compare sizes at one eps.

## Use the result
- As a size check against PyNX, run on a scan where the answer is known first (known-answer test).
- As a starting object or support for PyNX. With `--obj`, also pass `--support` (the ConvexAD support): without it PyNX starts from a support of the whole array and skips every run.
- Then normal QC.

## What it gave in the reference analysis
- A moderately strained scan: all 4 starts converged to 47.2–47.9k voxels, the PyNX size (46k).
- A strongly strained scan: starts ended at 25–43k, best 39k, against about 60k known: the loss prefers a too-small object on strongly strained peaks, like the PyNX log-likelihood.
- A large, strongly strained particle: supports 3-5x too small (simulation with known answer and real data); used as a PyNX start (RAAR/ER without HIO) it gave worse strain than random starts (phase-gradient corr with the truth 0.07-0.32). Do not use ConvexAD as a start for large strained particles; prefer a fixed SEM/model hull.
- These runs used the default starting radius (grid / 4), without an initial-guess scan: treat the size verdicts above as provisional.

## What it gave on a second dataset (with an initial-guess scan)
- Known answer (a validated scan, PyNX 25-29k voxels above 0.3-0.2): radius grid / 5 converged to 24-27k from all 4 starts at eps 0.4 and 0.8 (24k at 1.5); radius grid / 3 stayed at 62-211k with a higher loss.
- Early scans of one particle where free-support PyNX collapsed (PyNX runs median 19k): ConvexAD at grid / 5 gave 28-48k, at least the known-answer size, i.e. the particle did not shrink, PyNX collapsed.
- Seeding PyNX from ConvexAD did not rescue such a scan: a free support from the ConvexAD object collapsed again (mode weight 0.98 but solidity 0.56); a fixed ConvexAD support with HIO gave mode weight 0.75, R 0.88.
