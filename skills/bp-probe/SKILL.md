---
name: bp-probe
description: Reconstruct the Bragg ptychography illumination from a Siemens-star forward ptychography scan with PyNX, read its caustic and choose the propagation (focal_distance). Use before any braggptycho reconstruction or when the probe or its defocus is in doubt.
---

# Probe for Bragg ptychography

`ptycho.probe.submit_probe()` builds `pynx-ptycho-id01` from `[ptycho]` and `[detector]` and submits it on an x86 GPU node. Derive every input:
- distance from the calibration, never the h5 placeholder or an old command;
- initial probe `focus,<aperture radius>,<f>`, f = D drN / λ;
- `--roi auto`, `--maxsize 256`, `--mask maxipix`;
- `analysis,ML**150,position=1,ML**250,DM**400,nbprobe=3,probe=1` (right to left).
Reconstruct two scans of the star (two exposures) to see what is stable.

## Caustic
`ptycho.probe.caustic(probe, pixel, wavelength)` propagates the first mode (negative = upstream, as PyNX) and gives H/V FWHM along the beam.
- A flat caustic does not make the defocus unimportant: the phase curvature changes. Propagating by 0 instead of the PyNX focus cut one side of a crystal (FSC 0.70 -> 0.55). Use the PyNX focus and test one other value.
- H and V foci apart, or a shallow caustic: pick a value between them and test it in the reconstruction.
- If the first mode holds well below ~80 % of the power, test more modes.

## Pitfalls
- The star may not sit where the Bragg sample is along the beam: the distance is an assumption.
- A PyNX run on a Bragg map is not a probe.
- Check `cdiutils.wavefront.probe_metrics`; braggptycho `load_probe(method="pynx", focal_distance=...)` propagates it.
