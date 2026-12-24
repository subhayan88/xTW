"""Step 2: proof of concept for xTW on EPL 2015/16.

(a) Expected-delay model: how long should a restart take, given its type, location,
    period/minute and what caused the stoppage? No game-state or team information.
(b) Strategic test: do teams take longer than expected when they have more to gain
    from slowing the game (leading, late)? Match fixed effects, SEs clustered by match.
(c) xTW per team-match = sum of (observed - expected) seconds on that team's own restarts.
"""
import os

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output")
os.makedirs(OUT, exist_ok=True)

d = pd.read_csv(os.path.join(HERE, "data", "restarts_EPL_2015_16.csv"))
n_all = len(d)

# ---- sample: own-team restarts with a clean, measurable gap -------------------------
d = d[d.restart != "Kick Off"]                       # kick-offs follow goals: analysed separately
d = d[(d.delay > 0) & (d.delay <= 180)]
d = d[(d.sub_in_gap == 0) & (d.injury_in_gap == 0) & (d.card_in_gap == 0) & (d.other_stoppage == 0)]
d = d.copy()
d["log_delay"] = np.log(d.delay)
d["xbin"] = pd.cut(d.x, [0, 20, 40, 60, 80, 100, 121], include_lowest=True).astype(str)
d["wide"] = ((d.y < 18) | (d.y > 62)).astype(int)
d["tbin"] = np.select(
    [d.period == 1, d.minute < 60, d.minute < 75, d.minute < 85, d.minute < 90],
    ["1st half", "45-59", "60-74", "75-84", "85-89"], "90+")
d["state"] = np.select([d.score_diff > 0, d.score_diff < 0], ["leading", "trailing"], "level")
d["margin1"] = (d.score_diff.abs() == 1).astype(int)
# one context cell per restart type x pitch zone; rare cells and rare preceding events pooled
d["ctx"] = d.restart + " | " + d.xbin
small = d.ctx.map(d.ctx.value_counts()) < 200
d.loc[small, "ctx"] = d.loc[small, "restart"] + " | other zone"
rare = d.prev_event.map(d.prev_event.value_counts()) < 200
d.loc[rare, "prev_event"] = "Other"
print(f"restarts: {n_all} total, {len(d)} in clean sample")

# ---- (a) expected-delay model (context only, no team or game state) ------------------
base = smf.ols("log_delay ~ C(ctx) + wide + C(tbin) + foul_before + offside_before + C(prev_event)",
               data=d).fit()
smear = np.mean(np.exp(base.resid))                   # Duan smearing to get back to seconds
d["expected"] = np.exp(base.fittedvalues) * smear
d["excess"] = d.delay - d.expected
print(f"expected-delay model R^2 = {base.rsquared:.3f}")

# ---- (b) strategic test ---------------------------------------------------------------
d["state"] = pd.Categorical(d.state, ["level", "leading", "trailing"])
d["tbin"] = pd.Categorical(d.tbin, ["1st half", "45-59", "60-74", "75-84", "85-89", "90+"])
# Match fixed effects absorbed by within-match demeaning (dummies make the clustered
# covariance singular because there are more parameters than clusters).
import patsy
from scipy import stats
y, X = patsy.dmatrices("log_delay ~ C(ctx) + wide + foul_before + offside_before"
                       " + C(prev_event) + C(tbin) * C(state) + is_home", d, return_type="dataframe")
X = X.drop(columns="Intercept")
g = d.loc[y.index, "match_id"]
yd = y - y.groupby(g).transform("mean"); Xd = X - X.groupby(g).transform("mean")
Xd = Xd.loc[:, Xd.abs().sum() > 1e-9]
import statsmodels.api as sm
m = sm.OLS(yd, Xd).fit(cov_type="cluster", cov_kwds={"groups": g})
rows = []
for t in ["1st half", "45-59", "60-74", "75-84", "85-89", "90+"]:
    for s_ in ["leading", "trailing"]:
        names = [f"C(state)[T.{s_}]"] + ([f"C(tbin)[T.{t}]:C(state)[T.{s_}]"] if t != "1st half" else [])
        w = np.zeros(len(m.params)); w[[m.params.index.get_loc(n) for n in names]] = 1
        est = float(w @ m.params.values); se = float(np.sqrt(w @ m.cov_params().values @ w))
        rows.append({"time": t, "state": s_, "pct_vs_level": 100 * (np.exp(est) - 1),
                     "ci_low": 100 * (np.exp(est - 1.96 * se) - 1), "ci_high": 100 * (np.exp(est + 1.96 * se) - 1),
                     "p": float(2 * (1 - stats.norm.cdf(abs(est / se))))})
effects = pd.DataFrame(rows)
effects.to_csv(os.path.join(OUT, "state_time_effects.csv"), index=False)
print("\nRestart delay vs a level game at the same time (match FE, clustered SE):")
print(effects.round(3).to_string(index=False))

# by restart type, late (75+) leading vs level, one-goal games
late = d[d.tbin.isin(["75-84", "85-89", "90+"])]
by_type = late.groupby(["restart", "state"], observed=True).excess.mean().unstack().round(1)
print("\nMean excess delay (s) after 75', by restart type and state:")
print(by_type.to_string())

# ---- (c) xTW per team-match -----------------------------------------------------------
tm = d.groupby(["match_id", "team"]).agg(xTW=("excess", "sum"), restarts=("excess", "size")).reset_index()
tm_late_lead = (d[(d.state == "leading") & d.tbin.isin(["75-84", "85-89", "90+"])]
                .groupby(["match_id", "team"]).excess.sum().rename("xTW_leading_late").reset_index())
tm = tm.merge(tm_late_lead, how="left", on=["match_id", "team"]).fillna({"xTW_leading_late": 0})
tm.to_csv(os.path.join(OUT, "xtw_team_match.csv"), index=False)
team = tm.groupby("team").agg(matches=("match_id", "nunique"), xTW_per_match=("xTW", "mean"),
                              xTW_leading_late_per_match=("xTW_leading_late", "mean")).round(1)
team = team.sort_values("xTW_per_match", ascending=False)
team.to_csv(os.path.join(OUT, "xtw_team_season.csv"))
print("\nTeam-season xTW (seconds of excess restart delay per match):")
print(team.to_string())

# ---- figure ---------------------------------------------------------------------------
try:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8, 4.5))
    order = ["1st half", "45-59", "60-74", "75-84", "85-89", "90+"]
    for s, c in [("leading", "#E76F51"), ("trailing", "#2A9D8F")]:
        e = effects[effects.state == s].set_index("time").loc[order]
        xs = np.arange(len(order)) + (0.1 if s == "trailing" else -0.1)
        ax.errorbar(xs, e.pct_vs_level, yerr=[e.pct_vs_level - e.ci_low, e.ci_high - e.pct_vs_level],
                    fmt="o-", color=c, capsize=3, label=s)
    ax.axhline(0, color="grey", lw=0.8)
    ax.set_xticks(range(len(order))); ax.set_xticklabels(order)
    ax.set_ylabel("Restart delay vs level game (%)"); ax.set_xlabel("Match time")
    ax.set_title("EPL 2015/16: restart delay by game state and time (95% CI)")
    ax.legend(); fig.tight_layout(); fig.savefig(os.path.join(OUT, "state_time_effects.png"), dpi=160)
    print("\nfigure saved")
except ImportError:
    print("matplotlib not installed; skipping figure")
