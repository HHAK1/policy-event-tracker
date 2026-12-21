"""Descriptive decomposition, scenario tests and prospective paired randomisation."""

import csv, hashlib, itertools, subprocess, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).parent
SEED = 20261222
N = 5000


def check(folder, rows):
    for name, digest in [
        ("esg", "ec42734df2ebec642040ac6e34363b389f42d0876ee5a8124c29fc3180813561"),
        ("esg24", "22fad3a5e411552b451aaf8a6d0304967004bf43616142619e60b200fa084d13"),
    ]:
        p = folder / (name + ".pdf")
        assert hashlib.sha256(p.read_bytes()).hexdigest() == digest
        pages = (
            subprocess.check_output(["pdftotext", "-raw", str(p), "-"])
            .decode()
            .split("\f")
        )
        if name == "esg24":
            assert "22,333,137" in pages[74]
            continue
        for r in rows:
            for k, v in r.items():
                if k == "year":
                    continue
                idx = 70 if k == "withdrawal_ml" else 45 if k.endswith("_gj") else 71
                token = f"{int(v):,}" + (
                    str(v)[str(v).index(".") :].rstrip("0").rstrip(".") if v % 1 else ""
                )
                assert token in pages[idx], (k, token)
        assert "second quarter of 2024" in " ".join(pages[70].split())


def decompose(a, b):
    # E=Q*I. Divide the interaction term equally.
    q = a["dry_ore_t"]
    z = b["dry_ore_t"]
    for k in (
        "energy_gj",
        "diesel_gj",
        "gas_gj",
        "petrol_gj",
        "purchased_gj",
        "sold_gj",
        "dry_cu_conc_t",
        "dry_mo_conc_t",
    ):
        p = a[k] / q
        r = b[k] / z
        yield dict(
            year=b["year"],
            metric=k,
            change=b[k] - a[k],
            scale=(z - q) * (p + r) / 2,
            ratio=(r - p) * (q + z) / 2,
        )


def signs(k):
    return np.array(list(itertools.product([-1, 1], repeat=k)), float)


def exact(d, s):
    # One row per experiment. Half of the assignments suffice by symmetry.
    d = np.atleast_2d(d)
    if not np.isfinite(d).all():
        raise ValueError("incomplete pairs")
    stat = np.abs(d.sum(axis=1))
    return (np.abs(d @ s[: len(s) // 2].T) >= stat[:, None] - 1e-10).mean(axis=1)


def simulate():
    rng = np.random.default_rng(SEED)
    for k in (4, 5, 6, 8, 10, 12):
        s = signs(k)
        for sd in (0.05, 0.10, 0.20):
            # Paired differences of log changes after assigning signs at random.
            noise = rng.normal(size=(N, k)) * sd
            for effect in (0, 0.05, 0.10, 0.15):
                a = noise + np.log1p(effect)
                p = np.concatenate([exact(x, s) for x in np.array_split(a, 20)])
                yield dict(
                    pairs=k,
                    sd=sd,
                    effect=effect,
                    trials=N,
                    p_min=2 / 2**k,
                    rejection_rate=(p <= 0.05).mean(),
                )


def run(out, source=None):
    out.mkdir(exist_ok=True, parents=True)
    with (ROOT / "baseline.csv").open() as f:
        rows = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(f)]
    if source:
        check(source, rows)
    assert [r["year"] for r in rows] == [2023, 2024, 2025]
    for r in rows:
        net = (
            sum(r[k] for k in ("diesel_gj", "gas_gj", "petrol_gj", "purchased_gj"))
            - r["sold_gj"]
        )
        assert abs(net - r["energy_gj"]) < 0.5
        r["ore_intensity"] = r["energy_gj"] / r["dry_ore_t"]
        r["conc_intensity"] = r["energy_gj"] / r["wet_conc_t"]
        r["cu_ratio"] = r["dry_cu_conc_t"] / r["dry_ore_t"]
        r["mo_ratio"] = r["dry_mo_conc_t"] / r["dry_ore_t"]

    def write(file, items):
        items = list(items)
        with (out / file).open("w") as f:
            w = csv.DictWriter(f, fieldnames=items[0], lineterminator="\n")
            w.writeheader()
            for item in items:
                w.writerow(
                    {
                        k: round(float(v), 10) if isinstance(v, float) else v
                        for k, v in item.items()
                    }
                )

    write(
        "changes.csv",
        (
            dict(
                metric=k,
                base=a[k],
                end=b[k],
                year=b["year"],
                growth_pct=100 * (b[k] / a[k] - 1),
            )
            for a, b in zip(rows, rows[1:])
            for k in a
            if k not in ("year", "withdrawal_ml")
        ),
    )
    write("bridge.csv", (x for a, b in zip(rows, rows[1:]) for x in decompose(a, b)))
    write("simulation.csv", simulate())


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
