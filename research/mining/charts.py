import csv
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

D = Path(__file__).parent
ink = "#153449"
pine = "#006C61"
rust = "#A33E20"
plt.rcParams.update(
    {
        "text.color": ink,
        "axes.labelcolor": ink,
        "xtick.color": ink,
        "ytick.color": ink,
        "font.size": 10,
        "pdf.fonttype": 42,
    }
)


def read(name):
    with (D / (name + ".csv")).open() as f:
        return list(csv.DictReader(f))


a = {
    r["metric"]: [float(r[x]) / 1e6 for x in ("2023", "2024", "2025")]
    for r in read("inputs")
}
z = read("results")


def chart():
    fig, ax = plt.subplots(figsize=(7.1, 2.52), layout="constrained")
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=6)
    ax.grid(axis="x", color="#d9e3e3", linewidth=0.65)
    ax.set_axisbelow(True)
    return fig, ax


fig, ax = chart()
rows = ["pretax_cash", "income_tax", "royalty23", "ocf"]
for i, k in enumerate(rows):
    v = (a[k][2] - a[k][1]) * (-1 if i in (1, 2) else 1)
    ax.barh(3 - i, v, height=0.48, color=ink if i == 3 else pine if v > 0 else rust)
    ax.text(v + 0.7, 3 - i, f"{v:+.2f}", va="center", weight="bold")
ax.set_yticks(
    range(4),
    [
        "Net operating cash",
        "Lower royalty payments",
        "Lower income tax paid",
        "Change before payments",
    ],
)
ax.set_xlim(-2, 49)
ax.set_xlabel("Contribution to change, AMD billion")
fig.savefig(D / "bridge.pdf")
fig, ax = chart()
for i, r in enumerate(z):
    for j, (k, c) in enumerate([("metal", rust), ("large", pine)]):
        y = 2 - i + 0.13 * (1 - 2 * j)
        lo, hi = [float(r["foreign_" + k + "_" + v]) / 1e6 for v in ["low", "high"]]
        ax.plot(
            [lo, hi],
            [y, y],
            color=c,
            lw=3,
            marker="o",
            ms=4,
            label=None if i else ["Metal customers", "Large debtors (conditional)"][j],
        )
        ax.text(lo - 0.55, y, f"{lo:.2f}", ha="right", va="center", color=c, fontsize=9)
        ax.text(hi + 0.55, y, f"{hi:.2f}", va="center", color=c, fontsize=9)
ax.set_xlim(5, 41)
ax.set_ylim(-0.35, 2.4)
ax.set_yticks([0, 1, 2], ["2025", "2024", "2023"])
ax.set_xlabel("Foreign receivables in each group, AMD billion")
ax.legend(frameon=False, ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1))
fig.savefig(D / "ranges.pdf")
