#!/usr/bin/env bash
# Reproduce every table and figure. Raw open data are cached in $XTW_RAW (default ~/xtw_raw, ~6 GB).
set -euo pipefail
cd "$(dirname "$0")"
python3 revision/00_fetch_raw.py           # StatsBomb events + Wyscout open data
python3 00_fetch_odds.py                   # football-data.co.uk odds, 2015/16
for c in "2 27 EPL_2015_16" "11 27 LaLiga_2015_16" "12 27 SerieA_2015_16" "7 27 Ligue1_2015_16" \
         "43 3 WC_2018" "43 106 WC_2022" "55 43 Euro_2020" "55 282 Euro_2024"; do
  python3 01_extract_restarts.py $c
done
python3 02_proof_of_concept.py
python3 03_pooled_and_robustness.py
python3 04_added_time_and_tournaments.py
python3 05_value_of_minute.py
python3 06_figures.py
python3 07_figure4_ci.py
for s in 01_benchmark_validation 02_main_model_revisions 03_event_context 04_wyscout_restarts \
         05_cross_provider_validation 06_wyscout_replication 07_added_time_and_tournaments \
         08_numerical_state 09_figures 11_additional_cis 10_supplementary; do
  python3 revision/$s.py
done
echo "done: tables in output/ and output/revision/, figures in paper/figures*/"
