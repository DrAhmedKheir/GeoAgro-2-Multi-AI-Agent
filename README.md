# SciMAI Decision Assurance in-silico test bed

Reproduces Figs. 1-3, Table 2 and the graphical abstract of the short communication
"Evidence-governed scientific agency for wise agricultural systems".

Requirements: Python 3, numpy, matplotlib, pillow.

    python scimai_da_experiment.py 8      # ~3 min; writes results_raw.pkl, results_summary.json
    python fig_results.py <outdir>        # Figures 2-3 and table_results.json
    python fig_concept.py <outdir>/Figure_1
    python fig_ga.py <outdir>             # graphical abstract

Seeds: 1000-1007 (nominal), 1500-1507 (distribution shift). All values are synthetic
assumptions documented in Supplementary Table S1; the test bed demonstrates the logic of
Decision Assurance and is not a field validation.
