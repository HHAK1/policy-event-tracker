# Real publication labeling pilot

28 actual English headlines from the Armenian Prime Minister's official site, found in public search results and manually labeled in this development session. The source URLs and publication dates are retained. The labels describe the primary subject of the publication, not verified legal effect. The records are a purposive single-annotator pilot, not a representative sample or independently adjudicated ground truth.

Codebook:
- statement: speech, interview, press briefing or media remarks, even if they mention earlier actions.
- contact: reported meeting, reception or call, without a new signed instrument as the primary subject.
- agreement: reported signing or adoption of a joint document; no inference of ratification, binding force or implementation.
- ambiguous/unrelated: leave unlabelled for now, never force a label.

When a release describes both a meeting and signing, label by the primary reported development. Related releases are grouped by partner or policy topic. The groups are approximate, not verified unique events. The sample deliberately includes multiple partners and all three categories.

Run python publication_model.py after installing the UI requirements. Four-fold grouped cross-validation holds out entire partner/topic groups and compares TF-IDF logistic regression against a majority baseline. This is exploratory: headlines contain publication-type cues; one publisher dominates; groups overlap in actors; no independent external test exists. These three labels are separate from the seven event categories and the original synthetic classifier. Never infer legal status from this model.

The unreviewed archive corpus is separate. Run python collect.py --source pm --pages 20 to collect candidates; counts depend on access. The workflow "Collect public publications" attempts the same task and uploads a private-to-run-access artifact of candidate links and headlines when successful. It does not publish or automatically label candidates in git. Review source pages, remove unrelated content, group related publications and obtain a second reviewer before building a larger benchmark. Do not copy complete articles into this repository.
