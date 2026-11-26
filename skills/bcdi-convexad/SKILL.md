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
2. **alpha (support-size weight), per particle.** The paper gives no value; the package README
   says 0, the code default is 0.8. 0.8 multiplies the unnormalised voxel sum and empties the
   support; alpha = 0 works on some particles but lets others grow several times too large at
   almost the same MAE. Scan alpha on a log grid
   around (data term) / (expected support voxels), typically 1e-6 to 3e-5. Choose the MAE
   minimum, then check it (below).
3. **Optimiser settings of the package README, not only the paper's Methods:**
   `phase_type="displacement"` (with the reflection's hkl), `clip_norm=1.0`, eps 0.8,
   beta 0.01, 32 restarts, 2000 steps. With the free ("grid") phase and no clipping, strong
   phase (> ~4.5 pi) stalls in wrong polyhedra even at 3000 steps; with these settings it was
   solved to ~5.5 pi. Read the README and demo of the installed version before running.
4. **Data as the authors used them.** Bin only when GPU memory forces it, and say so: the
   object fitted to binned data and zero-padded to the full grid refines badly (peaked
   modulus). N 64-256; more half-spaces for rounded sides.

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
  refine each with 300 ER (ScaleObj first, support update every 50 cycles restricted to the
  border, InitPSF fwhm 0.5, tv 0.01 as the demo, the mask passed to PyNX), combine by mode decomposition, as for PyNX runs:
  compare modes with modes.
- Check the support after ER against the ConvexAD outline: at the strongest phases ER can
  shrink the object (amplitude drops where the phase varies fastest) while Eq. 7 improves.
  Control the ER chain once by refining a known-good ConvexAD object (e.g. the authors').
- Do not add modulus smoothing to that ER: starting from the soft ConvexAD edge, it drags weak
  border voxels in and makes the modulus less homogeneous.
- The package demo sets `support_update_border_n`, but `CDI_one_reconstruction` reads
  `update_border_n`: set the latter.
- With a PSF, PyNX `LLK() * cdi` is wrong in PyNX <= 2026.2 (FFT scale missing in the PSF
  convolution): report the LLK printed during the cycles unless the PyNX in use has the fix.

## Limits
Concave or detached multi-domain objects, twins and stacking-fault domains cannot be
represented (paper p. 13): use the result as an outline only, or not at all.
