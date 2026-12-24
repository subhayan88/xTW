"""Download 2015/16 pre-match odds from football-data.co.uk into data/odds/ (used by 05_value_of_minute.py)."""
import os
import urllib.request

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "odds")
os.makedirs(OUT, exist_ok=True)
for code in ["E0", "SP1", "I1", "F1"]:
    path = os.path.join(OUT, f"{code}_1516.csv")
    if not os.path.exists(path):
        urllib.request.urlretrieve(f"https://football-data.co.uk/mmz4281/1516/{code}.csv", path)
    print("odds:", path)
