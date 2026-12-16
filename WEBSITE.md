# Armenia Policy Watch — web prototype

Search and filter the two curated datasets, view original sources, export CSV and choose any two historical records for side-by-side reading. The comparison tool only displays dates, record types, topics, descriptions and original links. It does not infer dishonesty, contradictions or causality. Descriptions are summaries; selected records overlap and source audits are ongoing.

## Preview
```sh
python build_site.py
python -m http.server 8000 --directory dist
```
Open http://localhost:8000. The GitHub Actions preview workflow also generates a downloadable website artifact.

## Optional database snapshot
After running the enriched Kafka/Spark replay into research_stream.db:
```sh
python build_site.py --stream-db research_stream.db
python -m http.server 8000 --directory dist
```
The build uses a read-only database connection, publishes only exact matches to the curated JSON on all eleven stored fields, and excludes changed or unknown records. It refuses an empty match set. This is a conservative publication allowlist, not proof of independent source verification. Historical data still comes from the repository. This is a snapshot handoff, not a live web service; the end-to-end Kafka/Spark connection still requires testing. Run without --stream-db for the complete curated repository snapshot.

## GitHub Pages
A manually triggered deployment workflow is included. In GitHub repository Settings > Pages, select GitHub Actions as the build source. Then open Actions > Publish website to GitHub Pages > Run workflow. The deployment run reports the actual public URL if successful. No public deployment or domain is confirmed yet. Review source accuracy and publication permissions before deployment. No credentials or paid hosting are needed for the static prototype.

## Next steps
Source audit and correction history, bilingual interface, expanding comparable historical archive coverage, and a reviewed backend refresh process. Do not automatically publish unreviewed publications or classifier predictions.

## Language and deployment update
The header offers Armenian and English interface modes via ?lang=hy or ?lang=en. Curated record summaries and actor names remain in their original stored English; the Armenian interface explicitly discloses this. Pushes to main changing website assets, reviewed datasets or build files trigger Pages deployment. Collection artifacts remain separate from the published archive. The data panel shows UTC build time and commit ID.

## Publication dashboard V4
The Pages build imports available shards from bulk collection run 49716329485, deduplicates URLs, and publishes original headline metadata separately from curated events. It rebuilds when that collection completes. VADER is an experimental English-only lexical baseline; no Armenian sentiment or political truth score is produced. Counts are URL records, not independent events. Local builds without imported shards show an unavailable archive notice.
