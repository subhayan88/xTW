"""Revision step 6: replication of the main score-state x time model on Wyscout 2017/18 data
for the big-five leagues (different season, players, provider and tagging staff) (R1.7, R2.17).
Wyscout logs no substitution or injury events, so stoppage gaps cannot be excluded; the closest
StatsBomb comparison is therefore the 'all gaps kept' specification.
"""
import os
import sys
import warnings

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis_lib import CONTEXT, DATA, OUT, fe_ols, load, prepare, state_time_table  # noqa: E402

warnings.filterwarnings("ignore")
RO = os.path.join(OUT, "revision")
MAIN = f"log_delay ~ {CONTEXT} + C(tbin) * C(state)"
WYL = ["WY_EPL_2017_18", "WY_LaLiga_2017_18", "WY_SerieA_2017_18", "WY_Ligue1_2017_18", "WY_Bundesliga_2017_18"]

w = pd.concat([pd.read_csv(os.path.join(DATA, f"restarts_{l}.csv")) for l in WYL], ignore_index=True)
for c in ["sub_in_gap", "injury_in_gap", "card_in_gap", "other_stoppage"]:
    w[c] = 0
w["team"] = w.team.astype(str)
w = prepare(w)
tabs = []
t = state_time_table(fe_ols(w, MAIN)); t["sample"] = "Wyscout 2017/18, five leagues"; tabs.append(t)
for lg in WYL:
    t = state_time_table(fe_ols(w[w.competition == lg], MAIN)); t["sample"] = lg; tabs.append(t)
sb = prepare(load(["EPL_2015_16", "LaLiga_2015_16", "SerieA_2015_16", "Ligue1_2015_16"]), exclude_stoppages=False)
t = state_time_table(fe_ols(sb, MAIN)); t["sample"] = "StatsBomb 2015/16, all gaps kept"; tabs.append(t)
out = pd.concat(tabs)
out.to_csv(os.path.join(RO, "wyscout_replication.csv"), index=False)
print(f"Wyscout sample: {w.match_id.nunique()} matches, {len(w)} restarts")
show = out[out["sample"].isin(["Wyscout 2017/18, five leagues", "StatsBomb 2015/16, all gaps kept"])]
print(show.assign(cell=show.pct.round(1).astype(str) + " [" + show.lo.round(1).astype(str) + ", " + show.hi.round(1).astype(str) + "]")
      .pivot_table(index=["state", "time"], columns="sample", values="cell", aggfunc="first").to_string())
late = out[out.time == "75-84"].pivot_table(index="sample", columns="state", values="pct").round(1)
print("\n75-84 by league:\n", late.to_string())
