"""Step 1: build a restart-level dataset from StatsBomb open event data.

For every dead-ball restart (throw-in, goal kick, free kick, corner, kick-off) we record:
  - delay: seconds from the end of the last event before the stoppage to the restart action
  - restart type, pitch location, restarting team
  - game state for the restarting team (score difference, minute, period)
  - flags for stoppages inside the gap that legitimately lengthen it
    (goal, substitution, injury, card, foul, offside, half start)

Raw match files are cached in /tmp so the workspace only keeps the compact CSV.
Usage: python3 01_extract_restarts.py <competition_id> <season_id> <label>
"""
import csv
import json
import os
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = "https://raw.githubusercontent.com/statsbomb/open-data/master/data"
CACHE = os.environ.get("XTW_RAW", os.path.expanduser("~/xtw_raw")) + "/statsbomb"
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

RESTART_PASS_TYPES = {"Throw-in", "Goal Kick", "Free Kick", "Corner", "Kick Off"}
# Events that, if they fall inside the dead-ball gap, explain part of the delay
STOPPAGE_TYPES = {"Substitution", "Injury Stoppage", "Bad Behaviour", "Foul Committed",
                  "Tactical Shift", "Referee Ball-Drop", "Player Off", "Player On", "Half Start"}


def fetch(path):
    local = os.path.join(CACHE, path.replace("/", "_"))
    if not os.path.exists(local):
        os.makedirs(CACHE, exist_ok=True)
        with urllib.request.urlopen(f"{BASE}/{path}", timeout=60) as r:
            data = r.read()
        with open(local, "wb") as f:
            f.write(data)
    with open(local, "rb") as f:
        return json.load(f)


def secs(ev):
    h, m, s = ev["timestamp"].split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def end_secs(ev):
    return secs(ev) + (ev.get("duration") or 0.0)


def restart_kind(ev):
    if ev["type"]["name"] == "Pass":
        t = ev.get("pass", {}).get("type", {}).get("name")
        return t if t in RESTART_PASS_TYPES else None
    if ev["type"]["name"] == "Shot" and ev.get("shot", {}).get("type", {}).get("name") == "Free Kick":
        return "Free Kick"
    return None


def is_goal(ev):
    if ev["type"]["name"] == "Shot" and ev["shot"]["outcome"]["name"] == "Goal":
        return ev["team"]["id"]
    if ev["type"]["name"] == "Own Goal For":
        return ev["team"]["id"]
    return None


def process(match, label):
    mid = match["match_id"]
    # score is tracked by team id: names can differ between match and event files
    home, away = match["home_team"]["home_team_id"], match["away_team"]["away_team_id"]
    home_name, away_name = match["home_team"]["home_team_name"], match["away_team"]["away_team_name"]
    events = sorted(fetch(f"events/{mid}.json"), key=lambda e: e["index"])
    score = {home: 0, away: 0}
    rows = []
    last_live = None      # last on-ball event before the current stoppage
    gap_events = []       # events seen since last_live
    for ev in events:
        kind = restart_kind(ev)
        if kind and last_live is not None and last_live["period"] == ev["period"] and ev["period"] <= 2:
            team = ev["team"]["id"]
            opp = away if team == home else home
            delay = secs(ev) - end_secs(last_live)
            types_in_gap = {g["type"]["name"] for g in gap_events}
            cards = any(g["type"]["name"] == "Bad Behaviour" or
                        g.get("foul_committed", {}).get("card") for g in gap_events)
            rows.append({
                "competition": label, "match_id": mid, "home": home_name, "away": away_name,
                "period": ev["period"], "minute": ev["minute"], "second": ev["second"],
                "restart": kind, "team": home_name if team == home else away_name, "is_home": int(team == home),
                "x": (ev.get("location") or [None, None])[0], "y": (ev.get("location") or [None, None])[1],
                "score_diff": score[team] - score[opp],
                "delay": round(delay, 3),
                "prev_event": last_live["type"]["name"],
                # in-period kick-offs only happen after a goal
                "after_goal": int(kind == "Kick Off"),
                "sub_in_gap": int("Substitution" in types_in_gap),
                "injury_in_gap": int("Injury Stoppage" in types_in_gap),
                "card_in_gap": int(cards),
                "foul_before": int(last_live["type"]["name"] in {"Foul Committed", "Foul Won"} or
                                   "Foul Committed" in types_in_gap),
                "offside_before": int(last_live["type"]["name"] == "Offside" or
                                      last_live.get("pass", {}).get("outcome", {}).get("name") == "Pass Offside"),
                "other_stoppage": int(bool(types_in_gap & {"Tactical Shift", "Referee Ball-Drop", "Player Off", "Player On"})),
            })
        g = is_goal(ev)
        if g:
            score[g] += 1
        # Update the "last live action" pointer. Stoppage bookkeeping events and the
        # second half of paired events (Foul Won, Ball Receipt) do not count as live play.
        name = ev["type"]["name"]
        if kind:
            last_live, gap_events = ev, []
        elif name in STOPPAGE_TYPES or name in {"Starting XI", "Half End", "Own Goal Against", "Foul Won", "Ball Receipt*"}:
            gap_events.append(ev)
        else:
            last_live, gap_events = ev, []
    return rows


def main():
    comp, season, label = sys.argv[1], sys.argv[2], sys.argv[3]
    matches = fetch(f"matches/{comp}/{season}.json")
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda m: process(m, label), matches))
    rows = [r for res in results for r in res]
    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, f"restarts_{label}.csv")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"{label}: {len(matches)} matches, {len(rows)} restarts -> {out}")


if __name__ == "__main__":
    main()
