"""Turn the report's chart workbook into data/findings.json for the Findings page.

Usage: python scripts/build_findings.py "PATH/TO/Chart Data_Final Report.xlsx" [data/findings.json]
"""
import json
import sys

import openpyxl

PROFILE_COLS = {"Broadly low": "P1", "Near average": "P2", "Broadly high": "P3", "Very high": "P4"}
SHEETS = {
    "Figure 3": ("country_shares", "country"),
    "Figure 4": ("canada_groups", "group"),
    "Figure 5": ("gini", "predictor"),
    "Figure 6": ("teer", "category"),
    "Figure 7": ("occupation", "category"),
    "Figure 8": ("skill_type", "category"),
    "Figure 9": ("by_year", "year"),
    "Figure 10": ("teer_year", "category"),
    "Figure 11": ("occupation_year", "category"),
    "Figure 12": ("teer_profiles", "category"),
    "Figure 13": ("occupation_profiles", "category"),
}


def tidy(ws, key):
    rows = list(ws.iter_rows(values_only=True))
    title, source = rows[0][0], rows[1][0]
    header = [h for h in rows[3] if h is not None]
    out = []
    for r in rows[4:]:
        if r[0] is None:
            continue
        r = list(r)[: len(header)]
        if header[0] == "Characteristic":  # Figure 4: two label columns
            base = {"characteristic": r[0], "group": r[1]}
            values = zip(header[2:], r[2:])
        else:
            base = {key: r[0]}
            values = zip(header[1:], r[1:])
        for col, v in values:
            if v is None:
                continue
            row = dict(base)
            if col in PROFILE_COLS:
                row["profile"] = PROFILE_COLS[col]
            elif col in ("APS (%)",):
                pass
            else:
                row["series"] = col if not isinstance(col, float) else int(col)
            row["value"] = round(float(v), 3)
            out.append(row)
    return {"title": title, "source": source, "approximate": "approximate" in (source or "").lower(), "rows": out}


def main(xlsx, out="data/findings.json"):
    wb = openpyxl.load_workbook(xlsx, data_only=True)
    result = {name: tidy(wb[sheet], key) for sheet, (name, key) in SHEETS.items()}
    with open(out, "w") as f:
        json.dump(result, f, separators=(",", ":"), ensure_ascii=False)
    print(out, sum(len(v["rows"]) for v in result.values()), "rows")


if __name__ == "__main__":
    main(*sys.argv[1:])
