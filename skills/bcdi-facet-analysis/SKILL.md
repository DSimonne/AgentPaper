---
name: bcdi-facet-analysis
description: Find and index BCDI facets from the surface-normal density, treat internal surfaces (twin boundaries, gaps) separately, group by symmetry, follow facet strain and size through conditions. Use after the surface is validated, or for facet/twin-boundary questions.
---

# Facet analysis

Only after QC and `bcdi-surface`. Read the surface postprocessing (`S<scan>/surface_<window>/`, weak window, experiment parameter `postprocessing.apodize_surface`), not the main outputs: a strong apodization widens the edge and rounds facets (`surface_post.py` adds the set to existing results). Needs `FacetDensityAnalyser`, not in the released cdiutils (0.2.1): check it imports first; if not, say so and stop. Code: `cdiutils.facetanalysis.FacetDensityAnalyser` (`analyse`, `from_reference`, `statistics`, `scan_peaks`, `summarise`, `persistent_new_facets`, plots); the notebook only calls these. Reference scan = `facet_reference` in `particles.json`.

1. **Facets = peaks of the normal density** (Grothausmann et al., Ultramicroscopy 122, 65 (2012), pp. 4-5): normals from the support smoothed 1.5 voxels, outer layer; von Mises-Fisher kernel 3°, Fibonacci grid; peaks with >= 60 voxels within 5°, 8° apart. Spectral clustering into a fixed number gave indices 10-19° off: don't.
   - Small particles (~2000 surface voxels): assign normals to the nearest low-index direction (tolerances of 3) and compare each family's surface share with chance (toolkit function `bcdi.flat_facets.index_normals`); report only families above chance in every repeat scan.
2. **Orientation**: top = measured reflection direction (check |Q| and its tilt). Fit one rotation about the top on low-index peaks (a planar gap must be {111}), refine by weighted Kabsch on all indexed facets; reject if the top tilts > 2°.
3. **Index against chance**: {100}, {110}, {111} within 4°, index 2 within 2.5°, index 3 within 1.5° (~3-5 % chance each); otherwise "vicinal", followed by its direction.
4. **Symmetry**: orbits of the symmetry keeping the top (for [111]: C3v, permutations of hkl with signs kept). Equivalent facets in the same environment should match; spread beyond repeat scatter = different environment (Simonne et al., Appl. Catal. B 383, 126055 (2026), p. 9).
5. **Internal surfaces**: gap faces are never facets; label both sides (+n, -n), follow strain, d-spacing, size, index, roughness; compare with the parallel external facet. If both sides diffract into the measured peak, a Σ3 twin across that {111} is excluded (twinned (111) 38.9° away): thin twinned lamella or faulted region.
6. **Series**: voxels within 5° of reference facets, patches >= 30 voxels; strain (`het_strain_from_dspacing`) and d-spacing in the outer layer and 1.5-2.5 voxels below; repeat-scan scatter; a new facet only if found in every repeat of a state. Pole figures (`cdiutils.analysis.pole_figure`; CXI (z, y, x) -> xu (x = z, y = x, z = y)).
