---
name: bcdi-surface
description: Choose the BCDI isosurface per particle and check the surface voxels. Use after phasing and before any surface, facet, depth or volume comparison.
---

# Surface of a BCDI reconstruction

Decide per particle, from its own data, and state what the choice rests on.

1. Start at the left foot of the bulk amplitude peak (cdiutils `find_isosurface`).
2. Compare support and amplitude cuts with the outline (convex hull at the steepest edge, ~0.4). Lower the level if the foot crops the edge.
3. Several domains (twin, planar gap): the support must never bridge the gap (a bridged boundary shows as a high-strain stripe). Either
   - raise the level just above the highest level at which the validated scans split into their domains (pieces > 5 % of the volume), one level per particle; flag scans that still bridge; or
   - normalise each domain to its own plateau (`normalise_domains`) and cut at one fraction.
   Check boundaries with `find_planar_defects` (angle, number, spacing; a {111} twin plane is 70.5° from a [111] top).
4. Checks: repeat scans agree in volume and Dice; surface layer vs the layer 1.5-2.5 voxels deeper; show amplitude cuts and the histogram with the chosen level to the user.
5. Record the level per scan (`S<scan>_qc.json`) and keep it fixed for every compared quantity.

Notes: a low level smears the surface, and reproducibility alone always prefers the lowest level. Compare volumes only at equal level; otherwise compare outlines.
