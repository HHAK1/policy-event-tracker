"""Reproduce the political alignment audit and fixed-volume gas arithmetic."""

from collections import defaultdict, Counter
import csv, gzip, json, sys
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent


def read():
    d = json.loads(gzip.decompress((ROOT / "../../data/un_votes.json.gz").read_bytes()))
    return d["country_codes"], d["ballots"]


def compare(d, pre, post, peer="RUS", common=False):
    countries, ballots = d
    i, j = map(countries.index, ["ARM", peer])
    groups = defaultdict(list)
    years = tuple(pre) + tuple(post)
    for date, res, uid, title, topics, v, tally in ballots:
        y = int(date[:4])
        if y in years:
            groups[" ".join(title.casefold().split())].append((y, res, v[i], v[j]))

    def valid(r):
        return r[2] in "YNA" and r[3] in "YNA"

    def match(row):
        return int(row[2] == row[3])

    def raw(period):
        return mean(
            match(r) for g in groups.values() for r in g if r[0] in period and valid(r)
        )

    rows = []
    for title, g in sorted(groups.items()):
        if common and Counter(r[0] for r in g) != Counter(years):
            continue
        left = [r for r in g if r[0] in pre and valid(r)]
        right = [r for r in g if r[0] in post and valid(r)]
        if not left or not right or (common and len(left) + len(right) != len(years)):
            continue
        # Pair every earlier ballot with every later ballot within its title.
        # Average the two possible orders of replacing the countries' vote distributions.
        arms = []
        peers = []
        for _, _, a, b in left:
            for _, _, c, e in right:
                arms.append(((c == b) - (a == b) + (c == e) - (a == e)) / 2)
                peers.append(((a == e) - (a == b) + (c == e) - (c == b)) / 2)
        before = mean(map(match, left))
        after = mean(map(match, right))
        assert abs(after - before - mean(arms) - mean(peers)) < 1e-10
        rows.append(
            dict(
                title=title,
                before=before,
                after=after,
                arm=mean(arms),
                peer_change=mean(peers),
                votes=" ".join(f"{r}={a}{b}" for _, r, a, b in left + right),
            )
        )

    def avg(k):
        return mean(r[k] for r in rows)

    changes = [r["after"] - r["before"] for r in rows]
    leave = [(sum(changes) - x) / (len(rows) - 1) for x in changes]
    return (
        dict(
            peer=peer,
            before_start=pre[0],
            after_start=post[0],
            strict=int(common),
            titles=len(rows),
            raw_pre=raw(pre),
            raw_post=raw(post),
            matched_pre=avg("before"),
            matched_post=avg("after"),
            change=mean(changes),
            arm=avg("arm"),
            peer_change=avg("peer_change"),
            leave_min=min(leave),
            leave_max=max(leave),
        ),
        rows,
    )


def write(file, rows):
    with file.open("w") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow(
                {k: round(v, 9) if isinstance(v, float) else v for k, v in r.items()}
            )


def run(out):
    out.mkdir(parents=True, exist_ok=True)
    d = read()
    results = []
    for a, b in [(2010, 2015), (2010, 2014), (2007, 2010), (2010, 2017)]:
        for peer in ["RUS", "FRA", "USA", "CHN"]:
            for strict in [False, True]:
                stats, rows = compare(d, range(a, a + 3), range(b, b + 3), peer, strict)
                results.append(stats)
                if a == 2010 and b == 2015 and peer == "RUS":
                    write(out / ("annual.csv" if strict else "matched.csv"), rows)
    write(out / "windows.csv", results)
    write(
        out / "gas.csv",
        [
            dict(
                share=f,
                premium_USD_per_1000m3=p,
                volume_million_m3=2229 * f,
                annual_increment_million_USD=2.229 * f * p,
            )
            for f in [0.1, 0.25, 0.5, 1]
            for p in [10, 25, 50, 100]
        ],
    )


def contrast(d):
    codes, ballots = d
    Y = [2010, 2011, 2012, 2015, 2016, 2017]
    groups = defaultdict(list)
    for date, res, uid, title, _, v, _ in ballots:
        y = int(date[:4])
        if y in Y:
            groups[" ".join(title.casefold().split())].append((y, res, v))
    output = []
    for title, g in sorted(groups.items()):
        if Counter(x[0] for x in g) != Counter(Y):
            continue
        for peer in ("FRA", "USA", "CHN"):
            a, r, p = [
                [v[codes.index(k)] for _, _, v in sorted(g)]
                for k in ("ARM", "RUS", peer)
            ]
            if not set(a + r + p) <= set("YNA"):
                continue

            def agreement(x, span):
                return mean(a[j] == x[j] for j in span)

            def delta(x):
                return agreement(x, range(3, 6)) - agreement(x, range(3))

            output.append(
                dict(
                    title=title,
                    peer=peer,
                    arm="".join(a),
                    rus="".join(r),
                    other="".join(p),
                    fixed_split=int(len(set(r)) == len(set(p)) == 1 and p != r),
                    rus_delta=delta(r),
                    other_delta=delta(p),
                    difference=delta(r) - delta(p),
                )
            )
    return output


if __name__ == "__main__":
    out = Path(sys.argv[1])
    run(out)
    write(out / "contrast.csv", contrast(read()))
