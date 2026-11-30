---
name: dfxm-layers
description: DFXM line-beam layer stacks (one BLISS dataset per samz layer) - checking what the macro really stepped, per-layer moments into a stacked volume with run_layer_stack.py, sections layer vs column, and what the layer and row axes mean before any sample-frame volume. Use for layer scans, 3D DFXM volumes, or when a layer macro's output looks like repeats.
---

# DFXM layer stacks

## Before computing
- List the layer datasets and their scans (`<series>_<layer>_1.1`, `_0002_1.1`, ...): `DFXMSeries(master, f"{prefix}_{layer}", scan_pattern=re.escape(...) + r"_(?:(\d{4})_)?1\.1$")`.
- **Check every motor the macro claims to step** (positioners of each scan, frame sums): a layer macro can leave chi fixed, so the "mosaicity" scans are repeats. Then sum them (more statistics, mu only) and say there is no chi axis.
- Find the line rows (row profile of a summed layer) and keep a band around it (`roi`), not the full frame.

## Computing
`python dfxm/scripts/run_layer_stack.py <master> <out.h5> <prefix> <first> <last> <outer_motor> <layer_motor> <y0> <y1> '<scan regex suffix>'` on a CPU job: per-layer moments stacked as `maps/<name>` (layer, row, column) with `layer_positions`. Scan discovery over a large master file dominates the time (~1 min per layer).

## Reading
- Sections `report.layer_sections`: median over a band of rows around the brightest row, layer motor vs column; tilt, FWHM, or strain (strain stacks: give the pixel and d1).
- Thin high-FWHM rows at the same detector rows in every layer are beam edges, not sample.
- Planar features crossing a section at an angle (intensity and FWHM) are candidate walls or slip bands: confirm in neighbouring layers before naming them.

## Geometry (do not guess)
How samz and the rows inside the line image map onto depth and position along the beam depends on the line-beam geometry (incidence angle, focus, which direction is scanned). Keep motor and detector coordinates until it is written down by the scientist; no sample-frame volume or depth claim before that.
