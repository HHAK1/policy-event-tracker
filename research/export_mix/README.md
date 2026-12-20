# Russia’s share of Armenian merchandise exports, 2024–25

Independent research note, 21 December 2026. Descriptive sensitivity analysis. No peer review. AI assistance was used for code, checks, drafting and translation.

Run from repository root with Python 3 (assertions enabled):

    python research/export_mix/replicate.py
    git diff --exit-code -- site/export-sensitivity.csv

The script checks the SHA-256 of [the frozen sector panel](../../data/sector_trade.json.gz). For an updated data vintage, review the revised source, results and page before changing the checksum. The panel was assembled by [sector_trade.py](../../sector_trade.py) from UN Comtrade (Armenia, exports, world and Russia, all transport modes and customs procedures, current USD). See the annual AG2 source URLs in the snapshot and [UN Comtrade](https://comtradeplus.un.org/). Overall totals use the world and Russia export observations in [the trade panel](../../data/trade_network.json.gz). No raw records are included in the output CSV.

For each eligible HS 2022 chapter c, compute 100 × (exports to Russia − chapter c exports to Russia) / (world exports − chapter c world exports). Require both records in both years. The all row uses the full annual totals. Differences are percentage points computed before rounding. Each sensitivity row omits one chapter independently. These are overlapping accounting comparisons. They are neither independent samples nor a test of statistical significance.

The Russia-bound value fell by about USD 221 million while worldwide exports fell by about USD 4.73 billion. Outside HS 71, Russia-bound value rose slightly while worldwide value rose faster. Both fractions therefore move in the opposite direction to their numerators. Neither change identifies a causal effect. Gross export value does not measure local value added, quantities, buyer switching costs or dependence of specific firms.
