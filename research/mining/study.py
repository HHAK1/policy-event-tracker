"""Reproduce the accounting bridges and feasible allocations. Amounts in AMD thousands."""

import csv, sys, hashlib, subprocess
from pathlib import Path
from math import ceil, isclose

BASE = Path(__file__).parent
FILES = {
    "esg": "ec42734df2ebec642040ac6e34363b389f42d0876ee5a8124c29fc3180813561",
    23: "5add2c3c6f230a9f0968924a38c6d8fe048aa2b690d82db8315ec9b732cf5538",
    24: "568ddd31edd144f5f88516feeff369608d2686881ec06743458e581cbd120275",
    25: "f8244d88f95089b9a337d39e093e138af8fccda7f2b91789e877d5b8af2a9d92",
}
YEARS = (2023, 2024, 2025)


def check(root, rows):
    for y, h in FILES.items():
        p = root / f"{y}.pdf"
        assert hashlib.sha256(p.read_bytes()).hexdigest() == h
        pages = (
            subprocess.check_output(["pdftotext", "-layout", str(p), "-"])
            .decode()
            .split("\f")
        )
        if y == 23:
            assert "6,106,168" in pages[4]
            continue
        if y == "esg":
            assert all(x in pages[9] for x in ("135.6", "167.2", "38.8"))
            continue
        for r in rows:
            page = r[f"page{y}"]
            if not page or r["metric"] == "count":
                continue
            for t in ((2023,) if y == 24 else (2024, 2025)):
                v = float(r[str(t)])
                token = f"{int(v):,}" if v.is_integer() else f"{v}"
                if v:
                    assert token in pages[int(page) - 1], (t, r["metric"], token, page)


def bounds(t, a, b):
    if not (t > 0 and 0 <= a <= t and 0 <= b <= t):
        raise ValueError
    return max(0, a + b - t), min(a, b)


def estimate(y, d):
    t = d["total"]
    f = d["foreign"]
    m = d["metal_customers"]
    assert f + d["domestic"] == t == m + d["other_customers"]
    assert d["revenue"] == sum(
        d[k] for k in ("copper", "moly", "ferro", "freight", "other")
    )
    assert d["pretax_cash"] - d["income_tax"] - d["royalty23"] == d["ocf"]
    bank = d["bank_short"] + d["bank_long"]
    short = d["bank_short"] + d["other_short_sec"] + d["other_short_unsec"]
    assert d["debt"] == short + d["bank_long"] + d["other_long"]
    cap = d["ppe"] + d["stripping"] + d["intangible"]
    lo, hi = bounds(t, f, m)
    large = t * d["large_pct"] / 100
    l, h = bounds(t, f, large)
    r = t * (0.005 if y == 2025 else 0.05) / 100
    return dict(
        year=y,
        foreign_metal_low=lo,
        foreign_metal_high=hi,
        foreign_large_low=l,
        foreign_large_high=h,
        rounding_low=bounds(t, f, large - r)[0],
        rounding_high=bounds(t, f, large + r)[1],
        min_large_foreign=max(
            int(l > 0), d["count"] - max(0, ceil(d["domestic"] / 1e6) - 1)
        ),
        cap=cap,
        after_cap=d["ocf"] - cap,
        after_dividend=d["ocf"] - cap - d["cash_dividend"],
        royalty_accrual=d["royalty2"] + d["royalty3"],
        short=short,
        short_share=short / d["debt"],
        bank=bank,
        nonbank=d["debt"] - bank,
        related_scale=d["common_sales"] / d["revenue"],
    )


def products(a, b):
    for k in ("copper", "moly", "ferro", "freight", "other"):
        delta = b[k] - a[k]
        qty = unit = 0
        if k in ("copper", "moly"):
            x, z = a[k + "_dmt"], b[k + "_dmt"]
            p, q = a[k] / x, b[k] / z
            qty = (z - x) * (p + q) / 2
            unit = (q - p) * (x + z) / 2
            assert isclose(qty + unit, delta)
        yield dict(
            product=k,
            change=delta,
            volume=qty,
            unit_value=unit,
            unallocated=round(delta - qty - unit),
        )


def write(path, rows):
    with path.open("w") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def run(out, root=None):
    with (BASE / "inputs.csv").open() as f:
        rows = list(csv.DictReader(f))
    if root:
        check(root, rows)
    a = [{r["metric"]: float(r[str(y)]) for r in rows} for y in YEARS]
    z = [estimate(y, d) for y, d in zip(YEARS, a)]
    assert z[2]["rounding_low"] > z[1]["rounding_high"]
    assert z[2]["foreign_metal_low"] < z[1]["foreign_metal_high"]
    out.mkdir(exist_ok=True, parents=True)
    opening = -6106168
    for d, r in zip(a, z):
        closing = d["payable"] - d["receivable"]
        charge = r["royalty_accrual"] + d["royalty1"] + d["prior"]
        implied = charge + opening - closing
        usd = implied / d["rate"] / 1000
        r.update(
            charge=charge,
            opening_net=opening,
            closing_net=closing,
            implied=implied,
            usd_m=usd,
            gap_m=usd - d["usd_reported"],
        )
        opening = closing
    write(out / "results.csv", z)
    write(out / "mix.csv", list(products(a[1], a[2])))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
