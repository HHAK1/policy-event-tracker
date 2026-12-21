from evaluate import *
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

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


def axis():
    fig, ax = plt.subplots(figsize=(7, 2.85), layout="constrained")
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=6)
    ax.set_axisbelow(True)
    return fig, ax


fig, ax = axis()
with (ROOT / "results/changes.csv").open() as f:
    d = {
        r["metric"]: float(r["growth_pct"])
        for r in csv.DictReader(f)
        if float(r["year"]) == 2025
    }
for i, (k, l) in enumerate(
    zip(
        [
            "conc_intensity",
            "dry_ore_t",
            "ore_intensity",
            "wet_conc_t",
            "energy_gj",
            "diesel_gj",
        ],
        [
            "Energy / wet tonne of concentrate",
            "Dry ore treated",
            "Energy / dry tonne of ore",
            "Wet concentrate output",
            "Total energy",
            "Diesel energy",
        ],
    )
):
    ax.barh(i, d[k], color=rust if "intensity" in k else pine, height=0.52)
    ax.text(d[k] + 0.35, i, f"{d[k]:.2f}%", va="center")
ax.set_yticks(
    range(6),
    [
        "Energy / wet tonne of concentrate",
        "Dry ore treated",
        "Energy / dry tonne of ore",
        "Wet concentrate output",
        "Total energy",
        "Diesel energy",
    ],
)
ax.set_xlim(0, 27)
ax.set_xticks([])
fig.savefig("energy.pdf")
fig, ax = axis()
with (ROOT / "results/simulation.csv").open() as f:
    rows = list(csv.DictReader(f))
for sd, c in [(0.05, pine), (0.10, ink), (0.20, rust)]:
    z = [r for r in rows if float(r["sd"]) == sd and float(r["effect"]) == 0.1]
    ax.plot(
        [int(r["pairs"]) for r in z],
        [float(r["rejection_rate"]) * 100 for r in z],
        label=f"Pair SD {sd:.2f}",
        color=c,
        marker="o",
        ms=4,
    )
ax.set_xticks([4, 5, 6, 8, 10, 12])
ax.set_ylim(-3, 104)
ax.set_xlabel("Independent matched pairs")
ax.set_ylabel("Rejection rate (%)")
ax.axhline(80, color="#829299", ls="--", lw=1)
ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1), ncol=3)
fig.savefig("power.pdf")
