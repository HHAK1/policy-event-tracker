"""Common calendar comparisons, no causal estimate."""

import pandas as pd
from pathlib import Path
import numpy as np
import sys

ROOT = Path(__file__).parent


def run(out):
    x = pd.read_csv(ROOT / "../eu_access/results/foil_monthly.csv")
    x["year"] = x.month.str[:4].astype(int)
    x["m"] = x.month.str[-2:].astype(int)
    assert not x.duplicated(["partner", "year", "m"]).any()
    valid = [
        k
        for k, g in x.groupby("partner")
        if len(g) == 108 and g[["kg", "eur"]].gt(0).all().all()
    ]
    assert "AM" in valid
    print(valid)
    x = x[x.partner.isin(valid)]
    rows = []
    for name, months in [
        ("full", range(1, 13)),
        ("feb_dec", range(2, 13)),
        ("feb_jun", range(2, 7)),
        ("jul_dec", range(7, 13)),
        ("feb_dec_ex_nov", [m for m in range(2, 13) if m != 11]),
    ]:
        z = x[x.m.isin(months)].groupby(["partner", "year"])[["kg", "eur"]].sum()
        for year in range(2018, 2026):
            a = z.xs(year - 1, level=1)
            b = z.xs(year, level=1)
            change = b / a - 1
            rest = change.drop("AM")
            rows.append(
                dict(
                    window=name,
                    year=year,
                    n=len(rest),
                    old_kg=a.loc["AM", "kg"],
                    kg=b.loc["AM", "kg"],
                    eur=b.loc["AM", "eur"],
                    kg_growth=change.loc["AM", "kg"],
                    value_growth=change.loc["AM", "eur"],
                    median_kg=rest.kg.median(),
                    gap_pp=100 * (change.loc["AM", "kg"] - rest.kg.median()),
                    pooled_kg=b.drop("AM").kg.sum() / a.drop("AM").kg.sum() - 1,
                    rank_kg=1 + int((rest.kg > change.loc["AM", "kg"]).sum()),
                )
            )
    df = pd.DataFrame(rows)
    df.to_csv(out / "windows.csv", index=False, float_format="%.10g")
    print(
        df[(df.window == "feb_dec") | (df.year == 2025)].round(3).to_string(index=False)
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
