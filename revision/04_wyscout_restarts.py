"""Revision step 4: restart-level data from the Wyscout open dataset (Pappalardo et al., 2019).
Used for (i) cross-provider validation of restart timing at the 2018 World Cup and
(ii) replication on the 2017/18 big-five league seasons (R1.2, R1.7, R2.2, R2.17).

Delay = time of the restart minus the time of the last on-ball event before it.
Wyscout gives event start times only (no durations), so delays here include the duration of
the last action; the StatsBomb delays start at its end. Score state is tracked from goal tags
(101 goal, 102 own goal). Wyscout does not log substitutions as events, so gaps containing them
cannot be excluded; delays are capped at 180 s as in the main analysis.
"""
import json
import os

import numpy as np
import pandas as pd

WY = os.environ.get("XTW_RAW", os.path.expanduser("~/xtw_raw")) + "/wyscout"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
COMPS = {"World_Cup": "WY_WC_2018", "England": "WY_EPL_2017_18", "Spain": "WY_LaLiga_2017_18",
         "Italy": "WY_SerieA_2017_18", "France": "WY_Ligue1_2017_18", "Germany": "WY_Bundesliga_2017_18"}
RESTARTS = {"Throw in": "Throw-in", "Goal kick": "Goal Kick", "Corner": "Corner",
            "Free Kick": "Free Kick", "Free kick cross": "Free Kick", "Free kick shot": "Free Kick"}
NOT_LIVE = {"Interruption", "Foul", "Offside"}   # stoppage bookkeeping, not on-ball play


def tags(e):
    return {t["id"] for t in e["tags"]}


def build(src, label):
    ev = json.load(open(os.path.join(WY, f"events_{src}.json")))
    ms = {m["wyId"]: m for m in json.load(open(os.path.join(WY, f"matches_{src}.json")))}
    rows = []
    ev.sort(key=lambda e: (e["matchId"], e["matchPeriod"], e["eventSec"]))
    cur = None
    for e in ev:
        mid, per = e["matchId"], e["matchPeriod"]
        if per not in ("1H", "2H"):
            continue
        if cur != (mid, per):
            if cur is None or cur[0] != mid:
                m = ms[mid]
                teams = {int(k): v["side"] for k, v in m["teamsData"].items()}
                goals = {t: 0 for t in teams}
            cur, last_live, flags = (mid, per), None, set()
        t = tags(e)
        sub = e["subEventName"]
        if e["eventName"] == "Free Kick" and sub in RESTARTS and last_live is not None:
            team = e["teamId"]; opp = [k for k in goals if k != team][0]
            x, y = e["positions"][0]["x"], e["positions"][0]["y"]
            sec = e["eventSec"]
            rows.append({"competition": label, "match_id": mid, "period": 1 if per == "1H" else 2,
                         "minute": int(sec // 60) + (45 if per == "2H" else 0), "second": int(sec % 60),
                         "t_sec": sec, "restart": RESTARTS[sub], "team": team,
                         "is_home": int(teams[team] == "home"), "x": x * 1.2, "y": y * 0.8,
                         "score_diff": goals[team] - goals[opp], "delay": round(sec - last_live["eventSec"], 3),
                         "prev_event": last_live["eventName"],
                         "foul_before": int("Foul" in flags), "offside_before": int("Offside" in flags)})
        # goals: tag 101 on shots / free-kick shots / penalties; own goal tag 102 counts for the opponent
        if 101 in t and e["eventName"] in ("Shot", "Free Kick"):
            goals[e["teamId"]] += 1
        if 102 in t:
            goals[[k for k in goals if k != e["teamId"]][0]] += 1
        if e["eventName"] in NOT_LIVE:
            flags.add(e["eventName"])
        elif e["eventName"] == "Free Kick" and sub in RESTARTS or e["eventName"] not in NOT_LIVE:
            last_live, flags = e, set()
    d = pd.DataFrame(rows)
    d.to_csv(os.path.join(OUT, f"restarts_{label}.csv"), index=False)
    print(f"{label}: {d.match_id.nunique()} matches, {len(d)} restarts, median delay {d.delay.median():.1f}s")


if __name__ == "__main__":
    for src, label in COMPS.items():
        build(src, label)
