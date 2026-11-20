---
name: bcdi-convexad
description: BCDI phase retrieval with ConvexAD (convexad_tf, convex polyhedral support) as a size/shape estimate, PyNX start or cross-check. Use when a support is hard to find, PyNX sizes disagree, or the user asks for ConvexAD.
---

# ConvexAD

Package `convexad_tf` (TensorFlow; JAX: matteomasto/convexad). Model `convex_ad.PhaseRetrievalModel`: convex polyhedron (N facets), uniform amplitude.

## Run
- x86 GPU job, counted in the GPU budget. Input: the scan's PyNX input, mask applied as zeros (the loss has no mask).
- Use the package's model and `train_step`; check that the support size moves (a hand wrapper once froze the scale).
- Options: `--batch`, `--steps`, `--n-facets`, `--eps` (edge softness), `--size-factor` (start radius = min(grid)/factor), `--metric`.

## Fit
- Convex, uniform particles that are not too strained. Twin boundaries cannot be represented: check first (`bcdi-surface`), use the result as an outline only.
- The start matters most: scan `--size-factor` {3, 5} x `--eps` {0.4, 0.8, 1.5}, 4 starts each, on a known-answer scan and the target; keep settings whose starts agree with each other and with the known answer. A too-large start stays too large; larger eps shrinks the hard support, so compare sizes at one eps.
- On strongly strained peaks the loss prefers a too-small object (like PyNX).

## Use
- Size check against PyNX, after a known-answer test. When free-support PyNX collapses, a ConvexAD size at least the known size says the particle did not shrink.
- PyNX start: pass `--obj` and `--support` (otherwise every run is skipped). Seeding did not rescue collapsed scans, and on large strained particles it gave worse strain than random starts: prefer a fixed model hull there.
