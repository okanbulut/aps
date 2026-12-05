import json, os
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CSV = os.environ.get("APS_CSV")
CHARTS = os.environ.get("APS_CHARTS")
COUNTS = {"Canada": 3717, "Finland": 1297, "Germany": 1369, "Japan": 1794,
          "Norway": 1099, "United Kingdom": 1578}


def load(name):
    return json.loads((DATA / name).read_text())


@pytest.fixture(scope="module")
def classified():
    if not CSV:
        pytest.skip("APS_CSV not set")
    import build_data
    return build_data.load_classified(CSV)


def test_classified_count(classified):
    assert len(classified) == 10854
    assert classified.Country.value_counts().to_dict() == COUNTS


def test_cprob_mapping(classified):
    import build_data
    probs = classified[[f"APS_K4_CPROB{i}" for i in range(1, 5)]].to_numpy()
    argmax = probs.argmax(1)
    for idx, label in enumerate(classified.APS_K4_Class):
        pass
    tab = pd.crosstab(argmax, classified.APS_K4_Class)
    assert (tab.gt(0).sum(axis=1) == 1).all()
    mapping = {int(i): tab.columns[tab.loc[i].argmax()] for i in tab.index}
    assert [build_data.short_name(mapping[i]) for i in range(4)] == [p["id"] for p in build_data.PROFILES]


def test_shares_sum_to_one():
    rows = load("shares_country.json")["rows"]
    for c in COUNTS:
        assert abs(sum(r["share"] for r in rows if r["country"] == c) - 1) < 1e-9


def test_matches_report():
    if not CHARTS:
        pytest.skip("APS_CHARTS not set")
    fig = pd.read_excel(CHARTS, sheet_name="Figure 3", header=3).set_index("Country")
    rows = load("shares_country.json")["rows"]
    cols = ["Broadly low", "Near average", "Broadly high", "Very high"]
    for r in rows:
        report = fig.loc[r["country"], cols[["P1", "P2", "P3", "P4"].index(r["profile"])]]
        assert abs(100 * r["share"] - report) <= 1.0, r


def test_standard_errors_positive():
    for r in load("shares_country.json")["rows"]:
        assert 0 < r["se"] < 0.05


def test_small_cells_hidden():
    for r in load("groups.json")["rows"]:
        if r["status"] == "too_few":
            assert r["share"] is None and r["n"] < 30
        if r["status"] == "ok":
            assert r["n"] >= 30 and r["share"] is not None


def test_not_released():
    rows = load("groups.json")["rows"]
    def status(c, v):
        return {r["status"] for r in rows if r["country"] == c and r["variable"] == v}
    assert status("Norway", "education") == {"not_released"}
    assert status("Germany", "education") == {"not_released"}
    assert status("Japan", "earnings") == {"not_released"}
    assert "ok" in status("Canada", "education")


def test_skills_reasonable():
    for r in load("skills.json")["rows"]:
        assert 100 < r["mean"] < 400 and 0 < r["se"] < 20


def test_indicators_complete():
    rows = load("indicators.json")["rows"]
    assert len({r["indicator"] for r in rows}) == 11
    assert len({r["country"] for r in rows}) == 7  # six countries + All


def test_no_microdata():
    total = sum(p.stat().st_size for p in DATA.glob("*.json"))
    assert total < 300_000
    text = "".join(p.read_text() for p in DATA.glob("*.json"))
    assert "SEQID" not in text and "GLOBAL_ID" not in text
