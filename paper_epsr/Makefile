.PHONY: all manuscript cover highlights audit clean

all: manuscript cover highlights audit

manuscript:
	pdflatex -interaction=nonstopmode manuscript.tex
	bibtex manuscript
	pdflatex -interaction=nonstopmode manuscript.tex
	pdflatex -interaction=nonstopmode manuscript.tex

cover:
	cd submission_files && pdflatex -interaction=nonstopmode cover_letter.tex && pdflatex -interaction=nonstopmode cover_letter.tex

highlights:
	cd submission_files && pdflatex -interaction=nonstopmode highlights.tex && pdflatex -interaction=nonstopmode highlights.tex

audit:
	cd .. && python3 paper_epsr/audit_epsr.py

clean:
	rm -f *.aux *.bbl *.blg *.log *.out *.spl submission_files/*.aux submission_files/*.log submission_files/*.out
