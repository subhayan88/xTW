# Variable definitions

## Restart-level files (`data/restarts_<competition>.csv`, built by `01_extract_restarts.py`)

| Variable | Definition |
|---|---|
| `competition` | Label, e.g. `EPL_2015_16`, `WC_2018` |
| `match_id` | StatsBomb match id |
| `home`, `away` | Team names from the match file |
| `period` | 1 or 2 (extra time excluded) |
| `minute`, `second` | Match clock at the restart (StatsBomb `minute` continues from 45 in the second half) |
| `restart` | Throw-in, Goal Kick, Free Kick, Corner, Kick Off (a shot coded as a free kick counts as Free Kick) |
| `team`, `is_home` | Restarting team; 1 if it is the home team |
| `x`, `y` | Restart location in StatsBomb coordinates (120 × 80, attacking left to right) |
| `score_diff` | Restarting team's goals minus opponent's at the moment of the restart |
| `delay` | Seconds from the end of the last live on-ball action (timestamp + duration) to the restart timestamp. Covers ball out or whistle, retrieval, referee decision and repositioning |
| `prev_event` | Type of the last live on-ball action before the stoppage |
| `after_goal` | 1 for in-period kick-offs (which follow goals) |
| `sub_in_gap`, `injury_in_gap`, `card_in_gap` | 1 if a substitution, injury stoppage, or card (Bad Behaviour or foul with a card) is recorded inside the gap |
| `other_stoppage` | 1 if a tactical shift, referee ball-drop, or player off/on is recorded inside the gap |
| `foul_before`, `offside_before` | 1 if the stoppage was caused by a foul / offside |

Wyscout files (`data/restarts_WY_*.csv`) use the same columns where available. `delay` there is the restart time minus the *start* time of the last on-ball event (Wyscout records no durations), `x`, `y` are rescaled to 120 × 80, and stoppage flags are zero because Wyscout logs no substitutions or injuries.

## Derived variables (`analysis_lib.prepare`)

| Variable | Definition |
|---|---|
| Sample | Kick-offs dropped; `0 < delay ≤ 180`; main analysis drops gaps with any stoppage flag |
| `log_delay` | Natural log of `delay` |
| `wide` | 1 if `y < 18` or `y > 62` (within 18 m of a touchline) |
| `ctx` | Restart type × 20 m band of `x`; cells with < 200 restarts pooled to "restart type, other zone" |
| `prev_event` | Categories with < 200 restarts pooled to "Other" |
| `tbin` | 1st half, 45-59, 60-74, 75-84, 85-89, 90+ |
| `state` | leading / level / trailing from `score_diff` |
| `margin` | absolute `score_diff`, capped at 2 |
| `team_match` | Fixed-effect group: match × team |

## Benchmark and xTW

- Benchmark: OLS of `log_delay` on `C(ctx) + wide + foul_before + offside_before + C(prev_event) + C(tbin) + C(competition)`. Expected delay in seconds = exp(fitted) × mean(exp(residual)) (Duan smearing). Parameters: `results/revision/benchmark_coefficients.csv`.
- Excess delay = `delay` − expected delay. xTW for a team in a match = sum of its excess delays (s); xTW per restart = mean excess delay. Out-of-sample versions use ten-fold cross-validation by match (`revision/01_benchmark_validation.py`).

## Value of a minute (`05_value_of_minute.py`)

Poisson scoring rates for each team are calibrated so that a 94-minute match reproduces the margin-free bookmaker home/draw/away probabilities. For each restart, expected points (3 win, 1 draw) are computed from the score and minutes remaining. `vom` = expected points with one minute less remaining − expected points now; `vom_pos`, `vom_neg` are its positive and negative parts. `init_adv` = pre-match expected points of the team − of the opponent; `performance` = current − pre-match expected points.

## Half-level table (`output/revision/half_table.csv`)

`added_min` = timestamp of the Half End event − 45:00, in minutes (time played, not the announced minimum). Counts of goals, substitutions, cards, red cards (red or second yellow), injury stoppages and fouls are split into before 45:00 (`goals`, ...) and during added time (`goals_in_added`, ...).
