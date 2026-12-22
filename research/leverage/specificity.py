"""Explore benchmark selection, voting rules and temporal leakage in the annual sample."""

from collections import Counter, defaultdict
from statistics import mean
from pathlib import Path
import sys
from study import read, write

YEARS = (2010, 2011, 2012, 2015, 2016, 2017)


def sample(codes, ballots):
    groups = defaultdict(list)
    for date, symbol, _, title, _, votes, _ in ballots:
        year = int(date[:4])
        if year in YEARS:
            groups[" ".join(title.casefold().split())].append((year, votes))
    output = {}
    for title, records in sorted(groups.items()):
        if Counter(y for y, _ in records) != Counter(YEARS):
            continue
        choices = {
            k: "".join(v[i] for _, v in sorted(records)) for i, k in enumerate(codes)
        }
        if set(choices["ARM"] + choices["RUS"]) <= set("YNA"):
            output[title] = choices
    return output


def delta(a, b, rule):
    def score(x, y):
        if rule == "exact":
            return int(x == y)
        if rule == "shared_yes_no":
            return int(x == y and x in "YN")
        if rule == "ordinal":
            return 1 - abs("NAY".index(x) - "NAY".index(y)) / 2
        raise ValueError(rule)

    scores = [score(x, y) for x, y in zip(a, b, strict=True)]
    return (sum(scores[3:]) - sum(scores[:3])) / 3


def audit(codes, annual):
    for peer in sorted(set(codes) - {"ARM", "RUS"}):
        for horizon in (3, 6):
            eligible = []
            for votes in annual.values():
                r, p = votes["RUS"][:horizon], votes[peer][:horizon]
                if len(set(r)) == len(set(p)) == 1 and p != r and p[0] in "YAN":
                    eligible.append(votes)
            changes = [delta(v["ARM"], v["RUS"], "exact") for v in eligible]
            yield dict(
                peer=peer,
                screen_years=horizon,
                titles=len(changes),
                gains=sum(x > 0 for x in changes),
                declines=sum(x < 0 for x in changes),
                change=mean(changes) if changes else None,
            )


def run(out):
    out.mkdir(exist_ok=True, parents=True)
    codes, ballots = read()
    annual = sample(codes, ballots)
    write(out / "comparators.csv", list(audit(codes, annual)))
    write(
        out / "coding.csv",
        [
            dict(
                title=t,
                arm=v["ARM"],
                rus=v["RUS"],
                **{
                    k: delta(v["ARM"], v["RUS"], k)
                    for k in ("exact", "shared_yes_no", "ordinal")
                }
            )
            for t, v in annual.items()
        ],
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
