from identify import *
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

g, L = growth(panel())
with (BASE / "results/specifications.csv").open() as f:
    rows = {r["spec"]: r for r in csv.DictReader(f)}
with (BASE / "results/weights.csv").open() as f:
    w = {
        (r["spec"], r["side"]): np.array([float(r[k] or 0) for k in list(panel())[1:]])
        for r in csv.DictReader(f)
    }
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
    fig, ax = plt.subplots(figsize=(7, 2.95), layout="constrained")
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=6)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#d9e3e3", linewidth=0.65)
    ax.axhline(0, color=ink, lw=0.8)
    return fig, ax


fig, ax = axis()
t = np.arange(2018, 2026)
ax.axvspan(2024.5, 2025.25, color="#edf1f0")
for k, m, c, title in [
    ("cap0.3_extra0", "o", pine, "Closest match"),
    ("zero_frontier", "s", rust, "Zero-gap reconstruction"),
]:
    e = 100 * (g[:, 0] - g[:, 1:] @ w[k, "low"])
    ax.plot(t, e, color=c, marker=m, label=title, lw=1.6, ms=4)
ax.set_xticks(t)
ax.set_xlim(2017.8, 2025.25)
ax.set_ylabel("Growth gap (log points)")
ax.legend(frameon=False, loc="upper left")
fig.savefig("paths.pdf")
fig, ax = axis()
s = np.linspace(0, 0.085, 86)
r = np.array([solve(g, extra=i)[1:3] for i in s])
ax.fill_between(s * 100, pct(r[:, 0]), pct(r[:, 1]), color="#c6e8df")
ax.plot(s * 100, pct(r), color=pine, lw=1.4)
z = float(rows["zero_frontier"]["slack"]) * 100
ax.axvline(z, color=rust, ls="--")
ax.scatter([z], [0], color=rust)
ax.text(z + 0.14, 4, "Zero first feasible", color=rust)
ax.set_xlabel("Additional permitted historical error (log points)")
ax.set_ylabel("Gap vs forecast (%)")
ax.set_xlim(0, 8.5)
fig.savefig("frontier.pdf")
