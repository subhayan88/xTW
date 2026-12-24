"""Revision step 11: 95% confidence intervals for estimates previously reported with p-values only
(R1 minor 3, R2.16): linear trends, value of a minute per SD, underdog effects, margins, numerical
state, and every row of Table 5."""
import os
import sys
import warnings

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis_lib import CONTEXT, LEAGUES, OUT, TBINS, fe_ols, lincom, load, pct, prepare  # noqa: E402

warnings.filterwarnings("ignore")
RO = os.path.join(OUT, "revision")
MAIN = f"log_delay ~ {CONTEXT} + C(tbin) * C(state)"
rows = []


def add(group, label, est, se, p, unit="%"):
    if unit == "%":
        rows.append({"group": group, "estimate": label, "value": pct(est), "lo": pct(est - 1.96 * se),
                     "hi": pct(est + 1.96 * se), "p": p, "unit": "%"})
    else:
        rows.append({"group": group, "estimate": label, "value": est, "lo": est - 1.96 * se, "hi": est + 1.96 * se,
                     "p": p, "unit": unit})


raw = load(LEAGUES)
d = prepare(raw)

# linear trend
ms = fe_ols(d, f"log_delay ~ {CONTEXT} + mins90 * C(state)")
for s in ["leading", "trailing"]:
    add("Linear trend per 10 min vs level", s, *lincom(ms, [f"mins90:C(state)[T.{s}]"]))

# margins after 75'
late = d[d.tbin.isin(["75-84", "85-89", "90+"])].copy()
late["grp"] = pd.Categorical(late.state.astype(str) + late.margin.map({0: "", 1: " by 1", 2: " by 2+"}),
                             ["level", "leading by 1", "leading by 2+", "trailing by 1", "trailing by 2+"])
mm = fe_ols(late, f"log_delay ~ {CONTEXT} + C(tbin) + C(grp)", fe="match_id")
for g in ["leading by 1", "leading by 2+", "trailing by 1", "trailing by 2+"]:
    add("After 75', by margin (match FE)", g, *lincom(mm, [f"C(grp)[T.{g}]"]))

# Table 5 rows
specs = {
    "Main": (d, MAIN, "team_match"),
    "Cap at 120 s": (prepare(raw, cap=120), MAIN, "team_match"),
    "Match fixed effects": (d, MAIN, "match_id"),
    "Throw-ins only": (d[d.restart == "Throw-in"], MAIN.replace(" + C(prev_event)", ""), "team_match"),
    "Goal kicks only": (d[d.restart == "Goal Kick"], MAIN.replace(" + C(prev_event)", ""), "team_match"),
    "Free kicks only": (d[d.restart == "Free Kick"], MAIN, "team_match"),
    "Corners only": (d[d.restart == "Corner"], MAIN.replace(" + C(prev_event)", ""), "team_match"),
    "Delay in seconds (OLS)": (d, MAIN.replace("log_delay", "delay"), "team_match"),
}
for name, (dd, f, fe) in specs.items():
    m = fe_ols(dd, f, fe=fe)
    for s in ["leading", "trailing"]:
        e = lincom(m, [f"C(state)[T.{s}]", f"C(tbin)[T.75-84]:C(state)[T.{s}]"])
        add("Table 5, 75-84 min", f"{name}: {s}", *e, unit="s" if "seconds" in name else "%")

# numerical state
rc = pd.read_csv(os.path.join(RO, "restart_red_cards.csv")).drop_duplicates(["match_id", "period", "minute", "second", "team"])
dn = d.merge(rc, on=["match_id", "period", "minute", "second", "team"], how="left")
dn["man"] = pd.Categorical(dn.man_diff.clip(-1, 1).map({-1: "fewer", 0: "equal", 1: "more"}), ["equal", "more", "fewer"])
m = fe_ols(dn, MAIN + " + C(man)")
for k in ["more", "fewer"]:
    add("Numerical state (vs equal numbers)", f"man {k}", *lincom(m, [f"C(man)[T.{k}]"]))

# value of a minute per SD, within team and match; underdog effects
vm = pd.read_csv(os.path.join(OUT, "restarts_with_value_of_minute.csv"))
vm["tbin"] = pd.Categorical(vm.tbin, TBINS)
vm["state"] = pd.Categorical(vm.state, ["level", "leading", "trailing"])
sd = vm.vom.std()
mf = fe_ols(vm, f"log_delay ~ {CONTEXT} + C(tbin) + vom_pos + vom_neg")
for v in ["vom_pos", "vom_neg"]:
    e, se, p = lincom(mf, [v])
    add("Value of a minute, per SD, team-match FE", v, e * sd, se * sd, p)
lv = vm[vm.state == "level"].copy()
lv["late"] = (lv.minute >= 75).astype(int)
mu = fe_ols(lv, f"log_delay ~ {CONTEXT} + C(tbin) + underdog + underdog:late", fe="match_id")
add("Level score, underdog vs favourite (match FE)", "before 75'", *lincom(mu, ["underdog"]))
add("Level score, underdog vs favourite (match FE)", "additional after 75'", *lincom(mu, ["underdog:late"]))

out = pd.DataFrame(rows)
out.to_csv(os.path.join(RO, "additional_cis.csv"), index=False)
print(out.round(2).to_string(index=False))
print("n restarts with odds:", len(vm))
