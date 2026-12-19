# Geopolitical multiplex: economic exposure, voting agreement, and official attention

**Research question:** Do Armenia’s observed international economic connections, multilateral voting behaviour and official publication attention correspond, and how does that correspondence vary over time?

This release is an Armenia-centred **multiplex ego network**: one focal node, 23 predeclared sovereign partner nodes, distinct annual edges per layer, and a separate documentary event register. It does not construct an all-country trade network, infer alliances, or collapse the layers into one political rating.

## Source 1 – bilateral merchandise trade

Source: **UN Comtrade**, [public API documentation](https://comtrade.un.org/en/api-docs), annual commodity trade, HS as reported by Armenia (reporter 51), total commodities, both exports and imports, World plus all returned partners, partner2 = World, total customs and transport mode. The frozen extract covers all 18 calendar years 2008–2025. All 18 preview responses returned fewer than the 500-record cap (234–295 rows per request), for a total of 4,811 distinct year/partner-code/flow records including World denominators. Each row retains the source partner code and ISO label, original primary value, flow, aggregation/reporting flags and HS classification. Response SHA-256, endpoint and count are retained per year. No 2026 annual trade data are supplied.

The API's primary values are current US dollars, not inflation-adjusted. Import and export valuations can differ; merchandise trade includes re-exports where recorded and is not domestic value added, services, investment, or geopolitical influence. Trade reported by Armenia can differ from partner-reported mirror trade; this implementation does not substitute mirrors. Special customs territories and aggregate partner categories are shown as source labels in the broad trade table, not as sovereign UN members.

For country i, direction D (X exports or M imports), and year t:

```
s_i,t,D = V_i,t,D / V_World,t,D
s_i,t,total = (X_i,t + M_i,t) / (X_World,t + M_World,t)
```

A partner ISO is joined exactly and must identify one row per requested direction; an absent or ambiguous row is unknown, never imputed as zero. Combined trade requires both directions. The displayed partner subset does not define the denominator. The public all-partner table ranks only eligible recorded partner codes and includes a link to the original request. The free public research interface is within UN Comtrade's [free visualization/analytics and small-data re-dissemination exemptions](https://uncomtrade.org/docs/re-dissemination-of-data/); [license agreement](https://comtrade.un.org/en/license-agreement). Data attribution is retained in the interface and snapshot.

## Sources 2–3 – recorded votes and official discourse

* See [UN_VOTE_RESEARCH.md](UN_VOTE_RESEARCH.md) for the frozen 2,838-ballot UN Digital Library dataset. For every focal partner and calendar year, compute raw same-vote rate, pair-specific three-category Cohen κ and number of shared cast ballots. Both countries must cast one of Y, N or A. κ and raw agreement in the multiplex require at least 20 shared cast ballots, and κ is undefined when marginals force expected agreement of one. No-votes and absent members are excluded, not treated as abstentions; annual source coverage and agenda composition differ. 2026 is incomplete through 17 September.
* Official attention counts a language-neutral URL family once if at least one available Armenian or English listing headline (first 400 chars) explicitly names the country under predeclared rules. Denominator = all retained families for calendar year, not only name-bearing families. Country names rather than people's names are matched; titles with multiple names count toward each applicable country independently. The Armenian Iran rule preserves the capital letter to avoid confusing a colloquial pronoun with the country. No supervised entity validation or sentiment classification has been performed. For each year, publish the actual counts, PM/president composition, bilingual-family counts and up to four deterministic source records per country. The same source universe is refreshed by the existing daily Pages workflow; frozen historical analysis remains reproducible on its source snapshot. Earliest coverage is sparse and archive composition changes. The official publication archive is not the population of diplomatic activity.

## Cross-layer analysis

For the selected annual year, edge weights remain separate: monetary share (trade), signed κ (voting), publication mention share (official attention). Fixed circular positions are a reading aid, not geographical or ideological coordinates. Line thickness is monotone in absolute edge weight scaled within the current year and layer; a dashed negative κ is below chance agreement, not necessarily direct opposition. A gray node means the layer lacks an observation; zero also has no edge. Each country's table shows actual units and change relative to a user-selected baseline; the three annual series are separately scaled.

The fixed partner panel contains neighbours, relevant diplomatic partners, and prominent merchandise trading economies: RUS, CHN, ARE, GEO, IRN, USA, FRA, DEU, GBR, AZE, TUR, BLR, KAZ, IND, UKR, GRC, ISR, NLD, ITA, CHE, BEL, BGR, VNM. It is a selected panel, not the set of all countries. For two layers retain the intersection of observed partners, then calculate midrank Spearman correlation as Pearson correlation on ranks (at least five paired rows, nonconstant ranks). The top-quintile overlap is Jaccard similarity between sets at or above the top ceil(n/5) rank threshold, including boundary ties. Both are descriptive summaries, not tests of significance, causal models, or predictions. Non-voting and missing trade affect coverage. A correlation between two layers does not imply interdependence or influence. The scatter plot uses a square-root horizontal trade-share axis to show small shares, and original percentage ticks. Click a node or scatter point to inspect source records and annual values.

The primary-source register separately records an observed documentary milestone, date, partner (country or institution), stage, summary, and source. EAEU and EU are organizations, not proxies for Russia and France. Signature, initialling, declaration, adoption, publication and entry into force are different; no ongoing membership or implementation is inferred from a historical event. The register is a purposive sample, not a complete treaty inventory. It includes the EAEU accession and CEPA stages, Georgia and China declarations, US partnership texts and Azerbaijan border commission regulation / peace agreement initialling, all linked to authoritative documents.

## Illustrative frozen results

From the exact source extract, combined merchandise share and κ (three-category, pair-specific denominator):

| Partner | Trade share 2018 | Trade share 2025 | κ 2018 | κ 2025 |
|---|---:|---:|---:|---:|
| Russia | 26.43% | 36.04% | 0.444 (105) | 0.214 (180) |
| China | 10.68% | 12.11% | 0.250 (103) | 0.304 (180) |
| UAE | 2.52% | 10.10% | 0.077 (105) | 0.186 (179) |
| France | 1.64% | 0.99% | 0.207 (105) | 0.293 (180) |
| United States | 2.54% | 1.31% | -0.057 (105) | -0.021 (180) |

In 2024 Russia's trade share was 41.43%, and the UAE's reached 17.86%. The findings illustrate that merchandise exposure and recorded voting agreement do not move in lockstep. There is no causal interpretation: Armenian and partner votes, agenda, trade composition, price and re-export flows may all vary. Russia's voting κ declined while trade share rose; France's trade share fell while κ increased. 2018 trade-vote Spearman ρ = +0.171 (n=23); 2025 ρ = -0.178 (n=22). The difference is not a formal time-change test because year-specific eligible sets differ. On the fixed common-to-both-year country subset, recompute both estimates before comparing them. The 2025 observed cross-section alone gives weak negative rank correspondence among eligible focal partners. This is a research lead rather than proof of a structural break.

In the frozen public official archive (10,937 language editions / 6,190 URL families), 2025 has 616 families (603 PM, 13 president). USA appears in 12, China in 10, Russia and Georgia in nine each, France in eight. These are headline mention counts, not diplomatic visit counts or official support. The website recomputes them on every refreshed retained archive; results may change.

## Reproduce / verify

```sh
python trade_network.py data/trade_network.json.gz --verify
# Deliberate acquisition; source caps and rate limits respected:
python trade_network.py new-trade.json.gz --cache trade-raw-cache
python geopolitical_attention.py dist/data/publications.json attention.json
python geopolitical_attention.py dist/data/publications.json attention.json --verify
node tests/test_geopolitical.cjs
python -m unittest discover -s tests -p test_website_geopolitical.py
```

The standard Pages pipeline regenerates attention from the retained base and incremental archive, validates the frozen trade data, runs tests, and deploys. The trade snapshot is versioned deliberately, rather than automatically changing annually without verification.
