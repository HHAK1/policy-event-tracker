# Political communication measurement: initial literature and protocol

## Literature
- Grimmer & Stewart (2013), Text as Data, Political Analysis 21, 267–297. https://doi.org/10.1093/pan/mps028 — validate measures against human judgments for the specific research task.
- Haselmayer & Jenny (2017), Sentiment analysis of political communication: combining a dictionary approach with crowdcoding, Quality & Quantity 51, 2623–2646. https://doi.org/10.1007/s11135-016-0412-4 — build and validate domain- and language-specific dictionaries.
- Thomson et al. (2017), The Fulfillment of Parties’ Election Pledges, AJPS 61, 527–542. https://doi.org/10.1111/ajps.12313 — explicit pledge definitions and documented fulfillment; separate eligibility, authority, deadlines and outcomes.
- Sentiment Is Not Stance: Target-Aware Opinion Classification for Political Text Analysis. https://www.cambridge.org/core/journals/political-analysis/article/sentiment-is-not-stance-targetaware-opinion-classification-for-political-text-analysis/743A9DD62DF3F2F448E199BDD1C37C8D — distinguish general tone from a position toward an identified target.
- ParlaSent (2025), mapping sentiment in political discourse with large language models. https://doi.org/10.1080/2474736X.2025.2508377 — candidate domain-specific multilingual baseline; Armenian validity not established.

## Measurement design
Current unit: official publication URL and headline. VADER compound score is lexical tone in English only. Year/month averages, positive and negative shares, and counts are descriptive of the collected sample; suppress estimates with n<10. No interpolation across missing periods. Stratify by office and genre; neither office nor genre establishes authorship. Translation editions may overlap. No scores rank political actors or establish honesty.

Next: define separate human annotation fields for tone, topic, target-specific position, uncertainty, speech act and testable commitment. Keep original text, dates, source and language; review full context where permitted. Sample across historical periods, languages and genres; use two independent annotators and adjudication. Report class prevalence, agreement, macro F1 and calibration, with temporal and source-held-out evaluation. Benchmark VADER against a political-domain model before interpreting changes. For implementation tracking use explicit deadlines, linked documented outcomes and censoring; avoid conflating changed circumstances with intent. Historical period boundaries are descriptive, not causal estimates.

The current archive is purposive and coverage differs by time and office. No statistically representative conclusions or causal effects are claimed. For subsequent analysis, use fixed genre/source strata and report coverage, missingness and sensitivity to archive selection. The website displays only exploratory lexical headline tone, not an assessment of political performance.
