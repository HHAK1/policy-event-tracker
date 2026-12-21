# Kajaran • prospective evaluation of development finance

[Working paper](Kajaran_Evaluation.pdf) · 22 December 2026 · [Research page](https://hhak1.github.io/policy-event-tracker/publications.html?lang=en#edb)

The descriptive baseline covers 2023–25. The financing counterfactual is unresolved. The paired experiment concerns equipment only. It is proposed, has no operational observations and has not been registered. No commercial relationship or operator approval is implied.

## Replicate from this directory
Use Python 3.12. To rebuild figures and typeset the paper install TeX Live with Latin Modern, microtype, booktabs, fancyhdr and hyperref. The optional source check also needs Poppler utilities and curl.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install numpy==2.3.5 matplotlib==3.10.8
export OPENBLAS_NUM_THREADS=1
python evaluate.py rebuilt
diff -qr results rebuilt
python -m unittest test_edb
python plot.py
pdflatex -halt-on-error paper.tex
pdflatex -halt-on-error paper.tex
```

Figures use the checked-in results. The table text in paper.tex is manually typeset. Check numerical equality before using edited inputs. To verify the original company reports run the following without Python optimisation.

```sh
mkdir -p inputs
curl -fLsS "$(sed -n '1p' sources.txt)" -o inputs/esg.pdf
curl -fLsS "$(sed -n '2p' sources.txt)" -o inputs/esg24.pdf
python evaluate.py rebuilt inputs
```

Sources in order correspond to paper references 6, 7, 2, 3, 4, 5. All eight links are in paper.tex. SHA-256 checks identify the exact report files. Page-level numeric token checks help catch transcription errors but cannot establish row or column identity. Inspect PDF tables directly when updating.

- baseline.csv uses 2025 report data, tonnes by wet/dry basis, gigajoules, full-time equivalents and withdrawal in megalitres. FY2024 report cross-checks dry ore. Water is excluded from growth because the reporting method changed.
- results/changes.csv gives percentage changes. Intensities use total energy per dry tonne of ore or wet tonne of combined concentrate. Copper and molybdenum ratios measure dry concentrate mass per dry tonne of ore.
- results/bridge.csv splits level changes into volume and ratio terms, sharing the interaction equally. Subtract sales in energy totals.
- results/simulation.csv uses fractional effects and rejection rates. SD is for the within-pair contrast in log changes. Scenarios share noise across effect sizes within each pair-count and SD combination. Simulation rows are hypothetical.

## Field protocol
Keep sensitive files outside the repository. Copy units_template.csv to units.csv and enter unique unit IDs. In links.csv use links_template.csv to record every plausible undirected interference link and mechanism. Screen before assignment.

```sh
python rollout.py screen units.csv links.csv
```

The pair ceiling ignores matching and safety constraints. Aggregate linked components externally, counting each tonne and scheduled hour once. Rebuild and independently validate the cluster graph. Stop if resources still cross clusters. Do not remove edges to manufacture replication.

Only after documented independent fair allocation within each pair, fill completed.csv at the final cluster level with pair IDs, early or late assignment, dry tonnes and scheduled hours for the two 12-week windows. Check completeness against the original roster, including lost pairs. Use the final verified graph (header only if independent).

```sh
python rollout.py test-randomized completed.csv cluster_links.csv
```

The enumerator supports up to 16 pairs. It cannot verify the lottery or discover unreported spillovers. It rejects linked units and undefined log outcomes. Preserve failed observations. Report missingness and raw quantities. See pages 5–8 for timing, assumptions and conditions for withholding claims.
