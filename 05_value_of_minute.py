"""Step 5: robustness against team strength, following Greve, Rudi & Walvekar (2019).

1. Match pre-match betting odds (football-data.co.uk, Pinnacle; Bet365 fallback) to StatsBomb matches.
2. Calibrate per-minute Poisson scoring rates for each team so the model reproduces the
   bookmaker's home/draw/away probabilities (margin removed by normalisation).
3. For every restart, compute the restarting team's expected points (3 win, 1 draw) given the
   score and time remaining, and:
     - value of a minute (VoM): expected points if one minute less remains, minus now;
       split into positive and negative parts as in Greve et al.
     - initial advantage: pre-match expected points of the team minus those of the opponent
     - performance: expected points now minus pre-match expected points
4. Compare models of log restart delay: score-and-time state (ours) vs value-based vs
   semi value-based vs combined, and test whether underdogs slow down when level late.
"""
import difflib
import os
import warnings

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import optimize, stats

from analysis_lib import CONTEXT, DATA, LEAGUES, OUT, fe_ols, lincom, load, pct, prepare

warnings.filterwarnings("ignore")
ODDS = {"EPL_2015_16": ("E0", "2/27"), "LaLiga_2015_16": ("SP1", "11/27"),
        "SerieA_2015_16": ("I1", "12/27"), "Ligue1_2015_16": ("F1", "7/27")}
MATCH_MIN = 94.0        # nominal 90 + typical added time; used for calibration and remaining time
GMAX = 12               # goal grid for the Poisson calculations
CACHE = os.environ.get("XTW_RAW", os.path.expanduser("~/xtw_raw")) + "/statsbomb"

# ---- 1. match odds to StatsBomb matches -------------------------------------------------
def norm(s):
    return (s.lower().replace("fc", "").replace("ac ", "").replace("as ", "").replace("cf", "")
            .replace(".", "").replace("-", " ").strip())


rows = []
for label, (code, cs) in ODDS.items():
    o = pd.read_csv(os.path.join(DATA, "odds", f"{code}_1516.csv"), encoding="latin1").dropna(subset=["HomeTeam"])
    o["date"] = pd.to_datetime(o.Date, dayfirst=True).dt.date
    sb = pd.read_json(os.path.join(CACHE, f"matches_{cs.replace('/', '_')}.json"))
    for m in sb.itertuples():
        date = pd.to_datetime(m.match_date).date()
        cand = o[(pd.to_datetime(o.date) - pd.Timestamp(date)).abs() <= pd.Timedelta(days=1)]
        if cand.empty:
            continue
        h, a = norm(m.home_team["home_team_name"]), norm(m.away_team["away_team_name"])
        sim = cand.apply(lambda r: difflib.SequenceMatcher(None, h, norm(r.HomeTeam)).ratio()
                         + difflib.SequenceMatcher(None, a, norm(r.AwayTeam)).ratio(), axis=1)
        best = cand.loc[sim.idxmax()]
        ph, pd_, pa = [best.get(f"PS{x}") if pd.notna(best.get(f"PS{x}")) else best.get(f"B365{x}") for x in "HDA"]
        rows.append({"match_id": m.match_id, "competition": label, "sim": sim.max(),
                     "goals_ok": int(best.FTHG == m.home_score and best.FTAG == m.away_score),
                     "oh": ph, "od": pd_, "oa": pa,
                     "home_name": m.home_team["home_team_name"], "away_name": m.away_team["away_team_name"]})
mo = pd.DataFrame(rows)
print(f"Odds matched: {len(mo)} matches; final score agrees with odds file in {mo.goals_ok.mean():.1%}")
mo = mo[mo.goals_ok == 1].copy()
inv = 1 / mo[["oh", "od", "oa"]].values
mo[["ph", "pdraw", "pa"]] = inv / inv.sum(axis=1, keepdims=True)

# ---- 2. calibrate Poisson rates ---------------------------------------------------------
G = np.arange(GMAX + 1)


def outcome_probs(mu_h, mu_a):
    ph, pa = stats.poisson.pmf(G, mu_h), stats.poisson.pmf(G, mu_a)
    j = np.outer(ph, pa)
    return np.tril(j, -1).sum(), np.trace(j), np.triu(j, 1).sum()


def calibrate(p):
    f = lambda x: np.array(outcome_probs(*np.exp(x))) - p
    x = optimize.least_squares(f, np.log([1.4, 1.1]), bounds=(np.log(0.05), np.log(6))).x
    return np.exp(x)


mus = np.array([calibrate(r) for r in mo[["ph", "pdraw", "pa"]].values])
mo["rate_h"], mo["rate_a"] = mus[:, 0] / MATCH_MIN, mus[:, 1] / MATCH_MIN   # goals per minute
fit_err = np.abs(np.array([outcome_probs(*mu) for mu in mus]) - mo[["ph", "pdraw", "pa"]].values).max()
print(f"Calibration: max abs error in outcome probabilities {fit_err:.4f}")


# ---- 3. expected points and value of a minute for each restart --------------------------
def expected_points(rate_own, rate_opp, rem, diff):
    """Vectorised expected points for the team, given remaining minutes and goal difference."""
    po = stats.poisson.pmf(G[None, :], (rate_own * rem)[:, None])
    pp = stats.poisson.pmf(G[None, :], (rate_opp * rem)[:, None])
    # distribution of (own future goals - opp future goals)
    k = np.arange(-GMAX, GMAX + 1)
    dist = np.zeros((len(rem), len(k)))
    for i in G:
        dist[:, GMAX + i - G] += po[:, [i]] * pp
    final = diff[:, None] + k[None, :]
    return (dist * np.where(final > 0, 3.0, np.where(final == 0, 1.0, 0.0))).sum(axis=1)


raw = load(LEAGUES)
d = prepare(raw).merge(mo[["match_id", "rate_h", "rate_a", "home_name"]], on="match_id", how="inner")
own = np.where(d.is_home == 1, d.rate_h, d.rate_a)
opp = np.where(d.is_home == 1, d.rate_a, d.rate_h)
rem = np.maximum(0.5, MATCH_MIN - (d.minute + d.second / 60).clip(upper=MATCH_MIN - 0.5)).values
diff = d.score_diff.values.astype(float)
ep_now = expected_points(own, opp, rem, diff)
ep_less = expected_points(own, opp, np.maximum(0.0, rem - 1), diff)
ep_start_own = expected_points(own, opp, np.full(len(d), MATCH_MIN), np.zeros(len(d)))
ep_start_opp = expected_points(opp, own, np.full(len(d), MATCH_MIN), np.zeros(len(d)))
d["vom"] = ep_less - ep_now
d["vom_pos"] = d.vom.clip(lower=0)
d["vom_neg"] = (-d.vom).clip(lower=0)
d["init_adv"] = ep_start_own - ep_start_opp
d["performance"] = ep_now - ep_start_own
d["underdog"] = (d.init_adv < 0).astype(int)
d.to_csv(os.path.join(OUT, "restarts_with_value_of_minute.csv"), index=False)
print(f"Restarts with odds: {len(d)} of {len(prepare(raw))}; value of a minute: mean {d.vom.mean():.4f}, "
      f"sd {d.vom.std():.4f}")

# ---- 4. model comparison ----------------------------------------------------------------
base = f"log_delay ~ {CONTEXT} + C(tbin) + C(competition) + is_home"
models = {
    "Context only": base,
    "Score-and-time state (ours)": base + " + C(tbin) * C(state)",
    "Value-based (Greve et al.)": base + " + vom_pos + vom_neg",
    "Semi value-based (Greve et al.)": base + " + init_adv + performance",
    "State + value-based": base + " + C(tbin) * C(state) + vom_pos + vom_neg",
}
fits, comp = {}, []
for name, f in models.items():
    m = smf.ols(f, d).fit(cov_type="cluster", cov_kwds={"groups": d.match_id})
    fits[name] = m
    comp.append({"model": name, "aic": m.aic, "r2": m.rsquared, "n": int(m.nobs)})
comp = pd.DataFrame(comp)
comp["delta_aic_vs_context"] = comp.aic - comp.aic.iloc[0]
comp.to_csv(os.path.join(OUT, "value_model_comparison.csv"), index=False)
print("\nModel comparison (pooled OLS, log delay; lower AIC is better):")
print(comp.round(4).to_string(index=False))

sd = d.vom.std()
coef_rows = []
for name in ["Value-based (Greve et al.)", "State + value-based"]:
    m = fits[name]
    for v in ["vom_pos", "vom_neg"]:
        coef_rows.append({"model": name, "term": v, "pct_per_sd": pct(m.params[v] * sd),
                          "p": m.pvalues[v]})
m = fits["Semi value-based (Greve et al.)"]
for v in ["init_adv", "performance"]:
    coef_rows.append({"model": "Semi value-based (Greve et al.)", "term": v,
                      "pct_per_sd": pct(m.params[v] * d[v].std()), "p": m.pvalues[v]})
cr = pd.DataFrame(coef_rows)
cr.to_csv(os.path.join(OUT, "value_model_coefficients.csv"), index=False)
print("\nEffect on delay of a one-SD change (log model):")
print(cr.round(4).to_string(index=False))

# Do the state x time effects survive controlling for the value of a minute?
both = fits["State + value-based"]
print("\nState effects at 75-84' after controlling for value of a minute (pooled, clustered):")
for s in ["leading", "trailing"]:
    est, se, p = lincom(both, [f"C(state)[T.{s}]", f"C(tbin)[T.75-84]:C(state)[T.{s}]"])
    print(f"   {s:8s}: {pct(est):+.1f}%  (p={p:.2g})")

# Within the same team and match: does the value of a minute still predict delay?
mfe = fe_ols(d, f"log_delay ~ {CONTEXT} + C(tbin) + vom_pos + vom_neg")
print("\nValue of a minute with team-match fixed effects (per SD):")
for v in ["vom_pos", "vom_neg"]:
    print(f"   {v}: {pct(mfe.params[v] * sd):+.1f}%  (p={mfe.pvalues[v]:.2g})")

# ---- 5. underdogs in level games late: the case score-based states miss -----------------
lv = d[(d.state == "level")].copy()
lv["late"] = (lv.minute >= 75).astype(int)
mu = fe_ols(lv, f"log_delay ~ {CONTEXT} + C(tbin) + underdog + underdog:late", fe="match_id")
est, se, p = lincom(mu, ["underdog:late"])
est0, se0, p0 = lincom(mu, ["underdog"])
print(f"\nLevel games before 75': underdog vs favourite {pct(est0):+.1f}% (p={p0:.2g})")
print(f"Level games after 75': additional underdog vs favourite gap {pct(est):+.1f}% "
      f"[{pct(est - 1.96 * se):+.1f}, {pct(est + 1.96 * se):+.1f}] (p={p:.2g}), "
      f"relative to the same gap earlier in level games (match FE)")
pd.DataFrame([{"underdog_late_level_pct": pct(est), "lo": pct(est - 1.96 * se), "hi": pct(est + 1.96 * se), "p": p}]
             ).to_csv(os.path.join(OUT, "underdog_level_late.csv"), index=False)
