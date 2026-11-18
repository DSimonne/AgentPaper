---
name: bcdi-surface
description: Choose the surface (isosurface) of a BCDI reconstruction and check the surface voxels, per particle, before any surface, facet or depth analysis. Use after phase retrieval and before post-processing results are interpreted, and whenever surface strain, facet strain or volumes are compared between scans.
---

# Surface of a BCDI reconstruction

The surface voxels carry the surface and facet strain, so the support must follow the real surface. There is no general rule: decide it **per particle**, from that particle's data, and say what it rests on (the expert's rule: never generalise from one particle, adapt to each).

## Steps
1. Amplitude histogram of the mode: the left foot of the bulk peak (cdiutils `find_isosurface`) is the starting point.
2. Look at the support against the amplitude (cuts through the particle) and the outline (convex hull at the steepest part of the edge, about 0.4). If the foot crops the edge, lower it for that particle. The fill fraction 0.88 of the outline was calibrated on the expert's visual review of 8 scans of one particle; it is not a rule for other particles.
3. Several domains (twins, a planar gap): never let the support bridge the gap (physically wrong). A bridged boundary shows as a stripe of high heterogeneous strain on the slices; a correct surface leaves a gap there. Two ways, then count the regions of the support:
   - Raise the level until the boundary is cut: for each validated scan of the particle, the lowest level at which the support splits into the domains (labels of `amplitude / max > level`, pieces > 5 % of the volume). Take one level for the whole particle just above the highest split level of its validated scans (second dataset: one particle split at 0.225-0.425, used 0.45; another at 0.175-0.30, used 0.35, set after the expert found 0.2 too low). A scan that still bridges at that level is flagged, not used to raise it.
   - Or normalise each domain to its own plateau (cdiutils `normalise_domains`) and cut each at the same fraction (0.40 for the twinned particle of the reference analysis), when the domains have different plateaus.
   - Locate and check the boundaries themselves with cdiutils `find_planar_defects` (branch planar-defects): angle to the measured direction, number of boundaries, spacing (a {111} twin boundary is at 70.5 deg to a [111] top facet).
4. Checks before using surface voxels:
   - repeat scans of one state: volume and Dice agree (volume spread fell from 8.8 to 2.6 % on the twinned particle with the per-domain surface);
   - surface-layer values compared with the layer 1.5–2.5 voxels deeper along the normal (`facet_series.py`), and repeat-scan scatter of the surface values;
   - show the choice to the user (amplitude cuts, histogram with the chosen level) and let them judge, as was done in the reference analysis.
5. Record the isosurface per scan (`S<scan>_qc.json`, final csv) and keep it the same for all quantities compared between scans.

## Notes
- A low threshold puts the surface in the blurred tail and smears it; reproducibility alone always prefers the lowest level, so it cannot choose the level by itself.
- Volumes at the surface are not comparable between scans with different thresholds; compare outlines (hull at the steepest edge) instead.
