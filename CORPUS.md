# Bulk historical publication corpus

Collects public archive links and short title metadata from the prime minister and presidential websites. Armenian and English editions are separate URL records, not independent political events. No full article text is copied, no candidates are automatically labelled or published to the website. The archive dates are inferred from URLs and need review.

The initial bulk workflow requests multiple ranges in both languages, including presidential press-release pages 600–999 as an exploratory attempt to reach earlier administrations. Page offsets shift over time and language editions can differ. The resulting coverage.json records actual observed dates, per-year URL counts, pages with results and empty or failed pages; it is not evidence that all publications in those years were collected.

Run a local shard with python bulk_collect.py --office president --lang hy --section statements-and-messages --start 0 --end 10 --out shard. Merge multiple shard directories with python merge_corpus.py shards corpus. The GitHub Actions workflow runs the initial bulk crawl and combines its artifacts. The earlier 360-publication collection is a separate artifact and may overlap with this corpus.

Collection respects robots.txt, throttles requests, stops a shard on access limiting, and retains missing-page evidence. The archive may contain unrelated domestic subjects. Before analysis, review dates and relevance, link translation editions, deduplicate content across publications, and verify claims against independent sources. A URL count does not establish a count of commitments, legal milestones or unique events.
