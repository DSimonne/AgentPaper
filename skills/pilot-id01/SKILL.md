---
name: pilot-id01
description: Pilot a BCDI beamtime at ID01 (ESRF) from the data being written - find particles in diffraction maps, propose the BLISS commands to align the beam on them (lab_piy, lab_piz, eta, centre of rotation), place the detector so the Bragg peak sits in the right detector region, and check each step before the rocking curve. Use during a beamtime when hunting or aligning particles, after a scanning diffraction map or mosaic, before a BCDI rocking scan, or when an alignment scan looks wrong.
---

# BCDI pilot (ID01, BLISS)

Learned on two beamtimes, one with a 2x2-chip pixel detector and one with a large monolithic detector. Every number below was measured on one setup: treat it as a starting point and re-measure it (sections 2 and 8) at each beamtime.

**What the pilot does:** reads the master file while it is written (read-only, `HDF5_USE_FILE_LOCKING=FALSE`, skip entries that raise `KeyError`/`OSError`/`RuntimeError`), decides the next step and writes the BLISS commands for the scientist to run. The agent never runs BLISS commands itself and never claims a motor moved: it checks the next scan's positioners. Rocking scans are then handed to `bcdi-workflow`.

## 1. Coordinates
- Piezo `pix, piy, piz` (um) and coarse `thx, thy, thz` (mm) sit on the eta circle. `pix // thx`, `piy // thy` on the sample surface: a mosaic stitches only with `X = 1000 thx + pix`, `Y = 1000 thy + piy`.
- BLISS pseudo-motors (check them from the piezo readings during the scans): `lab_piz` = vertical, moves `(pix, piz)` by `(sin eta, cos eta)`; `lab_pix` = along the beam, `(cos eta, -sin eta)`; `lab_piy = piy`. So `lab_x = pix cos eta - piz sin eta`, `lab_z = pix sin eta + piz cos eta`.
- **Particle identity** (flat sample, particle in the beam), invariant under `lab_pix` and coarse moves: `S = 1000 (thx, thy, thz) + (pix, piy, piz)`, `U = Sx + Sz cot(eta)`, `V = Sy`. One particle kept U within 0.1 um through a 20 um `lab_pix` move; particles differed by > 15 um. U shifts ~3 um per 0.08 deg of eta: compare at the same eta, tolerance ~6 um in U, 3 um in V. Compare map positions in U too (7 um of height = 17 um in X at eta 22 deg).

## 2. Before the sample (once per setup)
- Detector calibration on the direct beam (sample out): a 3x3 `amesh delta ... nu ...` around zero, fitted with a detector-calibration fit (e.g. E. Bellec's `detector_calibration_fit`). The master file may store an untilted placeholder: use the fit.
- The same mesh gives the detector conversion (pixels per degree of delta and nu, direct-beam pixel at delta = nu = 0). Example: ~324.5 px/deg at ~1 m for 55 um pixels. Recompute for each distance and detector.
- Optics: beam size from the slit gap and a probe check (ptychography on a Siemens star). Measured lab_piz FWHM on particles 0.4-0.7 um, lab_piy 0.8-1.8 um.

## 3. Diffraction condition and detector placement
1. Substrate reflection first, as orientation reference: a wide then fine `fscan eta`; eta ~ theta means the surface normal is along the eta zero.
2. Particle reflection near the specular position first. If the measured Q is tilted from the eta-axis frame (sample slightly misaligned), follow the specular Q wherever the tilt puts it (nu for a sideways tilt, an eta offset for the rest), or flatten the sample with the hexapod rotations first. On one setup a 2.9 deg tilt moved the peaks to nu = -2 and the rocking maxima 1.4 deg above theta.
   - With a sparse particle coverage the specular direction is enough to find particles; going off-specular to catch misoriented particles is an option, not the default.
3. **Detector placement rule**: with the peak at (row r, col c), move `delta += (r_t - r) / px_per_deg_delta`, `nu += (c_t - c) / px_per_deg_nu`. Moving the detector does not change the Bragg condition (eta).
   - On a multi-chip detector, target the chip with the fewest masked pixels (count them in the detector's pixel mask) and keep the pipeline crop (e.g. 200x200) on one chip, ~100 px from the gaps and edges. Use a lima ROI on that region as the map and alignment counter.
   - On a large monolithic detector, put the peaks near the centre, changing nu per particle if needed.
   - Check that streaks (facets, truncation rod) leave the crop in as few directions as possible.

## 4. Find particles: maps in diffraction condition
- Map at the eta of the ensemble rocking maximum, detector fixed, e.g. `asxdm pix 5 95 45 piy 5 95 45 0.01` (2 um step, under a minute) or 90 x 90 at 1 um (~8 min). **Mosaic**: step `thx`, `thy` by the piezo range (5x5 tiles = 450 x 450 um in 17 min).
- Candidates (`pilot.ParticleFinder`, reproduced the expert's hand-picked top 13 within ~1 um):
  - Rank on the **whole-detector sum**, not on one lima ROI: peaks land anywhere on the detector. Stitch in (X, Y), smooth 1 px, local maxima in 5x5 px above background + 10 noise, integrate over 7x7 px, rank by the integral.
  - **Position to store = thx, thy for the piezo centre, plus the map's piz and thz.** Visiting candidates at a piz inherited from the previous particle's alignment put the beam 27-45 um off along pix (dSz cot eta): two candidates were never found that way. Going to a particle must restore piz (and thz), or shift pix by -dSz cot(eta).
  - Per candidate, from the detector frame at its brightest map point: Bragg peak pixel, the **delta / nu** that put it in the target region (section 3), and 2D shape hints: `single`, `unclear` (second maximum > 40 % at 8-15 px = fringe scale) or `split` (>= 15 px and >= 0.5 of the first). These hints were checked only partly on known outcomes (a `split` particle failed phasing, another `split` one phased); the map frame is a slice away from each particle's rocking maximum. A peak near a chip gap gives a false split.
  - Output: CSV + a BLISS dict with thx, thy, thz, pix, piy, piz, eta, delta, nu and the hints as comments, the map with candidates coloured by hint, a gallery of the frames.
- **One eta catches only particles within ~ +-0.04 deg** of their rocking maximum (FWHM 0.06-0.09 deg): a good particle 0.12 deg off ranked #25. Map at 2-3 etas (`dsxdm_3D`, which hung once: fall back to plain maps) or accept a biased selection.
- Go to a candidate, check with a quick `fscan eta <eta-0.2> 0.01 40 0.1` and, if needed, a 30 um zoom map. A peak not above background after two alignment loops is not a particle.

## 4b. Maps with a substrate peak next to the particle reflection
- When the substrate peak is close in |Q| (~1 %) and on the specular rod, offset the detector in nu and map through several lima ROI strips, one mosaic per nu. The strip on the specular side can be polluted by the specular ensemble of epitaxial particles, not by the substrate.
- First calibrate 2theta on a theta-2theta scan: the substrate reflection must come out at its tabulated d. The scan also gives the specular rod's column at a known nu and the substrate row at a known delta.
- Pixel -> angles: elevation `gamma = delta - (row - row0) / px_per_deg`, azimuth `nu - (col - col0) / px_per_deg`, `cos 2theta = cos gamma cos azimuth`; `psi` = sideways angle from the specular rod.
- Rank each strip against its own background (`pilot.RoiMapAnalyser`), merge the same spot seen in neighbouring strips, then keep: |psi| >= 0.6 deg (closer = specular ensemble), `band_ratio` <= 1 (> 1 = on the streak of the specular ensemble), `spot_pixels` >= 4 (a hot pixel or zinger gives 1), not at the detector edge, and detector angles that put the substrate spot **off** the detector, because the rocking range a 300 nm particle needs (~+-0.4 deg) can cross the substrate Bragg angle.
- Particles may concentrate along lines on the sample: map along them.
- Rocking: start with an attenuator and/or an asymmetric range away from the substrate.
- Asymmetric reflections: check the detector-angle limit of the setup first, and the distance to the nearest substrate node relative to the window a particle of the target size needs. Angles for any reflection, energy and geometry (coplanar, incidence = exit, fixed incidence): `cdiutils.simulation.SupportedCrystal.reflection_angles()` / `.angles_vs_energy()` (development branch), checked against xrayutilities. phi is relative: set it on the first asymmetric peak found.

## 5. Align (loop until stable, typically 2-3 times)
```python
ID01newdataset("ALIGNMENT")
fscan(eta, eta0 - 0.2, 0.01, 40, 0.1); goto_peak()
dscan(lab_piy, -3, 3, 30, 0.1); goto_peak()
dscan(lab_piz, -3, 3, 30, 0.1); goto_peak()
```
Checks after each scan (alignment ROI counter; centroid above the median background):
- **Maximum at a scan edge -> do not just goto_peak**: re-scan centred there with a larger range (+-6 um). One particle walked lab_piz down 3 um per loop (10 um in all) because every 6 um scan peaked at its lower edge.
- Converged when two loops agree within 0.1 um (lab_piz) / 0.3 um (lab_piy) / 0.01 deg (eta) and the peak counts stop rising.
- Peak FWHM: lab_piz ~0.6 um, lab_piy ~0.8-1.8 um for a 350 nm particle; much wider = two particles or the edge of a blob.
- **Robust version: `align_particle_robust()`**, on its own 100 x 100 px lima ROI around the target pixel (a neighbouring particle in the beam diffracts elsewhere on the detector). In each scan the peak **nearest to the position before the scan** (>= 30 % of the strongest, 5 sigma above background) is chosen and the motor goes to its own half-maximum centroid, not to the scan centroid, which a side particle drags; a peak at the scan edge triggers one rescan with a doubled range; loops eta -> phi (asymmetric reflections only) -> lab_piy -> lab_piz until the shifts are below 0.005 deg / 0.3 um / 0.1 um, warning if the peak height halves; then the Bragg peak is put back on the target pixel. `goto_cen` uses the session's selected counter: avoid it in unattended runs.

## 6. Centre of rotation (before the rocking curve)
- Measure lab_piz at three etas (eta0 - 0.08, eta0, eta0 + 0.08), fit the peak position against eta: **slope s (um/deg) = (pi/180) x (distance downstream of the axis along the beam)**.
- **Correction: `umvr(lab_pix, -s * 180/pi)`**. Verify the sign on the data, not on the macro text: a +20 um move raised a slope of +0.61 to +0.96 um/deg, exactly as predicted for the wrong direction; -35 um was needed. "Moved in the wrong direction" was also logged repeatedly on the other beamtime.
- On one setup the axis sat at **lab_x ~ 0 um**: if this holds, `umvr(lab_pix, -lab_x)` puts a particle on the axis without measuring; re-check with one centre-of-rotation set.
- Why it matters: the particle walks s um vertically per degree of eta, against a ~0.5 um vertical beam.

## 7. Rocking curve (BCDI)
- `ID01newdataset("BCDI")`, `ascan eta eta_max-0.5 eta_max+0.5 150 2` (0.0067 deg step, ~7 min) or `dscan(eta, -0.75, 0.75, 250, 1)`; then `goto_peak()` (eta was found off after a scan).
- Hand over to `bcdi-workflow`: a watcher assigns each new scan to a particle by (U, V) and submits the first phasing. Full rocking curves are sometimes taken in ALIGNMENT datasets: take both.
- Unattended series: loop {alignment lab_piy, lab_piz, eta with goto_peak, each in try/except} -> BCDI scan -> optional wait; `d2scan(eta, delta)` without goto_peak (it would move delta).

## 8. Checks the pilot reports
- Peak position on the detector of every new scan (target region of section 3), peak counts vs the previous scan of the same particle (x10 drops after gas changes = particle out of the beam).
- Particle identity (U, V), new vs known; centre-of-rotation slope if three-eta data exist.
- Before saying a scan is ready to phase: alignment converged, centre of rotation within ~10 um, peak in the target region.

## Code
Beamtime procedures, not data analysis: they are kept out of the analysis package, as a small `pilot` package in the experiment's `SCRIPTS/pilot/` with tests (some against a mock BLISS session), imported with that folder on `sys.path`.
- **`ParticleFinder`** (section 4): `load_maps(name, scans)`, `stitch()`, `find_candidates()`, `priority_order` (single bright peaks, then unclear, then split, then weak singles), `to_bliss(path, notes)`, `plot_map()`, `plot_frames()`. For another detector pass `detector`, `target_pixel`, `pixels_per_degree` and `gap_pixels`.
- **`AlignmentChecker`** (sections 5-6): `scan_peak(entry)` / `scan_table(prefix, start_time)` (max, centroid above half max, FWHM, advice `goto peak` / `rescan centred on ... range x2` / `no peak`), `centre_of_rotation(entries)` (slope, distance, correction), `particle_coordinates(entry)` (hexapod, U, V, lab_x). Centroid slopes differ from maxima slopes by ~+-4 um in distance on asymmetric tails.
- **`RoiMapAnalyser`** (section 4b): `load_set(...)`, `find_candidates()` (peak pixel, two_theta, d_spacing, psi, band_ratio, spot_pixels, at_edge), `selection(...)`, `bliss_positions(chosen, target_pixel)`, `to_bliss(...)`, `plot_particles(...)`.
- **BLISS side, `bliss_pilot.py`** (user script run by the scientist): `load_particles`, `go_to_particle(n)` (all motors in one umv), `center_peak()` (peak after a 3x3 median, delta/nu moved by (target - peak) / px_per_deg, twice; no move if no peak), `align_particle()`, `align_particle_robust()`, `go_align_measure(n)`, `find_peak_in_eta()`, and `measure_particles(numbers, rocking, ...)` for unattended series (each particle in try/except; skipped and logged when no peak; hooks to insert / remove an attenuator around the rocking curve).
