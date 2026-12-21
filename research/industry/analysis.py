"""Rebuild all derived panels. No imputed prices, unreported partner = zero recorded value only."""

from pathlib import Path
import math, sys, hashlib, json, csv
import pandas as pd
import numpy as np
import pycountry
from fetch import codes, ind, urls

HERE = Path(__file__).resolve().parent
MARKETS = "BEL DEU ESP FRA GBR ITA NLD POL USA".split()
KEYS = "growth inflation fx fdi fixed manufacturing credit imports_growth lending current_account reer remittances manufacturing_share gdp".split()


def table(path):
    return pd.read_csv(path)


def raw(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def wdi(path):
    meta, data = raw(path)
    mapping = dict(zip(ind.split(";"), KEYS, strict=True))
    assert meta["pages"] == 1 and meta["total"] == len(data) == len(
        codes.split(";")
    ) * 9 * len(KEYS)
    rows = [
        (
            r["countryiso3code"],
            int(r["date"]),
            mapping[r["indicator"]["id"]],
            r["value"],
        )
        for r in data
    ]
    df = (
        pd.DataFrame(rows, columns=["iso", "year", "series", "value"])
        .pivot(index=["iso", "year"], columns="series", values="value")
        .reset_index()
    )
    assert set(df.iso) == set(codes.split(";")) and set(df.year) == set(
        range(2017, 2026)
    )
    return df[["iso", "year"] + KEYS]


def flows(path, k, y, p, flow):
    d = raw(path)
    assert 0 < d["count"] == len(d["data"]) < 500
    values = {}
    seen = set()
    world = None
    for r in d["data"]:
        assert (
            r["reporterISO"],
            r["refYear"],
            r["flowCode"],
            r["cmdCode"],
            r["partner2Code"],
            r["customsCode"],
            r["motCode"],
        ) == (k, y, flow, p, 0, "C00", 0)
        code = r["partnerCode"]
        v = r["primaryValue"]
        iso = r["partnerISO"]
        assert code not in seen and v >= 0 and math.isfinite(v)
        seen.add(code)
        if code == 0:
            world = v
        else:
            assert iso not in values
            values[iso] = v
    assert world and abs(world - math.fsum(values.values())) < 0.10
    return world, values


def hhi(v):
    total = math.fsum(v)
    return sum((x / total) ** 2 for x in v) if total else None


def analyze(root, buyers, arm, out):
    out.mkdir(exist_ok=True, parents=True)

    def save(name, t):
        pd.DataFrame(t).to_csv(out / (name + ".csv"), index=False, float_format="%.10g")

    save(
        "manifest",
        [dict(file=k, url=url, sha256=digest(root / k)) for k, url in urls()],
    )
    macro = wdi(root / "wdi.json")
    save("macro", macro)
    prices = table(HERE / "metal.csv").set_index("year")
    eu = table(HERE / "../foil_drivers/results/trade.csv").set_index("year")
    a = macro[macro.iso == "ARM"].set_index("year")
    euro = macro[macro.iso == "DEU"].set_index("year")
    eu27 = set(
        "AUT BEL BGR HRV CYP CZE DNK EST FIN FRA DEU GRC HUN IRL ITA LVA LTU LUX MLT NLD POL PRT ROU SVK SVN ESP SWE".split()
    )
    foil = []
    for y in [2024, 2025]:
        w, v = flows(root / f"foil-{y}.json", "ARM", y, "7607", "X")
        foil.append(
            dict(
                year=y,
                world_7607=w,
                eu_7607=math.fsum(v for k, v in v.items() if k in eu27),
                eu_760711=eu.loc[y, "eu_usd"],
            )
        )
    save("scope", foil)
    series = []
    for y in range(2017, 2026):
        w, d = flows(root / f"input-{y}.json", "ARM", y, "7601", "M")
        f, x = flows(arm / f"760711-{y}.json", "ARM", y, "760711", "X")
        assert abs(f - eu.loc[y, "world_usd"]) < 0.01
        fx = a.loc[y, "fx"]
        metal = prices.loc[y, "usd_tonne"]
        series.append(
            dict(
                year=y,
                input_usd=w,
                rus_share=d.get("RUS", 0) / w,
                source_hhi=hhi(d.values()),
                non_rus=w - d.get("RUS", 0),
                exports=f,
                export_hhi=hhi(x.values()),
                deu=x.get("DEU", 0),
                usa=x.get("USA", 0),
                deu_share=x.get("DEU", 0) / f,
                fx=fx,
                reer=a.loc[y, "reer"],
                al=metal,
                amd=f * fx,
                metal_equivalent=f / metal,
                eu_kg=eu.loc[y, "eu_import_kg"],
                eu_unit_usd=eu.loc[y, "eu_import_eur"]
                / eu.loc[y, "eu_import_kg"]
                / euro.loc[y, "fx"],
            )
        )
    save("chain", series)
    obs = []
    total = {}
    for y in range(2021, 2026):
        for k in MARKETS:
            w, s = flows(buyers / f"{k}-{y}.json", k, y, "760711", "M")
            total[k, y] = w
            for iso, v in s.items():
                if pycountry.countries.get(alpha_3=iso) and iso != k:
                    obs.append(dict(o=iso, k=k, y=y, v=v))
    mat = pd.DataFrame(obs).pivot(index="o", columns=["y", "k"], values="v").fillna(0)
    # Year-specific market size and baseline participation.
    changes = []
    for o in sorted(mat.index):
        for y in range(2022, 2026):
            v0 = mat.loc[o, y - 1].reindex(MARKETS).to_numpy()
            v1 = mat.loc[o, y].reindex(MARKETS).to_numpy()
            if v0.sum() <= 0 or v1.sum() <= 0:
                continue
            base = v0 * np.array([total[k, y] / total[k, y - 1] for k in MARKETS])
            gaps = v1 - base
            changes.append(
                dict(
                    origin=o,
                    year=y,
                    outside=int(o not in MARKETS),
                    baseline=v0.sum(),
                    sales=v1.sum(),
                    growth=v1.sum() / v0.sum() - 1,
                    h0=hhi(v0),
                    h1=hhi(v1),
                    change=hhi(v1) - hhi(v0),
                    adjusted=hhi(v1) - hhi(base),
                    net=gaps.sum(),
                    min_gap=gaps.sum() - max(gaps),
                    key=MARKETS[np.argmax(gaps)],
                    deu_gap=gaps[1],
                    effective=1 / hhi(v1),
                    base_effective=1 / hhi(v0),
                )
            )
    changes = pd.DataFrame(changes)
    save("arm_detail", changes[changes.origin == "ARM"])
    ranks = []
    for y in range(2022, 2026):
        for floor in (5, 10, 25, 50):
            for external in (0, 1):
                s = changes[
                    (changes.year == y)
                    & (changes.baseline >= floor * 1e6)
                    & (changes.outside >= external)
                ]
                r = s[s.origin == "ARM"].iloc[0]
                ranks.append(
                    dict(
                        year=y,
                        minimum_m=floor,
                        external_only=external,
                        n=len(s),
                        rank=1 + (s.change > r.change).sum(),
                        adj_rank=1 + (s.adjusted > r.adjusted).sum(),
                        median=s.change.median(),
                        p90=s.change.quantile(0.9),
                        median_adj=s.adjusted.median(),
                        expanding=(s.growth > 0).sum(),
                        both=((s.change > 0) & (s.growth > 0)).sum(),
                    )
                )
    save("ranks", ranks)
    # Rebuild both denominators after removing an importer. Keep the primary
    # peer list fixed and report attrition if all sales were in that country.
    peers = changes[
        (changes.year == 2025) & (changes.baseline >= 1e7) & (changes.outside == 1)
    ]
    variants = []
    for omit in ["none", "pooled", *MARKETS]:

        def basket(o, y):
            s = mat.loc[o, y].copy()
            if omit == "pooled":
                s.loc["DEU"] += s.loc["BEL"]
                s = s.drop("BEL")
            elif omit != "none":
                s = s.drop(omit)
            return s

        vals = {}
        for o in peers.origin:
            prev, now = basket(o, 2024), basket(o, 2025)
            if min(prev.sum(), now.sum()) > 0:
                vals[o] = hhi(now) - hhi(prev)
        g = basket("ARM", 2025).sum() / basket("ARM", 2024).sum() - 1
        variants.append(
            dict(
                omit=omit,
                n=len(vals),
                arm_delta=vals["ARM"],
                rank=1 + sum(v > vals["ARM"] for v in vals.values()),
                growth=g,
            )
        )
    save("leave_out", variants)
    fixed = changes[
        (changes.year == 2022) & (changes.baseline >= 1e7) & (changes.outside == 1)
    ].origin
    f = changes[(changes.year == 2025) & changes.origin.isin(fixed)]
    s = peers.sort_values("change", ascending=False)
    save("peers", s[["origin", "growth", "h0", "h1", "change", "adjusted"]])
    save(
        "fixed_cohort",
        f[["origin", "growth", "h0", "h1", "change", "adjusted"]].sort_values(
            "change", ascending=False
        ),
    )
    print(
        "2021 fixed cohort",
        len(fixed),
        "retained",
        len(f),
        "rank",
        1 + (f.change > f[f.origin == "ARM"].change.iloc[0]).sum(),
    )
    counts = changes[changes.origin == "ARM"]
    assert np.allclose(
        counts.net,
        table(HERE / "../foil_drivers/results/summary.csv").query("group=='all'").gap,
        atol=0.05,
    )

    countries = []
    for k in MARKETS:
        old = total[k, 2024]
        new = total[k, 2025]
        fx = macro[macro.iso == k].set_index("year").fx
        s0, s1 = [mat.loc["ARM", (y, k)] for y in (2024, 2025)]
        countries.append(
            dict(
                market=k,
                usd_growth=new / old - 1,
                local_growth=new * fx[2025] / (old * fx[2024]) - 1,
                arm_local_growth=s1 * fx[2025] / (s0 * fx[2024]) - 1,
                pp=100 * (s1 / new - s0 / old),
                gap=s1 - new * s0 / old,
            )
        )
    save("markets", countries)
    # How sensitive is the forecast to a range of unobserved variable cost shares?
    # Deliberately scenario-only. Hold physical inputs and dollar sales fixed.
    stress = []
    for q in (0, 0.25, 0.5, 0.75, 1):
        for shock in (-0.10, 0.10):
            for price in (0, 0.10):
                stress.append(
                    dict(
                        input_cost_share=q,
                        fx_change=shock,
                        metal_change=price,
                        change_per_base_sales=(1 + shock) * (1 - q * (1 + price))
                        - (1 - q),
                    )
                )
    save("stress", stress)


if __name__ == "__main__":
    analyze(*map(Path, sys.argv[1:]))
