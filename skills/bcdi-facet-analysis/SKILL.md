---
name: bcdi-facet-analysis
description: Final step of a BCDI analysis: find and index the facets of a crystal from the density of its surface normals, treat internal surfaces (twin boundaries, planar gaps) on their own, group facets by symmetry around the measured direction, and follow their strain, size and appearance through the conditions. Use once reconstruction quality and the surface are validated (bcdi-surface), for dewetted or faceted particles, or when the user asks about facets, twin boundaries or facet strain.
---

# Facet analysis

Only after the reconstructions pass QC and the surface is checked (bcdi-surface): facet values come from the outermost voxels.

Code: `cdiutils.facetanalysis.FacetDensityAnalyser` (branch `facets` of David's cdiutils until merged into `dev`): `analyse()` on a reference scan, `from_reference()` for the others, `statistics()`, `scan_peaks()`, `summarise()`, `persistent_new_facets()` and the plotting methods. Tests: `tests/test_facet_density.py`. In the reference analysis the batch drivers are `facet_index_ref.py <p>` and `facet_series.py <p>` (run through `run_particle.sh <p> facets`), and `build_facet_notebook.py <p>` makes the notebook, which only calls class methods. The reference scan is `facet_reference` in `particles.json`.

## 1. Facets = peaks of the normal density (after FacetAnalyser)
Grothausmann et al., Ultramicroscopy 122, 65 (2012): facets are peaks of the density of surface-normal orientations on the unit sphere ("Gaussian splat", PDF p. 4–5), so the number of facets comes from the data, not from a chosen cluster count.
- Normals: gradient of the support smoothed over 1.5 voxels, outer voxel layer.
- Density: von Mises–Fisher kernel, 3° wide, on a Fibonacci grid; peaks = local maxima with at least 60 voxels within 5°, 8° apart.
- cdiutils `FacetAnalysisProcessor` (spectral clustering into a fixed number) was tried first: its automatic indices were 10–19° off on a twinned particle. Its bug fixes are on the cdiutils topic branches (split from the old devel-claude, tag `archive/devel-claude`).

### Small particles
With only a few thousand surface voxels (e.g. a 250 nm particle at 10 nm voxels), the default density peaks (min_count 60) find only the interface, and lowering min_count gives side peaks that change between repeat scans. Then assign every surface normal to the nearest cubic direction with the tolerances of section 3 and compare each family's share of the surface with the share expected for isotropic normals (chance). Report only the families above chance in every repeat scan; the rest of the surface is rounded at that resolution.

## 2. Orientation
- Top = the measured specular reflection: (111) → [111]; (200) → [100] ((100) is forbidden in fcc). Check |Q| against the d-spacing and the tilt of Q from the vertical.
- One rotation about the top is fitted on the peaks with the low-index families, a planar gap being required to be a {111} plane; then refined by a weighted Kabsch fit on all indexed facets, rejected if it tilts the top by more than 2°.

## 3. Indexing with a chance level
With 2–4° precision on the normals, a random direction falls within 4° of a {100}/{110}/{111} direction 3 % of the time, but within 4° of some direction up to index 3 34 % of the time. So: lowest index first, {100}, {110}, {111} within 4°, index 2 within 2.5°, index 3 within 1.5° (about 3–5 % chance each, `facet_tools.INDEX_LEVELS`, `chance_level`). Otherwise the peak is "vicinal": still a flat region, followed by its measured direction.

## 4. Symmetry
Facets equivalent by the symmetry that keeps the top in place form an orbit: for [111], the 3-fold axis and three mirrors (C3v), i.e. the permutations of (h, k, l) with signs kept (`facet_tools.orbit_label`). Equivalent facets in the same environment should have the same strain; a spread inside an orbit beyond the repeat-scan scatter points to a different environment (substrate, planar defect, facet size). Simonne et al., Appl. Catal. B 383, 126055 (2026), p. 9: same facet type in different environments differs, symmetry-equivalent facets similar.

## 5. Internal surfaces
The faces of a planar gap (twin lamella) look into the particle, not outside: they are never facets. Both faces are labelled (sides +n and −n of the plane normal) whatever their orientation, and followed on their own: strain, d-spacing, size, plane index and misfit, position from the centre, roughness. Compare them with the external facet parallel to the plane. Crystallography: if both sides of a gap diffract into the measured peak, a Σ3 twin across that {111} plane is excluded (the twinned (111) would be 38.9° away), so the gap is most likely a thin twinned lamella or faulted region.

## 6. Through the series
- Each scan: voxels assigned to the reference facets within 5° and in connected patches of at least 30 voxels; strain (`het_strain_from_dspacing`) and d-spacing in the outer layer and 1.5–2.5 voxels below; share of the facet next to the gap.
- Reliability: outer layer against the layers below, repeat-scan scatter per facet.
- Appearance: density peaks searched again in every scan and matched to the reference; a new facet is reported only if found in every repeat scan of a state.
- Reciprocal space: pole figures of the reference Bragg peak (`cdiutils.analysis.pole_figure`, axis "2", xrayutilities frame) with the facet normals (CXI (z, y, x) → xu (x = z, y = x, z = y); streaks are centrosymmetric).
