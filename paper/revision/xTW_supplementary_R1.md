# Supplementary Material

Expected time-wasting (xTW): an open-data measure of excess restart delay in elite football

## S1. Comparison with published restart durations

**Table S1.** Mean restart durations (s), excluding stoppages with substitutions: this study (StatsBomb, 2015/16 Premier League) and Morgulev and Galily (2014/15 Premier League, different provider).

| Restart | This study | Morgulev and Galily |
|---|---|---|
| Goal kicks | 27.0 | 26.9 |
| Throw-ins | 14.5 | 14.8 |
| Free kicks after offside | 23.7 | 22.8 |
| Other free kicks | 30.6 | 28.1 |
| Corners | 27.8 | 23.8 |
| All restarts | 21.9 | 21.3 |

## S2. Expected-delay benchmark

Dependent variable: log restart delay (s). OLS, n = 141,237, R² = 0.385, 38 parameters. Predictions are converted to seconds with Duan's smearing factor (1.136). Restart-type × pitch-zone cells use 20 m bands along the pitch (StatsBomb 120 × 80 coordinates); cells and previous-event categories with fewer than 200 restarts are pooled. Reference categories (in the intercept): corner taken from x 100-120 m; previous event 'Ball Recovery'; first half; Premier League.

**Table S2.** Benchmark coefficients.

| Term | Coefficient | SE | p |
|---|---|---|---|
| Intercept | 3.413 | 0.015 | < 0.001 |
| Free Kick, x 0-20 m | -0.538 | 0.029 | < 0.001 |
| Free Kick, x 100-120 m | 0.187 | 0.032 | < 0.001 |
| Free Kick, x 20-40 m | -0.815 | 0.028 | < 0.001 |
| Free Kick, x 40-60 m | -1.045 | 0.028 | < 0.001 |
| Free Kick, x 60-80 m | -0.871 | 0.029 | < 0.001 |
| Free Kick, x 80-100 m | -0.037 | 0.029 | 0.202 |
| Goal Kick, x 0-20 m | -0.151 | 0.008 | < 0.001 |
| Throw-in, x 0-20 m | -0.523 | 0.010 | < 0.001 |
| Throw-in, x 100-120 m | -0.786 | 0.007 | < 0.001 |
| Throw-in, x 20-40 m | -0.713 | 0.007 | < 0.001 |
| Throw-in, x 40-60 m | -0.866 | 0.007 | < 0.001 |
| Throw-in, x 60-80 m | -0.918 | 0.007 | < 0.001 |
| Throw-in, x 80-100 m | -0.941 | 0.007 | < 0.001 |
| Previous event: Block | -0.021 | 0.014 | 0.140 |
| Previous event: Carry | -0.202 | 0.016 | < 0.001 |
| Previous event: Clearance | 0.028 | 0.014 | 0.049 |
| Previous event: Dribble | 0.005 | 0.032 | 0.871 |
| Previous event: Duel | -0.021 | 0.014 | 0.134 |
| Previous event: Goal Keeper | 0.023 | 0.014 | 0.109 |
| Previous event: Interception | -0.026 | 0.015 | 0.083 |
| Previous event: Miscontrol | -0.058 | 0.015 | < 0.001 |
| Previous event: Offside | -0.011 | 0.030 | 0.702 |
| Previous event: Other | 0.071 | 0.039 | 0.064 |
| Previous event: Pass | -0.159 | 0.014 | < 0.001 |
| Previous event: Pressure | -0.178 | 0.015 | < 0.001 |
| Previous event: Shield | -0.152 | 0.018 | < 0.001 |
| Time: 45-59 | -0.066 | 0.004 | < 0.001 |
| Time: 60-74 | -0.061 | 0.004 | < 0.001 |
| Time: 75-84 | -0.078 | 0.005 | < 0.001 |
| Time: 85-89 | -0.079 | 0.007 | < 0.001 |
| Time: 90+ | -0.082 | 0.007 | < 0.001 |
| Competition: La Liga 2015/16 | -0.106 | 0.004 | < 0.001 |
| Competition: Ligue 1 2015/16 | -0.151 | 0.004 | < 0.001 |
| Competition: Serie A 2015/16 | -0.170 | 0.004 | < 0.001 |
| Within 18 m of a touchline | -0.045 | 0.006 | < 0.001 |
| Foul before stoppage | 0.604 | 0.027 | < 0.001 |
| Offside before stoppage | 0.526 | 0.028 | < 0.001 |


## S3. Cross-provider agreement (2018 World Cup)

Each StatsBomb restart was paired with the Wyscout restart of the same type in the same match and half whose clock time was closest (within 10 s). Wyscout records event start times only, so its delays include the duration of the last action.

**Fig. S1.** StatsBomb against Wyscout restart delays (left) and Bland-Altman plot (right; solid line: mean difference; dashed: 95% limits of agreement).

**Table S3a.** Agreement statistics.

| Statistic | Value |
|---|---|
| statsbomb restarts | 4,651 |
| matches | 64.000 |
| paired | 4,610 |
| share paired | 0.991 |
| pearson r | 0.984 |
| spearman r | 0.979 |
| r (log) | 0.970 |
| bias SB-WY (s) | -0.373 |
| sd diff (s) | 3.564 |
| LoA lower (s) | -7.358 |
| LoA upper (s) | 6.613 |
| median abs diff (s) | 0.899 |
| share within 2 s | 0.797 |
| score state agrees | 0.999 |


**Table S3b.** Agreement by restart type.

| Restart | Pairs | Pearson r | Mean difference (s) | Median absolute difference (s) |
|---|---|---|---|---|
| Corner | 561 | 0.984 | 0.631 | 0.803 |
| Free Kick | 1,246 | 0.989 | 0.048 | 0.748 |
| Goal Kick | 677 | 0.994 | -1.401 | 1.411 |
| Throw-in | 2,126 | 0.958 | -0.556 | 0.915 |


**Table S3c.** Leading and trailing effects after 75 minutes estimated with each provider's delays on the same paired restarts (team-within-match fixed effects; 95% CI).

| Timing | State | Effect after 75' (%) | Lower | Upper | n |
|---|---|---|---|---|---|
| StatsBomb | leading | 30.7 | 14.8 | 48.8 | 4225 |
| StatsBomb | trailing | -32.7 | -40.6 | -23.7 | 4225 |
| Wyscout | leading | 23.9 | 9.8 | 39.8 | 4225 |
| Wyscout | trailing | -30.3 | -38.2 | -21.4 | 4225 |


## S4. Out-of-sample performance, calibration and stability of the benchmark

Ten-fold cross-validation with whole matches held out. Errors in seconds use the smearing back-transformation.

**Table S4a.** Out-of-sample performance.

| Model | R² (log) | RMSE (log) | RMSE (s) | MAE (s) | Median AE (s) | Mean bias (s) |
|---|---|---|---|---|---|---|
| OLS in-sample | 0.385 |  |  |  |  |  |
| OLS out-of-sample (10-fold by match) | 0.384 | 0.534 | 8.819 | 6.404 | 4.979 | -0.249 |
| Null (overall mean) | -0.000 | 0.680 | 11.821 | 9.086 | 8.017 | 0.000 |
| Gradient boosting out-of-sample (adds raw x,y) | 0.404 | 0.525 | 8.373 | 6.142 | 4.828 | -0.232 |


**Table S4b.** Calibration by decile of the out-of-sample expected delay.

| Decile | Mean expected (s) | Mean observed (s) | Restarts |
|---|---|---|---|
| 1 | 9.8 | 10.1 | 14135 |
| 2 | 10.9 | 11.1 | 14124 |
| 3 | 11.8 | 12.0 | 14115 |
| 4 | 12.9 | 13.0 | 14125 |
| 5 | 14.8 | 15.2 | 14122 |
| 6 | 17.8 | 18.7 | 14123 |
| 7 | 21.3 | 21.5 | 14122 |
| 8 | 24.9 | 23.6 | 14146 |
| 9 | 27.5 | 26.2 | 14118 |
| 10 | 36.9 | 34.6 | 14107 |


**Fig. S2.** Calibration: mean observed against mean out-of-sample expected delay by decile.

**Table S4c.** Stability of team-level xTW.

| Statistic | Value |
|---|---|
| Team xTW per restart: OLS vs gradient boosting (Spearman) | 0.976 |
| Team xTW per restart: full vs leave-one-league-out benchmark (Spearman) | 0.997 |
| Split-half (odd vs even matches) correlation of team xTW per restart | 0.835 |
| Split-half reliability, Spearman-Brown corrected | 0.910 |


## S5. Main estimates with Holm-adjusted p-values

**Table S5.** Restart delay relative to a level score, team-within-match fixed effects; the twelve estimates form the primary family of tests.

| Time | State | Effect (%) | Lower | Upper | p | Holm-adjusted p |
|---|---|---|---|---|---|---|
| 1st half | leading | 20.6 | 19.0 | 22.3 | < 0.001 | < 0.001 |
| 1st half | trailing | -14.0 | -15.1 | -12.9 | < 0.001 | < 0.001 |
| 45-59 | leading | 24.2 | 22.0 | 26.5 | < 0.001 | < 0.001 |
| 45-59 | trailing | -17.4 | -18.9 | -15.8 | < 0.001 | < 0.001 |
| 60-74 | leading | 34.4 | 31.8 | 37.1 | < 0.001 | < 0.001 |
| 60-74 | trailing | -20.3 | -21.9 | -18.7 | < 0.001 | < 0.001 |
| 75-84 | leading | 35.6 | 32.5 | 38.9 | < 0.001 | < 0.001 |
| 75-84 | trailing | -25.2 | -27.1 | -23.3 | < 0.001 | < 0.001 |
| 85-89 | leading | 41.8 | 37.3 | 46.5 | < 0.001 | < 0.001 |
| 85-89 | trailing | -24.4 | -26.9 | -21.9 | < 0.001 | < 0.001 |
| 90+ | leading | 38.1 | 33.4 | 43.0 | < 0.001 | < 0.001 |
| 90+ | trailing | -32.2 | -34.5 | -29.9 | < 0.001 | < 0.001 |


## S6. Value of a minute

Variables: vom = value of a minute; vom_pos, vom_neg = its positive and negative parts; leading, trailing = score-state indicators; mins = match minute; score_diff = goal difference; performance and init_adv = semi value-based variables.

**Table S6a.** Correlations among the value-of-a-minute variables, score state and match time.

| Variable | vom | vom_pos | vom_neg | leading | trailing | mins | leading_x_mins | trailing_x_mins | score_diff | performance | init_adv |
|---|---|---|---|---|---|---|---|---|---|---|---|
| vom | 1.000 | 0.795 | -0.827 | 0.606 | -0.308 | -0.029 | 0.612 | -0.295 | 0.377 | 0.742 | -0.387 |
| vom_pos | 0.795 | 1.000 | -0.316 | 0.608 | -0.263 | 0.209 | 0.659 | -0.236 | 0.366 | 0.637 | -0.185 |
| vom_neg | -0.827 | -0.316 | 1.000 | -0.384 | 0.238 | 0.238 | -0.347 | 0.243 | -0.249 | -0.570 | 0.434 |
| leading | 0.606 | 0.608 | -0.384 | 1.000 | -0.322 | 0.217 | 0.900 | -0.289 | 0.711 | 0.773 | 0.231 |
| trailing | -0.308 | -0.263 | 0.238 | -0.322 | 1.000 | 0.248 | -0.290 | 0.897 | -0.729 | -0.687 | -0.240 |
| mins | -0.029 | 0.209 | 0.238 | 0.217 | 0.248 | 1.000 | 0.375 | 0.419 | -0.028 | -0.036 | -0.008 |
| leading_x_mins | 0.612 | 0.659 | -0.347 | 0.900 | -0.290 | 0.375 | 1.000 | -0.260 | 0.677 | 0.746 | 0.215 |
| trailing_x_mins | -0.295 | -0.236 | 0.243 | -0.289 | 0.897 | 0.419 | -0.260 | 1.000 | -0.693 | -0.657 | -0.224 |
| score_diff | 0.377 | 0.366 | -0.249 | 0.711 | -0.729 | -0.028 | 0.677 | -0.693 | 1.000 | 0.808 | 0.322 |
| performance | 0.742 | 0.637 | -0.570 | 0.773 | -0.687 | -0.036 | 0.746 | -0.657 | 0.808 | 1.000 | -0.035 |
| init_adv | -0.387 | -0.185 | 0.434 | 0.231 | -0.240 | -0.008 | 0.215 | -0.224 | 0.322 | -0.035 | 1.000 |


**Table S6b.** Model comparison on the same sample with team-within-match fixed effects.

| Model | AIC | ΔAIC vs context | Within R² | n |
|---|---|---|---|---|
| Context only | 211499.090 | 0.000 | 0.402 | 141237 |
| Score state x time | 204467.272 | -7031.817 | 0.431 | 141237 |
| Value of a minute (positive and negative parts) | 206903.737 | -4595.353 | 0.421 | 141237 |
| Initial advantage + performance | 205105.954 | -6393.136 | 0.428 | 141237 |
| Score state x time + value of a minute | 204186.638 | -7312.452 | 0.432 | 141237 |


## S7. Added time: sensitivity

Dependent variable: added time played in the half (min). Robust standard errors. 'Counts split' separates goals, substitutions, cards, injuries and fouls before 45:00 from those during added time. 'No events in added time' keeps halves with no goal, substitution, card or injury after 45:00.

**Table S7.** Association between added time played and restart delay (95% CI).

| Half | Specification | Delay measure | Coefficient | Lower | Upper | p | n | R² |
|---|---|---|---|---|---|---|---|---|
| 1 | Main (whole-half counts) | Excess restart delay (min) | 0.034 | 0.004 | 0.064 | 0.027 | 1515 | 0.511 |
| 1 | Counts split: before vs during added time | Excess restart delay (min) | 0.027 | -0.004 | 0.058 | 0.089 | 1515 | 0.476 |
| 1 | + red cards | Excess restart delay (min) | 0.028 | -0.003 | 0.059 | 0.076 | 1515 | 0.481 |
| 1 | + close score at half end | Excess restart delay (min) | 0.027 | -0.004 | 0.058 | 0.087 | 1515 | 0.476 |
| 1 | + events during added time | Excess restart delay (min) | 0.033 | 0.005 | 0.061 | 0.019 | 1515 | 0.569 |
| 1 | All controls | Excess restart delay (min) | 0.035 | 0.007 | 0.063 | 0.014 | 1515 | 0.574 |
| 1 | Gross restart time instead of excess | Gross restart time (min) | 0.039 | 0.020 | 0.057 | < 0.001 | 1515 | 0.480 |
| 1 | Expected and excess separately | Excess restart delay (min) | 0.037 | 0.005 | 0.068 | 0.022 | 1515 | 0.480 |
| 1 | Halves with no events in added time | Excess restart delay (min) | 0.017 | -0.011 | 0.045 | 0.224 | 1320 | 0.511 |
| 2 | Main (whole-half counts) | Excess restart delay (min) | 0.091 | 0.049 | 0.134 | < 0.001 | 1517 | 0.302 |
| 2 | Counts split: before vs during added time | Excess restart delay (min) | 0.083 | 0.039 | 0.128 | < 0.001 | 1517 | 0.236 |
| 2 | + red cards | Excess restart delay (min) | 0.083 | 0.039 | 0.128 | < 0.001 | 1517 | 0.238 |
| 2 | + close score at half end | Excess restart delay (min) | 0.049 | 0.007 | 0.092 | 0.024 | 1517 | 0.316 |
| 2 | + events during added time | Excess restart delay (min) | 0.081 | 0.041 | 0.121 | < 0.001 | 1517 | 0.377 |
| 2 | All controls | Excess restart delay (min) | 0.054 | 0.015 | 0.092 | 0.006 | 1517 | 0.434 |
| 2 | Gross restart time instead of excess | Gross restart time (min) | 0.126 | 0.101 | 0.151 | < 0.001 | 1517 | 0.280 |
| 2 | Expected and excess separately | Excess restart delay (min) | 0.125 | 0.080 | 0.169 | < 0.001 | 1517 | 0.280 |
| 2 | Halves with no events in added time | Excess restart delay (min) | 0.075 | 0.017 | 0.133 | 0.011 | 787 | 0.238 |


## S8. Exclusions

**Table S8a.** Excluded restarts by category (league sample; gap categories overlap).

| Category | Restarts |
|---|---|
| non-positive delay | 93 |
| delay > 180 s | 60 |
| delay > 180 s, of which with a stoppage flag | 60 |
| gap contains substitution | 6593 |
| gap contains injury stoppage | 2909 |
| gap contains card | 6172 |
| gap contains tactical shift / dropped ball / player off-on | 4096 |
| gap contains any of these (excluded) | 16042 |


**Table S8b.** Effects at 75-84 minutes with each excluded category added back (95% CI).

| Specification | n | Leading, 75-84 min | Trailing, 75-84 min |
|---|---|---|---|
| Main (all stoppage gaps excluded) | 141237 | +35.6% [+32.5, +38.9] | -25.2% [-27.1, -23.3] |
| Gaps with substitutions added back | 145780 | +32.7% [+29.8, +35.8] | -23.9% [-25.7, -22.1] |
| Gaps with injury stoppages added back | 142600 | +35.2% [+32.0, +38.4] | -24.9% [-26.8, -23.0] |
| Gaps with cards added back | 146428 | +34.0% [+31.0, +37.1] | -24.9% [-26.7, -23.0] |
| Gaps with other stoppages added back | 142886 | +35.7% [+32.5, +38.9] | -25.2% [-27.0, -23.3] |
| All gaps kept, with stoppage dummies | 157279 | +30.5% [+27.7, +33.3] | -23.0% [-24.7, -21.2] |


## S9. Additional context

Home advantage, pre-match strength and match importance are constant within a team and match and are absorbed by the fixed effects; Table S9a reports whether they change the late-game score-state effects (interaction with an indicator for minute ≥ 75).

**Table S9a.** Interactions of the late score-state effects with context.

| Moderator | State | Additional late effect (95% CI) | p |
|---|---|---|---|
| Home team | leading | +2.6% [-0.1, +5.2] | 0.055 |
| Home team | trailing | -1.0% [-3.7, +1.8] | 0.472 |
| Above-median pre-match strength | leading | +1.8% [-0.8, +4.4] | 0.175 |
| Above-median pre-match strength | trailing | +0.4% [-2.5, +3.3] | 0.798 |
| Last quarter of season | leading | +2.3% [-0.7, +5.3] | 0.141 |
| Last quarter of season | trailing | +0.5% [-2.5, +3.7] | 0.745 |


**Table S9b.** Numerical state after red cards and second yellows.

| Specification | n | Leading, 75-84 min | Trailing, 75-84 min | One player more | One player fewer |
|---|---|---|---|---|---|
| Main | 141237 | +35.6% [+32.5, +38.9] | -25.2% [-27.1, -23.3] |  |  |
| + numerical state | 141237 | +36.6% [+33.4, +39.9] | -25.6% [-27.5, -23.8] | -16.9% (p < 0.001) | +11.2% (p < 0.001) |
| Equal numbers only | 132467 | +36.8% [+33.3, +40.3] | -25.1% [-27.1, -23.1] |  |  |


## S10. Replication on Wyscout 2017/18

Score-state × time model with team-within-match fixed effects (1,826 matches, 181,800 restarts). Wyscout logs no substitutions or injuries, so stoppage gaps are kept; the comparable StatsBomb column also keeps them, without indicators.

**Table S10.** Restart delay relative to a level score (%, 95% CI).

| State | Time | Bundesliga 2017/18 | La Liga 2017/18 | Ligue 1 2017/18 | Premier League 2017/18 | Serie A 2017/18 | StatsBomb 2015/16, all gaps kept | Wyscout 2017/18, five leagues |
|---|---|---|---|---|---|---|---|---|
| leading | 1st half | 19.1 [15.9, 22.4] | 21.6 [18.4, 24.9] | 21.4 [18.0, 25.0] | 18.0 [15.2, 21.0] | 21.4 [18.3, 24.6] | 22.0 [20.2, 23.8] | 20.3 [18.9, 21.8] |
| leading | 45-59 | 18.2 [13.6, 23.0] | 20.7 [16.5, 25.2] | 27.5 [22.5, 32.7] | 18.6 [14.4, 22.9] | 23.2 [18.6, 28.0] | 25.5 [23.1, 27.9] | 21.7 [19.7, 23.9] |
| leading | 60-74 | 23.5 [18.1, 29.1] | 26.9 [21.7, 32.3] | 29.3 [24.2, 34.5] | 24.4 [19.7, 29.3] | 33.5 [28.3, 38.9] | 33.4 [30.6, 36.3] | 27.5 [25.2, 29.8] |
| leading | 75-84 | 22.5 [16.3, 29.1] | 36.2 [29.6, 43.1] | 35.3 [28.6, 42.4] | 30.8 [24.8, 37.1] | 31.6 [25.0, 38.6] | 34.6 [31.2, 38.1] | 31.5 [28.6, 34.5] |
| leading | 85-89 | 29.1 [19.7, 39.2] | 39.4 [30.5, 49.1] | 35.3 [26.8, 44.2] | 35.8 [27.8, 44.4] | 27.0 [18.5, 36.2] | 38.4 [33.9, 43.1] | 33.5 [29.6, 37.6] |
| leading | 90+ | 29.0 [18.0, 41.0] | 33.0 [22.8, 44.0] | 34.2 [24.2, 44.9] | 24.6 [16.5, 33.2] | 26.6 [18.5, 35.2] | 34.5 [29.7, 39.5] | 28.9 [24.7, 33.3] |
| trailing | 1st half | -9.1 [-11.7, -6.5] | -13.8 [-16.3, -11.3] | -15.0 [-17.4, -12.7] | -7.6 [-10.0, -5.0] | -15.5 [-17.8, -13.2] | -12.0 [-13.3, -10.7] | -12.4 [-13.5, -11.3] |
| trailing | 45-59 | -14.5 [-17.8, -10.9] | -14.4 [-17.5, -11.2] | -13.2 [-16.4, -9.9] | -14.4 [-17.5, -11.1] | -16.3 [-19.6, -13.0] | -15.3 [-17.0, -13.6] | -14.4 [-15.9, -12.9] |
| trailing | 60-74 | -21.8 [-25.3, -18.1] | -20.4 [-23.7, -17.1] | -19.1 [-22.5, -15.7] | -18.5 [-21.7, -15.2] | -18.3 [-21.7, -14.8] | -18.6 [-20.4, -16.7] | -19.5 [-21.0, -17.9] |
| trailing | 75-84 | -27.0 [-31.0, -22.8] | -23.2 [-27.0, -19.2] | -22.9 [-27.1, -18.5] | -20.2 [-24.1, -16.1] | -21.3 [-25.4, -16.9] | -24.7 [-26.7, -22.6] | -22.8 [-24.7, -21.0] |
| trailing | 85-89 | -26.0 [-31.6, -20.0] | -29.8 [-34.3, -25.0] | -27.1 [-31.6, -22.3] | -24.6 [-29.1, -19.8] | -25.8 [-31.1, -20.2] | -25.1 [-27.7, -22.5] | -26.6 [-28.8, -24.3] |
| trailing | 90+ | -30.0 [-36.1, -23.4] | -27.9 [-33.4, -22.0] | -31.1 [-36.2, -25.7] | -30.9 [-35.3, -26.2] | -30.0 [-34.7, -25.0] | -32.9 [-35.4, -30.4] | -29.9 [-32.2, -27.5] |


## S11. Confidence intervals for further estimates

**Table S11.** 95% confidence intervals for estimates reported in Sections 4.2, 4.3 and 4.6 and Table 5.

| Analysis | Estimate | Value | Lower | Upper | p | Unit |
|---|---|---|---|---|---|---|
| Linear trend per 10 min vs level | leading | 2.3 | 2.0 | 2.6 | < 0.001 | % |
| Linear trend per 10 min vs level | trailing | -3.1 | -3.4 | -2.8 | < 0.001 | % |
| After 75', by margin (match FE) | leading by 1 | 46.2 | 40.6 | 52.1 | < 0.001 | % |
| After 75', by margin (match FE) | leading by 2+ | 26.8 | 19.5 | 34.5 | < 0.001 | % |
| After 75', by margin (match FE) | trailing by 1 | -21.8 | -24.9 | -18.6 | < 0.001 | % |
| After 75', by margin (match FE) | trailing by 2+ | -16.8 | -21.4 | -11.8 | < 0.001 | % |
| Table 5, 75-84 min | Main: leading | 35.6 | 32.5 | 38.9 | < 0.001 | % |
| Table 5, 75-84 min | Main: trailing | -25.2 | -27.1 | -23.3 | < 0.001 | % |
| Table 5, 75-84 min | Cap at 120 s: leading | 35.7 | 32.5 | 38.9 | < 0.001 | % |
| Table 5, 75-84 min | Cap at 120 s: trailing | -25.2 | -27.1 | -23.3 | < 0.001 | % |
| Table 5, 75-84 min | Match fixed effects: leading | 29.5 | 26.4 | 32.8 | < 0.001 | % |
| Table 5, 75-84 min | Match fixed effects: trailing | -21.0 | -23.0 | -18.9 | < 0.001 | % |
| Table 5, 75-84 min | Throw-ins only: leading | 48.1 | 42.6 | 53.7 | < 0.001 | % |
| Table 5, 75-84 min | Throw-ins only: trailing | -21.5 | -24.4 | -18.4 | < 0.001 | % |
| Table 5, 75-84 min | Goal kicks only: leading | 25.6 | 20.5 | 30.9 | < 0.001 | % |
| Table 5, 75-84 min | Goal kicks only: trailing | -31.5 | -35.2 | -27.7 | < 0.001 | % |
| Table 5, 75-84 min | Free kicks only: leading | 26.3 | 20.0 | 32.8 | < 0.001 | % |
| Table 5, 75-84 min | Free kicks only: trailing | -32.4 | -36.0 | -28.5 | < 0.001 | % |
| Table 5, 75-84 min | Corners only: leading | 25.7 | 19.6 | 32.1 | < 0.001 | % |
| Table 5, 75-84 min | Corners only: trailing | -12.1 | -16.3 | -7.7 | < 0.001 | % |
| Table 5, 75-84 min | Delay in seconds (OLS): leading | 4.2 | 3.8 | 4.6 | < 0.001 | s |
| Table 5, 75-84 min | Delay in seconds (OLS): trailing | -4.3 | -4.7 | -3.9 | < 0.001 | s |
| Numerical state (vs equal numbers) | man more | -16.9 | -19.1 | -14.6 | < 0.001 | % |
| Numerical state (vs equal numbers) | man fewer | 11.2 | 8.6 | 13.8 | < 0.001 | % |
| Value of a minute, per SD, team-match FE | vom_pos | 13.3 | 12.4 | 14.2 | < 0.001 | % |
| Value of a minute, per SD, team-match FE | vom_neg | -12.5 | -13.4 | -11.7 | < 0.001 | % |
| Level score, underdog vs favourite (match FE) | before 75' | 19.8 | 18.1 | 21.6 | < 0.001 | % |
| Level score, underdog vs favourite (match FE) | additional after 75' | 20.0 | 15.5 | 24.5 | < 0.001 | % |


## S12. Tournaments before and after the 2022 guidance

**Table S12a.** Late score-state effects (after 75 minutes, relative to a level score) before and after the guidance; the change is the ratio of the post- to pre-guidance relative delay (95% CI).

| Tournament | State | Before (%) | After (%) | Ratio (%) | Lower | Upper | p |
|---|---|---|---|---|---|---|---|
| World Cup | leading | 31.1 | 41.1 | 7.6 | -8.7 | 26.8 | 0.381 |
| World Cup | trailing | -33.9 | -31.8 | 3.1 | -11.9 | 20.7 | 0.705 |
| Euro | leading | 48.5 | 61.7 | 8.9 | -12.1 | 34.8 | 0.436 |
| Euro | trailing | -34.6 | -32.3 | 3.4 | -15.8 | 27.0 | 0.748 |
| Both | leading | 37.6 | 48.8 | 8.1 | -5.4 | 23.6 | 0.251 |
| Both | trailing | -34.3 | -32.2 | 3.1 | -9.2 | 17.1 | 0.634 |


**Table S12b.** Added time played (min) before and after (95% CI).

| Comparison | Half | Before (min) | After (min) | Difference | Lower | Upper |
|---|---|---|---|---|---|---|
| WC_2018->WC_2022 | 1 | 2.09 | 4.00 | 1.91 | 1.26 | 2.56 |
| WC_2018->WC_2022 | 2 | 4.99 | 7.40 | 2.41 | 1.71 | 3.11 |
| Euro_2020->Euro_2024 | 1 | 1.95 | 2.02 | 0.06 | -0.47 | 0.59 |
| Euro_2020->Euro_2024 | 2 | 4.55 | 5.24 | 0.69 | 0.03 | 1.35 |

