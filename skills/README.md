# Skills for X-ray nanodiffraction analysis

The twenty skills that the agent wrote from the rules it had logged under
the expert's corrections. Each skill is a folder with a `SKILL.md` file in
the open Agent Skills format (<https://agentskills.io>): a short header
saying when the skill applies, followed by the procedure and the checks to
make afterwards. An agent reads only the header until a task matches. They
hold generic workflow rules; results of particular samples stay with each
experiment.

The five BCDI skills were written at the end of the supervised BCDI
analysis described in the paper and have been invoked on further
experiments, but not evaluated on new data. The others were written later,
the same way, from the logbooks of a Bragg ptychography commissioning
experiment, an SXDM beamtime and two piloted BCDI beamtimes; they are
reported in the paper without a comparison with the expert. The four
dark-field X-ray microscopy (DFXM) skills write down the beamline's DFXM
know-how so that the agent can take on such analyses as well.

| skill | what it covers |
|---|---|
| `bcdi-workflow` | the whole BCDI analysis of an experiment folder, from inventory and calibration to strain, surface, defects and facets, with the points where the scientist reviews notebooks |
| `bcdi-alien-clustering` | removing a neighbouring particle's Bragg peak or other parasitic scattering by DBSCAN clustering (after E. Bellec's alienclustering) |
| `bcdi-convexad` | ConvexAD (convex polyhedral support, automatic differentiation) as a size estimate, a starting object or a cross-check |
| `bcdi-surface` | choosing the surface of a reconstruction per particle before any surface, facet or depth analysis |
| `bcdi-facet-analysis` | finding and indexing facets from the density of surface normals, internal surfaces, symmetry and evolution through a series |
| `bp-workflow` | the Bragg ptychography analysis of an experiment (inventory, probe, reconstructions, metrics, summary) and what commissioning showed about overlap, exposure and scan mode |
| `bp-acquisition` | planning and reading back a Bragg ptychography acquisition: grid and real overlap, footprint, rocking step, detector limits, drift checks |
| `bp-probe` | the probe from a test-pattern scan with PyNX, its caustic and the propagation to the sample |
| `bp-reconstruction` | braggptycho reconstructions on GPU jobs, reading the criterion, judging the result |
| `sxdm-workflow` | SXDM at ID01: organisation, which process skill and notebook to use when, review points, common rules |
| `sxdm-acquisition` | planning and checking SXDM measurements: angles, map step against beam size, times, drift marker, rocking range, mosaics, focus series |
| `sxdm-live-inspection` | looking at SXDM data during a beamtime: scans and counters, map and detector, mosaics, rocking-series quick look, reciprocal-space maps |
| `sxdm-detector-rois` | detector-region maps, dominant-region map, NMF components, and how not to over-read them |
| `sxdm-5d-reflection` | one reflection of a 5D series: inventory, drift, bad pixels, the Bragg peak in 3D, q map, strain and tilt |
| `sxdm-strain-tensor` | strain tensor and lattice rotation from three or more reflections of the same area |
| `dfxm-workflow` | DFXM: how the data are organised (mosaicity, strain and layer series), which process skill to use, darfix pitfalls, review points |
| `dfxm-moments` | per-pixel moments of DFXM rocking series with background, noise and relative thresholds; grain masks; local width against tilt spread |
| `dfxm-strain` | axial strain from 2theta scans and the geometric 2theta gradient across the field |
| `dfxm-layers` | line-beam layer stacks: checking what the macro stepped, stacked moments, sections |
| `pilot-id01` | piloting a BCDI beamtime at ID01 (ESRF): particles in diffraction maps, alignment, detector placement, with the BLISS commands left for the scientist to run |

## Using them

With Claude Code, copy the folders into `~/.claude/skills/` (for all your
projects) or into `.claude/skills/` of a project. Other agents that support
the Agent Skills format read the same files.

The skills call the community packages
[PyNX](https://pynx.esrf.fr), [cdiutils](https://github.com/clatlan/cdiutils),
[alienclustering](https://github.com/ewbellec/alienclustering) and
[ConvexAD](https://github.com/matteomasto/convexad), which have to be
installed separately.

## Things to know

* **These skills may be updated.** They are working documents that grow as
  the agent and the scientists who supervise it meet new data, and changes
  are tracked in this repository's history. The version described in the
  paper is the one tagged at submission; check the history if you need to
  reproduce it exactly.
* **Skills hold generic rules only.** They explain the workflow and when
  each method applies, independently of any experiment, and are kept short
  so that an agent spends few tokens reading them. Anything specific to a
  particle or an experiment (values, thresholds, what worked or failed on
  it) belongs in that experiment's own instruction file and logbook. Early
  drafts that still mixed the two are in the history.
* They were written on the ESRF cluster. Slurm partitions, environments and
  package names refer to that setup: adapt them to your own facility.
* Some steps call methods that are, at the time of writing, on local
  development branches of cdiutils and PyNX, not yet in the released
  packages.
* A rule calibrated on one particle is not a rule for another: re-derive
  every threshold on your own data; that caveat is part of the procedure.

## Licence

MIT (see `../LICENSE`): free to use, copy, modify and redistribute with the copyright notice.
