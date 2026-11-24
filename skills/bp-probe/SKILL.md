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
Reconstruct two scans of the star (two exposures) to see what is stable: 0.1 s and 1 s gave the same FWHM and focus within ~6 µm. Never copy the logbook's live command (placeholder distance, guessed aperture).

## Caustic
`ptycho.probe.caustic(probe, pixel, wavelength)` propagates the first mode (negative = upstream, as PyNX) and gives H/V FWHM along the beam.
- A flat caustic does not make the defocus unimportant: the phase curvature changes. Propagating by 0 instead of the PyNX focus cut one side of a crystal (FSC 0.70 -> 0.55). Use the PyNX focus and test one other value.
- H and V foci apart, or a shallow caustic: pick a value between them and test it in the reconstruction.
- If the first mode holds well below ~80 % of the power, test more modes.
- Tails: an FZP probe of ~170 nm FWHM held only ~57 % of its first-mode power within 200 nm and ~90 % within ~1.2 µm. Give `pilot.bragg_ptycho.probe_window(modes[:1], pixel, 0.9)` to the acquisition plan (rocking step, Eq. 12 of Li et al. 2021) and check that the reconstruction window holds it.

## Pitfalls
- The star may not sit where the Bragg sample is along the beam: the distance is an assumption.
- A PyNX run on a Bragg map is not a probe.
- Check `cdiutils.wavefront.probe_metrics`; braggptycho `load_probe(method="pynx", focal_distance=...)` propagates it.
