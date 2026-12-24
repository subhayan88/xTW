"""Shared helpers for the xTW analyses."""
import os

import numpy as np
import pandas as pd
import patsy
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
OUT = os.path.join(HERE, "output")
os.makedirs(OUT, exist_ok=True)

LEAGUES = ["EPL_2015_16", "LaLiga_2015_16", "SerieA_2015_16", "Ligue1_2015_16"]
TBINS = ["1st half", "45-59", "60-74", "75-84", "85-89", "90+"]
CONTEXT = "C(ctx) + wide + foul_before + offside_before + C(prev_event)"


def load(labels):
    return pd.concat([pd.read_csv(os.path.join(DATA, f"restarts_{l}.csv")) for l in labels], ignore_index=True)


def prepare(d, cap=180, exclude_stoppages=True, drop_kickoffs=True):
    """Clean sample and derived variables. Returns a copy."""
    d = d.copy()
    if drop_kickoffs:
        d = d[d.restart != "Kick Off"]
    d = d[(d.delay > 0) & (d.delay <= cap)]
    if exclude_stoppages:
        d = d[(d.sub_in_gap == 0) & (d.injury_in_gap == 0) & (d.card_in_gap == 0) & (d.other_stoppage == 0)]
    d["log_delay"] = np.log(d.delay)
    xbin = pd.cut(d.x, [0, 20, 40, 60, 80, 100, 121], include_lowest=True).astype(str)
    d["wide"] = ((d.y < 18) | (d.y > 62)).astype(int)
    d["ctx"] = d.restart + " | " + xbin
    small = d.ctx.map(d.ctx.value_counts()) < 200
    d.loc[small, "ctx"] = d.loc[small, "restart"] + " | other zone"
    rare = d.prev_event.map(d.prev_event.value_counts()) < 200
    d.loc[rare, "prev_event"] = "Other"
    d["tbin"] = pd.Categorical(np.select(
        [d.period == 1, d.minute < 60, d.minute < 75, d.minute < 85, d.minute < 90],
        TBINS[:5], TBINS[5]), TBINS)
    d["state"] = pd.Categorical(np.select([d.score_diff > 0, d.score_diff < 0], ["leading", "trailing"], "level"),
                                ["level", "leading", "trailing"])
    d["margin"] = d.score_diff.abs().clip(upper=2)
    d["mins90"] = np.where(d.period == 1, d.minute.clip(upper=45), d.minute.clip(lower=45)) / 10.0
    d["team_match"] = d.match_id.astype(str) + "|" + d.team
    return d.reset_index(drop=True)


def fe_ols(d, formula, fe="team_match", cluster="match_id"):
    """OLS with one absorbed fixed effect (within transformation), SEs clustered."""
    y, X = patsy.dmatrices(formula, d, return_type="dataframe")
    X = X.drop(columns="Intercept", errors="ignore")
    g = d.loc[y.index, fe]
    yd = y - y.groupby(g).transform("mean")
    Xd = X - X.groupby(g).transform("mean")
    Xd = Xd.loc[:, Xd.abs().sum() > 1e-9]
    return sm.OLS(yd, Xd).fit(cov_type="cluster", cov_kwds={"groups": d.loc[y.index, cluster]})


def lincom(m, names):
    """Sum of named coefficients: estimate, se, p."""
    w = np.zeros(len(m.params))
    for n in names:
        w[m.params.index.get_loc(n)] = 1
    est = float(w @ m.params.values)
    se = float(np.sqrt(w @ m.cov_params().values @ w))
    return est, se, float(2 * (1 - stats.norm.cdf(abs(est / se))))


def pct(est):
    return 100 * (np.exp(est) - 1)


def state_time_table(m):
    rows = []
    for t in TBINS:
        for s in ["leading", "trailing"]:
            names = [f"C(state)[T.{s}]"] + ([f"C(tbin)[T.{t}]:C(state)[T.{s}]"] if t != TBINS[0] else [])
            est, se, p = lincom(m, names)
            rows.append({"time": t, "state": s, "pct": pct(est), "lo": pct(est - 1.96 * se),
                         "hi": pct(est + 1.96 * se), "p": p})
    return pd.DataFrame(rows)


def expected_delay(d, extra="C(competition)"):
    """Context-only model of log delay; returns expected seconds (Duan smearing) and the fit."""
    f = f"log_delay ~ {CONTEXT} + C(tbin)" + (f" + {extra}" if extra else "")
    fit = smf.ols(f, data=d).fit()
    return np.exp(fit.fittedvalues) * np.mean(np.exp(fit.resid)), fit
