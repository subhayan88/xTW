"""Revision step 2: analyses on the existing restart data (no raw events needed).
 a. Exclusions by category and main estimates with each category re-included   (R2.3)
 b. Model comparison on the same sample with the same team-within-match FE      (R2.6)
 c. Correlations among value of a minute, score state and time                  (R2.10)
 d. Practical magnitudes: seconds per restart and per match                     (R1.6)
 e. Holm correction for the score-state x time family                           (R2.16)
 f. xTW per restart and its link with the number of restarts                    (R1 minor 4)
 g. Tournament comparison: changes with 95% CIs                                 (R1.5, R2.13)
 h. Context interactions: home, team strength, stage of season                  (R1.3)
"""
import os
import sys
import warnings

import numpy as np
import pandas as pd
import patsy
from statsmodels.stats.multitest import multipletests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis_lib import CONTEXT, LEAGUES, OUT, TBINS, fe_ols, lincom, load, pct, prepare, state_time_table  # noqa

warnings.filterwarnings("ignore")
RO = os.path.join(OUT, "revision")
MAIN = f"log_delay ~ {CONTEXT} + C(tbin) * C(state)"
raw = load(LEAGUES)
d = prepare(raw)
res = {}


def late(m, s, tb="75-84"):
    return lincom(m, [f"C(state)[T.{s}]", f"C(tbin)[T.{tb}]:C(state)[T.{s}]"])


def ci(est, se):
    return f"{pct(est):+.1f}% [{pct(est - 1.96 * se):+.1f}, {pct(est + 1.96 * se):+.1f}]"


# ---- a. exclusions ------------------------------------------------------------------------
x = raw[(raw.restart != "Kick Off")]
counts = {"non-positive delay": int((x.delay <= 0).sum()), "delay > 180 s": int((x.delay > 180).sum()),
          "delay > 180 s, of which with a stoppage flag": int(((x.delay > 180) & (x[["sub_in_gap", "injury_in_gap", "card_in_gap", "other_stoppage"]].sum(1) > 0)).sum())}
x = x[(x.delay > 0) & (x.delay <= 180)]
for c, lab in [("sub_in_gap", "substitution"), ("injury_in_gap", "injury stoppage"), ("card_in_gap", "card"),
               ("other_stoppage", "tactical shift / dropped ball / player off-on")]:
    counts[f"gap contains {lab}"] = int((x[c] > 0).sum())
counts["gap contains any of these (excluded)"] = int((x[["sub_in_gap", "injury_in_gap", "card_in_gap", "other_stoppage"]].sum(1) > 0).sum())
pd.Series(counts).to_csv(os.path.join(RO, "exclusion_counts.csv"))
print("a. exclusions:", counts)
full = prepare(raw, exclude_stoppages=False)
rows = []
for lab, keep in [("Main (all stoppage gaps excluded)", None), ("Gaps with substitutions added back", "sub_in_gap"),
                  ("Gaps with injury stoppages added back", "injury_in_gap"), ("Gaps with cards added back", "card_in_gap"),
                  ("Gaps with other stoppages added back", "other_stoppage"), ("All gaps kept, with stoppage dummies", "all")]:
    if keep is None:
        dd, f = d, MAIN
    elif keep == "all":
        dd, f = full, MAIN + " + sub_in_gap + injury_in_gap + card_in_gap + other_stoppage"
    else:
        others = [c for c in ["sub_in_gap", "injury_in_gap", "card_in_gap", "other_stoppage"] if c != keep]
        dd, f = full[full[others].sum(1) == 0], MAIN + f" + {keep}"
    m = fe_ols(dd, f)
    rows.append({"spec": lab, "n": len(dd), "leading_75_84": ci(*late(m, "leading")[:2]),
                 "trailing_75_84": ci(*late(m, "trailing")[:2])})
pd.DataFrame(rows).to_csv(os.path.join(RO, "exclusion_sensitivity.csv"), index=False)
print(pd.DataFrame(rows).to_string(index=False))

# ---- b. model comparison with the same FE on the same sample ------------------------------
vm = pd.read_csv(os.path.join(OUT, "restarts_with_value_of_minute.csv"))
vm = prepare(vm.assign(restart=vm.restart), cap=180) if "log_delay" not in vm else vm
vm["tbin"] = pd.Categorical(vm.tbin, TBINS); vm["state"] = pd.Categorical(vm.state, ["level", "leading", "trailing"])
base = f"log_delay ~ {CONTEXT} + C(tbin)"
models = {"Context only": base, "Score state x time": base + " + C(tbin):C(state) + C(state)",
          "Value of a minute (positive and negative parts)": base + " + vom_pos + vom_neg",
          "Initial advantage + performance": base + " + performance",
          "Score state x time + value of a minute": base + " + C(tbin):C(state) + C(state) + vom_pos + vom_neg"}
cmp = []
for k, f in models.items():
    m = fe_ols(vm, f)
    n, kpar = m.nobs, len(m.params) + vm.team_match.nunique()
    ll = -n / 2 * (np.log(2 * np.pi * m.ssr / n) + 1)
    cmp.append({"model": k, "aic_fe": 2 * kpar - 2 * ll, "within_r2": m.rsquared, "n": int(n)})
cmp = pd.DataFrame(cmp); cmp["delta_aic"] = cmp.aic_fe - cmp.aic_fe.iloc[0]
cmp.to_csv(os.path.join(RO, "model_comparison_same_fe.csv"), index=False)
print("\nb. same-FE comparison (initial advantage is absorbed by the FE):\n", cmp.round(3).to_string(index=False))
mboth = fe_ols(vm, models["Score state x time + value of a minute"])
for s in ["leading", "trailing"]:
    e, se, p = late(mboth, s); res[f"state_plus_vom_{s}_75_84_FE"] = f"{ci(e, se)} p={p:.2g}"
print("   state effects at 75-84 with VoM, same FE:", {k: v for k, v in res.items()})

# ---- c. correlations -------------------------------------------------------------------------
vm["leading"] = (vm.state == "leading").astype(int); vm["trailing"] = (vm.state == "trailing").astype(int)
vm["mins"] = np.where(vm.period == 1, vm.minute.clip(upper=45), vm.minute.clip(lower=45))
vm["leading_x_mins"] = vm.leading * vm.mins; vm["trailing_x_mins"] = vm.trailing * vm.mins
corr = vm[["vom", "vom_pos", "vom_neg", "leading", "trailing", "mins", "leading_x_mins", "trailing_x_mins",
           "score_diff", "performance", "init_adv"]].corr().round(3)
corr.to_csv(os.path.join(RO, "vom_correlations.csv"))
late_lead = vm[(vm.state == "leading") & (vm.tbin == "75-84")]
print("\nc. corr(vom_pos, leading)=", corr.loc["vom_pos", "leading"], " corr(vom_pos, leading x mins)=",
      corr.loc["vom_pos", "leading_x_mins"], f" share of vom_pos>0 that are leading: {(vm[vm.vom_pos>0].leading.mean()):.3f}")

# ---- d. practical magnitudes -------------------------------------------------------------------
ms = fe_ols(d, MAIN.replace("log_delay", "delay"))
mag = []
lead_late = d[(d.state == "leading") & (d.minute >= 75)]
per_match = lead_late.groupby(["match_id", "team"]).size()
for tb in TBINS:
    for s in ["leading", "trailing"]:
        names = [f"C(state)[T.{s}]"] + ([f"C(tbin)[T.{tb}]:C(state)[T.{s}]"] if tb != TBINS[0] else [])
        e, se, p = lincom(ms, names)
        mag.append({"time": tb, "state": s, "sec_per_restart": e, "lo": e - 1.96 * se, "hi": e + 1.96 * se, "p": p})
mag = pd.DataFrame(mag)
mag.to_csv(os.path.join(RO, "effects_in_seconds.csv"), index=False)
lead_cells = mag[mag.state == "leading"].set_index("time").sec_per_restart
cnt = d[d.state == "leading"].groupby(["match_id", "team", "tbin"]).size().unstack(fill_value=0)
cnt = cnt[cnt.sum(1) > 0]
avg_restarts_when_leading = cnt.mean()
sec_per_match_leading = float((cnt * lead_cells.reindex(cnt.columns).values).sum(1).mean())
late_restarts = float(per_match.mean())
late_sec = float(mag.query("state=='leading' and time in ['75-84','85-89','90+']").sec_per_restart.mean())
res.update({"mean restarts by leading team after 75' (team-matches that lead)": late_restarts,
            "approx extra seconds per such team-match after 75'": late_restarts * late_sec,
            "extra seconds per match while leading (all periods, mean over team-matches that ever lead)": sec_per_match_leading})
print("\nd. seconds per restart:\n", mag.round(2).to_string(index=False))
print("   ", {k: round(v, 1) for k, v in res.items() if isinstance(v, float)})

# ---- e. Holm ---------------------------------------------------------------------------------
st = state_time_table(fe_ols(d, MAIN))
st["p_holm"] = multipletests(st.p, method="holm")[1]
st.to_csv(os.path.join(RO, "state_time_holm.csv"), index=False)
print("\ne. max Holm-adjusted p across 12 state x time cells:", st.p_holm.max())

# ---- f. xTW per restart ------------------------------------------------------------------------
ex = pd.read_csv(os.path.join(RO, "restarts_oos_expected.csv"))
tm = ex.groupby(["match_id", "team"]).agg(xtw=("excess_oos", "sum"), n=("excess_oos", "size")).reset_index()
tm["xtw_per_restart"] = tm.xtw / tm.n
fr = {"corr(xTW total, n restarts)": tm.xtw.corr(tm.n), "corr(xTW per restart, n restarts)": tm.xtw_per_restart.corr(tm.n),
      "sd xTW per restart (s)": tm.xtw_per_restart.std(), "mean restarts per team-match": tm.n.mean()}
pd.Series(fr).to_csv(os.path.join(RO, "xtw_per_restart_summary.csv"))
print("\nf.", {k: round(v, 3) for k, v in fr.items()})

# ---- h. context interactions (constant-within-match factors are absorbed by the FE) ------------
vm["late"] = (vm.minute >= 75).astype(int)
vm["home"] = vm.is_home
vm["strong"] = (vm.init_adv > vm.init_adv.median()).astype(int)
vm["date_rank"] = vm.groupby("competition").match_id.rank(method="dense", pct=True)
vm["run_in"] = (vm.date_rank > 0.75).astype(int)  # last quarter of the season
inter = []
for s_ in ["leading", "trailing"]:
    vm[f"{s_}_late"] = (vm.state == s_).astype(int) * vm.late
for v in ["home", "strong", "run_in"]:
    for s_ in ["leading", "trailing"]:
        vm[f"{s_}_x_{v}"] = (vm.state == s_).astype(int) * vm[v]
        vm[f"{s_}_late_x_{v}"] = vm[f"{s_}_late"] * vm[v]
    m = fe_ols(vm, f"{base} + C(state) + leading_late + trailing_late + leading_x_{v} + trailing_x_{v}"
                   f" + leading_late_x_{v} + trailing_late_x_{v}")
    for s_ in ["leading", "trailing"]:
        e, se, p = lincom(m, [f"{s_}_late_x_{v}"])
        inter.append({"moderator": v, "state": s_, "extra_late_effect": ci(e, se), "p": p})
pd.DataFrame(inter).to_csv(os.path.join(RO, "context_interactions.csv"), index=False)
print("\nh.\n", pd.DataFrame(inter).to_string(index=False))

pd.Series(res).to_csv(os.path.join(RO, "misc_results.csv"))
