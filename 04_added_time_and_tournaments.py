"""Step 4: (a) validate xTW against referees' added time; (b) compare tournaments before and
after FIFA's 2022 guidance on calculating stoppage time more accurately.

Added time actually played in a half = Half End timestamp minus the nominal 45:00.
"""
import json
import os
import warnings

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from analysis_lib import CONTEXT, LEAGUES, OUT, expected_delay, fe_ols, lincom, load, pct, prepare

warnings.filterwarnings("ignore")
CACHE = os.environ.get("XTW_RAW", os.path.expanduser("~/xtw_raw")) + "/statsbomb"
TOURN = ["WC_2018", "WC_2022", "Euro_2020", "Euro_2024"]


def secs(ts):
    h, m, s = ts.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def half_stats(match_id):
    ev = json.load(open(os.path.join(CACHE, f"events_{match_id}.json")))
    rows = {}
    for p in (1, 2):
        e = [x for x in ev if x["period"] == p]
        end = [secs(x["timestamp"]) for x in e if x["type"]["name"] == "Half End"]
        name = lambda n: sum(x["type"]["name"] == n for x in e)
        goals = sum((x["type"]["name"] == "Shot" and x["shot"]["outcome"]["name"] == "Goal")
                    or x["type"]["name"] == "Own Goal For" for x in e)
        cards = sum(x["type"]["name"] == "Bad Behaviour" or bool(x.get("foul_committed", {}).get("card")) for x in e)
        rows[p] = {"added_min": (max(end) - 45 * 60) / 60 if end else np.nan, "goals": goals,
                   "subs": name("Substitution"), "cards": cards, "injuries": name("Injury Stoppage"),
                   "fouls": name("Foul Committed")}
    return rows


def match_table(labels, d):
    out = []
    for m in d.match_id.unique():
        hs = half_stats(m)
        for p in (1, 2):
            out.append({"match_id": m, "period": p, **hs[p]})
    t = pd.DataFrame(out)
    comp = d.drop_duplicates("match_id").set_index("match_id").competition
    t["competition"] = t.match_id.map(comp)
    return t


# ---- (a) does excess restart delay predict added time? (four leagues) -------------------
raw = load(LEAGUES)
d = prepare(raw)
d["expected"], _ = expected_delay(d)
d["excess"] = d.delay - d.expected
ex = d.groupby(["match_id", "period"]).agg(excess_min=("excess", lambda s: s.sum() / 60),
                                          lead_late_min=("excess", lambda s: 0)).reset_index()
late_lead = (d[(d.state == "leading") & (d.minute >= 75)].groupby(["match_id", "period"])
             .excess.sum().div(60).rename("lead_late_excess_min"))
ex = ex.drop(columns="lead_late_min").merge(late_lead, how="left", on=["match_id", "period"]).fillna(0)
ht = match_table(LEAGUES, raw).merge(ex, on=["match_id", "period"], how="left").fillna({"excess_min": 0})
ht = ht[(ht.added_min > -1) & (ht.added_min < 15)]
ht.to_csv(os.path.join(OUT, "added_time_by_half.csv"), index=False)

print("(a) Added time played (minutes) vs excess restart delay (minutes), by half, four leagues")
print(ht.groupby("period")[["added_min", "excess_min"]].describe().loc[:, (slice(None), ["mean", "std"])].round(2))
res_a = []
for p in (1, 2):
    h = ht[ht.period == p]
    f = "added_min ~ excess_min + goals + subs + cards + injuries + fouls + C(competition)"
    r = smf.ols(f, h).fit(cov_type="HC1")
    res_a.append({"half": p, "n": len(h), "coef_excess": r.params["excess_min"], "se": r.bse["excess_min"],
                  "p": r.pvalues["excess_min"], "r2": r.rsquared})
    print(f"   half {p}: +1 min excess restart delay -> {r.params['excess_min']:+.3f} min added "
          f"(se {r.bse['excess_min']:.3f}, p={r.pvalues['excess_min']:.2g}); "
          f"goal {r.params['goals']:+.2f}, sub {r.params['subs']:+.2f}, card {r.params['cards']:+.2f}, n={len(h)}")
pd.DataFrame(res_a).to_csv(os.path.join(OUT, "added_time_validation.csv"), index=False)

# ---- (b) tournaments before vs after the 2022 stoppage-time guidance ---------------------
traw = load(TOURN)
td = prepare(traw)
td["post"] = td.competition.isin(["WC_2022", "Euro_2024"]).astype(int)
td["pair"] = np.where(td.competition.str.startswith("WC"), "World Cup", "Euro")
tt = match_table(TOURN, traw)
tt = tt[(tt.added_min > -1) & (tt.added_min < 20)]
print("\n(b) Tournaments: mean added time played per half (minutes) and restart delays")
summ = tt.groupby(["competition", "period"]).added_min.mean().unstack().round(2)
summ.columns = ["1st half added", "2nd half added"]
summ["median restart delay (s)"] = td.groupby("competition").delay.median().round(1)
summ["matches"] = td.groupby("competition").match_id.nunique()
print(summ.reindex(TOURN).to_string())
summ.to_csv(os.path.join(OUT, "tournament_summary.csv"))

td["late"] = (td.minute >= 75).astype(int)
f = f"log_delay ~ {CONTEXT} + C(tbin) + C(state) * late * post"
res_b = []
for pair in ["World Cup", "Euro", "Both"]:
    sub = td if pair == "Both" else td[td.pair == pair]
    m = fe_ols(sub, f.replace(" + C(prev_event)", "") if pair != "Both" else f)
    for s in ["leading", "trailing"]:
        pre_e, pre_se, _ = lincom(m, [f"C(state)[T.{s}]", f"C(state)[T.{s}]:late"])
        chg, chg_se, chg_p = lincom(m, [f"C(state)[T.{s}]:post", f"C(state)[T.{s}]:late:post"])
        res_b.append({"pair": pair, "state": s, "late_effect_pre_pct": pct(pre_e),
                      "late_effect_post_pct": pct(pre_e + chg), "change_logpts": chg, "se": chg_se, "p": chg_p})
rb = pd.DataFrame(res_b)
rb.to_csv(os.path.join(OUT, "tournament_policy_comparison.csv"), index=False)
print("\n   Delay vs level game after 75', before vs after the 2022 guidance (team-match FE):")
for r in rb.itertuples():
    print(f"   {r.pair:9s} {r.state:8s}: before {r.late_effect_pre_pct:+.1f}%  after {r.late_effect_post_pct:+.1f}%  "
          f"(change p={r.p:.2g})")
