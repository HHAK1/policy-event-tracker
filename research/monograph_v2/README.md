# Dependent Growth and Strategic Autonomy — research monograph, second edition

This edition retains the first-edition core at e4501117c1f4cedab16dafbf1461248a48720edb, the mechanism extension at f2236330d430402cb279a014c5504f101f4c9099, and adds a ten-paper publication architecture, international literature, a continuous-discount sensitivity analysis, a capability-conversion stock model, six study protocols and expanded political-network evidence. No new causal estimate is claimed.

From the repository root, using Python and the prior master paper's requirements (Pandoc, Poppler, Liberation and DejaVu fonts):
```sh
python -m pip install -r research/master_paper/requirements.txt
python research/monograph_v2/build_book.py /tmp/armenia-book-build /tmp/Armenia_Research_Monograph_V2.pdf
```
The build first regenerates prior figures if absent, checks mechanism decomposition and threshold code, then assembles Markdown from the preserved first edition and modular programme, extension, political and references chapters. It produces the combined editable Markdown, figure PDFs and PDF. For separate TeX source, run pandoc on the combined Markdown from the build directory (LaTeX engine not used for verified PDF).

The included sensitivity script reproduces 420 existing scores, computes the break-even discount under equal or unequal fractions and saves discount_sensitivity.csv. See the parent identification modules for input provenance. The source and evidence package is a selected **derived-data** archive, not all original raw trade sources or a complete clean-checkout replay of every econometric result. Original estimates are archived, not independently re-estimated here. Source permissions, versioning, and restricted raw inputs remain as described in research/REPLICATION_INDEX.md. See the first edition for detailed empirical studies and data limitations. The six proposed protocols are prospective, not preregistered or completed.
