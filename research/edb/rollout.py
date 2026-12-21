"""Network screen and paired randomisation test. Only for documented random allocation."""

import csv, sys, math, json
from collections import defaultdict
from evaluate import signs, exact


def screen(units, edges):
    if not units or len(set(units)) != len(units) or any(not u.strip() for u in units):
        raise ValueError("unique nonempty unit identifiers required")
    adj = {k: set() for k in units}
    for a, b in edges:
        if a == b or a not in adj or b not in adj:
            raise ValueError("invalid link")
        adj[a].add(b)
        adj[b].add(a)
    seen = set()
    blocks = []
    for u in sorted(adj):
        if u in seen:
            continue
        queue = [u]
        block = set()
        while queue:
            node = queue.pop()
            if node not in block:
                block.add(node)
                queue.extend(adj[node] - block)
        seen.update(block)
        blocks.append(sorted(block))
    return blocks


def assess(rows, edges):
    blocks = screen([r["unit"] for r in rows], edges)
    if len(blocks) != len(rows):
        raise ValueError("linked units: redesign before randomisation")
    groups = defaultdict(dict)
    for r in rows:
        k = r["pair"]
        arm = r["assignment"]
        if not k.strip() or arm not in ("early", "late") or arm in groups[k]:
            raise ValueError("invalid pairing")
        v = [
            float(r[f])
            for f in ("before_dry_t", "before_hours", "after_dry_t", "after_hours")
        ]
        if any(not math.isfinite(x) or x <= 0 for x in v):
            raise ValueError(
                "log endpoint undefined: report failed endpoint, never drop units"
            )
        a, b, c, d = v
        groups[k][arm] = math.log((c / d) / (a / b))
    if any(len(g) != 2 for g in groups.values()):
        raise ValueError("missing pair member")
    n = len(groups)
    if n > 16:
        raise ValueError("enumerator limited to 16 pairs")
    gap = [g["early"] - g["late"] for g in groups.values()]
    return dict(
        pairs=n,
        mean_log_difference=sum(gap) / n,
        relative_pct=100 * math.expm1(sum(gap) / n),
        sharp_null_p=float(exact(gap, signs(n))[0]),
        minimum_p=2 / 2**n,
    )


if __name__ == "__main__":
    with open(sys.argv[2]) as f:
        rows = list(csv.DictReader(f))
    with open(sys.argv[3]) as f:
        edges = [(r["source"], r["target"]) for r in csv.DictReader(f)]
    if sys.argv[1] == "screen":
        b = screen([r["unit"] for r in rows], edges)
        print(json.dumps(dict(components=b, pair_ceiling=len(b) // 2)))
    elif sys.argv[1] == "test-randomized":
        print(json.dumps(assess(rows, edges)))
    else:
        raise ValueError("choose screen or test-randomized")
