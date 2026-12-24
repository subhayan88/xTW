"""Revision step 10: build the Supplementary Material (markdown) from the revision outputs.
Sections and labels follow the order in which the manuscript first cites them."""
import os
import re

import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RO = os.path.join(HERE, "output", "revision")
OUTMD = os.path.join(HERE, "paper", "revision", "xTW_supplementary_R1.md")
r = lambda f: pd.read_csv(os.path.join(RO, f))  # noqa: E731
COMP = {"EPL_2015_16": "Premier League 2015/16", "LaLiga_2015_16": "La Liga 2015/16", "SerieA_2015_16": "Serie A 2015/16",
        "Ligue1_2015_16": "Ligue 1 2015/16", "WY_EPL_2017_18": "Premier League 2017/18", "WY_LaLiga_2017_18": "La Liga 2017/18",
        "WY_SerieA_2017_18": "Serie A 2017/18", "WY_Ligue1_2017_18": "Ligue 1 2017/18", "WY_Bundesliga_2017_18": "Bundesliga 2017/18"}


def fmt_p(v):
    return "< 0.001" if v < 0.001 else f"{v:.3f}"


def table(df, floatfmt="{:.3f}", pcols=("p", "p_holm")):
    df = df.copy()
    for c in df.columns:
        if c in pcols and df[c].dtype.kind == "f":
            df[c] = df[c].map(lambda v: "" if pd.isna(v) else fmt_p(v))
        elif df[c].dtype.kind == "f":
            df[c] = df[c].map(lambda v: "" if pd.isna(v) else (f"{v:,.0f}" if float(v).is_integer() and abs(v) > 99 else floatfmt.format(v)))
    head = "| " + " | ".join(map(str, df.columns)) + " |\n|" + "---|" * len(df.columns) + "\n"
    body = "".join("| " + " | ".join(re.sub(r"\(p=0\)", "(p < 0.001)", str(v)).replace("|", "/") for v in row) + " |\n" for row in df.values)
    return head + body


def pretty(t):
    m = re.match(r"C\(ctx\)\[T\.(.+) \| (.+)\]$", t)
    if m:
        b = re.findall(r"[-\d.]+", m.group(2))
        z = f"x {max(0, float(b[0])):.0f}-{min(120, float(b[1])):.0f} m" if len(b) == 2 else "other zones"
        return f"{m.group(1)}, {z}"
    for pre, lab in [("C(prev_event)[T.", "Previous event: "), ("C(tbin)[T.", "Time: "), ("C(competition)[T.", "Competition: ")]:
        if t.startswith(pre):
            v = t[len(pre):-1]
            return lab + COMP.get(v, v)
    return {"wide": "Within 18 m of a touchline", "foul_before": "Foul before stoppage", "offside_before": "Offside before stoppage"}.get(t, t)


L = ["# Supplementary Material", "",
     "Expected time-wasting (xTW): an open-data measure of excess restart delay in elite football", ""]

L += ["## S1. Comparison with published restart durations", "",
      "**Table S1.** Mean restart durations (s), excluding stoppages with substitutions: this study (StatsBomb, 2015/16 Premier League) "
      "and Morgulev and Galily (2014/15 Premier League, different provider).", "",
      "| Restart | This study | Morgulev and Galily |\n|---|---|---|\n| Goal kicks | 27.0 | 26.9 |\n| Throw-ins | 14.5 | 14.8 |\n"
      "| Free kicks after offside | 23.7 | 22.8 |\n| Other free kicks | 30.6 | 28.1 |\n| Corners | 27.8 | 23.8 |\n| All restarts | 21.9 | 21.3 |", ""]

c = r("benchmark_coefficients.csv").rename(columns={"Unnamed: 0": "Term", "coef": "Coefficient", "se": "SE"})
c["Term"] = c.Term.map(pretty)
L += ["## S2. Expected-delay benchmark", "",
      "Dependent variable: log restart delay (s). OLS, n = 141,237, R² = 0.385, 38 parameters. Predictions are converted to seconds "
      "with Duan's smearing factor (1.136). Restart-type × pitch-zone cells use 20 m bands along the pitch (StatsBomb 120 × 80 "
      "coordinates); cells and previous-event categories with fewer than 200 restarts are pooled. Reference categories (in the "
      "intercept): corner taken from x 100-120 m; previous event 'Ball Recovery'; first half; Premier League.", "",
      "**Table S2.** Benchmark coefficients.", "", table(c[["Term", "Coefficient", "SE", "p"]]), ""]

cp = r("cross_provider_summary.csv").rename(columns={"Unnamed: 0": "Statistic", "0": "Value"})
cb = r("cross_provider_by_type.csv").rename(columns={"restart": "Restart", "n": "Pairs", "r": "Pearson r", "bias": "Mean difference (s)", "median_abs": "Median absolute difference (s)"})
ce = r("cross_provider_effects.csv").rename(columns={"provider": "Timing", "state": "State", "late_effect_pct": "Effect after 75' (%)", "lo": "Lower", "hi": "Upper"})
L += ["## S3. Cross-provider agreement (2018 World Cup)", "",
      "Each StatsBomb restart was paired with the Wyscout restart of the same type in the same match and half whose clock time was closest "
      "(within 10 s). Wyscout records event start times only, so its delays include the duration of the last action.", "",
      "**Fig. S1.** StatsBomb against Wyscout restart delays (left) and Bland-Altman plot (right; solid line: mean difference; dashed: 95% limits of agreement).", "",
      "**Table S3a.** Agreement statistics.", "", table(cp), "",
      "**Table S3b.** Agreement by restart type.", "", table(cb), "",
      "**Table S3c.** Leading and trailing effects after 75 minutes estimated with each provider's delays on the same paired restarts "
      "(team-within-match fixed effects; 95% CI).", "", table(ce, "{:.1f}"), ""]

p = r("benchmark_oos_performance.csv").rename(columns={"model": "Model", "r2_log": "R² (log)", "rmse_log": "RMSE (log)", "rmse_s": "RMSE (s)", "mae_s": "MAE (s)", "median_ae_s": "Median AE (s)", "mean_bias_s": "Mean bias (s)"})
s = r("benchmark_stability.csv").rename(columns={"Unnamed: 0": "Statistic", "0": "Value"})
s["Statistic"] = s.Statistic.map({"spearman_oos_vs_gb": "Team xTW per restart: OLS vs gradient boosting (Spearman)",
                                  "spearman_oos_vs_leave_one_league_out": "Team xTW per restart: full vs leave-one-league-out benchmark (Spearman)",
                                  "split_half_r": "Split-half (odd vs even matches) correlation of team xTW per restart",
                                  "spearman_brown": "Split-half reliability, Spearman-Brown corrected"})
cal = r("benchmark_calibration.csv").rename(columns={"dec": "Decile", "pred_mean": "Mean expected (s)", "obs_mean": "Mean observed (s)", "n": "Restarts"})
cal["Decile"] = cal.Decile + 1
L += ["## S4. Out-of-sample performance, calibration and stability of the benchmark", "",
      "Ten-fold cross-validation with whole matches held out. Errors in seconds use the smearing back-transformation.", "",
      "**Table S4a.** Out-of-sample performance.", "", table(p), "",
      "**Table S4b.** Calibration by decile of the out-of-sample expected delay.", "", table(cal, "{:.1f}"), "",
      "**Fig. S2.** Calibration: mean observed against mean out-of-sample expected delay by decile.", "",
      "**Table S4c.** Stability of team-level xTW.", "", table(s), ""]

h = r("state_time_holm.csv")[["time", "state", "pct", "lo", "hi", "p", "p_holm"]].rename(
    columns={"time": "Time", "state": "State", "pct": "Effect (%)", "lo": "Lower", "hi": "Upper", "p_holm": "Holm-adjusted p"})
L += ["## S5. Main estimates with Holm-adjusted p-values", "",
      "**Table S5.** Restart delay relative to a level score, team-within-match fixed effects; the twelve estimates form the primary family of tests.", "",
      table(h.rename(columns={"Holm-adjusted p": "p_holm"}), "{:.1f}").replace("p_holm", "Holm-adjusted p"), ""]

co = r("vom_correlations.csv").rename(columns={"Unnamed: 0": "Variable"})
mc = r("model_comparison_same_fe.csv").rename(columns={"model": "Model", "aic_fe": "AIC", "within_r2": "Within R²", "delta_aic": "ΔAIC vs context"})
L += ["## S6. Value of a minute", "",
      "Variables: vom = value of a minute; vom_pos, vom_neg = its positive and negative parts; leading, trailing = score-state indicators; "
      "mins = match minute; score_diff = goal difference; performance and init_adv = semi value-based variables.", "",
      "**Table S6a.** Correlations among the value-of-a-minute variables, score state and match time.", "", table(co), "",
      "**Table S6b.** Model comparison on the same sample with team-within-match fixed effects.", "", table(mc[["Model", "AIC", "ΔAIC vs context", "Within R²", "n"]], "{:.3f}"), ""]

at = r("added_time_sensitivity.csv")[["half", "spec", "term", "coef", "lo", "hi", "p", "n", "r2"]].rename(
    columns={"half": "Half", "spec": "Specification", "term": "Delay measure", "coef": "Coefficient", "lo": "Lower", "hi": "Upper", "r2": "R²"})
at["Specification"] = at.Specification.str.replace("Main (as submitted, whole-half counts)", "Main (whole-half counts)", regex=False)
at["Delay measure"] = at["Delay measure"].map({"excess_min": "Excess restart delay (min)", "gross_min": "Gross restart time (min)"})
L += ["## S7. Added time: sensitivity", "",
      "Dependent variable: added time played in the half (min). Robust standard errors. 'Counts split' separates goals, substitutions, cards, "
      "injuries and fouls before 45:00 from those during added time. 'No events in added time' keeps halves with no goal, substitution, "
      "card or injury after 45:00.", "", "**Table S7.** Association between added time played and restart delay (95% CI).", "", table(at), ""]

ex = r("exclusion_counts.csv").rename(columns={"Unnamed: 0": "Category", "0": "Restarts"})
es = r("exclusion_sensitivity.csv").rename(columns={"spec": "Specification", "leading_75_84": "Leading, 75-84 min", "trailing_75_84": "Trailing, 75-84 min"})
L += ["## S8. Exclusions", "", "**Table S8a.** Excluded restarts by category (league sample; gap categories overlap).", "",
      table(ex), "", "**Table S8b.** Effects at 75-84 minutes with each excluded category added back (95% CI).", "", table(es), ""]

ci = r("context_interactions.csv").rename(columns={"moderator": "Moderator", "state": "State", "extra_late_effect": "Additional late effect (95% CI)"})
ci["Moderator"] = ci.Moderator.map({"home": "Home team", "strong": "Above-median pre-match strength", "run_in": "Last quarter of season"})
ns = r("numerical_state.csv").rename(columns={"spec": "Specification", "leading": "Leading, 75-84 min", "trailing": "Trailing, 75-84 min",
                                              "man_more": "One player more", "man_fewer": "One player fewer"})
L += ["## S9. Additional context", "",
      "Home advantage, pre-match strength and match importance are constant within a team and match and are absorbed by the fixed effects; "
      "Table S9a reports whether they change the late-game score-state effects (interaction with an indicator for minute ≥ 75).", "",
      "**Table S9a.** Interactions of the late score-state effects with context.", "", table(ci), "",
      "**Table S9b.** Numerical state after red cards and second yellows.", "", table(ns.fillna("")), ""]

rep = r("wyscout_replication.csv")
rep["cell"] = rep.pct.round(1).astype(str) + " [" + rep.lo.round(1).astype(str) + ", " + rep.hi.round(1).astype(str) + "]"
rep["sample"] = rep["sample"].map(lambda v: COMP.get(v, v))
pv = rep.pivot_table(index=["state", "time"], columns="sample", values="cell", aggfunc="first").reset_index().rename(columns={"state": "State", "time": "Time"})
L += ["## S10. Replication on Wyscout 2017/18", "",
      "Score-state × time model with team-within-match fixed effects (1,826 matches, 181,800 restarts). Wyscout logs no substitutions "
      "or injuries, so stoppage gaps are kept; the comparable StatsBomb column also keeps them, without indicators.", "",
      "**Table S10.** Restart delay relative to a level score (%, 95% CI).", "", table(pv), ""]

ac = r("additional_cis.csv").rename(columns={"group": "Analysis", "estimate": "Estimate", "value": "Value", "lo": "Lower", "hi": "Upper", "unit": "Unit"})
L += ["## S11. Confidence intervals for further estimates", "",
      "**Table S11.** 95% confidence intervals for estimates reported in Sections 4.2, 4.3 and 4.6 and Table 5.", "", table(ac, "{:.1f}"), ""]

tc = r("tournament_changes_ci.csv").rename(columns={"pair": "Tournament", "state": "State", "before_pct": "Before (%)", "after_pct": "After (%)",
                                                    "change_ratio_pct": "Ratio (%)", "change_lo": "Lower", "change_hi": "Upper"})
ta = r("tournament_added_time_ci.csv").rename(columns={"pair": "Comparison", "half": "Half", "before": "Before (min)", "after": "After (min)",
                                                       "diff": "Difference", "lo": "Lower", "hi": "Upper"})
L += ["## S12. Tournaments before and after the 2022 guidance", "",
      "**Table S12a.** Late score-state effects (after 75 minutes, relative to a level score) before and after the guidance; the change is "
      "the ratio of the post- to pre-guidance relative delay (95% CI).", "", table(tc, "{:.1f}"), "",
      "**Table S12b.** Added time played (min) before and after (95% CI).", "", table(ta, "{:.2f}"), ""]

os.makedirs(os.path.dirname(OUTMD), exist_ok=True)
open(OUTMD, "w").write("\n".join(L))
print("written", OUTMD)
