"""Build the Comparative Dashboard summary files from the PIAAC APS dataset.

Usage: python scripts/build_data.py PATH/TO/PIAAC_APS_dashboard_data_LABELS.csv [out_dir]

Only weighted summaries are written; no respondent-level data leaves this script.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from survey import PROBS, pv_mean, weighted_share

MIN_N = 30
COUNTRIES = ["Canada", "Finland", "Germany", "Japan", "Norway", "United Kingdom"]

PROFILES = [
    {"id": "P1", "name": "Broadly low APS", "match": "Broadly low"},
    {"id": "P2", "name": "Near-average APS with a social-related weakness", "match": "Near-average"},
    {"id": "P3", "name": "Broadly high APS with metacognitive and searching strengths", "match": "Broadly high"},
    {"id": "P4", "name": "Very high APS with searching, digital, personal, and metacognitive-application strengths", "match": "Very high"},
]

INDICATORS = {
    "Cog_Definition_EAP_theta": "Cognitive: defining the problem",
    "Cog_Searching_EAP_theta": "Cognitive: searching for solutions",
    "Cog_Application_EAP_theta": "Cognitive: applying solutions",
    "Meta_Definition_EAP_theta": "Metacognitive: defining the problem",
    "Meta_Searching_EAP_theta": "Metacognitive: searching for solutions",
    "Meta_Application_EAP_theta": "Metacognitive: applying solutions",
    "InfoEnv_Digital_EAP_theta": "Digital information environment",
    "InfoEnv_Physical_EAP_theta": "Physical information environment",
    "Context_Work_EAP_theta": "Work context",
    "Context_Personal_EAP_theta": "Personal context",
    "Social_Related_EAP_theta": "Social",
}

DROP = {"Not administered", "Not stated or inferred", "Don't know", "Refused",
        "Valid skip", "Unknown", "Not computable (education or job requirement missing)"}


def _decile_band(v):
    order = ["Lowest decile", "2th decile", "3th decile", "4th decile", "5th decile",
             "6th decile", "7th decile", "8th decile", "9th decile", "Highest decile"]
    if v not in order:
        return v
    i = order.index(v) // 2
    return ["Bottom 20%", "20% to 40%", "40% to 60%", "60% to 80%", "Top 20%"][i]


def _life_sat(v):
    if v in ("Extremely dissatisfied",):
        return "0 to 5"
    if v == "Extremely satisfied":
        return "8 to 10"
    try:
        n = int(v)
    except (TypeError, ValueError):
        return v
    return "0 to 5" if n <= 5 else ("6 to 7" if n <= 7 else "8 to 10")


# id: (column, label, category order or None, recode or None)
VARIABLES = {
    "age": ("AGEG10LFS", "Age group", ["24 or less", "25-34", "35-44", "45-54", "55 plus"], None),
    "gender": ("GENDER_R", "Gender", ["Female", "Male"], None),
    "education": ("EDLEVEL3", "Education level", ["Low", "Medium", "High"], None),
    "birthplace": ("BORNLANG", "Birthplace and language",
                   ["Native-born and native-language", "Native-born and foreign-language",
                    "Foreign-born and native-language", "Foreign-born and foreign-language"], None),
    "employment": ("C2_D05", "Employment status", ["Employed", "Unemployed", "Out of the labour force"], None),
    "occupation": ("ISCOSKIL4", "Occupation skill level",
                   ["Skilled occupations", "Semi-skilled white-collar occupations",
                    "Semi-skilled blue-collar occupations", "Elementary occupations",
                    "Has not worked more than 5 years"], None),
    "earnings": ("EARNMTHALLDCLC2", "Monthly earnings (country distribution)",
                 ["Bottom 20%", "20% to 40%", "40% to 60%", "60% to 80%", "Top 20%"], _decile_band),
    "match": ("qualification_match", "Qualification match", ["Underqualified", "Matched", "Overqualified"], None),
    "health": ("I2_Q03_T", "Self-reported health", ["Poor", "Fair", "Good", "Very good", "Excellent"], None),
    "lifesat": ("I2_Q05", "Life satisfaction (0 to 10)", ["0 to 5", "6 to 7", "8 to 10"], _life_sat),
}

DOMAINS = {"literacy": "PVLIT", "numeracy": "PVNUM", "aps": "PVAPS"}


def short_name(label: str) -> str:
    for p in PROFILES:
        if label.startswith(p["match"]):
            return p["id"]
    raise ValueError(label)


def load_classified(csv_path) -> pd.DataFrame:
    df = pd.read_csv(csv_path, low_memory=False)
    return df[df["APS_Classified"] == "Yes"].reset_index(drop=True)


def check_mapping(df: pd.DataFrame) -> None:
    """CPROB1..4 must correspond to P1..P4."""
    argmax = df[PROBS].to_numpy().argmax(1)
    ids = df["APS_K4_Class"].map(short_name)
    assert (ids == pd.Series(argmax).map(lambda i: f"P{i + 1}")).all(), "CPROB order differs from P1..P4"


def r4(x):
    return None if x is None else round(float(x), 5)


def build_shares(df):
    rows = []
    for c in COUNTRIES:
        g = df[df.Country == c]
        share, se = weighted_share(g)
        for k, p in enumerate(PROFILES):
            rows.append({"country": c, "n": int(len(g)), "profile": p["id"],
                         "share": float(share[k]), "se": r4(se[k])})
    return rows


def build_indicators(df):
    rows = []
    for c in ["All"] + COUNTRIES:
        g = df if c == "All" else df[df.Country == c]
        w = g["SPFWT0"].to_numpy(float)
        if c == "All":  # pool countries with equal total weight each
            w = w / g.groupby("Country")["SPFWT0"].transform("sum").to_numpy(float)
        for k, p in enumerate(PROFILES):
            wk = w * g[PROBS[k]].to_numpy(float)
            for col, label in INDICATORS.items():
                rows.append({"country": c, "profile": p["id"], "indicator": label,
                             "mean": round(float((wk * g[col]).sum() / wk.sum()), 3)})
    return rows


def build_groups(df):
    rows = []
    for c in COUNTRIES:
        g = df[df.Country == c]
        for vid, (col, label, order, recode) in VARIABLES.items():
            values = g[col].map(recode) if recode else g[col]
            released = values.notna().any() and not values.isin(DROP).all()
            for cat in order:
                sub = g[values == cat]
                base = {"country": c, "variable": vid, "category": cat, "n": int(len(sub))}
                if not released:
                    rows += [{**base, "profile": p["id"], "share": None, "se": None,
                              "status": "not_released"} for p in PROFILES]
                elif len(sub) < MIN_N:
                    rows += [{**base, "profile": p["id"], "share": None, "se": None,
                              "status": "too_few"} for p in PROFILES]
                else:
                    share, se = weighted_share(sub)
                    rows += [{**base, "profile": p["id"], "share": r4(share[k]), "se": r4(se[k]),
                              "status": "ok"} for k, p in enumerate(PROFILES)]
    return rows


def build_skills(df):
    rows = []
    for c in COUNTRIES:
        g = df[df.Country == c]
        for k, p in enumerate(PROFILES):
            for dom, prefix in DOMAINS.items():
                cols = [f"{prefix}{i}" for i in range(1, 11)]
                mean, se = pv_mean(g, cols, weight_by=g[PROBS[k]])
                rows.append({"country": c, "profile": p["id"], "domain": dom,
                             "mean": round(mean, 1), "se": round(se, 2)})
    return rows


def write(out: Path, name: str, rows, **meta):
    payload = {"source": "PIAAC Cycle 2 public-use files; APS profiles from Bulut et al. (2026)",
               "method": "SPFWT0-weighted means of posterior profile probabilities; "
                         "SEs from 80 replicate weights (Fay BRR, k = 0.3)",
               **meta, "rows": rows}
    (out / name).write_text(json.dumps(payload, separators=(",", ":")))


def main(csv_path, out_dir="data"):
    out = Path(out_dir)
    out.mkdir(exist_ok=True)
    df = load_classified(csv_path)
    check_mapping(df)
    meta = {"profiles": [{"id": p["id"], "name": p["name"]} for p in PROFILES]}
    write(out, "shares_country.json", build_shares(df), **meta)
    write(out, "indicators.json", build_indicators(df), **meta)
    write(out, "groups.json", build_groups(df), min_n=MIN_N, **meta,
          variables=[{"id": k, "label": v[1], "categories": v[2]} for k, v in VARIABLES.items()])
    write(out, "skills.json", build_skills(df), **meta)
    for p in sorted(out.glob("*.json")):
        print(f"{p.name}: {p.stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    main(*sys.argv[1:])
