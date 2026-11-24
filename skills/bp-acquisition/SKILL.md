---
name: bp-acquisition
description: Plan and check 3D Bragg ptychography acquisitions at ID01 (grid and real overlap, amesh vs step_mesh counting, footprint, field of view, rocking step, Maxipix limits, drift maps, probe scan) and read back what was measured. Use before or during a BP beamtime, when writing a BP macro, or before reconstructing a BP dataset.
---

# Bragg ptychography acquisition

Never run BLISS: write the macro, check it, the user runs it.

## Read back first
`EXPERIMENT=<folder> python -m ptycho.inventory` (scalar counters only, fast): grid, steps, encoder scatter, cost per point, photons per angle, overflow / dead-time flags, optics; then `ptycho.figures.acquisition_table` for real overlaps. Before any reconstruction or trusting a label.

## Grid and overlap
- `amesh` / `dmesh_3D` take n **intervals** (step = range/n); `step_mesh` / `step_mesh_3D` take n **points** (step = range/(n-1)). Same arguments give a coarser step_mesh grid.
- Footprint: along the beam FWHM_v / sin(eta), across FWHM_h. Overlap = 1 - step/footprint per direction; aim at 50-70 % (fails below ~35-40 %).
- Field of view: at least one footprint of margin around the crystal (edges reconstruct worse, Li et al., Nat. Commun. 12, 7059 (2021), p. 5); size the crystal first with a BCDI rocking curve.
- step_mesh encoder positions have a constant start offset and nm scatter: use the recorded positions. At >= 0.25 s step_mesh may not record them (`positions_complete` in the inventory): dry-run 3 angles at the planned exposure first; also check that `ct()` before the first `step_mesh_3D` and the point counts are accepted.

## Rocking step
Li et al. 2021, Eq. 12 (p. 11): Δθ <= λ / (2 cos θB [T cos 2θB + W cos θB]) (T thickness, W beam width). A coarser step works with braggptycho `upsampling`. Cover the whole rocking curve.

## Detector (Maxipix, Ponchut et al., JINST 6, C01069 (2011))
- 11810 counts per pixel and frame (sec. 3.5, p. 6); dead time 1.2 µs, non-paralysable, loss = N x 1.2e-6 at N counts/s (sec. 3.3, p. 5). Put `counter_depth`, `dead_time` in `[detector]`.
- `amesh` accumulates (no overflow); `step_mesh` does not: keep the brightest pixel below the depth or attenuate. Dead-time loss at the peak can reach 10-34 % even at 0.03 s: filter the central angles.

## Drift
- Drift maps at the same eta before and after each dataset; measure drift by the centre of mass of the particle footprint, not phase correlation.
- Check the after-map still holds the particle and the rocking curve still has a peak (a flat curve = crystal lost). Re-centre eta between datasets if it drifts by a sizeable fraction of the rocking width.

## Probe
Siemens star, same optics, slits and OSA (`bp-probe`); redo after any OSA/FZP change.
