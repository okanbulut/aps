# Dashboard data

These JSON files hold weighted summary estimates only. No respondent-level data is stored in this repository.

- **Source:** PIAAC Cycle 2 public-use files for Canada, Finland, Germany, Japan, Norway and the United Kingdom, restricted to the 10,854 adults with an APS profile (`APS_Classified == "Yes"`). Profiles come from the four-profile latent profile model in Bulut et al. (2026).
- **Profile shares:** `SPFWT0` weighted mean of each respondent's posterior probability of belonging to each profile (`APS_K4_CPROB1` to `APS_K4_CPROB4`), the same method used in the final report. Country shares match the report's Figure 3 to one decimal place.
- **Standard errors:** 80 replicate weights (`SPFWT1` to `SPFWT80`) with balanced repeated replication and Fay's adjustment, factor 0.3 ([NCES PIAAC Cycle 2 technical notes](https://nces.ed.gov/surveys/piaac/2023/technical_notes.asp)). Literacy, numeracy and APS means combine the 10 plausible values with Rubin's rules.
- **Suppression:** groups with fewer than 30 unweighted respondents are marked `too_few` and show no estimate.
- **Not released:** when a country's public-use file has no values for a variable, all its rows are marked `not_released`. In this dataset that covers education (Germany, Norway), occupation (Germany), earnings (Finland, Japan) and qualification match (Germany, Norway, United Kingdom).
- **Indicator means:** posterior-probability weighted means of the 11 APS indicator scores (EAP, common international metric). "All" gives each country equal total weight.

To rebuild, run `python scripts/build_data.py PATH/TO/PIAAC_APS_dashboard_data_LABELS.csv data`. The CSV stays outside the repository.
