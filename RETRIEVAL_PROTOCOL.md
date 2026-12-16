# Original speech retrieval and comparison protocol

The speech collection run 49772896341 extracted candidate article containers from 111 of 120 requested pages (52 Armenian, 59 English). Neither extraction nor institutional provenance establishes speaker identity. No original text was stored in the published artifacts.

The retrieval pilot reacquires up to 60 sampled pages under robots policies, checks extracted text hashes against the original pilot, and indexes normalized paragraphs in memory. It applies separate Armenian and English character n-gram TF-IDF searches for five fixed policy topics. Public outputs contain source links, paragraph locators, hashes, rank and similarity, not full text. Similarity identifies potential relevance only, not stance, inconsistency, veracity or fulfillment. No inferred individual attributes are published.

Two reviewers independently inspect the original passage and label relevance, attribution, proposition, stance and speech act. A locator is the one-based paragraph index after the extraction rules, not a publisher paragraph number. A changed text hash is excluded. A proper retrieval evaluation requires judging relevant and nonrelevant passages, including some not returned by the baseline; top-k relevance labels alone cannot establish recall.

The separate curated-summary benchmark uses same manually assigned policy case and a later date as a weak relevance proxy. It compares word and character TF-IDF using recall@3, recall@5 and mean reciprocal rank. Case IDs are not supplied as model features. This small, selected dataset is a diagnostic only; it is not a validated stance or contradiction benchmark.

Next use reviewed passages to build a labelled proposition dataset, compare multilingual embeddings with lexical retrieval, and evaluate pair-level relations against independent annotation. Preserve source, scope, time, conditions and attribution. Do not equate changed circumstances or language with deception.
