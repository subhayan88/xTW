"""Revision step 8: control for numerical superiority/inferiority after red cards (R1.3),
which varies within a match and so is not absorbed by the team-within-match fixed effects."""
import os
import sys
import warnings

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis_lib import CONTEXT, LEAGUES, OUT, fe_ols, lincom, load, pct, prepare  # noqa: E402

warnings.filterwarnings("ignore")
RO = os.path.join(OUT, "revision")
MAIN = f"log_delay ~ {CONTEXT} + C(tbin) * C(state)"
rc = pd.read_csv(os.path.join(RO, "restart_red_cards.csv")).drop_duplicates(["match_id", "period", "minute", "second", "team"])
d = prepare(load(LEAGUES)).merge(rc, on=["match_id", "period", "minute", "second", "team"], how="left")
d["man"] = pd.Categorical(d.man_diff.clip(-1, 1).map({-1: "fewer", 0: "equal", 1: "more"}), ["equal", "more", "fewer"])
rows = []
for lab, dd, f in [("Main", d, MAIN), ("+ numerical state", d, MAIN + " + C(man)"),
                   ("Equal numbers only", d[d.man == "equal"], MAIN)]:
    m = fe_ols(dd, f)
    r = {"spec": lab, "n": len(dd)}
    for s in ["leading", "trailing"]:
        e, se, _ = lincom(m, [f"C(state)[T.{s}]", f"C(tbin)[T.75-84]:C(state)[T.{s}]"])
        r[s] = f"{pct(e):+.1f}% [{pct(e - 1.96 * se):+.1f}, {pct(e + 1.96 * se):+.1f}]"
    if "C(man)" in f:
        for k in ["more", "fewer"]:
            e, se, p = lincom(m, [f"C(man)[T.{k}]"]); r[f"man_{k}"] = f"{pct(e):+.1f}% (p={p:.2g})"
    rows.append(r)
out = pd.DataFrame(rows)
out.to_csv(os.path.join(RO, "numerical_state.csv"), index=False)
print("restarts with unequal numbers:", int((d.man != "equal").sum()))
print(out.to_string(index=False))
