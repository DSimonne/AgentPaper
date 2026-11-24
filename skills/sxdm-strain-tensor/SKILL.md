---
name: sxdm-strain-tensor
description: Strain tensor and lattice rotation from three or more non-coplanar 5D-SXDM reflections of the same area - aligning reflections, reciprocal basis per point, cell, polar decomposition, reference cell and checks (labels, handedness, common area). Use after each reflection has its q map, or for strain tensor, shear, tilt or twist maps.
---

# Strain tensor from several reflections

`python -m sxdm.campaign.tensor` (`[sxdm.tensor]`), on `sxdm.process.tensor` (`reciprocal_basis`, `direct_basis`, `cell_parameters`, `reference_cell`, `strain_rotation`, `deformation_tensors`).

| Step | The user reviews |
|---|---|
| q map of each reflection (`sxdm-5d-reflection`), same method | each map alone |
| align reflections (measured one after the other) | shifts, overlay, common area |
| cell per point: q_i = B* h_i (least squares beyond 3), A = 2π B*^-T | a, b, c, angles; mean cell vs material |
| F = A A0^-1 = R U: strain U - I, rotation R vs mean orientation | six strain, three rotation maps |

## Checks
- **Labels**: compare the angles between the mean q of the reflections with the cell before running; a wrong label (e.g. 24-2 for 422) gives a left-handed cell (`lefthanded_points`) or a mean cell far from the material. A reflection several tenths of a degree off while its |q| fits = a tilted domain: one lattice cannot fit the set.
- Reflections must span 3D; same q convention (geometry, energy, offsets). Without angle offsets the tensor is relative to the average cell (`reference = "average"`).
- **Alignment**: fluorescence pictures (default) or |q| maps (`align_on = "qmap"`): run both. A surface marker misses the parallax of a buried layer (moves with phi). If no shift, flip or rotation makes the maps correlate, there is no tensor: say so.
- In-plane strain lobes that copy the rotation maps = rotation leaking into strain (different tilts seen, e.g. a cut peak): trust out-of-plane strain and rotations only.
- Fluorescence on its own grid: convert shifts through µm.
- Literature values (Poisson ratio, lattice parameters) need a checked citation with page; the package takes them as arguments.
