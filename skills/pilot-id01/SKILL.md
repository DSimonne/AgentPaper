---
name: pilot-id01
description: Pilot a BCDI beamtime at ID01 (ESRF) from the data being written - find particles in diffraction maps, write the BLISS commands to align on them (lab_piy, lab_piz, eta, centre of rotation), place the Bragg peak on the detector, check each step before the rocking curve. Use when hunting or aligning particles, after a map or mosaic, or when an alignment scan looks wrong.
---

# BCDI pilot (ID01, BLISS)

Read the master file while it is written (read-only, `HDF5_USE_FILE_LOCKING=FALSE`, skip entries raising `KeyError`/`OSError`/`RuntimeError`), decide the next step, write BLISS commands for the user. Never claim a motor moved: check the next scan's positioners. Rocking scans then go to `bcdi-workflow`. Every number below is a starting point: re-measure per beamtime.

## 1. Coordinates
- Piezo `pix, piy, piz` (µm) and hexapod `thx, thy, thz` (mm) sit on the eta circle; `pix // thx`, `piy // thy` on the sample. Mosaic: `X = 1000 thx + pix`, `Y = 1000 thy + piy`.
- `lab_piz` (vertical) moves (pix, piz) by (sin η, cos η); `lab_pix` (along beam) by (cos η, -sin η); `lab_piy = piy`. So `lab_x = pix cos η - piz sin η`, `lab_z = pix sin η + piz cos η`.
- Particle identity (flat sample): `S = 1000 (thx, thy, thz) + (pix, piy, piz)`, `U = Sx + Sz cot η`, `V = Sy`; compare at the same eta (U moves with cot η), tolerance ~6 µm in U, 3 µm in V.

## 2. Once per setup
- Detector calibration on the direct beam (sample out): small `amesh delta .. nu ..`, fitted with `detector_calibration_fit`; the master file holds a placeholder. The same mesh gives `pixels_per_degree` (rows/deg delta, cols/deg nu) and the direct-beam pixel: put them in the experiment's `[detector]` (`target_pixel`, `pixels_per_degree`, `gap_pixels`).
- Optics (OSA/CRL scans, slit gap vs beam size); a Siemens-star ptychography checks the probe.

## 3. Diffraction condition and detector placement
1. Substrate reflection first (orientation reference): wide `fscan eta`, then fine.
2. Particle reflection near specular. If the sample is tilted, follow the specular Q (nu for a sideways tilt, eta offset otherwise) or flatten with the hexapod first (`makeSampleFlat`). Off-specular hunting is an option, not the default.
3. Peak at (r, c) -> `delta += (r_t - r) / ppd_row`, `nu += (c_t - c) / ppd_col`; moving the detector does not change eta.
   - Target the detector region with the fewest bad pixels (check the pixel mask per chip; Maxipix 2x2: keep the crop on one chip, away from the gap cross). Use a lima ROI there as map/alignment counter.
   - Streaks (facets, rods) should leave the crop in as few directions as possible.

## 4. Find particles: maps in diffraction condition
- `asxdm pix .. piy ..` at the eta of the ensemble rocking maximum; mosaic by stepping thx/thy by the piezo range.
- `pilot.ParticleFinder`: rank on the **whole-detector sum** (`<det>_int`), not one ROI (peaks land anywhere); stitch, smooth 1 px, local maxima in 5x5 above background + 10 noise, integrate 7x7, rank.
- Store **thx, thy for pix = piy = 50 plus the map's piz and thz**; restore piz (or shift pix by -ΔSz cot η) when visiting, otherwise the beam misses the particle by tens of µm.
- Per candidate: peak pixel, delta/nu for the target region, shape hint `single` / `unclear` / `split` (a peak near a chip gap looks split). Hints do not predict phasing success.
- One eta catches only particles within ~±0.04° of their maximum: map at 2-3 etas (`dsxdm_3D(..., eta, -0.2, 0.2, 3)`) or accept the bias.
- Visit: `mv(thx, thy)` + piezo, quick `fscan eta`, zoom map if needed. No peak above background after two loops = not a particle.

### Substrate peak close to the particle reflection
- Calibrate 2θ on a θ-2θ scan (substrate d must come out right). Pixel -> angles: elevation `γ = delta - (row - r0)/ppd_row`, azimuth `nu - (col - c0)/ppd_col`, `cos 2θ = cos γ cos az`; ψ = sideways angle from the specular rod.
- Offset the detector in nu, map through ROI strips (one mosaic per nu); `pilot.RoiMapAnalyser`: rank each strip against its own background, merge spots across strips, keep |ψ| >= 0.6°, `band_ratio` <= 1 (not on the specular streak), `spot_pixels` >= 4 (zingers), not at the edge, substrate spot off the detector.
- Rock with an attenuator and/or asymmetrically away from the substrate node. For asymmetric reflections check the delta limit; angles from `cdiutils.simulation.SupportedCrystal.reflection_angles()` (branch `winterbottom`). phi: set on the first asymmetric peak.

## 5. Align (2-3 loops)
```python
ID01newdataset("ALIGNMENT")
fscan(eta, eta0 - 0.2, 0.01, 40, 0.1); goto_peak()
dscan(lab_piy, -3, 3, 30, 0.1); goto_peak()
dscan(lab_piz, -3, 3, 30, 0.1); goto_peak()
```
- Maximum at a scan edge: rescan centred there with a doubled range, never just `goto_peak` (it walks).
- Converged when two loops agree within 0.1 µm (lab_piz), 0.3 µm (lab_piy), 0.01° (eta) and counts stop rising. A much wider peak than the beam = two particles or a blob edge.
- Unattended: `align_particle_robust()` on its own `align` ROI around the target pixel: picks the peak nearest the start position, goes to its half-maximum centroid, one rescan on an edge, eta -> phi (asymmetric only) -> lab_piy -> lab_piz until 0.005° / 0.3 µm / 0.1 µm, then `center_peak()`. Avoid `goto_cen` unattended (session counter).

## 6. Centre of rotation (before the rocking curve)
- lab_piz peak at three etas (±0.08°); slope s (µm/deg) = (π/180) x distance downstream of the axis. Correction `umvr(lab_pix, -s * 180/pi)`. **Check the sign on the next data**, not on the macro text.
- If the axis sits at a fixed `lab_x`, `umvr(lab_pix, -lab_x)` centres a particle without measuring; re-check with one COR.

## 7. Rocking curve
`ID01newdataset("BCDI")`, `ascan eta max-0.5 max+0.5 150 2` (or `dscan`), then `goto_peak()`. The watcher assigns scans to particles by (U, V). Unattended series: loop {align with try/except} -> BCDI scan; `d2scan(eta, delta)` without goto_peak.

## 8. Report
Peak position in the target region, counts vs the previous scan of the particle (x10 drop = particle out of beam), identity (U, V), COR slope. Ready to phase = alignment converged, COR within ~10 µm, peak in the target region.

## Code (the toolkit's `pilot` package, not cdiutils; tests against a mock BLISS session)
- `ParticleFinder` (load_maps, stitch, find_candidates, priority_order, to_bliss, plots); `AlignmentChecker` (scan_peak, scan_table, centre_of_rotation, particle_coordinates); `RoiMapAnalyser` (load_set, find_candidates, selection, bliss_positions, to_bliss, plot_particles). Settings from `[detector]`.
- BLISS side `bliss_pilot.py`, deployed to `SCRIPTS/pilot/` with `pilot.deploy_bliss_script()`, run by the user only: `load_particles`, `go_to_particle`, `center_peak`, `align_particle`, `align_particle_robust`, `make_align_roi`, `find_peak_in_eta`, `go_align_measure`, `measure_particles(numbers, rocking, ..., robust=True)` (each particle in try/except, attenuator hooks, log).
- After a map: candidates notebook -> `SCRIPTS/pilot/particles_<map>.py` -> in BLISS `load_particles(...)`, `go_align_measure(n)`.
