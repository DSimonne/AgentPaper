---
name: sxdm-5d-reflection
description: One reflection of a 5D-SXDM series at ID01 - inventory, drift, bad pixels and the Bragg peak as a 3D object, per-pixel q map, strain and tilt - with sxdm.campaign.reflection and the sxdm package. Use for every reflection before a tensor, when 5D maps look wrong, or when comparing with U. Oji's runner.
---

# One 5D-SXDM reflection

`python -m sxdm.campaign.reflection <name> inventory|drift|peak|qmap` (heavy steps: `python -m sxdm.campaign.jobs <names> peak,qmap 32`). Results in `PROCESSED_DATA/Claude/sxdm/<name>/`, with `<name>_qc.json` (code versions).

| Step | The user reviews |
|---|---|
| inventory | scans, grids, rocking range and step, energy, distance, counters with contrast |
| counter (`figures.counters`) | which counter shows the sample, which scans hold it (`fluorescence_in`) |
| drift | shifts, residual, far scan on the reference before/after |
| peak | summed frames, bad pixels, the 3D peak and its box, rocking curve, **voxels per eta map** |
| qmap | |q|, strain, tilt; valid area |

## Drift
- Fluorescence scans may map another area or grid (marker, odd/even scans): keep them on their own grid and convert shifts through µm (`drift.convert_shifts`, `shifts_between`).
- Shifts are applied while reading (`qpixel_map(..., shifts=)`), no shifted copies; points without data become NaN.
- Edge registration plateaus near 0.04 px; a plateau near 0.5 px = one scan flipping between roundings.
- **No fluorescence counter**: diffraction counters change contrast with eta (consecutive maps can anti-correlate) and their registration is nonsense. Set `drift_correction = false`, say the maps are not drift-corrected, ask for a fluorescence counter or marker next time.

## Peak
- Seed in the rocking contrast (`peaks.rocking_contrast`), not raw sums (flat background, bright detector rows, flux drift win there).
- Grow down to `peak_level` (3σ floor), keep all angles in the box, bridge module gaps when growing, mask them in the q map. Derive the level per reflection by looking.
- **Film on substrate**: the strongest voxel is often the sharp substrate peak, even 0.1 % away in |q|. Plot counts vs |q| and frames with |q| contours; set `peak_q_range` on the film; `peak_grow = false` keeps unconnected lobes (domains).
- **Rod crossing the detector with eta** (thin film, gradient along the normal; step larger than the peak width): each map shows the peak elsewhere and growth keeps one map. Lower `peak_level` until every map holds a part.
- Use peak voxels, not the whole box (background pulls the COM to the box centre).
- A peak cut at the end of the rocking range biases the tilt: flag it.
- With fluorescence-only scans in the file, load the diffraction scans only (`Dataset.load(path, scans=...)`).

## Comparing
U. Oji's runner and the tutorial helpers give the same q maps for the same voxels; compare after the fact and state each strain sign convention. Older id01lib used hc = 12398 eV Å (uniform -3.4e-5 in |q|).
