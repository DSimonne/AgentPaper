# Build the manuscript and the supplementary information.
# `make figures` executes figures/figures.ipynb in place (rnice.env
# kernel); it reads only data/, so it runs without access to the experiment.
PYTHON ?= python3

all: main.pdf supplementary.pdf

%.pdf: %.tex references.bib $(wildcard figures/*.pdf)
	pdflatex -interaction=nonstopmode $*.tex
	bibtex $*
	pdflatex -interaction=nonstopmode $*.tex
	pdflatex -interaction=nonstopmode $*.tex

figures:
	$(PYTHON) -c "import nbformat, nbclient; p = 'figures/figures.ipynb'; nb = nbformat.read(p, 4); nbclient.NotebookClient(nb, kernel_name='rnice.env', timeout=900, resources={'metadata': {'path': 'figures'}}).execute(); nbformat.write(nb, p)"

clean:
	rm -f *.aux *.bbl *.blg *.log *.out *.toc

.PHONY: all figures clean
