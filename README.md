# Policy Event Tracker V5

PSL M2 Data Streaming prototype: distinguish political statements, institutional actions and legal milestones.

- [Research dataset](data/research_events.json): 44 curated events, 41 distinct source URLs, nine cases, October 2022–December 2026.
- [Research guide V5](RESEARCH_V5.md): enriched evidence metadata and native Spark windows.
- [Quickstart](QUICKSTART.md): original four-event demonstration.

Run `python research.py` for the enriched replay without Kafka or Spark. For candidate discovery, run `python collect.py --source pm --pages 10` or `python collect.py --source both --pages 5`. The PM collector traverses press releases, interviews and statements; collection is broad and may include unrelated domestic publications. Candidates remain separate and unreviewed. Live archive collection still requires an internet-connected runtime test.

Run `python -m unittest discover -s tests -v` after installing the UI requirements. The GitHub Actions workflow runs the local unit suite. Full Kafka/Spark integration and real-world ML evaluation remain open. The project is a purposive pilot, not a representative geopolitical index. Armenia's domestic accession-process law does not mean EU membership.
