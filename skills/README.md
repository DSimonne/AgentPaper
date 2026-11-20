# BCDI skills

The five skills that the agent wrote, at the end of its supervised BCDI
analysis, from the rules it had logged under the expert's corrections. Each
skill is a folder with a `SKILL.md` file in the open Agent Skills format
(<https://agentskills.io>): a short header saying when the skill applies,
followed by the procedure and the checks to make afterwards. An agent reads
only the header until a
task matches. The skills have been invoked on one further experiment but not
yet evaluated on new data.

| skill | what it covers |
|---|---|
| `bcdi-workflow` | the whole analysis of an experiment folder, from inventory and calibration to strain, surface, defects and facets, with the points where the scientist reviews notebooks |
| `bcdi-alien-clustering` | removing a neighbouring particle's Bragg peak or other parasitic scattering by DBSCAN clustering (after E. Bellec's alienclustering) |
| `bcdi-convexad` | ConvexAD (convex polyhedral support, automatic differentiation) as a size estimate, a starting object or a cross-check |
| `bcdi-surface` | choosing the surface of a reconstruction per particle before any surface, facet or depth analysis |
| `bcdi-facet-analysis` | finding and indexing facets from the density of surface normals, internal surfaces, symmetry and evolution through a series |

A sixth skill, `pilot-id01` (specific to the ID01 beamline at the ESRF), was written later, while the agent assisted two
beamtimes: finding particles in diffraction maps, aligning them and placing
the detector, with the BLISS commands left for the scientist to run. It is not
part of the analysis described in the paper.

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
