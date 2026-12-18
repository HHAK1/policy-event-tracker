"""Audit shared source documents before training longitudinal classifiers.

This uses only frozen packet metadata, not human labels, ranks or model scores.
URL language normalization and exact document hashes are conservative duplicate
proxies: different slugs or paraphrased translations can still conceal overlap.
"""
from collections import Counter, defaultdict
from datetime import date
import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit
from pair_review import verify_pool

CUTOFFS = ("2018-05-08", "2020-09-27", "2023-09-19", "2024-01-01", "2025-01-01")


def url_family(url):
    u = urlsplit(url)
    parts = u.path.strip('/').split('/')
    if parts[0].lower() in ('hy', 'en'):
        parts = parts[1:]
    return u.hostname.lower() + '/' + '/'.join(parts).lower()


class Groups:
    def __init__(self):
        self.parents = {}

    def find(self, key):
        self.parents.setdefault(key, key)
        if self.parents[key] != key:
            self.parents[key] = self.find(self.parents[key])
        return self.parents[key]

    def join(self, a, b):
        a, b = self.find(a), self.find(b)
        if a != b:
            self.parents[max(a, b)] = min(a, b)


def audit(pool):
    pairs = list(verify_pool(pool).values())
    sources = {}
    seen_id, seen_hash, seen_family = {}, {}, {}
    duplicates = Groups()
    for pair in pairs:
        for side in ('earlier', 'later'):
            item = pair[side]
            url = item['source']
            date.fromisoformat(item['publication_date'])
            meta = {k: item[k] for k in ('publication_date', 'document_id', 'text_sha256')}
            if url in sources and sources[url] != meta:
                raise ValueError('Conflicting source metadata')
            sources[url] = meta
            duplicates.find(url)
            for value, seen in ((item['document_id'], seen_id),
                                (item['text_sha256'], seen_hash),
                                (url_family(url), seen_family)):
                if value in seen:
                    duplicates.join(url, seen[value])
                seen[value] = url
    family = {url: duplicates.find(url) for url in sources}
    by_family = defaultdict(list)
    for url, group in family.items():
        by_family[group].append(url)
    group_dates = {g: sorted(sources[u]['publication_date'] for u in urls)
                   for g, urls in by_family.items()}
    edge_groups = Groups()
    edges = {}
    references = Counter()
    for pair in pairs:
        a, b = [family[pair[s]['source']] for s in ('earlier', 'later')]
        edge_groups.join(a, b)
        edges[pair['pair_id']] = (a, b)
        references.update((a, b))
    components = Counter(edge_groups.find(a) for a, _ in edges.values())
    temporal = []
    for cutoff in CUTOFFS:
        # Assign whole source families, excluding any group straddling cutoff.
        train = {g for g, dates in group_dates.items() if dates[-1] < cutoff}
        test = {g for g, dates in group_dates.items() if dates[0] >= cutoff}
        train_pairs = [pid for pid, (a,b) in edges.items() if a in train and b in train]
        test_pairs = [pid for pid, (a,b) in edges.items() if a in test and b in test]
        train_sources = {g for pid in train_pairs for g in edges[pid]}
        test_sources = {g for pid in test_pairs for g in edges[pid]}
        train_ids, test_ids = set(train_pairs), set(test_pairs)
        excluded = set(edges) - train_ids - test_ids
        temporal.append({
            'cutoff': cutoff, 'train_pairs': len(train_ids), 'test_pairs': len(test_ids),
            'excluded_pairs': len(excluded), 'train_families': len(train_sources),
            'test_families': len(test_sources), 'shared_families': len(train_sources & test_sources),
            'train_pair_ids': sorted(train_ids), 'test_pair_ids': sorted(test_ids),
            'excluded_pair_ids': sorted(excluded),
        })
    return {
        'schema': 'apw-corpus-audit-v1', 'packet_id': pool['packet_id'],
        'pair_count': len(pairs), 'source_urls': len(sources),
        'source_families': len(by_family),
        'multi_url_families': sum(len(urls) > 1 for urls in by_family.values()),
        'component_pair_counts': sorted(components.values(), reverse=True),
        'retain_all_disjoint_split_possible': len(components) >= 2,
        'topics': dict(sorted(Counter(p['topic'] for p in pairs).items())),
        'languages': dict(sorted(Counter(p['language'] for p in pairs).items())),
        'max_family_references': max(references.values()),
        'temporal_splits': temporal,
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--packet', default='data/pair_review_pool.json')
    parser.add_argument('--output', default='corpus-audit.json')
    args = parser.parse_args()
    result = audit(json.loads(Path(args.packet).read_text(encoding='utf-8')))
    Path(args.output).write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print({k:v for k,v in result.items() if k != 'temporal_splits'})
