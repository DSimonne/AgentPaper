---
name: pilot-id01
description: Pilot a BCDI beamtime at ID01 (ESRF) from the data being written - find particles in diffraction maps, write the BLISS commands to align on them (lab_piy, lab_piz, eta or phi, centre of rotation), place the Bragg peak on the detector, check each step before the rocking curve. Use when hunting or aligning particles, after a map or mosaic, or when an alignment scan looks wrong.
---

# BCDI pilot (ID01, BLISS)

Read the master file while it is written (read-only, `HDF5_USE_FILE_LOCKING=FALSE`, skip entries raising `KeyError`/`OSError`/`RuntimeError`), decide the next step, write BLISS commands for the user. Never claim a motor moved: check the next scan's positioners. Rocking scans then go to `bcdi-workflow`. Every number below is a starting point: re-measure per beamtime.

## 1. Geometry and coordinates
- Lab frame: x along the beam (downstream), y horizontal, z up. Huber 4-circle, mu = 0.
- Sample stack (bottom to top): eta (about y) -> phi (about z at eta = 0, tilts with eta) -> hexapod `thx, thy, thz` (mm) -> piezo `pix, piy, piz` (µm); `pix // thx`, `piy // thy`, `piz // thz`. Mosaic: `X = 1000 thx + pix`, `Y = 1000 thy + piy`.
- Detector: nu (about z, horizontal scattering) carries delta (about y, vertical). All four circles left-handed: `R_axis(angle)` = right-handed rotation by -angle. `Q_lab = R_y(eta) R_z(phi) Q_sample`; `k_f = k R_z(nu) R_y(delta) x`, `Q = k_f - k x`; positive delta sends the beam up, positive nu towards -y; `cos 2θ = cos δ cos ν`. xrayutilities: `QConversion(['z-','y-','z-'], ['z-','y-'], [1,0,0])` (mu, eta, phi; nu, delta).
- `lab_pix, lab_piy, lab_piz` are pseudo motors (move the sample along lab axes using eta and phi; each moves several piezos). phi part (checked at eta = 0): `lab_pix = pix cos φ + piy sin φ`, `lab_piy = -pix sin φ + piy cos φ`, `lab_piz = piz`, so `lab_piy = piy` only at φ = 0. eta part: `lab_x = x cos η - z sin η`, `lab_z = x sin η + z cos η` on the phi-rotated (x, y, z). Read `lab_*` from the positioners rather than recomputing.
- Rocking motor set by the reflection: specular (Q along the phi axis) -> eta only; in-plane -> phi only; off-specular -> eta or phi (multi-Bragg: eta fixed at θ of the specular, phi brings the other reflections; condition `2k x·Q_lab + |Q|² = 0`). Use that motor (`ROCK`) for alignment, centre of rotation and rocking curve.
- Hexapod rotations `rhx, rhy` pivot about thx = thy = thz = 0 (defined to ~50 µm). Their axes and senses are not settled: id01-core `ID01psic` and xsocs use rhx = `y+`, rhy = `x-`, while a user stated "right-handed about x, y". The hexapod sits on phi, so its axes turn with phi. Before using rhx/rhy in a correction, make one small move and check which way the peak goes. A sample at distance d from the pivot moves by d·Δθ (rad), **not shown by any motor readback**: re-align after a rotation, never calibrate delta/nu across one.
- Particle identity (flat sample): `S = 1000 (thx, thy, thz) + (pix, piy, piz)`, `U = Sx + Sz cot η`, `V = Sy`; compare at the same eta and phi, tolerance ~6 µm in U, 3 µm in V.

## 2. Once per setup
- Detector calibration on the direct beam (sample out): small `amesh delta .. nu ..`, fitted with `detector_calibration_fit`; the master file holds a placeholder. The same mesh gives `pixels_per_degree` (rows/deg delta, cols/deg nu) and the direct-beam pixel: put them in the experiment's `[detector]` (`target_pixel`, `pixels_per_degree`, `gap_pixels`).
- Optics (OSA/CRL scans, slit gap vs beam size); a Siemens-star ptychography checks the probe.
- Count rates (Maxipix): short counts can under-report; compare the rate at two count times (e.g. 0.01 s and 0.1 s) before using it.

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
fscan(eta, eta0 - 0.2, 0.01, 40, 0.1); goto_peak()   # or phi (ROCK, section 1)
dscan(lab_piy, -3, 3, 30, 0.1); goto_peak()
dscan(lab_piz, -3, 3, 30, 0.1); goto_peak()
```
- Maximum at a scan edge: rescan centred there with a doubled range, never just `goto_peak` (it walks).
- Converged when two loops agree within 0.1 µm (lab_piz), 0.3 µm (lab_piy), 0.01° (ROCK) and counts stop rising. A much wider peak than the beam = two particles or a blob edge.
- Wire samples (rare): centre on the edges of the transmission dip with an erf top-hat + baseline fit, not the half maximum; fine scan wider than dip + baseline.
- Unattended: `align_particle_robust()` on its own `align` ROI around the target pixel: picks the peak nearest the start position, goes to its half-maximum centroid, one rescan on an edge, eta -> phi (asymmetric only) -> lab_piy -> lab_piz until 0.005° / 0.3 µm / 0.1 µm, then `center_peak()`. Avoid `goto_cen` unattended (session counter).

## 6. Centre of rotation (before the rocking curve)
- ROCK = eta: lab_piz peak at three etas (±0.08°); slope s (µm/deg) = (π/180) x distance downstream of the axis. Correction `umvr(lab_pix, -s * 180/pi)`. **Check the sign on the next data**, not on the macro text.
- ROCK = phi (η = 0): follow the lab_piy peak at three phis (slope s, µm/deg). For the same downstream offset the slope has the opposite sign to the eta case (piezos along +x, +y, +z: +d·Δη in z under eta, −d·Δφ in y under phi), so the correction is `umvr(lab_pix, +s * 180/pi)` if the eta one is right. Derived, not checked on data: **check the sign on the first phi COR**.
- If the axis sits at a fixed `lab_x`, `umvr(lab_pix, -lab_x)` centres a particle without measuring; re-check with one COR.

## 7. Rocking curve
`ID01newdataset("BCDI")`, `ascan eta max-0.5 max+0.5 150 2` (or phi, or `dscan`; range from the alignment scan in the same motor), then `goto_peak()`. The watcher assigns scans to particles by (U, V). Unattended series: loop {align with try/except} -> BCDI scan; `d2scan(eta, delta)` without goto_peak.

## 8. Report
Peak position in the target region, counts vs the previous scan of the particle (x10 drop = particle out of beam), identity (U, V), COR slope. Ready to phase = alignment converged, COR within ~10 µm, peak in the target region.

## Code (the toolkit's `pilot` package, not cdiutils; tests against a mock BLISS session)
- `ParticleFinder` (load_maps, stitch, find_candidates, priority_order, to_bliss, plots); `AlignmentChecker` (scan_peak, scan_table, centre_of_rotation, particle_coordinates); `RoiMapAnalyser` (load_set, find_candidates, selection, bliss_positions, to_bliss, plot_particles). Settings from `[detector]`.
- BLISS side `bliss_pilot.py`, deployed to `SCRIPTS/pilot/` with `pilot.deploy_bliss_script()`, run by the user only: `load_particles`, `go_to_particle`, `center_peak`, `align_particle`, `align_particle_robust`, `make_align_roi`, `find_peak_in_eta`, `go_align_measure`, `measure_particles(numbers, rocking, ..., robust=True)` (each particle in try/except, attenuator hooks, log).
- After a map: candidates notebook -> `SCRIPTS/pilot/particles_<map>.py` -> in BLISS `load_particles(...)`, `go_align_measure(n)`.
