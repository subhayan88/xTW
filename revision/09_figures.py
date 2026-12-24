"""Revision step 9: figures for the revised manuscript (paper/figures_revision/).
Fig 1 unchanged in content. Fig 2 now shows xTW per restart (R1 minor 4). Fig 3 drops the
'full compensation' reference line and shows the fitted association with its 95% CI (R2.7,
R2.11). Fig 4 reports the change with its 95% CI rather than a p-value (R2.13).
Fig A1 (cross-provider agreement) is produced by step 5; Fig A2 is the calibration plot.
"""
import os
import shutil
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
from analysis_lib import LEAGUES, OUT, expected_delay, load, prepare  # noqa: E402

RO = os.path.join(OUT, "revision")
FIG = os.path.join(HERE, "paper", "figures_revision")
os.makedirs(FIG, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
LEAD, PRE = "#C8553D", "#9AA5B1"
LABELS = {"EPL_2015_16": "Premier League", "LaLiga_2015_16": "La Liga", "SerieA_2015_16": "Serie A", "Ligue1_2015_16": "Ligue 1"}

shutil.copy(os.path.join(HERE, "paper", "figures", "Figure_1.png"), os.path.join(FIG, "Figure_1.png"))

# ---- Fig 2: xTW per restart vs strength ---------------------------------------------------
ex = pd.read_csv(os.path.join(RO, "restarts_oos_expected.csv"))
comp = load(LEAGUES)[["match_id", "competition"]].drop_duplicates()
ex = ex.merge(comp, on="match_id")
v = pd.read_csv(os.path.join(OUT, "restarts_with_value_of_minute.csv"), usecols=["competition", "team", "init_adv"])
s = v.groupby(["competition", "team"]).init_adv.mean().rename("strength").reset_index()
ts = ex.groupby(["competition", "team"]).excess_oos.mean().rename("xtw_pr").reset_index().merge(s, on=["competition", "team"])
r = ts.xtw_pr.corr(ts.strength)
fig, ax = plt.subplots(figsize=(7.2, 4.4))
for (lg, lab), mk in zip(LABELS.items(), ["o", "s", "^", "D"]):
    t = ts[ts.competition == lg]
    ax.scatter(t.strength, t.xtw_pr, marker=mk, s=28, alpha=0.8, label=lab)
for row in pd.concat([ts.nlargest(4, "xtw_pr"), ts.nsmallest(3, "xtw_pr")]).itertuples():
    ax.annotate(row.team, (row.strength, row.xtw_pr), fontsize=8, xytext=(5, 2), textcoords="offset points")
k = np.polyfit(ts.strength, ts.xtw_pr, 1); xs = np.linspace(ts.strength.min(), ts.strength.max(), 50)
ax.plot(xs, np.polyval(k, xs), color="black", lw=1); ax.axhline(0, color="grey", lw=0.8)
ax.set_xlabel("Average pre-match expected-points advantage"); ax.set_ylabel("xTW per restart (s)")
ax.legend(frameon=False, fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "Figure_2.png"), dpi=300); plt.close(fig)
ts.to_csv(os.path.join(RO, "team_xtw_per_restart.csv"), index=False)
print(f"Fig 2: r(xTW per restart, strength) = {r:.2f}; top: {ts.nlargest(4, 'xtw_pr')[['team','xtw_pr']].round(2).values.tolist()}")

# ---- Fig 3: added time vs excess delay, fitted line with CI ----------------------------------
at = pd.read_csv(os.path.join(RO, "added_time_sensitivity.csv"))
H = pd.read_csv(os.path.join(RO, "half_table.csv"))
d = prepare(load(LEAGUES)); d["expected"], _ = expected_delay(d); d["excess"] = d.delay - d.expected
g = d.groupby(["match_id", "period"]).excess.sum().div(60).rename("excess_min").reset_index()
h = H[H.competition.isin(LEAGUES)].merge(g, on=["match_id", "period"], how="left").fillna({"excess_min": 0})
h = h[(h.added_min > -1) & (h.added_min < 15)]
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.4))
for ax, p in zip(axes, (1, 2)):
    hp = h[h.period == p].copy()
    hp["bin"] = pd.qcut(hp.excess_min, 10, duplicates="drop")
    b = hp.groupby("bin", observed=True).agg(x=("excess_min", "mean"), y=("added_min", "mean"))
    ax.scatter(hp.excess_min, hp.added_min, s=4, color="grey", alpha=0.15)
    ax.plot(b.x, b.y, "o", color=LEAD, label="Decile means")
    m = smf.ols("added_min ~ excess_min", hp).fit(cov_type="HC1")
    xs = np.linspace(-3, 4, 50); pr = m.get_prediction(pd.DataFrame({"excess_min": xs})).summary_frame(alpha=0.05)
    ax.plot(xs, pr["mean"], color="black", lw=1, label="Linear fit (95% CI)")
    ax.fill_between(xs, pr.mean_ci_lower, pr.mean_ci_upper, color="black", alpha=0.15)
    ax.set_xlim(-3, 4); ax.set_ylim(-0.5, 9)
    ax.set_title("First half" if p == 1 else "Second half"); ax.set_xlabel("Excess restart delay in the half (min)")
axes[0].set_ylabel("Added time played (min)"); axes[0].legend(frameon=False, fontsize=8, loc="upper left")
fig.tight_layout(); fig.savefig(os.path.join(FIG, "Figure_3.png"), dpi=300); plt.close(fig)

# ---- Fig 4: tournaments, with CI on the change --------------------------------------------------
ta = pd.read_csv(os.path.join(RO, "tournament_added_time_ci.csv"))
tc = pd.read_csv(os.path.join(RO, "tournament_changes_ci.csv"))
th = H[H.competition.isin(["WC_2018", "WC_2022", "Euro_2020", "Euro_2024"]) & (H.period == 2)]
th = th[(th.added_min > -1) & (th.added_min < 20)]
left = th.groupby("competition").added_min.agg(["mean", "std", "count"]).reindex(["WC_2018", "WC_2022", "Euro_2020", "Euro_2024"])
left["ci"] = 1.96 * left["std"] / np.sqrt(left["count"])
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.6))
xs = [0, 0.8, 2, 2.8]; cols = [PRE, LEAD, PRE, LEAD]
lab = ["WC 2018", "WC 2022", "Euro 2020", "Euro 2024"]
axes[0].bar(xs, left["mean"], width=0.75, color=cols, yerr=left["ci"], capsize=4, ecolor="black")
axes[0].set_ylabel("Second-half added time played (min)")
old = pd.read_csv(os.path.join(OUT, "figure4_with_ci.csv"))
old = old[old.panel == "leading_late"]
vals = [old[(old.pair == p) & (old["when"] == w)].iloc[0] for p in ["World Cup", "Euro"] for w in ["pre", "post"]]
axes[1].bar(xs, [v.pct for v in vals], width=0.75, color=cols,
            yerr=[[v.pct - v.lo for v in vals], [v.hi - v.pct for v in vals]], capsize=4, ecolor="black")
top = max(v.hi for v in vals)
for p, x in [("World Cup", 0.4), ("Euro", 2.4)]:
    c = tc[(tc.pair == p) & (tc.state == "leading")].iloc[0]
    axes[1].text(x, top * 1.03, f"ratio {c.change_ratio_pct:+.0f}%\n[{c.change_lo:+.0f}, {c.change_hi:+.0f}]", ha="center", fontsize=8)
axes[1].set_ylim(0, top * 1.2); axes[1].set_ylabel("Leading team's delay after 75′ vs level (%)")
for ax in axes:
    ax.set_xticks(xs, lab); ax.tick_params(axis="x", labelsize=8)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "Figure_4.png"), dpi=300); plt.close(fig)

# ---- Fig A2: calibration ------------------------------------------------------------------------
cal = pd.read_csv(os.path.join(RO, "benchmark_calibration.csv"))
fig, ax = plt.subplots(figsize=(4.2, 4))
ax.plot(cal.pred_mean, cal.obs_mean, "o-", color=LEAD); ax.plot([5, 40], [5, 40], "k:", lw=1)
ax.set(xlabel="Mean expected delay, out of sample (s)", ylabel="Mean observed delay (s)", xlim=(5, 40), ylim=(5, 40))
fig.tight_layout(); fig.savefig(os.path.join(FIG, "Figure_A2_calibration.png"), dpi=300); plt.close(fig)
print("figures written to", FIG)
