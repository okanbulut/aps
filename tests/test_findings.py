import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def load():
    return json.loads((ROOT / "data/findings.json").read_text())

def test_all_figures_present():
    f = load()
    for k in ["country_shares", "canada_groups", "gini", "teer", "occupation",
              "skill_type", "by_year", "teer_year", "occupation_year", "teer_profiles", "occupation_profiles"]:
        assert f[k]["rows"], k
        assert f[k]["title"] and f[k]["source"], k

def test_key_values():
    f = load()
    yr = {r["year"]: r["value"] for r in f["by_year"]["rows"]}
    assert yr[2021] == 30.2 and yr[2025] == 35.6
    teer = {r["category"][:1]: r["value"] for r in f["teer"]["rows"]}
    assert teer["0"] == 58.7 and teer["5"] == 10.0
    can = [r for r in f["country_shares"]["rows"] if r["country"] == "Canada"]
    assert {r["profile"]: r["value"] for r in can} == {"P1": 21.7, "P2": 17.9, "P3": 50.9, "P4": 9.5}

def test_approximate_flagged():
    f = load()
    assert f["by_year"]["approximate"] is True
