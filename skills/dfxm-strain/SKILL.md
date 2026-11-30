---
name: dfxm-strain
description: Axial strain from DFXM 2theta (obpitch) scans - per-pixel COM of 2theta, the geometric 2theta gradient across the field (pixel/d1 per detector row) and how to remove and check it, reference choice, what the local 2theta width means, and why absolute 2theta is not comparable across remounts. Use for any DFXM strain scan or when a strain map shows a smooth gradient along one image axis.
---

# Strain from DFXM 2theta scans

## Conversion
- Per-pixel COM of 2theta (`DFXMSeries(..., outer_motor="obpitch")`, moments over mu and 2theta together).
- epsilon = sin(theta_ref) / sin(theta) - 1 (Bragg's law): the axial (H33) term of the geometrical-optics formalism, eps = -cot(theta) * Delta(2theta) / 2 (Poulsen et al., J. Appl. Cryst. 54, 1555 (2021), Eq. 42, p. 1561).
- A 2theta scan gives the mean strain per pixel, not a strain distribution (Poulsen et al., J. Appl. Cryst. 51 (2018), p. 7 of 9). The local 2theta FWHM is usually the objective's angular acceptance (constant across conditions and magnifications): do not read it as heterogeneity.

## The geometric gradient
- A sample point at height h in the field reaches the objective centre at an angle h / d1 from the axis: the accepted 2theta changes by pixel / d1 per detector row (d1 = sample-objective distance along the diffracted beam). Over a 2048-row field this is several 1e-4 in strain: a smooth top-to-bottom strain gradient in raw maps is mostly this term.
- Remove the **computed** term (`report.strain_maps`, `geometric_two_theta_slope`), then fit a plane to the raw COM(2theta) of the grain and compare: in a box-beam image the two should agree within a few %. A systematic mismatch at one magnification for every dataset points to a wrong pixel size there (a nominal objective ratio is not a calibration), otherwise to a real gradient.
- Line-beam images: the rows inside the line are not necessarily image height; measure the 2theta gradient along the rows before applying pixel/d1, and do not interpret it while it disagrees (`dfxm-layers`).

## Reference and comparisons
- Reference = grain median of the same dataset. Absolute 2theta changes between remounts (sample height, obpitch zero) by amounts comparable to or larger than real strains: never compare mean strain across remounts without an internal reference (another grain, a second reflection, a powder line).
- Before calling a mean shift physical, compare it with the expected effect from cited literature (e.g. solute expansion per atom fraction) and with the strain sensitivity (~1e-5 at best; Yildirim et al., MRS Bull. 45, 277 (2020), p. 278).
- One reflection cannot separate two phases with close d spacings: compute the candidates (COD entry, structure factors) and ask for a second reflection.

## Report
Raw and corrected maps side by side, fitted vs computed slope, strain IQR in the mask, reference 2theta per condition, and the pixel-size caveat.
