# V20 · Political profiles and documentary accountability

## Research questions

1. How much does official publication coverage differ across people, years, institutional archives and language editions?
2. Can a reader distinguish a named mention from an attributed statement, and a statement from actual implementation?
3. Can the available archive recover the known source behind a provisional policy paraphrase, with and without metadata supplied?
4. Which pieces of documentary evidence were publicly dated by a selected milestone?

These are descriptive and retrieval questions, not a population survey, evaluation of incumbents, inference about private beliefs, or personal honesty index.

## Source base and units

The archive is the frozen V18/V19 snapshot from workflow run 49716329485: 10,937 Armenian and English listing editions, 6,190 language-neutral URL families, of which 4,747 have both language editions. The body layer remains the V19 independently sampled set (81 retained articles from 96 selected); it is not expanded in V20. The statement layer contains 49 previously coded, AI-assisted Armenian source readings from 23 distinct URL families, with 13 scope-screened comparisons. No new human adjudication is claimed. The case layer adds four documentary cases to the prior 18. The case and statement counts overlap: do not sum them as unique events.

Actor profiles join each explicit speaker and case actor by exact canonical name. Nineteen person rules in the V19 dictionary and four additional case-only people/institutions yield 23 profiles. Some actors have no attributed statement or case; absence is displayed as absence of data, not absence of political activity. Archive rules measure names, not pronouns, office titles, attendance, authority or actual speaker. A case attached to multiple actors appears in each relevant profile but is counted only once globally. In particular, Rustam Badasyan's statement about the Anti-Corruption Committee is not attributed to Nikol Pashinyan simply because the PM chaired the meeting.

## Archive profiles

For each year, archive office and language filter, the denominator is all distinct URL families present in that slice; the numerator is families with an explicit name rule in at least one selected edition. The combined view unions editions without adding translations. A numerator of zero with a nonzero denominator is displayed as zero; the absent name rule of a case-only person is **not measured**, not zero. Rates are conditional on archive coverage, which varies sharply by office, date, genre and language. Never compare name counts as popularity.

For co-mentions, require that both names occur together in the same edition. Deduplicate neighbor pairs at the family level, so a bilingual page pair cannot add two counts. No relationship type, sign, direction, influence, or alliance inferred. Both-language audit is independent of the selected language filter: among exact paired URL families, count both, English-only, Armenian-only, or neither. Report overlap both / union; not accuracy, translation fidelity or bias. Links to discordant editions are illustrative and limited to recent examples.

The profile filters constrain archive numbers by language/office/year, but attributed statements and cases by actor and publication/anchor year only, since they are source-reviewed rather than derived from archive mentions. V19 body counts respond to all filters and cover only the bounded source sample. Each statement comparison requires both dated statements to lie in the selected years and target; comparisons never aggregate to a consistency score.

Example computed totals, all years and both offices/languages:
- Nikol Pashinyan: 1,170 family mentions, 815 paired families with at least one matching edition (718 both, 81 English-only, 16 Armenian-only), 24 provisional statements, 8 comparisons, 11 linked cases.
- Serzh Sargsyan: 2,496 family mentions, 2,389 paired matched families (2,340 both, 20 English-only, 29 Armenian-only), 14 provisional statements, 3 comparisons, 5 linked cases.
Archive name rules differ by actor, and editorial sampling/tenure differs; these comparisons are not measurements of relative prominence.

## New documentary cases

Four carefully scoped documentary cases were selected in V20. The evidence relations are analyst-coded, not model inferences. Existing 18 cases remain unchanged in their original register. V20 compiles the new register with the same validation and joins both registers, retaining a distinct provenance hash. The case list is selected, not representative; there is no fulfillment rate for persons.

1. **December 2018 early parliamentary election**. [16 October address](https://www.primeminister.am/en/statements-and-messages/item/2018/10/16/Nikol-Pashinyan-message-16-10/) describes a resignation and December election plan. [President's 1 November decree](https://www.president.am/hy/decrees/item/4688/) set 9 December, [10 December message](https://www.president.am/en/statements-and-messages/item/2018/12/10/President-Armen-Sarkissian-message-after-Elections/) and [OSCE/ODIHR observation](https://odihr.osce.org/odihr/elections/405893) document occurrence. Outcome: election took place within the December window. 31 December is an operational upper bound, not a stated exact election date.
2. **Anti-Corruption Committee**. [3 October 2019 Cabinet report](https://www.primeminister.am/en/press-release/item/2019/10/03/Cabinet-meeting/) attributes the 2021 plan to Justice Minister Rustam Badasyan. [24 October 2022 chairman speech](https://www.anticorruption.am/en/post/speech-of-sasun-khachatryan-chairman-of-the-ra-anti-corruption-committee) reports operations since 23 October 2021. [PACE report, paragraphs 84 and 86](https://pace.coe.int/en/files/33567/html) independently documents the month and institution; it does not verify the exact day. Completion of establishment, not effectiveness or independence. 31 December 2021 is the upper bound of the announced year. The exact date comes from implementer evidence published after the deadline, so replay displays insufficient evidence at that date.
3. **Rome Statute**. [24 September 2023 address](https://www.primeminister.am/en/statements-and-messages/item/2023/09/24/Nikol-Pashinyan-messages/) reiterates the ratification decision. [17 October remarks](https://www.primeminister.am/en/press-release/item/2023/10/17/Nikol-Pashinyan-Roberta-Metsola/) report the parliamentary step. [UN depositary notification](https://treaties.un.org/doc/Publication/CN/2023/CN.471.2023-Eng.pdf) records deposit on 14 November 2023 and an effective date of 1 February 2024. The criterion is international deposit, not security outcomes or subsequent enforcement. No original deadline was specified.
4. **Protocol 13**. In [17 October 2023 remarks](https://www.primeminister.am/en/press-release/item/2023/10/17/Nikol-Pashinyan-Roberta-Metsola/) the PM dated a parliamentary ratification vote to 12 September. [Council of Europe announcement, 19 October](https://www.coe.int/en/web/human-rights-rule-of-law/-/armenia-becomes-45th-member-state-of-the-council-of-europe-to-abolish-the-death-penalty-in-all-circumstances) confirms that vote date, separately from deposit and subsequent effectiveness. Narrow factual corroboration, not an assessment of general human rights performance.

## Evidence replay

Each case has separate statement date, anchor publication date, optional criterion-specific deadline, source publication date, evidence event date (nullable), and evidence cutoff. At time t, the case is visible only after its anchor and event date; an evidence row is visible only when both its publication date and any exact event date are at or before min(t, cutoff). The original status rules run on the visible subset. Empty evidence is insufficient, not contradiction. Milestones include first availability, evidence dates once available, deadline, day after deadline (if within cutoff), final cutoff. This is retrospective replay based on documented publication dates; it is not a real-time log or proof that our collector possessed a document at that time. A forecast is not retrospectively treated as an outcome before its event date. A deadline can be passed but unresolved. After cutoff the last assessment is the last observed state, not a claim about today.

## Known-source retrieval experiment

A static information retrieval diagnostic, separate from V19 genre classification. Query is an existing English or Armenian provisional paraphrase for each of the 49 attributed statements. Each query has a known original URL family and source office/year. All 49 families are indexed in each language. Query text is not the article anchor; source readers generated it using original documents, so it is not a prospective independent user query. Multiple passages can share a family. No manual relevance judgments of other answers exist.

Index all 4,849 English and 6,088 Armenian listing anchors (at most 400 characters). Use separate TF-IDF word 1–2 grams and within-word character 3–5 grams, normalized text, sublinear TF and cosine similarity. No supervised fit or threshold tuning. The rank is exact matching source family position, deterministic URL-order tie break. A zero score is an abstention and never accidentally counts as a hit. For each query compute full-index rank and a separate **metadata-assisted diagnostic** restricted to its known office and publication year. The latter uses information unavailable to the unassisted model, so differences are not evidence of improved semantic understanding. IDF is estimated on the entire static archive, including later articles: not a historical forecasting experiment.

| Language | Method | Full top 10 | Year + office top 10 | Full MRR | Filtered MRR |
|---|---|---:|---:|---:|---:|
| EN | word | 7/49 | 17/49 | 0.067461 | 0.252674 |
| EN | character | 5/49 | 17/49 | 0.099942 | 0.297711 |
| HY | word | 4/49 | 12/49 | 0.085882 | 0.164307 |
| HY | character | 4/49 | 16/49 | 0.078719 | 0.215122 |

These poor hit rates are informative: headline lookup cannot be counted on to recover a source behind a nuanced paraphrase. Even narrowing metadata leaves most queries outside the top ten. Distinct relevant sources may exist, so low known-source rank is not a comprehensive search-quality measure. A full-passage search benchmark with independently written queries and graded judgments is the next scientific priority. The V20 dashboard exposes all query ranks, original links, and top 3 unassisted results, including errors.

## Reproduce

Run the standard site build and restore the same frozen archive artifact via the existing GitHub Actions workflow. Then:

    pip install -r requirements-atlas.txt
    python accountability.py dist/data/publications.json dist/data
    python accountability.py dist/data/publications.json dist/data --verify
    python -m unittest discover -s tests -p 'test_website*.py'

Both preview and production recompile the full profile and retrieval JSON, verify exact deterministic output and run the website suite. No fresh crawler, Kafka or Spark execution is part of this release. The archive is a static snapshot; V20 adds no background monitoring, causal estimate, individual honesty score or validated stance classifier.
