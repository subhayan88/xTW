"""Revision step 1: validate the expected-delay benchmark (R1.2, R2.4, R1 minor 2).
- Match-level out-of-sample tests (GroupKFold by match): R2, RMSE, MAE on log and seconds scales.
- Calibration: mean observed vs mean predicted delay by decile of prediction.
- Comparison with a gradient-boosting model on the same context features.
- Stability: refit on each league / leave one league out; team xTW from different benchmarks
  and split-half (odd vs even matches) reliability of team xTW per restart.
Outputs go to output/revision/.
"""
import os
import sys
import warnings

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import GroupKFold

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis_lib import CONTEXT, LEAGUES, OUT, load, prepare  # noqa: E402

warnings.filterwarnings("ignore")
RO = os.path.join(OUT, "revision")
os.makedirs(RO, exist_ok=True)
F = f"log_delay ~ {CONTEXT} + C(tbin) + C(competition)"

d = prepare(load(LEAGUES))
y = d.log_delay.values
folds = list(GroupKFold(n_splits=10).split(d, groups=d.match_id))


def smear_pred(fit, test):
    return np.exp(fit.predict(test)) * np.mean(np.exp(fit.resid))


# ---- 1. out-of-sample OLS benchmark ----------------------------------------------------
oos_log = np.empty(len(d)); oos_sec = np.empty(len(d))
for tr, te in folds:
    fit = smf.ols(F, d.iloc[tr]).fit()
    oos_log[te] = fit.predict(d.iloc[te])
    oos_sec[te] = smear_pred(fit, d.iloc[te])
full = smf.ols(F, d).fit()


def scores(pred_log, pred_sec, label):
    r2 = 1 - np.sum((y - pred_log) ** 2) / np.sum((y - y.mean()) ** 2)
    return {"model": label, "r2_log": r2, "rmse_log": np.sqrt(np.mean((y - pred_log) ** 2)),
            "rmse_s": np.sqrt(np.mean((d.delay - pred_sec) ** 2)), "mae_s": np.mean(np.abs(d.delay - pred_sec)),
            "median_ae_s": np.median(np.abs(d.delay - pred_sec)), "mean_bias_s": np.mean(d.delay - pred_sec)}


rows = [{"model": "OLS in-sample", "r2_log": full.rsquared}, scores(oos_log, oos_sec, "OLS out-of-sample (10-fold by match)")]
null_log = np.empty(len(d)); null_sec = np.empty(len(d))
for tr, te in folds:
    m = d.iloc[tr].log_delay.mean(); null_log[te] = m
    null_sec[te] = np.exp(m) * np.mean(np.exp(d.iloc[tr].log_delay - m))
rows.append(scores(null_log, null_sec, "Null (overall mean)"))

# ---- 2. gradient boosting on the same features -----------------------------------------
X = pd.get_dummies(d[["ctx", "prev_event", "tbin", "competition"]].astype(str)).astype(float)
X[["wide", "foul_before", "offside_before"]] = d[["wide", "foul_before", "offside_before"]].values
X[["x", "y"]] = d[["x", "y"]].fillna(60).values
gb_log = np.empty(len(d)); gb_sec = np.empty(len(d))
for tr, te in folds:
    gb = HistGradientBoostingRegressor(max_iter=400, learning_rate=0.05, max_leaf_nodes=31,
                                       min_samples_leaf=100, random_state=1)
    gb.fit(X.iloc[tr], y[tr])
    res = y[tr] - gb.predict(X.iloc[tr])
    gb_log[te] = gb.predict(X.iloc[te]); gb_sec[te] = np.exp(gb_log[te]) * np.mean(np.exp(res))
rows.append(scores(gb_log, gb_sec, "Gradient boosting out-of-sample (adds raw x,y)"))
perf = pd.DataFrame(rows)
perf.to_csv(os.path.join(RO, "benchmark_oos_performance.csv"), index=False)
print(perf.round(3).to_string(index=False))

# ---- 3. calibration by decile ------------------------------------------------------------
d["pred_oos"] = oos_sec; d["pred_gb"] = gb_sec
d["dec"] = pd.qcut(d.pred_oos, 10, labels=False)
cal = d.groupby("dec").agg(pred_mean=("pred_oos", "mean"), obs_mean=("delay", "mean"), n=("delay", "size")).reset_index()
cal.to_csv(os.path.join(RO, "benchmark_calibration.csv"), index=False)
print("\nCalibration (OLS, out-of-sample), mean predicted vs observed s by decile:")
print(cal.round(1).to_string(index=False))
print("calibration slope (obs on pred, decile means):", round(np.polyfit(cal.pred_mean, cal.obs_mean, 1)[0], 3))

# ---- 4. stability of the benchmark and of team xTW ---------------------------------------
d["excess_oos"] = d.delay - d.pred_oos
d["excess_gb"] = d.delay - d.pred_gb
lolo = np.empty(len(d))
for lg in LEAGUES:
    tr, te = d.competition != lg, d.competition == lg
    fit = smf.ols(F.replace(" + C(competition)", ""), d[tr]).fit()
    # level shift for the held-out league estimated from its own mean, as the benchmark includes competition
    p = fit.predict(d[te]); shift = d[te].log_delay.mean() - p.mean()
    lolo[te.values] = np.exp(p + shift) * np.mean(np.exp(fit.resid))
d["excess_lolo"] = d.delay - lolo
team = d.groupby(["competition", "team"]).agg(n=("delay", "size"),
                                            xtw_oos=("excess_oos", "mean"), xtw_gb=("excess_gb", "mean"),
                                            xtw_lolo=("excess_lolo", "mean")).reset_index()
stab = {"spearman_oos_vs_gb": team.xtw_oos.corr(team.xtw_gb, method="spearman"),
        "spearman_oos_vs_leave_one_league_out": team.xtw_oos.corr(team.xtw_lolo, method="spearman")}
# split-half reliability: team xTW per restart in odd vs even matches (by date order within team)
d["mrank"] = d.groupby(["competition", "team"]).match_id.rank(method="dense")
half = d.assign(h=(d.mrank % 2).astype(int)).groupby(["competition", "team", "h"]).excess_oos.mean().unstack()
r_half = half[0].corr(half[1])
stab["split_half_r"] = r_half
stab["spearman_brown"] = 2 * r_half / (1 + r_half)
pd.Series(stab).to_csv(os.path.join(RO, "benchmark_stability.csv"))
print("\nStability:", {k: round(v, 3) for k, v in stab.items()})
d[["match_id", "team", "period", "minute", "restart", "delay", "pred_oos", "pred_gb", "excess_oos"]].to_csv(
    os.path.join(RO, "restarts_oos_expected.csv"), index=False)

# ---- 5. full specification of the benchmark (appendix) -------------------------------------
coef = pd.DataFrame({"coef": full.params, "se": full.bse, "p": full.pvalues})
coef.to_csv(os.path.join(RO, "benchmark_coefficients.csv"))
print(f"\nBenchmark: {len(full.params)} parameters, n={int(full.nobs)}, R2={full.rsquared:.3f}, "
      f"smearing factor={np.mean(np.exp(full.resid)):.3f}")
