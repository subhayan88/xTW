"""Step 3: pooled analysis across the four full 2015/16 league seasons, plus robustness checks.

All models: log restart delay on restart context, game state x time, with team-within-match
fixed effects (same team, same match) and SEs clustered by match.
"""
import os
import warnings

import pandas as pd

from analysis_lib import (CONTEXT, LEAGUES, OUT, TBINS, expected_delay, fe_ols, lincom, load, pct,
                          prepare, state_time_table)

warnings.filterwarnings("ignore")
MAIN = f"log_delay ~ {CONTEXT} + C(tbin) * C(state)"
raw = load(LEAGUES)
d = prepare(raw)
print(f"Leagues pooled: {raw.match_id.nunique()} matches, {len(raw)} restarts, clean sample {len(d)}")

# ---- 1. main pooled result and per-league results ----------------------------------
tabs = []
m = fe_ols(d, MAIN)
t = state_time_table(m); t["sample"] = "Pooled"; tabs.append(t)
for lg in LEAGUES:
    t = state_time_table(fe_ols(d[d.competition == lg], MAIN)); t["sample"] = lg; tabs.append(t)
main = pd.concat(tabs)
main.to_csv(os.path.join(OUT, "pooled_state_time_effects.csv"), index=False)
wide = main.assign(cell=main.pct.round(1).astype(str) + "%").pivot_table(
    index=["state", "time"], columns="sample", values="cell", aggfunc="first")
print("\n1. Delay vs level game, same team & match (pooled and by league):")
print(wide.reindex(columns=["Pooled"] + LEAGUES).to_string())

# ---- 2. slope test: does the gap grow as time runs out? ------------------------------
ms = fe_ols(d, f"log_delay ~ {CONTEXT} + mins90 * C(state)")
print("\n2. Change in delay per 10 minutes of match time, relative to level games:")
slope_rows = []
for s in ["leading", "trailing"]:
    est, se, p = lincom(ms, [f"mins90:C(state)[T.{s}]"])
    slope_rows.append({"state": s, "pct_per_10min": pct(est), "se_log": se, "p": p})
    print(f"   {s:8s}: {pct(est):+.2f}% per 10 min (p={p:.2g})")
pd.DataFrame(slope_rows).to_csv(os.path.join(OUT, "slope_test.csv"), index=False)

# ---- 3. incentive strength: one-goal vs two-plus-goal margins, after 75' ---------------
late = d[d.tbin.isin(["75-84", "85-89", "90+"])].copy()
late["grp"] = pd.Categorical(
    late.state.astype(str) + late.margin.map({0: "", 1: " by 1", 2: " by 2+"}),
    ["level", "leading by 1", "leading by 2+", "trailing by 1", "trailing by 2+"])
mm = fe_ols(late, f"log_delay ~ {CONTEXT} + C(tbin) + C(grp)", fe="match_id")
print("\n3. After 75', delay vs level game, by margin (match FE):")
marg = []
for g in ["leading by 1", "leading by 2+", "trailing by 1", "trailing by 2+"]:
    est, se, p = lincom(mm, [f"C(grp)[T.{g}]"])
    marg.append({"group": g, "pct": pct(est), "lo": pct(est - 1.96 * se), "hi": pct(est + 1.96 * se), "p": p})
    print(f"   {g:15s}: {pct(est):+.1f}%  [{pct(est-1.96*se):+.1f}, {pct(est+1.96*se):+.1f}]")
pd.DataFrame(marg).to_csv(os.path.join(OUT, "margin_effects_late.csv"), index=False)

# ---- 4. robustness: leading/trailing effect at 75-84' under alternative choices --------
def late_effect(dd, formula=MAIN, fe="team_match"):
    mm_ = fe_ols(dd, formula, fe=fe)
    out = {}
    for s in ["leading", "trailing"]:
        est, se, p = lincom(mm_, [f"C(state)[T.{s}]", f"C(tbin)[T.75-84]:C(state)[T.{s}]"])
        out[s] = f"{pct(est):+.1f}% (p={p:.1g})"
    return out

specs = {
    "Main (cap 180s, stoppages excluded, team-match FE)": (d, MAIN, "team_match"),
    "Cap 120s": (prepare(raw, cap=120), MAIN, "team_match"),
    "Cap 300s": (prepare(raw, cap=300), MAIN, "team_match"),
    "Keep gaps with subs/injuries/cards": (prepare(raw, exclude_stoppages=False), MAIN, "team_match"),
    "Match FE instead of team-match FE": (d, MAIN, "match_id"),
    "Throw-ins only": (d[d.restart == "Throw-in"], MAIN.replace(" + C(prev_event)", ""), "team_match"),
    "Goal kicks only": (d[d.restart == "Goal Kick"], MAIN.replace(" + C(prev_event)", ""), "team_match"),
    "Free kicks only": (d[d.restart == "Free Kick"], MAIN, "team_match"),
    "Corners only": (d[d.restart == "Corner"], MAIN.replace(" + C(prev_event)", ""), "team_match"),
    "Seconds instead of log (OLS on delay)": (d, MAIN.replace("log_delay", "delay"), "team_match"),
}
rob = []
print("\n4. Robustness: effect at 75-84' vs level game")
for name, (dd, f, fe) in specs.items():
    r = late_effect(dd, f, fe)
    if "Seconds" in name:   # coefficients are in seconds, not log points
        mm_ = fe_ols(dd, f, fe=fe)
        r = {s: "{:+.1f}s (p={:.1g})".format(*lincom(mm_, [f"C(state)[T.{s}]", f"C(tbin)[T.75-84]:C(state)[T.{s}]"])[::2])
             for s in ["leading", "trailing"]}
    rob.append({"specification": name, "n": len(dd), **r})
    print(f"   {name:52s} leading {r['leading']:18s} trailing {r['trailing']}")
pd.DataFrame(rob).to_csv(os.path.join(OUT, "robustness.csv"), index=False)

# ---- 5. xTW per team-match and team-season (pooled expected-delay model) ---------------
d["expected"], fit = expected_delay(d)
d["excess"] = d.delay - d.expected
d.to_csv(os.path.join(OUT, "restarts_with_expected.csv"), index=False)
lead_late = d.state.eq("leading") & d.tbin.isin(["75-84", "85-89", "90+"])
tm = d.groupby(["competition", "match_id", "team"]).agg(
    xTW=("excess", "sum"), restarts=("excess", "size")).reset_index()
tm = tm.merge(d[lead_late].groupby(["match_id", "team"]).excess.sum().rename("xTW_leading_late").reset_index(),
              how="left", on=["match_id", "team"]).fillna({"xTW_leading_late": 0})
tm.to_csv(os.path.join(OUT, "xtw_team_match_pooled.csv"), index=False)
ts = (tm.groupby(["competition", "team"])
      .agg(matches=("match_id", "nunique"), xTW_per_match=("xTW", "mean"),
           xTW_leading_late_per_match=("xTW_leading_late", "mean")).round(1).reset_index())
ts.to_csv(os.path.join(OUT, "xtw_team_season_pooled.csv"), index=False)
print(f"\n5. Expected-delay model R^2 = {fit.rsquared:.3f}. Top 3 'leading late' teams per league:")
for lg in LEAGUES:
    top = ts[ts.competition == lg].nlargest(3, "xTW_leading_late_per_match")
    print(f"   {lg}: " + ", ".join(f"{r.team} ({r.xTW_leading_late_per_match}s)" for r in top.itertuples()))
