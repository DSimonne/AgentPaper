# From packages to skills — manuscript

LaTeX source of the paper on the supervised Claude agent that reconstructed
BCDI data of several types of particles, written for the Article format of the
target journal: main text ≤ 3,500 words, abstract ≤ 150 words, ≤ 6 display
items, about 50 references, unheaded introduction, Results and Methods with
subheadings, Discussion without subheadings.

| file | content |
|---|---|
| `main.tex` | manuscript (4 figures + 2 tables = 6 display items) |
| `supplementary.tex` | Supplementary Fig. 1, Supplementary Discussion, Note 1 |
| `references.bib` | references, journal entries from Crossref, preprints checked on arXiv; entries with `TODO` in `note` still need checking |
| `figures/figures.ipynb` | makes every figure (one cell each) and prints the numbers quoted in the text; executed, kernel `rnice.cdiutils` |
| `figures/data_paths.example.json` | format of the local `data_paths.json` (data location and scan names, not published) |
| `figures/paper_figures.py` | the plotting functions called by the notebook; reads the agent's result tables (read-only, located through `data_paths.json`) and `data/supervision_log.csv` |
| `data/supervision_log.csv` | date and keyword category of the expert's 66 distinct messages to the agent (message text not published) |

Build: `make` (pdflatex + bibtex); figures: run `figures/figures.ipynb`, or `make figures` to execute it in place.

Red `[...]` markers in the PDF are decisions or checks left to the authors.
