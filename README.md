# xTW: expected time-wasting (excess restart delay) from open football event data

Code for Saha, S., "Expected time-wasting (xTW): an open-data measure of excess restart delay in elite football", *Intelligent Sports and Health* (under review, manuscript ISH-D-26-00050).

xTW is the time a team takes over its restarts (throw-ins, goal kicks, free kicks and corners) beyond what a context-only benchmark predicts. The benchmark uses restart type, pitch zone, distance from the touchline, the event that ended play, foul or offside, match-time bin and competition. It contains no information about the teams or the score. xTW measures excess delay, not intent: part of any excess reflects legitimate game management.

## Data

Nothing proprietary is used, and no raw data are redistributed here. The scripts download:

| Source | Used for | Licence / terms |
|---|---|---|
| [StatsBomb open data](https://github.com/statsbomb/open-data) | 2015/16 Premier League, La Liga, Serie A, Ligue 1; World Cups 2018 and 2022; Euro 2020 and 2024 | StatsBomb Public Data User Agreement; please credit StatsBomb (Hudl) |
| [Wyscout open dataset](https://figshare.com/collections/Soccer_match_event_dataset/4415000) (Pappalardo et al., 2019, *Sci. Data* 6:236) | Cross-provider validation (World Cup 2018) and 2017/18 replication | Cite Pappalardo et al. (2019) |
| [football-data.co.uk](https://football-data.co.uk/) | Pre-match odds, 2015/16 | Free for research use |

## Reproduce

```bash
pip install -r requirements.txt
bash run_all.sh            # downloads ~6 GB to ~/xtw_raw (set XTW_RAW to change), then runs everything
```

The full run takes about 30-60 minutes on a laptop.

| Step | Script | Output |
|---|---|---|
| Restart data | `01_extract_restarts.py` | `data/restarts_<competition>.csv` |
| Main model, robustness, team xTW | `03_pooled_and_robustness.py` | `output/pooled_state_time_effects.csv`, `output/robustness.csv`, `output/xtw_team_*` |
| Added time, tournaments (submitted version) | `04_added_time_and_tournaments.py` | `output/added_time_*`, `output/tournament_*` |
| Value of a minute | `05_value_of_minute.py` | `output/value_model_*`, `output/restarts_with_value_of_minute.csv` |
| Figures (submitted version) | `06_figures.py`, `07_figure4_ci.py` | `paper/figures/` |
| Benchmark validation | `revision/01_benchmark_validation.py` | `output/revision/benchmark_*` |
| Exclusions, same-FE model comparison, seconds, Holm, context | `revision/02_main_model_revisions.py` | `output/revision/` |
| Red cards and half-level stoppages | `revision/03_event_context.py` | `output/revision/half_table.csv`, `restart_red_cards.csv` |
| Wyscout restarts | `revision/04_wyscout_restarts.py` | `data/restarts_WY_*.csv` |
| Cross-provider agreement | `revision/05_cross_provider_validation.py` | `output/revision/cross_provider_*`, Fig. S1 |
| 2017/18 replication | `revision/06_wyscout_replication.py` | `output/revision/wyscout_replication.csv` |
| Added-time sensitivity, tournament CIs | `revision/07_added_time_and_tournaments.py` | `output/revision/added_time_sensitivity.csv`, `tournament_*_ci.csv` |
| Numerical state | `revision/08_numerical_state.py` | `output/revision/numerical_state.csv` |
| Revised figures | `revision/09_figures.py` | `paper/figures_revision/` |
| Further confidence intervals | `revision/11_additional_cis.py` | `output/revision/additional_cis.csv` |
| Supplementary tables | `revision/10_supplementary.py` | `paper/revision/xTW_supplementary_R1.md` |

`results/` holds the derived, shareable outputs from our run (benchmark parameters, team-match and team-season xTW, and every table in the paper and supplement), so the numbers can be checked without re-running.

## Variables

See [`docs/variables.md`](docs/variables.md).

## Citation

If you use the code or measure, please cite the paper (details to be added on publication) and the data sources above.

## Licence

Code: MIT (see `LICENSE`). Data remain under their providers' terms.
