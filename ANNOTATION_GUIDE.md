# Armenian headline annotation pilot

Two reviewers independently label the same 300 sampled original Armenian headlines, using positive, neutral, negative, mixed or unclear. Label expressed linguistic tone, not whether the described event is desirable, true or politically justified. Neutral administrative announcements are neutral unless the wording itself expresses sentiment. Mixed indicates explicit competing valence; unclear indicates insufficient context. Record the target if explicit, uncertainty and notes. Do not infer the speaker's personal emotions.

The sample is reproducible with seed 42, stratified across observed periods, offices and genres, with exact normalized headline duplicates excluded. It deliberately overrepresents small strata and is not a probability sample. Review source links and original context when needed; mark uncertainty. Do not see the other reviewer's labels before completion.

Download both CSV files from the Prepare Armenian annotation sample workflow. Complete them separately. Run python annotation_agreement.py reviewer_a.csv reviewer_b.csv after installing scikit-learn. Report agreement and Cohen's kappa before adjudication. Preserve disagreements; create an adjudicated dataset separately. Do not train or publish an Armenian sentiment model before independent labels and held-out evaluation exist.
