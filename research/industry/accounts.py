"""Reconcile Armenal statements. Run normally or pass a directory of 24.pdf and 25.pdf."""

import csv, hashlib, subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent
FILES = {
    24: (
        "27f08a3028f7cbd74c80fdf4386b0264",
        "b468a4273c67fb40c72981949a0a968399be4ead003d7c04f0377c7e762fcb80",
    ),
    25: (
        "207d19bd53fc8aef89b53b6bfea6f30e",
        "1fef3a1988213786b3353346e7261f306d9c1706073cf2d388bc64ef8672d9e2",
    ),
}
EDGES = "al_plus_trading rusal_trading_international uralskaya trading_house sayanskaya sual_pm".split()


def verify(rows, root):
    for y, (name, sha) in FILES.items():
        p = root / f"{y}.pdf"
        assert hashlib.sha256(p.read_bytes()).hexdigest() == sha, name
        pages = (
            subprocess.check_output(["pdftotext", "-layout", str(p), "-"])
            .decode()
            .split("\f")
        )
        for r in rows:
            page = r[f"fy20{y}_pdf_page"]
            if not page or (
                y == 25 and page == "7"
            ):  # signed scan, visually transcribed
                continue
            for year in (1999 + y, 2000 + y):
                value = abs(int(r[str(year)]))
                if value:
                    assert f"{value:,}" in pages[int(page) - 1], (
                        year,
                        r["field"],
                        page,
                    )


def calculate(rows):
    for year in ("2023", "2024", "2025"):
        a = {r["field"]: int(r[year]) for r in rows if r[year]}
        sales = a["revenue"]
        assert sales == a["europe"] + a["cis"]
        edges = [a[k] for k in EDGES]
        assert sum(edges) + a["other_income"] == a["related_total"]
        assert 0 < sum(edges) <= sales
        floor = sum((x / sales) ** 2 for x in edges)
        rest = 1 - sum(edges) / sales
        result = dict(
            year=year,
            named_goods=sum(edges),
            residual=sales - sum(edges),
            named_share=1 - rest,
            lower_limit=floor,
            upper=floor + rest**2,
            two_equal=floor + rest**2 / 2,
        )
        if year != "2023":
            op = (
                sales
                - a["cost"]
                - a["selling"]
                - a["admin"]
                - a["impairment"]
                + a["other_net"]
            )
            assert op == a["operating"]
            assert op + a["fx_gain"] == a["pbt"]
            assert a["pbt"] + a["tax_credit"] == a["net"]
            result.update(
                ex_refund=op - a["refund"],
                cash_difference=a["refund"] - a["cash_tax_receipts_ex_profit"],
                refund_over_duties=a["refund"] / a["duties"],
                receivables_over_sales=a["trade_receivables"] / sales,
                cash_after_ppe=a["cash_operations"] - a["cash_ppe"],
            )
        yield result


if __name__ == "__main__":
    with (HERE / "accounts.csv").open() as f:
        rows = list(csv.DictReader(f))
    if len(sys.argv) > 1:
        verify(rows, Path(sys.argv[1]))
    results = list(calculate(rows))
    assert results[2]["two_equal"] < results[1]["lower_limit"] < results[2]["upper"]
    k = (results[1]["lower_limit"] - results[2]["lower_limit"]) / (
        1 - results[2]["named_share"]
    ) ** 2
    assert 0.5 < k < 1
    results[2]["necessary_largest_share"] = (
        (1 + (2 * k - 1) ** 0.5) / 2 * (1 - results[2]["named_share"])
    )
    writer = csv.DictWriter(sys.stdout, fieldnames=results[-1], lineterminator="\n")
    writer.writeheader()
    writer.writerows(results)
