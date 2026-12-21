from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter

d = Path(__file__).parent


def read(n):
    return pd.read_csv(d / "results" / f"{n}.csv")


navy = "#163446"
teal = "#007367"
rust = "#B34521"
pale = "#9eb8bc"
plt.rcParams.update(
    {
        "font.size": 9,
        "text.color": navy,
        "xtick.color": navy,
        "ytick.color": navy,
        "axes.labelcolor": navy,
        "axes.titlecolor": navy,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.edgecolor": pale,
        "pdf.fonttype": 42,
    }
)


def start(n=1, h=2.65):
    f, ax = plt.subplots(1, n, figsize=(6.45, h), layout="constrained")
    for a in np.atleast_1d(ax):
        a.set_axisbelow(True)
        a.grid(axis="y", color="#dce6e8", lw=0.6)
        a.tick_params(length=0, pad=5)
    return f, ax


def end(f, n):
    f.savefig(d / (n + ".pdf"), metadata={"CreationDate": None})
    plt.close(f)


chain = read("chain").set_index("year")
m = read("macro").query("iso=='ARM'").set_index("year")
f, ax = start(2, 2.65)
for a, title, fields in zip(
    ax,
    ["A   Export measures", "B   Currency and industry"],
    [
        [
            (chain.exports, "US dollars"),
            (chain.amd, "Dram"),
            (chain.metal_equivalent, "Metal-adjusted"),
        ],
        [
            (m.reer, "Real effective FX"),
            (chain.eu_kg, "EU foil weight"),
            (chain.al, "Aluminium price"),
        ],
    ],
):
    for (s, label), color, marker in zip(fields, [teal, rust, navy], ["o", "s", "^"]):
        a.plot(
            s.index,
            s / s[2021] * 100,
            label=label,
            color=color,
            marker=marker,
            ms=3,
            lw=1.6,
        )
    a.set_title(title, loc="left", fontsize=10)
    a.set_xticks(range(2017, 2026, 2))
    a.axhline(100, lw=0.8, c=pale, ls="--")
    a.set_ylim(36, 155)
    a.legend(
        fontsize=7.6,
        frameon=False,
        loc="lower left",
        bbox_to_anchor=(0, 1.10),
        ncol=2,
        columnspacing=0.8,
        handlelength=1.4,
    )
end(f, "currency")
f, a = start(h=2.9)
r = read("peers").sort_values("change")
a.bar(
    r.origin,
    r.change,
    color=[
        rust if k == "ARM" else teal if x > 0 else pale
        for k, x in zip(r.origin, r.change)
    ],
)
a.axhline(0, color=navy, lw=0.6)
a.tick_params(axis="x", labelrotation=65, labelsize=8)
a.set_ylabel("Change in destination HHI")
end(f, "rank")
f, a = start(h=2.6)
y = np.arange(2017, 2026)
a.plot(
    y,
    chain.rus_share * 100,
    color=rust,
    lw=1.9,
    marker="o",
    ms=4,
    label="Russia in unwrought imports",
)
a.plot(
    y,
    chain.deu_share * 100,
    color=teal,
    lw=1.9,
    marker="s",
    ms=4,
    label="Germany in foil exports",
)
a.plot(
    y,
    chain.usa / chain.exports * 100,
    color=navy,
    lw=1.9,
    marker="^",
    ms=4,
    label="US in foil exports",
)
a.set_xticks(y)
a.set_ylim(-3, 107)
a.yaxis.set_major_formatter(PercentFormatter(100, 0))
a.legend(
    frameon=False, fontsize=8, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0)
)
end(f, "chainplot")
f, a = start(h=2.9)
r = read("markets").sort_values("gap")
a.barh(r.market, r.gap / 1e6, color=[teal if v > 0 else rust for v in r.gap])
a.axvline(0, color=navy, lw=0.7)
a.grid(False)
a.grid(axis="x", color="#dce6e8")
a.set_xlim(-15, 36)
a.set_xlabel("2025 imports above or below fixed-share benchmark, US$ million")
for i, v in enumerate(r.gap / 1e6):
    a.text(
        v + (0.55 if v > 0 else -0.55),
        i,
        f"{v:+.2f}",
        ha="left" if v > 0 else "right",
        va="center",
        fontsize=8,
    )
end(f, "gap")
