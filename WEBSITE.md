# Armenia Policy Watch — web prototype

The site provides searchable historical and foreign-policy records, filters by period, category and topic, chronology, source links and filtered CSV export. Records are descriptive summaries, not verbatim quotes. It does not assign political ratings or infer dishonesty. The two datasets overlap. Neither constitutes a representative archive; source audit is ongoing.

## Preview
From the repository root:
```sh
python build_site.py
python -m http.server 8000 --directory dist
```
Open http://localhost:8000. No frontend packages or paid hosting needed. Do not open the HTML directly as a file: the browser needs HTTP to load JSON.

## Publish later
The site build workflow uploads the generated dist directory as an Actions artifact. To publish, configure a static hosting provider (for example GitHub Pages using an appropriate Pages deployment workflow) and deploy dist. No deployment or domain has been configured by this change.

## Data architecture
The initial website is a snapshot of the curated JSON files; it does not read Kafka or Spark directly. The eventual backend should expose reviewed records and event-window snapshots from a database populated by Spark. Keep candidate publications separate; never auto-promote a headline, model prediction or unresolved claim. Use a reviewed release workflow for public updates. The public website should expose correction history and clear source provenance, with bilingual labels and source-language metadata added in a later release.
