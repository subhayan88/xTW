"""Figure 4 with 95% confidence intervals.

Left: mean second-half added time played per tournament (95% CI of the mean across matches).
Right: leading team's restart delay after 75' vs a level score, before and after the 2022
guidance (95% CI from the team-within-match FE model, SEs clustered by match).
"""
import json
import os
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from analysis_lib import CONTEXT, OUT, fe_ols, lincom, load, pct, prepare

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "paper", "figures")
CACHE = os.environ.get("XTW_RAW", os.path.expanduser("~/xtw_raw")) + "/statsbomb"
TOURN = ["WC_2018", "WC_2022", "Euro_2020", "Euro_2024"]
LAB = ["WC 2018", "WC 2022", "Euro 2020", "Euro 2024"]
PRE, POST = "#9AA5B1", "#C8553D"


def secs(ts):
    h, m, s = ts.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


# ---- left panel: second-half added time per match ---------------------------------------
traw = load(TOURN)
rows = []
for mid, comp in traw.drop_duplicates("match_id")[["match_id", "competition"]].values:
    ev = json.load(open(os.path.join(CACHE, f"events_{mid}.json")))
    end = [secs(x["timestamp"]) for x in ev if x["period"] == 2 and x["type"]["name"] == "Half End"]
    if end:
        rows.append({"competition": comp, "added": (max(end) - 45 * 60) / 60})
at = pd.DataFrame(rows)
at = at[(at.added > -1) & (at.added < 20)]
left = at.groupby("competition").added.agg(["mean", "std", "count"]).reindex(TOURN)
left["ci"] = 1.96 * left["std"] / np.sqrt(left["count"])

# ---- right panel: leading-team effect after 75', before and after -----------------------
td = prepare(traw)
td["post"] = td.competition.isin(["WC_2022", "Euro_2024"]).astype(int)
td["pair"] = np.where(td.competition.str.startswith("WC"), "World Cup", "Euro")
td["late"] = (td.minute >= 75).astype(int)
f = f"log_delay ~ {CONTEXT.replace(' + C(prev_event)', '')} + C(tbin) + C(state) * late * post"
res = []
for pair in ["World Cup", "Euro"]:
    m = fe_ols(td[td.pair == pair], f)
    base = ["C(state)[T.leading]", "C(state)[T.leading]:late"]
    shift = ["C(state)[T.leading]:post", "C(state)[T.leading]:late:post"]
    for when, names in [("pre", base), ("post", base + shift)]:
        est, se, p = lincom(m, names)
        res.append({"pair": pair, "when": when, "pct": pct(est), "lo": pct(est - 1.96 * se),
                    "hi": pct(est + 1.96 * se), "p": p})
    _, _, pchg = lincom(m, shift)
    res.append({"pair": pair, "when": "change", "pct": np.nan, "lo": np.nan, "hi": np.nan, "p": pchg})
right = pd.DataFrame(res)
pd.concat([left.reset_index().assign(panel="added_time_2nd_half"), right.assign(panel="leading_late")]
          ).to_csv(os.path.join(OUT, "figure4_with_ci.csv"), index=False)
print(left.round(2).to_string()); print(right.round(2).to_string(index=False))

# ---- plot ---------------------------------------------------------------------------------
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False})
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.6))
xs = [0, 0.8, 2, 2.8]
cols = [PRE, POST, PRE, POST]
axes[0].bar(xs, left["mean"], width=0.75, color=cols, yerr=left["ci"], capsize=4, ecolor="black")
axes[0].set_ylabel("Second-half added time played (min)")
vals = [right[(right.pair == p) & (right.when == w)].iloc[0] for p in ["World Cup", "Euro"] for w in ["pre", "post"]]
axes[1].bar(xs, [v.pct for v in vals], width=0.75, color=cols,
            yerr=[[v.pct - v.lo for v in vals], [v.hi - v.pct for v in vals]], capsize=4, ecolor="black")
axes[1].set_ylabel("Leading team's delay after 75′ vs level (%)")
for p, x in [("World Cup", 0.4), ("Euro", 2.4)]:
    pv = right[(right.pair == p) & (right.when == "change")].p.iloc[0]
    top = max(v.hi for v in vals)
    axes[1].text(x, top * 1.04, f"change p = {pv:.2f}", ha="center", fontsize=8)
axes[1].set_ylim(0, max(v.hi for v in vals) * 1.15)
for ax in axes:
    ax.set_xticks(xs, LAB)
    ax.tick_params(axis="x", labelsize=8)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "Figure_4.png"), dpi=300)
print("saved", os.path.join(FIG, "Figure_4.png"))
