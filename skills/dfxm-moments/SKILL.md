---
name: dfxm-moments
description: Per-pixel moments of DFXM rocking series without darfix - streamed background, noise and relative thresholds, COM/FWHM/skewness/kurtosis along mu and the outer motor, grain masks, local width vs tilt spread, curvature and KAM-based GND estimates across conditions. Use for any mosaicity or strain series, when darfix maps look background-dominated, or to compare a grain across conditions.
---

# Per-pixel moments of a DFXM series

```python
from dfxm.moments import DFXMSeries
s = DFXMSeries(master_file, series, outer_motor="chi")   # or "obpitch"
s.estimate_background(); s.accumulate_moments(); s.save(path)
```
Batch on a CPU job: `python dfxm/scripts/run_moments.py <master> <outdir> <outer_motor> <binning> <series...>` (memory: a few full frames; time scales with the number of frames).

## Procedure
The numbers below are the module's defaults, starting values: check them on the raw rocking curves of a few pixels of each dataset and say what the chosen value rests on.
- Background: per-pixel median of the first and last few frames of every rocking scan (default 3); noise = 1.4826 x MAD of the same frames. Check that the rocking range leaves those frames off the Bragg condition.
- Threshold: keep counts above max(k sigma, a fraction of the pixel's own peak) (defaults 5 sigma, 2 %). With a low noise cut alone, isolated noise frames far from the peak dominate skewness, kurtosis and FWHM: a large median excess kurtosis, or widths approaching the scan range, are the symptom.
- Motor values are centred before the power sums (4th moment cancellation in float64).
- Moments as in darfix (Garriga Ferrer et al. 2023, pp. 531-532); FWHM = 2.355 sigma.
- Validate a change of the code on a synthetic series (known Gaussian peaks, `tests/test_moments.py`) and on one real series against the raw rocking curves of a few pixels.

## Grain masks (per dataset)
- Grain edge inside the field: Otsu on log10(integrated intensity) (bimodal histogram); show the contour.
- Field inside the grain: Otsu splits contrast inside the grain; use a cut relative to the field's own intensity (e.g. a fraction of the median) or the pixel peak against its noise, chosen by looking at the histogram.
- Registration of conditions on intensity fails when the beam footprint dominates the image (zero shift): use internal features (high-pass COM maps) or none, and say the fields are not registered.

## Reading the maps
- Per condition: local FWHM (median over the mask), tilt spread (IQR of the COM), grain-integrated FWHM (all frames). Plot local width against tilt spread (`report.width_vs_spread`): long-range rotation (bending, low-angle boundaries) raises the spread at constant local width; local disorder raises the local width.
- Tilt gradients along the image axes (`report.curvature_and_gnd`) include an imaging-geometry term (a pixel off the optical axis sees the objective at another angle), the same for all conditions in one geometry: compare differences between conditions, not absolute values. A non-linear profile (bands) is not a uniform curvature.
- GND estimate from the kernel average misorientation, rho = 2 KAM / (b s) (Pal et al., ChemRxiv 2025, doi:10.26434/chemrxiv-2025-xs83h, Eq. E3, PDF p. 16): a lower bound that depends on the step s and the tilt noise. At the native pixel it is noise-dominated (rho falls as s grows); compare conditions only at the same s, binned until the estimate no longer falls with s.
- Repeating patterns at a fixed period: an FFT over N pixels only returns periods N/k, so matching periods between magnifications prove nothing.

## Checks before reporting
- Coverage at the scan edges (`chi_edge_fraction`), saturated pixels (`n_saturated`), skipped scans.
- Same feature at two conditions only if the fields are registered.
