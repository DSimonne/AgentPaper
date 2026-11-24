---
name: sxdm-acquisition
description: Plan and check SXDM measurements at ID01 - reflection angles, map step vs beam, times, fluorescence drift marker, rocking range and step, mosaic positions, zone-plate focus series (caustic), reading back what was measured. Use when preparing SXDM or 5D-SXDM, writing its BLISS commands (printed, never run), or judging a dataset.
---

# Planning and checking SXDM

Notebooks `sxdm_planning` (angles, times, mosaic) and `sxdm_caustic`. Never run BLISS: print commands.

## Before measuring
- **Angles**: `sxdm.utils.general.calc_refl_id01(hkl, material, ip_dir, oop_dir, energy_eV)`; check with nu = 0 that delta = 2θ. In-plane reflections are unreachable with nu fixed (the fit returns zeros silently).
- **Step vs beam**: features below ~2 map steps are not resolved; to see a sub-µm beam, scan an edge at 50-100 nm steps.
- **Time** = points x (exposure + overhead); measure the overhead on the first map.
- **Drift marker**: a fluorescence counter with a sharp feature in every scan, or fast fluorescence maps between diffraction maps; write `fluorescence_in`, `fluorescence_counter` in the experiment's parameters. Without it the 5D maps cannot be drift-corrected or aligned between reflections.
- **Rocking range and step**: cover the whole peak of every region plus tails; step a fraction of the rocking width (measure it with a fine `fscan eta` first). A step larger than the width undersamples the peak (coarse tilt; a film rod jumps across the detector between maps).
- **Tensor**: >= 3 non-coplanar hkl on the same area, each with the drift marker; check the labels against the UB before measuring; a reference (substrate) peak for angle offsets if absolute values are needed; keep the film peak whole on the detector.

## Mosaics
Tiles at hexapod positions (`thx`, `thy`; `tobx`, `toby` in older data) one map width apart; print `umv` + map commands. Check once that features continue across tile edges.

## Focus series (caustic)
Same area at several `fzpx` (fzpy/fzpz may move too): `sxdm.campaign.caustic.CausticViewer` gives edge width (erf fit; unresolved below half a step), sharpness and image shift vs focus. A shift growing with `fzpx` = optics axis not along the beam.

## Reading back
After each dataset: `sxdm_inspect` and `python -m sxdm.campaign.reflection <name> inventory`. Only finished maps are used (end_reason SUCCESS); datasets can mix map sizes and fscans: set `scans = [...]`.
