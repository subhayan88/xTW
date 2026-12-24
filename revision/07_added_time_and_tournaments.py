"""Revision step 7: added-time association and tournament comparison, reworked (R1.4, R1.5, R2.7,
R2.8, R2.11, R2.13).
Added time: robust 95% CIs; sensitivity to red cards, score margin and stoppages during added
time; halves with no goal, substitution, card or injury during added time (where time played is
closest to the announced minimum); gross restart time instead of the benchmark residual.
Tournaments: changes in added time and in the late score-state effects with 95% CIs.
"""
import os
import sys
import warnings

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis_lib import CONTEXT, LEAGUES, OUT, expected_delay, fe_ols, lincom, load, pct, prepare  # noqa

warnings.filterwarnings("ignore")
RO = os.path.join(OUT, "revision")
TOURN = ["WC_2018", "WC_2022", "Euro_2020", "Euro_2024"]
H = pd.read_csv(os.path.join(RO, "half_table.csv"))


def half_delays(d):
    d = d.copy()
    d["expected"], _ = expected_delay(d)
    d["excess"] = d.delay - d.expected
    g = d.groupby(["match_id", "period"]).agg(excess_min=("excess", lambda s: s.sum() / 60),
                                              gross_min=("delay", lambda s: s.sum() / 60),
                                              expected_min=("expected", lambda s: s.sum() / 60)).reset_index()
    last = d.sort_values(["match_id", "period", "minute", "second"]).groupby(["match_id", "period"]).score_diff.last().abs()
    g["margin_end"] = last.values
    return g


raw = load(LEAGUES)
d = prepare(raw)
ht = H[H.competition.isin(LEAGUES)].merge(half_delays(d), on=["match_id", "period"], how="left").fillna(
    {"excess_min": 0, "gross_min": 0, "expected_min": 0})
ht = ht[(ht.added_min > -1) & (ht.added_min < 15)]
ht["close"] = (ht.margin_end <= 1).astype(int)
for c in ["goals", "subs", "cards", "injuries", "fouls", "reds"]:
    ht[c + "_all"] = ht[c] + ht[c + "_in_added"]     # whole-half counts, as in the submitted analysis
ctrl_all = "goals_all + subs_all + cards_all + injuries_all + fouls_all + C(competition)"
ctrl = "goals + subs + cards + injuries + fouls + C(competition)"   # counts before 45:00 only
specs = {
    "Main (as submitted, whole-half counts)": f"added_min ~ excess_min + {ctrl_all}",
    "Counts split: before vs during added time": f"added_min ~ excess_min + {ctrl}",
    "+ red cards": f"added_min ~ excess_min + {ctrl} + reds",
    "+ close score at half end": f"added_min ~ excess_min + {ctrl} + close",
    "+ events during added time": f"added_min ~ excess_min + {ctrl} + goals_in_added + subs_in_added + cards_in_added + injuries_in_added",
    "All controls": f"added_min ~ excess_min + {ctrl} + reds + close + goals_in_added + subs_in_added + cards_in_added + injuries_in_added",
    "Gross restart time instead of excess": f"added_min ~ gross_min + {ctrl}",
    "Expected and excess separately": f"added_min ~ expected_min + excess_min + {ctrl}",
}
rows = []
for p in (1, 2):
    hp = ht[ht.period == p]
    quiet = hp[(hp[["goals_in_added", "subs_in_added", "cards_in_added", "injuries_in_added"]].sum(1) == 0)]
    for name, f in list(specs.items()) + [("Halves with no events in added time", f"added_min ~ excess_min + {ctrl}")]:
        data = quiet if name.startswith("Halves with no") else hp
        r = smf.ols(f, data).fit(cov_type="HC1")
        v = "gross_min" if "gross" in f.split("~")[1].split("+")[0] else "excess_min"
        b, se = r.params[v], r.bse[v]
        rows.append({"half": p, "spec": name, "term": v, "coef": b, "lo": b - 1.96 * se, "hi": b + 1.96 * se,
                     "p": r.pvalues[v], "n": int(r.nobs), "r2": r.rsquared,
                     "coef_subs": r.params.get("subs", r.params.get("subs_all")), "coef_goals": r.params.get("goals", r.params.get("goals_all"))})
at = pd.DataFrame(rows)
at.to_csv(os.path.join(RO, "added_time_sensitivity.csv"), index=False)
print(at[["half", "spec", "term", "coef", "lo", "hi", "p", "n"]].round(3).to_string(index=False))

# ---- tournaments -----------------------------------------------------------------------------
traw = load(TOURN)
td = prepare(traw)
td["post"] = td.competition.isin(["WC_2022", "Euro_2024"]).astype(int)
td["pair"] = np.where(td.competition.str.startswith("WC"), "World Cup", "Euro")
td["late"] = (td.minute >= 75).astype(int)
f = f"log_delay ~ {CONTEXT} + C(tbin) + C(state) * late * post"
res = []
for pair in ["World Cup", "Euro", "Both"]:
    sub = td if pair == "Both" else td[td.pair == pair]
    m = fe_ols(sub, f.replace(" + C(prev_event)", "") if pair != "Both" else f)
    for s in ["leading", "trailing"]:
        pre, pre_se, _ = lincom(m, [f"C(state)[T.{s}]", f"C(state)[T.{s}]:late"])
        chg, chg_se, chg_p = lincom(m, [f"C(state)[T.{s}]:post", f"C(state)[T.{s}]:late:post"])
        post = pre + chg
        # ratio of (1+post effect)/(1+pre effect), in percent, with CI
        res.append({"pair": pair, "state": s, "before_pct": pct(pre), "after_pct": pct(post),
                    "change_ratio_pct": pct(chg), "change_lo": pct(chg - 1.96 * chg_se),
                    "change_hi": pct(chg + 1.96 * chg_se), "p": chg_p})
tb = pd.DataFrame(res)
tb.to_csv(os.path.join(RO, "tournament_changes_ci.csv"), index=False)
print("\nLate score-state effect before/after, change as ratio of relative delays (95% CI):")
print(tb.round(1).to_string(index=False))
th = H[H.competition.isin(TOURN)].copy()
th = th[(th.added_min > -1) & (th.added_min < 20)]
ad = []
for pre, post in [("WC_2018", "WC_2022"), ("Euro_2020", "Euro_2024")]:
    for p in (1, 2):
        a = th[(th.competition == pre) & (th.period == p)].added_min
        b = th[(th.competition == post) & (th.period == p)].added_min
        diff = b.mean() - a.mean(); se = np.sqrt(a.var() / len(a) + b.var() / len(b))
        ad.append({"pair": f"{pre}->{post}", "half": p, "before": a.mean(), "after": b.mean(), "diff": diff,
                   "lo": diff - 1.96 * se, "hi": diff + 1.96 * se})
ad = pd.DataFrame(ad)
ad.to_csv(os.path.join(RO, "tournament_added_time_ci.csv"), index=False)
print("\nAdded time played (min) before/after with 95% CI:\n", ad.round(2).to_string(index=False))
