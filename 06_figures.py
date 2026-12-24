"""Step 6: figures for the manuscript (saved to paper/figures)."""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output")
FIG = os.path.join(HERE, "paper", "figures")
os.makedirs(FIG, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False})
LEAD, TRAIL = "#C8553D", "#2A7F8F"
ORDER = ["1st half", "45-59", "60-74", "75-84", "85-89", "90+"]
LABELS = {"EPL_2015_16": "Premier League", "LaLiga_2015_16": "La Liga",
          "SerieA_2015_16": "Serie A", "Ligue1_2015_16": "Ligue 1"}

# Figure 1: state x time effects, pooled with CI and each league
e = pd.read_csv(os.path.join(OUT, "pooled_state_time_effects.csv"))
fig, ax = plt.subplots(figsize=(7.2, 4.2))
x = np.arange(len(ORDER))
for s, c in [("leading", LEAD), ("trailing", TRAIL)]:
    for lg in LABELS:
        t = e[(e["sample"] == lg) & (e.state == s)].set_index("time").loc[ORDER]
        ax.plot(x, t.pct, color=c, alpha=0.25, lw=1)
    t = e[(e["sample"] == "Pooled") & (e.state == s)].set_index("time").loc[ORDER]
    ax.errorbar(x, t.pct, yerr=[t.pct - t.lo, t.hi - t.pct], fmt="o-", color=c, lw=2, capsize=3,
                label=f"Restarting team {s}")
ax.axhline(0, color="grey", lw=0.8)
ax.set_xticks(x, ["1st half", "45–59′", "60–74′", "75–84′", "85–89′", "90′+"])
ax.set_ylabel("Restart delay relative to a level score (%)")
ax.set_xlabel("Match time")
ax.legend(frameon=False, loc="center left")
fig.tight_layout(); fig.savefig(os.path.join(FIG, "Figure_1.png"), dpi=300); plt.close(fig)

# Figure 3: added time against excess restart delay, second halves (binned means)
a = pd.read_csv(os.path.join(OUT, "added_time_by_half.csv"))
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.4), sharey=False)
for ax, p in zip(axes, (1, 2)):
    h = a[a.period == p].copy()
    h["bin"] = pd.qcut(h.excess_min, 10, duplicates="drop")
    b = h.groupby("bin", observed=True).agg(x=("excess_min", "mean"), y=("added_min", "mean"))
    ax.scatter(h.excess_min, h.added_min, s=4, color="grey", alpha=0.15)
    ax.plot(b.x, b.y, "o-", color=LEAD)
    lim = [-3, 4]
    ax.plot(lim, [h.added_min.mean() + v for v in lim], ls=":", color="black", lw=1,
            label="Full compensation (slope 1)")
    ax.set_xlim(lim); ax.set_ylim(-0.5, 9)
    ax.set_title("First half" if p == 1 else "Second half")
    ax.set_xlabel("Excess restart delay in the half (min)")
axes[0].set_ylabel("Added time played (min)")
axes[0].plot([], [], "o-", color=LEAD, label="Decile means")
axes[0].legend(frameon=False, fontsize=8, loc="upper left")
fig.tight_layout(); fig.savefig(os.path.join(FIG, "Figure_3.png"), dpi=300); plt.close(fig)

# Figure 2: team-season xTW against pre-match strength
v = pd.read_csv(os.path.join(OUT, "restarts_with_value_of_minute.csv"), usecols=["competition", "team", "init_adv"])
s = v.groupby(["competition", "team"]).init_adv.mean().rename("strength").reset_index()
ts = pd.read_csv(os.path.join(OUT, "xtw_team_season_pooled.csv")).merge(s, on=["competition", "team"])
fig, ax = plt.subplots(figsize=(7.2, 4.4))
marks = dict(zip(LABELS, ["o", "s", "^", "D"]))
for lg, mk in marks.items():
    t = ts[ts.competition == lg]
    ax.scatter(t.strength, t.xTW_per_match, marker=mk, s=28, alpha=0.8, label=LABELS[lg])
OFFS = {"Bastia": (-38, 6), "Eibar": (6, 2), "Real Madrid": (-62, -4), "Barcelona": (-30, 8)}
for r in pd.concat([ts.nlargest(4, "xTW_per_match"), ts.nsmallest(3, "xTW_per_match")]).itertuples():
    ax.annotate(r.team, (r.strength, r.xTW_per_match), fontsize=8, xytext=OFFS.get(r.team, (5, 2)),
                textcoords="offset points")
k = np.polyfit(ts.strength, ts.xTW_per_match, 1)
xs = np.linspace(ts.strength.min(), ts.strength.max(), 50)
ax.plot(xs, np.polyval(k, xs), color="black", lw=1)
ax.axhline(0, color="grey", lw=0.8)
ax.set_xlabel("Average pre-match expected-points advantage")
ax.set_ylabel("xTW per match (s)")
ax.legend(frameon=False, fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "Figure_2.png"), dpi=300); plt.close(fig)

# Figure 4: tournaments before/after the 2022 guidance
tsum = pd.read_csv(os.path.join(OUT, "tournament_summary.csv")).set_index("competition")
tp = pd.read_csv(os.path.join(OUT, "tournament_policy_comparison.csv"))
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.4))
names = ["WC_2018", "WC_2022", "Euro_2020", "Euro_2024"]
lab = ["WC 2018", "WC 2022", "Euro 2020", "Euro 2024"]
cols = ["#9AA5B1", LEAD, "#9AA5B1", LEAD]
axes[0].bar(lab, tsum.loc[names, "2nd half added"], color=cols)
axes[0].set_ylabel("Second-half added time played (min)")
for i, pair in enumerate(["World Cup", "Euro"]):
    r = tp[(tp.pair == pair) & (tp.state == "leading")].iloc[0]
    axes[1].bar([2 * i, 2 * i + 0.8], [r.late_effect_pre_pct, r.late_effect_post_pct],
                width=0.75, color=["#9AA5B1", LEAD])
axes[1].set_xticks([0, 0.8, 2, 2.8], lab)
axes[1].set_ylabel("Leading team's delay after 75′ vs level (%)")
for ax in axes:
    ax.tick_params(axis="x", labelsize=8)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "Figure_4.png"), dpi=300); plt.close(fig)
print("figures written to", FIG)
