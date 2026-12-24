"""Revision step 3: extra context from the raw StatsBomb events.
 - numerical state at each restart (red cards so far, own minus opponent)            (R1.3)
 - per-half added-time table with stoppages before and during added time,
   red cards and goals in added time                                                (R2.7, R2.8)
Outputs: output/revision/restart_red_cards.csv, output/revision/half_table.csv
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis_lib import OUT, load  # noqa: E402

CACHE = os.environ.get("XTW_RAW", os.path.expanduser("~/xtw_raw")) + "/statsbomb"
RO = os.path.join(OUT, "revision")
LABELS = ["EPL_2015_16", "LaLiga_2015_16", "SerieA_2015_16", "Ligue1_2015_16",
          "WC_2018", "WC_2022", "Euro_2020", "Euro_2024"]


def secs(ts):
    h, m, s = ts.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def card(e):
    c = (e.get("bad_behaviour") or {}).get("card") or (e.get("foul_committed") or {}).get("card")
    return c["name"] if c else None


HOME = {}
for f in os.listdir(CACHE):
    if f.startswith("matches_"):
        for m in json.load(open(os.path.join(CACHE, f))):
            HOME[m["match_id"]] = m["home_team"]["home_team_id"]


def per_match(mid):
    ev = json.load(open(os.path.join(CACHE, f"events_{mid}.json")))
    reds, halves = [], []
    for e in ev:
        if card(e) in ("Red Card", "Second Yellow") and e["period"] <= 2:
            reds.append({"match_id": mid, "period": e["period"], "t": secs(e["timestamp"]),
                         "red_home": int(e["team"]["id"] == HOME[mid])})
    for p in (1, 2):
        es = [e for e in ev if e["period"] == p]
        end = [secs(e["timestamp"]) for e in es if e["type"]["name"] == "Half End"]
        T = max(end) if end else np.nan
        inst = lambda e: secs(e["timestamp"]) >= 45 * 60  # noqa: E731

        def count(pred, during=None):
            return sum(1 for e in es if pred(e) and (during is None or inst(e) == during))
        goal = lambda e: (e["type"]["name"] == "Shot" and e["shot"]["outcome"]["name"] == "Goal") or e["type"]["name"] == "Own Goal For"  # noqa
        row = {"match_id": mid, "period": p, "added_min": (T - 45 * 60) / 60 if end else np.nan}
        for lab, pred in [("goals", goal), ("subs", lambda e: e["type"]["name"] == "Substitution"),
                          ("cards", lambda e: card(e) is not None),
                          ("reds", lambda e: card(e) in ("Red Card", "Second Yellow")),
                          ("injuries", lambda e: e["type"]["name"] == "Injury Stoppage"),
                          ("fouls", lambda e: e["type"]["name"] == "Foul Committed")]:
            row[lab] = count(pred, False)          # before 45:00 of the half
            row[lab + "_in_added"] = count(pred, True)
        halves.append(row)
    return reds, halves


def main():
    raw = load(LABELS)
    mids = raw.match_id.unique()
    with ProcessPoolExecutor(max_workers=8) as pool:
        out = list(pool.map(per_match, mids, chunksize=20))
    reds = pd.DataFrame([r for o in out for r in o[0]])
    halves = pd.DataFrame([h for o in out for h in o[1]])
    halves["competition"] = halves.match_id.map(raw.drop_duplicates("match_id").set_index("match_id").competition)
    halves.to_csv(os.path.join(RO, "half_table.csv"), index=False)
    # numerical state at each restart
    r = raw[["match_id", "period", "minute", "second", "team", "is_home"]].copy()
    own = np.zeros(len(r)); opp = np.zeros(len(r))
    if len(reds):
        for (mid, rh), g in reds.groupby(["match_id", "red_home"]):
            sel = (r.match_id == mid).values
            # StatsBomb timestamps restart each period; compare on (period, clock) via elapsed minutes
            rt = r.loc[sel, "minute"] * 60 + r.loc[sel, "second"]
            gt = np.where(g.period == 1, g.t, g.t + 45 * 60)
            n_before = (gt[None, :] < rt.values[:, None]).sum(1)
            is_own = (r.loc[sel, "is_home"] == rh).values
            own[sel] += np.where(is_own, n_before, 0); opp[sel] += np.where(~is_own, n_before, 0)
    r["red_own"], r["red_opp"] = own, opp
    r["man_diff"] = r.red_opp - r.red_own        # +1: restarting team has one more player
    r[["match_id", "period", "minute", "second", "team", "red_own", "red_opp", "man_diff"]].to_csv(
        os.path.join(RO, "restart_red_cards.csv"), index=False)
    print("red cards:", len(reds), "| restarts with man advantage/disadvantage:",
          int((r.man_diff > 0).sum()), int((r.man_diff < 0).sum()), "| halves:", len(halves))


if __name__ == "__main__":
    main()
