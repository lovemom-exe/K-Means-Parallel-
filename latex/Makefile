# Group 89 LaTeX Makefile — XeLaTeX-native (no latexmk required)
XELATEX ?= xelatex
HUST_THEME_DIR = HUST_THEME_BEAMER___LATEX_BY_FRC
FLAGS = -recorder -no-shell-escape -halt-on-error -interaction=nonstopmode -output-directory=build
PRIVATE_PRE = \def\GroupPrivateRoster{1}
.DEFAULT_GOAL := all
.PHONY: all public slides public-slides report private private-slides private-report check clean

all: slides public-slides report

public: public-slides

slides private-slides: $(HUST_THEME_DIR)/beamerthemeHUST.sty

slides:
	mkdir -p build
	TEXINPUTS="$(HUST_THEME_DIR)::" $(XELATEX) $(FLAGS) -jobname=slides slides/main.tex > build/slides-pass1.log 2>&1
	TEXINPUTS="$(HUST_THEME_DIR)::" $(XELATEX) $(FLAGS) -jobname=slides slides/main.tex > build/slides-pass2.log 2>&1

public-slides:
	mkdir -p build
	$(XELATEX) $(FLAGS) -jobname=public slides/public.tex > build/public-pass1.log 2>&1
	$(XELATEX) $(FLAGS) -jobname=public slides/public.tex > build/public-pass2.log 2>&1

report:
	mkdir -p build
	$(XELATEX) $(FLAGS) -jobname=report report/main.tex > build/report-pass1.log 2>&1
	$(XELATEX) $(FLAGS) -jobname=report report/main.tex > build/report-pass2.log 2>&1
	$(XELATEX) $(FLAGS) -jobname=report report/main.tex > build/report-pass3.log 2>&1

private: private-slides private-report

private-slides: private/roster.local.tex
	mkdir -p private/build
	umask 077 && TEXINPUTS="$(HUST_THEME_DIR)::" $(XELATEX) -halt-on-error -interaction=nonstopmode -output-directory=private/build -jobname=slides '$(PRIVATE_PRE)\input{slides/main.tex}'
	umask 077 && TEXINPUTS="$(HUST_THEME_DIR)::" $(XELATEX) -halt-on-error -interaction=nonstopmode -output-directory=private/build -jobname=slides '$(PRIVATE_PRE)\input{slides/main.tex}'

private-report: private/roster.local.tex
	mkdir -p private/build
	umask 077 && $(XELATEX) -halt-on-error -interaction=nonstopmode -output-directory=private/build -jobname=report '$(PRIVATE_PRE)\input{report/main.tex}'
	umask 077 && $(XELATEX) -halt-on-error -interaction=nonstopmode -output-directory=private/build -jobname=report '$(PRIVATE_PRE)\input{report/main.tex}'
	umask 077 && $(XELATEX) -halt-on-error -interaction=nonstopmode -output-directory=private/build -jobname=report '$(PRIVATE_PRE)\input{report/main.tex}'
	umask 077 && $(XELATEX) -halt-on-error -interaction=nonstopmode -output-directory=private/build -jobname=report '$(PRIVATE_PRE)\input{report/main.tex}'

check: all
	test -s build/slides.pdf && test -s build/public.pdf && test -s build/report.pdf

clean:
	rm -f build/*.aux build/*.log build/*.nav build/*.out build/*.snm build/*.toc build/*.lof build/*.lot build/*.vrb build/*.fls build/slides.pdf build/public.pdf build/report.pdf
