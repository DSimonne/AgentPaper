---
name: sxdm-detector-rois
description: Separate several detector features in an SXDM map (domain or phase peaks, split peaks, streaks) and show where each comes from - detector-ROI maps in one pass, dominant-ROI map, NMF, profiles. Use when frames hold more than one feature, or for ROI, phase, domain or NMF maps.
---

# Detector ROIs in SXDM maps

Notebook `sxdm_detector_rois`; code `sxdm.process.rois`.

1. Draw boxes in `sxdm_inspect` (printed as `(x, y, width, height)`, x = column) into `ROIS`.
2. `rois.detector_roi_maps(path, scan, ROIS)`: all ROI maps from one read.
3. `rois.composite(maps)`: colour = dominant ROI (normalised log), brightness = total.
4. `rois.nmf_components(maps, n_components, random_state, max_iter)` and `rois.band_profile`.

## Don't over-read
- The dominant-ROI map depends on the normalisation (a weak ROI wins where all are weak): show the individual maps beside it.
- NMF is not unique: compare seeds and component numbers, interpret what is stable, through the ROI weights; raise `max_iter` until it converges.
- Keep boxes off module gaps and hot pixels, or mask them.
- `get_sxdm_pos_sum(mask_detector=...)`: True = excluded.
