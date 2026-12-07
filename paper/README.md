# Paper

**SciWM-Eval: Qualifying World Models for Scientific Discovery**  
Research and benchmark article, 2026-12-07.

- [Manuscript PDF](SciWM-Eval-2026-12-07.pdf) (40 pages)
- [LaTeX source](source/main.tex)
- [Numbered references](../REFERENCES.md)
- [Figure gallery](../figures/README.md)
- [Sci-Bench benchmark and reproduction commands](../benchmark/Sci-Bench.md)

The manuscript names contributors, corresponding authors, and affiliations in its Contributions section. Appendix A indexes the 177 corpus records.

## Build from source

With a full TeX Live 2026 installation, run from the repository root.

~~~bash
cd paper/source
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
~~~

The build produces `paper/source/main.pdf` and `paper/source/main.bbl`. The source includes the document class, seven figure PDFs, template emblems, bibliography style, and the repository edition of the 199-entry bibliography.

