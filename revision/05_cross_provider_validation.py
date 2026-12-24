"""Revision step 5: cross-provider validation of restart timing, 2018 World Cup (R1.2, R2.2).
Each StatsBomb restart is paired with the Wyscout restart of the same type, in the same match and
half, whose clock time is closest (within 10 s). Reports agreement (correlation, Bland-Altman
bias and limits of agreement) and the score-state effect estimated separately from each provider.
"""
import json
import os
import re
import sys
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis_lib import DATA, OUT, fe_ols, lincom, pct, prepare  # noqa: E402

warnings.filterwarnings("ignore")
RO = os.path.join(OUT, "revision")
WY = os.environ.get("XTW_RAW", os.path.expanduser("~/xtw_raw")) + "/wyscout"
FIG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "paper", "figures_revision")
os.makedirs(FIG, exist_ok=True)

sb = pd.read_csv(os.path.join(DATA, "restarts_WC_2018.csv"))
sb = sb[sb.period.isin([1, 2]) & (sb.restart != "Kick Off")].copy()
sb["clock"] = sb.minute * 60 + sb.second
wy = pd.read_csv(os.path.join(DATA, "restarts_WY_WC_2018.csv"))
wy["clock"] = wy.t_sec + np.where(wy.period == 2, 45 * 60, 0)
ms = pd.DataFrame(json.load(open(os.path.join(WY, "matches_World_Cup.json"))))
norm = lambda s: re.sub(r"[^a-z]", "", s.lower())  # noqa: E731
alias = {"korearepublic": "southkorea"}
key = lambda a, b: frozenset(alias.get(norm(x), norm(x)) for x in (a, b))  # noqa: E731
ms["k"] = ms.label.str.split(",").str[0].apply(lambda s: key(*s.split(" - ")))
wy = wy.merge(ms[["wyId", "k"]], left_on="match_id", right_on="wyId")
sb["k"] = [key(h, a) for h, a in zip(sb.home, sb.away)]

pairs = []
for (k, p, r), g in sb.groupby(["k", "period", "restart"]):
    w = wy[(wy.k == k) & (wy.period == p) & (wy.restart == r)]
    if w.empty:
        continue
    for i, s in g.iterrows():
        dt = (w.clock - s.clock).abs()
        if dt.min() <= 10:
            j = dt.idxmin()
            pairs.append({"sb_idx": i, "restart": r, "sb_delay": s.delay, "wy_delay": w.loc[j, "delay"],
                          "sb_score": s.score_diff, "wy_score": w.loc[j, "score_diff"]})
x = pd.DataFrame(pairs).drop_duplicates("sb_idx")
x = x[(x.sb_delay > 0) & (x.sb_delay <= 180) & (x.wy_delay > 0) & (x.wy_delay <= 180)]
diff = x.sb_delay - x.wy_delay
summary = {"statsbomb restarts": len(sb), "matches": sb.match_id.nunique(), "paired": len(x),
           "share paired": len(x) / len(sb), "pearson r": x.sb_delay.corr(x.wy_delay),
           "spearman r": x.sb_delay.corr(x.wy_delay, method="spearman"),
           "r (log)": np.log(x.sb_delay).corr(np.log(x.wy_delay)),
           "bias SB-WY (s)": diff.mean(), "sd diff (s)": diff.std(),
           "LoA lower (s)": diff.mean() - 1.96 * diff.std(), "LoA upper (s)": diff.mean() + 1.96 * diff.std(),
           "median abs diff (s)": diff.abs().median(), "share within 2 s": (diff.abs() <= 2).mean(),
           "score state agrees": (np.sign(x.sb_score) == np.sign(x.wy_score)).mean()}
by = x.groupby("restart").apply(lambda g: pd.Series({"n": len(g), "r": g.sb_delay.corr(g.wy_delay),
                                                     "bias": (g.sb_delay - g.wy_delay).mean(),
                                                     "median_abs": (g.sb_delay - g.wy_delay).abs().median()}))
pd.Series(summary).to_csv(os.path.join(RO, "cross_provider_summary.csv"))
by.to_csv(os.path.join(RO, "cross_provider_by_type.csv"))
print({k: round(v, 3) if isinstance(v, float) else v for k, v in summary.items()})
print(by.round(3))

# same late-game score-state effect estimated with each provider's delays on the paired restarts
s = sb.loc[x.sb_idx].copy()
res = []
for lab, col in [("StatsBomb", "sb_delay"), ("Wyscout", "wy_delay")]:
    dd = s.copy(); dd["delay"] = x.set_index("sb_idx").loc[dd.index, col].values
    dd = prepare(dd)
    dd["late"] = (dd.minute >= 75).astype(int)
    m = fe_ols(dd, "log_delay ~ C(ctx) + wide + foul_before + offside_before + C(tbin) + C(state)*late")
    for st in ["leading", "trailing"]:
        e, se, p = lincom(m, [f"C(state)[T.{st}]", f"C(state)[T.{st}]:late"])
        res.append({"provider": lab, "state": st, "late_effect_pct": pct(e), "lo": pct(e - 1.96 * se),
                    "hi": pct(e + 1.96 * se), "n": len(dd)})
pd.DataFrame(res).to_csv(os.path.join(RO, "cross_provider_effects.csv"), index=False)
print(pd.DataFrame(res).round(1).to_string(index=False))

fig, ax = plt.subplots(1, 2, figsize=(9, 3.8))
ax[0].scatter(x.wy_delay, x.sb_delay, s=4, alpha=0.3, color="#555")
ax[0].plot([0, 180], [0, 180], "k:", lw=1)
ax[0].set(xlabel="Wyscout delay (s)", ylabel="StatsBomb delay (s)", xlim=(0, 120), ylim=(0, 120),
          title=f"r = {summary['pearson r']:.3f}, n = {len(x):,}")
mean = (x.sb_delay + x.wy_delay) / 2
ax[1].scatter(mean, diff, s=4, alpha=0.3, color="#555")
for v, ls in [(summary["bias SB-WY (s)"], "-"), (summary["LoA lower (s)"], "--"), (summary["LoA upper (s)"], "--")]:
    ax[1].axhline(v, color="#c0392b", ls=ls, lw=1)
ax[1].set(xlabel="Mean of the two delays (s)", ylabel="StatsBomb minus Wyscout (s)", xlim=(0, 120), ylim=(-20, 20),
          title="Bland-Altman agreement")
for a in ax:
    a.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.savefig(os.path.join(FIG, "Figure_A1_cross_provider.png"), dpi=300)
