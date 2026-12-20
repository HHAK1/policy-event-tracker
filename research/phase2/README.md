# Strategic autonomy — Phase II development
**Research only. No causal headline, no public website deployment, no change to the frozen PSL streaming project.**
Frozen streaming commit: 3f8bd8f4a3b0477602c415fa81ee98d208bca827. Initial pre-analysis commit on the isolated branch: 31e9b9e85f2825880ca23c2bf51afb4ab44d7d6e. See [DESIGN.md](DESIGN.md) for frozen choices, [IDENTIFICATION.md](IDENTIFICATION.md) for six causal designs + financial extension, [INVENTORY.md](INVENTORY.md), [LITERATURE.tsv](LITERATURE.tsv), [ROADMAP.md](ROADMAP.md). Paper source in paper/; open preview.html locally (not Pages).

## Reproduce from repository root
Python 3.11+ with numpy, scipy, pandas, matplotlib; see requirements.txt in this directory. Raw source retrieval and downstream estimates are separate. No credentials. For an exact snapshot, check source hashes in results; APIs can revise. Observe UN Comtrade terms and limits.
```bash
python -m venv .venv-research
source .venv-research/bin/activate
pip install -r research/phase2/requirements.txt
mkdir -p phase2-output
python research/phase2/collect_wdi.py --dest phase2-output
python research/phase2/collect_japan.py --dest phase2-output --cache phase2-raw
python research/phase2/estimate_japan.py phase2-output/japan_panel.json phase2-output/japan_results.json
python research/phase2/plot_japan.py phase2-output/japan_results.json phase2-output
python research/phase2/secondary.py --data data --out phase2-output --wdi phase2-output/wdi_panel.csv
python research/phase2/reproduce_phase1.py data phase2-output/phase1
python research/phase2/test_phase2.py -v
python political_economy.py --verify
(cd research/phase2/paper && pdflatex working_paper.tex && pdflatex working_paper.tex)
```
The remote workflow completed, but Comtrade returned rate limits on several queries: 92 retained, 2,154 records; 5 importers and 18 eligible cells, **failed** minimum support, no coefficients reported. The permitted local collection captured 124 retained queries, six empty, 2,773 records, 71 eligible cells and 12 countries. The report uses local acquisition. Do not retry excessive requests or turn missing into zeros. The raw local panel is not publicly redistributed; source request manifests and hashes are committed, plus aggregate outputs. CI artifact is time-limited, not guaranteed long-term availability. WDI metadata and actual coverage preserved, not all requested series available.

Results:
- Replicated 2023–24 Russia import share increase 19.89 pp, 14.54 pp composition effect (HS71 vs rest).
- Historical supplier envelope coverage does not measure capacity. Persistence won both forecast holdouts; no tuning on held-out outcomes.
- Industrial budget +1 pp -> modeled gap improvement 1.54 pp; essentials same budget -> zero; simultaneous wheat alternative cap +1 pp per historical non-Russian lane -> modeled gap 6.25 pp smaller. Assumed capacities/recourse, not welfare or causal estimate.
- All-ballot ARM Russia-minus-France gap 18.88 -> 1.15 pp; 22 title recurring subset 36.41 -> 37.21 pp. Descriptive, not coercion.
- Primary quake regression 2011 coefficient -0.0694 log points per 10 pp prior Japan share, nominal 95% importer clustered CI [-0.3663,0.2275]; 2008 placebo similar, one event and small cluster count. No identified causal result.
- 17-country 2000–25 WDI panel, 9,521 non-null of 14,144 requested; six legacy WGI codes unavailable. No institutional moderation estimate.
- 44 institutional records conservatively crosswalked, 21 require manual review, not independent gold labels. No reliability claim.

Research tests: 5 passed (synthetic known coefficient, missing explicit partner, stop rule, LP monotonicity, temporal holdout isolation). CI base regression passed. Actual reproducibility logs in results. Model feasibility and predictive errors are distinct targets; no national-autonomy index.
