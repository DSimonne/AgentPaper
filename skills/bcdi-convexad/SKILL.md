---
name: bcdi-convexad
description: BCDI phase retrieval with ConvexAD (convex polyhedral support, flat amplitude, gradient descent; Masto et al. 2026) for low-photon or strongly phased convex particles, as a size/shape estimate or as the start of an ER refinement. Use when free-support PyNX fails or disagrees, when the photon count is low, or when the user asks for ConvexAD.
---

# ConvexAD

Method: Masto et al., arXiv:2611.05020 (2026). Support = intersection of N half-spaces
(sigmoid edge, steepness eps), amplitude flat inside and set by Parseval, phase free per
voxel on a grid half the data size (oversampling 2). Loss (Eq. 5, p. 6) = normalised MAE +
alpha x sum(support) + beta x TV(phase). Many restarts in parallel; the lowest loss wins;
then ER refinement (p. 7, 14).

## Before starting
- The method is the public JAX package `convexad` (github.com/matteomasto/convexad,
  `convexad.reconstruct`). The TensorFlow copy (`convexad_tf`) is older: do not judge the
  method on it.
- Check that `convexad` and `jax` (with a GPU) import in the environment of the route in use,
  and that PyNX imports where the ER refinement will run. If `convexad` does not import, say
  so and stop: do not install it into a shared environment, ask who maintains it.
- JAX runs on an x86 GPU partition (`compute.x86_gpu_partition`), never p9gpu; GPU jobs count in
  the GPU budget. If ConvexAD and PyNX live in different environments, run
  them as separate jobs that exchange the object as an npz (data shape, complex).

## Settings that matter (in this order)
1. **Mask.** The package loss has no mask: detector gaps and bad pixels are fitted as data and
   distort the outline (too thick, angular sides on a known plate). Before calling
   `reconstruct`, replace `convexad.losses.mae` by an MAE over the unmasked voxels only
   (sum(|Iobs - Icalc| w) / sum(Iobs w), w = 1 - mask; `fourier_loss` looks it up at trace
   time) and set the masked voxels to zero; or inpaint the gaps first.
2. **alpha (support-size weight), per particle.** The paper gives no value. The package
   default 0.8 multiplies the unnormalised voxel sum and empties the support; alpha = 0 lets
   the polyhedron grow several times too large at almost the same MAE. Scan alpha on a log grid
   around (data term) / (expected support voxels), typically 1e-6 to 3e-5. Choose the MAE
   minimum, then check it (below).
3. **Iterations and restarts.** Strong phase (> ~4 pi) needs more than "several hundred"
   steps: raise to 3000-4000 steps and 64 restarts before concluding it fails.
4. N (half-spaces), eps, phase type: secondary once 1-3 are right (N 64-256, eps 0.3-0.6,
   free or displacement phase gave the same particle). More half-spaces for rounded sides.
   beta 0.01 (package demo).

## Checks before trusting a result
- **Known answer first:** run the same settings on a scan of the same session with a
  validated reconstruction; require the same object in 3D.
- **Judge shape in 3D**, never on one cut centred on each object: after aligning the two
  objects (integer shift and twin), compare the supports (Dice overlap, volume ratio,
  extents along the principal axes) and draw three cuts at the same positions with both
  outlines.
- **Physical size:** the object must match the fringe spacing of the data (lambda D / p /
  period). An MAE minimum at an object far smaller than the fringes imply means the data are
  not a uniform convex crystal (domains, faults): stop, ConvexAD does not apply.
- A flat MAE over a wide range of alpha (no minimum) means the same.
- Loss values are not comparable to the paper's: score all runs and methods with one
  normalised MAE (calculated intensity scaled to the observed total, masked voxels left out).

## Refinement and final object
- Keep the K best restarts (`ReconstructionResult.all_params`, ranked by `all_losses`),
  refine each with 300 ER (support update every 50 cycles restricted to the border, InitPSF
  fwhm 0.5, tv 0.05, the mask passed to PyNX), combine by mode decomposition, as for PyNX runs:
  compare modes with modes.
- Do not add modulus smoothing to that ER: starting from the soft ConvexAD edge, it drags weak
  border voxels in and makes the modulus less homogeneous.
- The package demo sets `support_update_border_n`, but `CDI_one_reconstruction` reads
  `update_border_n`: set the latter.
- With a PSF, PyNX `LLK() * cdi` is wrong in PyNX <= 2026.2 (FFT scale missing in the PSF
  convolution): report the LLK printed during the cycles unless the PyNX in use has the fix.

## Limits
Concave or detached multi-domain objects, twins and stacking-fault domains cannot be
represented (paper p. 13): use the result as an outline only, or not at all.
