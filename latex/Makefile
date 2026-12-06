LATEXMK ?= latexmk
FLAGS = -norc -xelatex -halt-on-error -interaction=nonstopmode -file-line-error -outdir=build
.DEFAULT_GOAL := all
.PHONY: all slides report check clean
all: slides report

slides:
	$(LATEXMK) $(FLAGS) -jobname=slides slides/main.tex

report:
	$(LATEXMK) $(FLAGS) -jobname=report report/main.tex

check: all
	test -s build/slides.pdf && test -s build/report.pdf

clean:
	$(LATEXMK) -norc -C -outdir=build -jobname=slides slides/main.tex
	$(LATEXMK) -norc -C -outdir=build -jobname=report report/main.tex
