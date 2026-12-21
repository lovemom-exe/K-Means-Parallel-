LATEXMK ?= latexmk
HUST_THEME_DIR = HUST_THEME_BEAMER___LATEX_BY_FRC
FLAGS = -norc -xelatex -halt-on-error -interaction=nonstopmode -file-line-error
PRIVATE_FLAGS = -outdir=private/build -usepretex='\def\GroupPrivateRoster{1}'
.DEFAULT_GOAL := all
.PHONY: all slides report private private-slides private-report check clean
all: slides report

slides private-slides: export TEXINPUTS := $(HUST_THEME_DIR):$(TEXINPUTS):
slides:
	$(LATEXMK) $(FLAGS) -outdir=build -jobname=slides slides/main.tex

report:
	$(LATEXMK) $(FLAGS) -outdir=build -jobname=report report/main.tex

private: private-slides private-report

private-slides: private/roster.local.tex
	umask 077 && $(LATEXMK) $(FLAGS) $(PRIVATE_FLAGS) -jobname=slides slides/main.tex

private-report: private/roster.local.tex
	umask 077 && $(LATEXMK) $(FLAGS) $(PRIVATE_FLAGS) -jobname=report report/main.tex

check: all
	test -s build/slides.pdf && test -s build/report.pdf

clean:
	$(LATEXMK) -norc -C -outdir=build -jobname=slides slides/main.tex
	$(LATEXMK) -norc -C -outdir=build -jobname=report report/main.tex
