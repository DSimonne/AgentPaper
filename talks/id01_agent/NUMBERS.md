# Where each number of the talk comes from

Talk of 20 November 2026 (ID01 staff, ESRF Data Science). Re-check after any change.

| Slide | Number | Source |
|---|---|---|
| 3 | 43 scans, Dice 0.97 (min 0.84), strain r 0.96 (min 0.77), rms ratio 1.03 (0.82-1.20), detector-distance catch | `latex/main.tex`, Abstract and Results (agent vs expert) |
| 4 | conduct lessons, first-evening rule, objects four times too small | `latex/main.tex`, Results (first lessons) and Discussion |
| 5 | 25 scans / 3 h / 177 jobs / 9.0 GPU-h / 9 -> 14 validated; 72 scans / ~19 h / 20 GPU-h / 16 of 70; expert 8-14 min per scan | `latex/main.tex`, "Time and cost against the expert" |
| 7 | skills BCDI 5 + pilot, BP 4, SXDM 6 | `ls Packages/ClaudeID01/skills` (2026-11-19) |
| 8 | 28 commits (15 sxdm, 13 ClaudeID01), 40 -> 60 test functions (eecd142 -> 667dfac), helpers 4,056 + 532 lines, r = 0.92-0.97 | git logs; `wc -l` of the user's helper scripts; SXDM test-bench LOG.md (user 5D dataset; path kept locally) |
| 8 | strain sign, (d - d_ref)/d_ref = \|q_ref\|/\|q\| - 1 | Chahine et al., J. Appl. Cryst. 47, 762 (2014), eqs 2-3, p. 767 (library copy); `SXDM/SXDM_packages_review.md` |
| 8 | centre-of-mass bias 0.05-0.25 deg | memory sxdm-project, SXDM test-bench LOG.md |
| 9 | image shift -0.36 / +0.32 um per 100 units | `make_figures.py` (linear fit on the focus series) |
| 11 | 2.1 TB (1.8 TB tests), 0.39 TB vs expert 42 GB, ~9x | `latex/main.tex`, Methods and Discussion |
| 11 | 7 Python environments, 2 removal candidates | memory packages-state, inventory 2026-11-19 |

| 6 | probe 170 x 163 nm, focus 340 um from the star; quality plateau above ~48 % real overlap (FSC 0.66-0.79, Dice >= 0.97); step_mesh labels 40 % -> 7 % | memory bragg-ptycho-skills-project; commissioning LOG.md and figures |
| 8 | 16 master skills | `ls Packages/ClaudeID01/skills` |
| 13 | four ROIs, 22-30 % of the map each | legend of the dominant-ROI figure (live beamtime) |
| 3, 7, 10 | figures | paper Supp. Fig. 1, Supp. Fig. 2, Fig. 1e (`latex/figures`) |

Dropped as not verifiable: per-reflection dataset dimensions, hours of review.
