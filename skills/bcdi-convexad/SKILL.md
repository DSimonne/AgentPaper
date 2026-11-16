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

## Use the result
- As a starting object or support for PyNX: `pynx_recipe.py --obj <out>_obj.npz` or `--support <out>_support.npz`, then normal QC.
- As a size check against PyNX, run on a scan where the answer is known first (known-answer test).

## What it gave in the reference analysis (2026)
- A moderately strained scan: all 4 starts converged to 47.2–47.9k voxels, the PyNX size (46k).
- A strongly strained scan: starts ended at 25–43k, best 39k, against about 60k known: the loss prefers a too-small object on strongly strained peaks, like the PyNX log-likelihood.
- A large, strongly strained particle: supports 3-5x too small (simulation with known answer and real data); used as a PyNX start (RAAR/ER without HIO) it gave worse strain than random starts (phase-gradient corr with the truth 0.07-0.32). Do not use ConvexAD as a start for large strained particles; prefer a fixed SEM/model hull.
