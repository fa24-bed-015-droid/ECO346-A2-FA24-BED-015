"""ECO346 Assignment 2 - FA24-BED-015. Run from the repo root: python code/analysis.py"""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.cluster.hierarchy import linkage, leaves_list
from scipy.spatial.distance import squareform

plt.rcParams.update({"svg.fonttype": "none", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
FOCUS = "EGY"
MINE = ["EGY", "COL", "SWE", "BWA", "ALB", "PAK"]
BASE_YEAR = 1950          # Q3 base year: change if you choose another (and justify it)
COL = dict(zip(MINE, ["#d62728", "#1f77b4", "#2ca02c", "#ff7f0e", "#9467bd", "#8c564b"]))
OUT = "figures/"

wdi = pd.read_csv(BASE + "wdi_multi.csv")
mpd = pd.read_csv(BASE + "mpd2023.csv")
name = pd.read_csv(BASE + "countries.csv").set_index("iso3")["country"]

# ---------- cross-section (Q1-Q2) ----------
IND = ["gdppc_ppp", "life_exp", "u5mr", "ter_gross", "internet", "lfp_female", "fertility", "urban"]
w = wdi[wdi.year.between(2019, 2024)].sort_values("year")
cs = pd.concat({v: w.dropna(subset=[v]).groupby("iso3")[v].last() for v in IND}, axis=1).dropna()
print("cross-section countries:", len(cs), "(expected 137)")

def sc(x, lo, hi): return ((x - lo) / (hi - lo)).clip(0, 1)
S = pd.DataFrame({
    "GDP pc (log)": sc(np.log(cs.gdppc_ppp), np.log(100), np.log(75000)),
    "Life exp.": sc(cs.life_exp, 20, 85),
    "U5 mortality (rev.)": sc(cs.u5mr, 200, 0),
    "Tertiary enr.": sc(cs.ter_gross, 0, 100),
    "Internet": sc(cs.internet, 0, 100),
    "Women's LFP": sc(cs.lfp_female, 0, 100)})
five = S.iloc[:, :5]
I = pd.DataFrame({"I1": five.mean(1), "I2": np.exp(np.log(five.where(five > 0)).mean(1)).fillna(0) * (five > 0).all(1),
                  "I3": S.mean(1)})
R = I.rank(ascending=False, method="min").astype(int)
print("\nWorld ranks of my six countries:\n", R.loc[MINE].assign(country=name[MINE]))
print("\nFOCUS ranks I1,I2,I3:", R.loc[FOCUS].tolist())
print("mean |rank change| I1->I2: %.1f   I1->I3: %.1f" % ((R.I1 - R.I2).abs()[MINE].mean(), (R.I1 - R.I3).abs()[MINE].mean()))

# Fig 1 slopegraph
fig, ax = plt.subplots(figsize=(7, 6))
for c in MINE:
    ax.plot([0, 1, 2], R.loc[c, ["I1", "I2", "I3"]], "-o", color=COL[c], lw=2)
def spread(vals, gap=4):
    order = np.argsort(vals); y = np.array(vals, float)[order]
    for i in range(1, len(y)): y[i] = max(y[i], y[i - 1] + gap)
    out = np.empty_like(y); out[order] = y; return out
for j, k in enumerate(["I1", "I2", "I3"]):
    ys = spread(R.loc[MINE, k].values)
    for c, y in zip(MINE, ys):
        txt = f"{name[c]} ({R.loc[c, k]})"
        if j == 0: ax.text(-0.05, y, txt, ha="right", va="center", color=COL[c], fontsize=8)
        elif j == 2: ax.text(2.05, y, txt, ha="left", va="center", color=COL[c], fontsize=8)
ax.set_xticks([0, 1, 2]); ax.set_xticklabels(["I1 arithmetic (5)", "I2 geometric (5)", "I3 arithmetic (6)"])
ax.invert_yaxis(); ax.set_ylabel("World rank (1 = highest, of %d)" % len(cs)); ax.set_xlim(-1.1, 3.1)
ax.set_title("Figure 1. World ranks under three indices"); fig.tight_layout(); fig.savefig(OUT + "fig1_slopegraph.svg"); plt.close()

# Fig 2a heatmap
X = cs.copy(); X["gdppc_ppp"] = np.log(X.gdppc_ppp)
rho = X.corr(method="spearman")
order = leaves_list(linkage(squareform(1 - rho.values, checks=False), "average"))
rho_o = rho.iloc[order, order]
fig, ax = plt.subplots(figsize=(6.5, 5.5))
im = ax.imshow(rho_o, cmap="RdBu_r", vmin=-1, vmax=1)
ax.set_xticks(range(8)); ax.set_xticklabels(rho_o.columns, rotation=45, ha="right")
ax.set_yticks(range(8)); ax.set_yticklabels(rho_o.index)
for i in range(8):
    for j in range(8): ax.text(j, i, f"{rho_o.iloc[i, j]:.2f}", ha="center", va="center", fontsize=7, color="white" if abs(rho_o.iloc[i, j]) > 0.6 else "black")
fig.colorbar(im, label="Spearman rho"); ax.set_title("Figure 2a. Rank correlations, %d countries" % len(cs))
for s in ax.spines.values(): s.set_visible(False)
fig.tight_layout(); fig.savefig(OUT + "fig2a_heatmap.svg"); plt.close()
mean_abs = (rho.abs().sum() - 1) / 7
print("\nMean |rho| with the other seven indicators:\n", mean_abs.sort_values().round(3))

# Fig 2b small multiples (grey = world median)
fig, axs = plt.subplots(2, 3, figsize=(10, 5.5), sharex=True)
med = S.median()
for ax, c in zip(axs.flat, MINE):
    ax.barh(S.columns, S.loc[c], color=COL[c]); ax.scatter(med, S.columns, color="k", marker="|", s=120, zorder=3)
    ax.set_xlim(0, 1); ax.invert_yaxis(); ax.set_title(name[c])
    if ax not in axs[:, 0]: ax.set_yticklabels([])
fig.suptitle("Figure 2b. Goalpost scores (black tick = world median)"); fig.tight_layout(); fig.savefig(OUT + "fig2b_profiles.svg"); plt.close()
print("\nScores of my countries:\n", S.loc[MINE].round(2))

# ---------- panel (Q3-Q4) ----------
m = mpd[mpd.year.between(1950, 2022)]
P = m.pivot(index="year", columns="countrycode", values="gdppc")
P = P.dropna(axis=1).drop(columns=["RUS", "SUN", "CSK", "YUG"], errors="ignore")
print("\npanel countries:", P.shape[1], "(expected 141)", "| all mine present:", all(c in P for c in MINE))

def hp(y, lam=100):
    n = len(y); D = sparse.diags([1, -2, 1], [0, 1, 2], shape=(n - 2, n))
    return spsolve(sparse.eye(n) + lam * (D.T @ D), y)

y = P[FOCUS]; ly = np.log(y); yrs = y.index.values
fig, axs = plt.subplots(2, 2, figsize=(10, 7))
axs[0, 0].plot(yrs, y); axs[0, 0].set_title("(a) Level, linear axis")
axs[0, 1].plot(yrs, y); axs[0, 1].set_yscale("log"); axs[0, 1].set_title("(b) Level, log axis")
axs[1, 0].plot(yrs, 100 * y / y.loc[BASE_YEAR]); axs[1, 0].axhline(100, color="grey", lw=.5); axs[1, 0].set_title(f"(c) Index, {BASE_YEAR} = 100")
ma = ly.rolling(5, center=True).mean(); trend = pd.Series(hp(ly.values), index=yrs)
axs[1, 1].plot(yrs, ly, color="lightgrey", label="log GDP pc"); axs[1, 1].plot(yrs, ma, label="5-yr centered MA"); axs[1, 1].plot(yrs, trend, label="HP trend (λ=100)")
axs[1, 1].legend(frameon=False); axs[1, 1].set_title("(d) Log GDP pc, MA and HP trend")
fig.suptitle(f"Figure 3. {name[FOCUS]} GDP per capita, 1950-2022"); fig.tight_layout(); fig.savefig(OUT + "fig3_egypt_four_views.svg"); plt.close()
g = 100 * (ly.loc[2022] - ly.loc[1950]) / 72
print(f"\nQ3 base year: {BASE_YEAR} | average annual growth 1950-2022: {g:.2f}%")
print("last 5 yrs  MA (2018-2020 only, NaN at ends):", ma.loc[2018:2022].round(3).tolist(), "\n            HP:", trend.loc[2018:2022].round(3).tolist())

# Fig 4a
fig, ax = plt.subplots(figsize=(8, 6))
for c in P: ax.plot(P.index, P[c], color="#cccccc", lw=.5)
for c in MINE:
    ax.plot(P.index, P[c], color=COL[c], lw=2)
ly_end = np.log(P.loc[2022, MINE].values); order_ = np.argsort(ly_end); pos = ly_end[order_].copy()
for i in range(1, len(pos)): pos[i] = max(pos[i], pos[i - 1] + 0.12)   # push overlapping end labels apart (log scale)
for c, yy in zip(np.array(MINE)[order_], np.exp(pos)):
    ax.text(2023, yy, name[c], color=COL[c], va="center", fontsize=8)
ax.set_yscale("log"); ax.set_xlim(1950, 2040); ax.set_xticks(range(1950, 2030, 10)); ax.set_ylabel("GDP per capita (log axis)")
ax.set_title("Figure 4a. 141 countries, 1950-2022"); fig.tight_layout(); fig.savefig(OUT + "fig4a_spaghetti.svg"); plt.close()

# Fig 4b event time
dbl = {}
fig, ax = plt.subplots(figsize=(8, 5))
for c in MINE:
    hit = P.index[P[c] >= 2 * P.loc[1950, c]]
    dbl[c] = hit[0] if len(hit) else None
    if dbl[c] is None: continue
    t = np.arange(-10, 26); yr = dbl[c] + t; ok = (yr >= 1950) & (yr <= 2022)
    ax.plot(t[ok], 100 * P.loc[yr[ok], c].values / P.loc[dbl[c], c], color=COL[c], lw=2, label=f"{name[c]} ({dbl[c]})")
ax.axvline(0, color="grey", lw=.5); ax.axhline(100, color="grey", lw=.5); ax.legend(frameon=False, fontsize=8)
ax.set_xlabel("Years from doubling year (t = 0)"); ax.set_ylabel("GDP pc index (t=0 = 100)")
ax.set_title("Figure 4b. Event time around the doubling of 1950 GDP pc"); fig.tight_layout(); fig.savefig(OUT + "fig4b_event_time.svg"); plt.close()
print("\nDoubling years:", {c: dbl[c] for c in MINE}, "| focus:", dbl[FOCUS])

# Fig 4c sigma convergence
LP = np.log(P)
s6 = LP[MINE].std(axis=1, ddof=1); sw = LP.std(axis=1, ddof=1)
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(s6.index, s6, color="#d62728", lw=2, label="My six countries"); ax.plot(sw.index, sw, color="k", lw=2, label="All 141 countries")
ax.set_ylabel("Std. dev. of log GDP pc"); ax.legend(frameon=False); ax.set_title("Figure 4c. Sigma convergence")
fig.tight_layout(); fig.savefig(OUT + "fig4c_sigma.svg"); plt.close()
print(f"\nSD log GDPpc, six countries (sample, n-1): 1950 = {s6[1950]:.2f}, 2022 = {s6[2022]:.2f}")
print(f"  population (n) version:               1950 = {LP.loc[1950, MINE].std(ddof=0):.2f}, 2022 = {LP.loc[2022, MINE].std(ddof=0):.2f}")
print(f"  world (141, sample):                  1950 = {sw[1950]:.2f}, 2022 = {sw[2022]:.2f}")
