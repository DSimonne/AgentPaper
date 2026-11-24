---
name: sxdm-live-inspection
description: Look at SXDM data during an ID01 beamtime - datasets and scans, counter browser, map <-> detector, frame sums, mosaics, 5D rocking-series quick look, RSM of rocking scans - with the sxdm viewers and notebook templates. Use while data come in, to decide the next measurement, or to replace a user's live notebook.
---

# Live inspection of SXDM data

| Notebook | What | Package |
|---|---|---|
| `sxdm_inspect` | datasets, scan table, counter browser, map <-> detector, frame sums | `sxdm.io.bliss.get_scan_table`, `sxdm.widgets.bliss.InspectSXDMCounter`, `Inspect4DSXDM`, `get_sxdm_frame_sum` |
| `sxdm_mosaic` | tiles at hexapod positions, any counter / monitor | `sxdm.io.mosaic.Mosaic`, `sxdm.widgets.mosaic.MosaicViewer` |
| `sxdm_rocking_series` | counts vs eta and vs scan, browser, GIF | `get_counter_sxdm`, `sxdm.plot.gif_sxdm` |
| `sxdm_rsm` | gridded q space: projections, slice, line cut | `id01lib.xrd.qspace.bliss.get_qspace_gridded`, `sxdm.widgets.rsm.RSMViewer` |

## Rules
- Mosaic: X = 1000 thx + sign·pix, Y = 1000 thy + sign·piy (µm); hexapod names vary (`Mosaic` takes the first present); check signs once per beamtime.
- Draw tiles at measured positions; `Mosaic.stitch` only for overlapping tiles.
- A scan being written is zero-padded (`get_counter_sxdm`) or left out (`Dataset`): Reload when it ends.
- RSM without offsets is relative.
- Not the pilot's `ParticleFinder` (BCDI particles, `pilot-id01`).
