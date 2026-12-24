"""Revision step 0: re-download raw StatsBomb events (and Wyscout open data) to a persistent cache.
The original pipeline cached raw files in /tmp, which macOS has since cleared. Raw files stay
outside the project folder; only derived CSVs are written into xTW/.
"""
import json
import os
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor

SB = "https://raw.githubusercontent.com/statsbomb/open-data/master/data"
SB_CACHE = os.environ.get("XTW_RAW", os.path.expanduser("~/xtw_raw")) + "/statsbomb"
WY_CACHE = os.environ.get("XTW_RAW", os.path.expanduser("~/xtw_raw")) + "/wyscout"
COMPS = {"EPL_2015_16": (2, 27), "LaLiga_2015_16": (11, 27), "SerieA_2015_16": (12, 27),
         "Ligue1_2015_16": (7, 27), "WC_2018": (43, 3), "WC_2022": (43, 106),
         "Euro_2020": (55, 43), "Euro_2024": (55, 282)}
WYSCOUT = {"events.zip": "https://ndownloader.figshare.com/files/14464685"}


def get(url, path):
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with urllib.request.urlopen(url, timeout=120) as r:
            data = r.read()
        with open(path + ".part", "wb") as f:
            f.write(data)
        os.replace(path + ".part", path)
    return path


def main():
    ids = []
    for label, (c, s) in COMPS.items():
        p = get(f"{SB}/matches/{c}/{s}.json", f"{SB_CACHE}/matches_{c}_{s}.json")
        ms = json.load(open(p))
        print(label, len(ms), "matches", flush=True)
        ids += [m["match_id"] for m in ms]
    with ThreadPoolExecutor(max_workers=12) as pool:
        list(pool.map(lambda i: get(f"{SB}/events/{i}.json", f"{SB_CACHE}/events_{i}.json"), ids))
    print("StatsBomb events cached:", len(ids), flush=True)
    for name, url in WYSCOUT.items():
        z = get(url, f"{WY_CACHE}/{name}")
        zipfile.ZipFile(z).extractall(WY_CACHE)
    meta = json.load(urllib.request.urlopen("https://api.figshare.com/v2/articles/7770422", timeout=60))
    z = get(meta["files"][0]["download_url"], f"{WY_CACHE}/matches.zip")
    zipfile.ZipFile(z).extractall(WY_CACHE)
    print("Wyscout cached:", sorted(f for f in os.listdir(WY_CACHE) if f.endswith(".json")), flush=True)


if __name__ == "__main__":
    main()
