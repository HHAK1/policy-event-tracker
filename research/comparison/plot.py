from pathlib import Path
import csv
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).parent
rows = list(csv.DictReader((root / "results/primary.csv").read_text().splitlines()))
fig, axes = plt.subplots(1, 3, figsize=(9, 3.35), sharey=True)
for ax, y in zip(axes, ["2023", "2024", "2025"]):
    for i, k in enumerate(["ARM", "GEO", "MDA", "KGZ"]):
        r = next(x for x in rows if x["reporter"] == k and x["year"] == y)
        v = float(r["increase_pct"])
        ax.barh(i, v, color="#006C61" if k == "ARM" else "#38668A", height=0.54)
        ax.text(v + 0.24, i, f"{v:.2f}", va="center", color="#153449", fontsize=10)
    ax.set(
        xlim=(0, 14.7),
        xticks=[0, 5, 10],
        yticks=range(4),
        yticklabels=["Armenia", "Georgia", "Moldova", "Kyrgyzstan"],
        ylim=(3.6, -0.6),
    )
    ax.set_title(y, loc="left", color="#153449", fontweight="bold")
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=6, colors="#153449")
    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#DCE7EA")
fig.tight_layout()
fig.savefig("effects.pdf")
