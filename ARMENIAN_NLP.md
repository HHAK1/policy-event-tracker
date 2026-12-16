# Armenian political NLP: validation plan

The first target is linguistic sentiment, not evaluation of political actors or honesty. Unit of analysis: original Armenian headline or a separately sampled passage. Preserve original language, publication date, source and genre. Do not equate sentiment with stance.

1. Sample Armenian texts across source, genre and historical period, including neutral administrative language and crisis-related language. Link translation pairs where available but keep pairs in the same split.
2. Two independent Armenian-speaking annotators label the tone expressed by the text (positive, neutral, negative, mixed, or unclear), separately from the reported event's desirability. Record uncertainty, target if explicit, and adjudication.
3. Compare majority baseline, word/character TF-IDF logistic regression, and a multilingual transformer fine-tuned on Armenian labels. Do not assume a pretrained multilingual model supports Armenian adequately. Check tokenizer coverage and evaluate on an untouched chronological test set.
4. Report confusion matrix, macro F1, per-class recall, agreement, coverage and uncertainty. Compare genre/source strata and label drift. No public Armenian score until the benchmark has been evaluated.

The current English VADER timeline remains an exploratory lexical baseline. Full-text acquisition and annotation are separate from archive discovery. No Armenian training or validation result exists yet.
