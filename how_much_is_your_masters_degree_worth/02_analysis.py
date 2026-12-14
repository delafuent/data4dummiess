"""
how much is your master's degree worth? -- step 2: analysis
reads raw/ (from 01_fetch.py): oecd_earn_rel_upper.csv, oecd_earn_field.csv, estat_earn_ses22_16_hourly_educ.csv
writes agg_country.csv, agg_age.csv, agg_trend.csv, agg_field.csv, agg_sector.csv, summary.txt
definitions:
  bachelor = ISCED 6; master = ISCED 7-8 (master's AND doctoral: oecd does not separate them)
  oecd earnings: full-time full-year workers, both sexes, relative earnings (upper secondary = 100)
  master premium = master / bachelor - 1
run: python 02_analysis.py   (needs pandas)
"""
from pathlib import Path
import pandas as pd

HERE = Path(__file__).parent; RAW = HERE / "raw"
L = []
def rd(name):
    d = pd.read_csv(RAW / name, dtype=str, low_memory=False)
    d["OBS_VALUE"] = pd.to_numeric(d.OBS_VALUE, errors="coerce")
    return d[d.OBS_VALUE.notna()]

# ---------------------------------------------------------------- oecd, relative to upper secondary
up = rd("oecd_earn_rel_upper.csv")
up = up[(up.SEX == "_T") & (up.WORK_TIME_ARNGMNT == "FT") & up.ATTAINMENT_LEV.isin(["ISCED11A_6", "ISCED11A_7_8", "ISCED11A_5T8", "ISCED11A_0T2"])]
up["TIME_PERIOD"] = up.TIME_PERIOD.astype(int)
w = up.pivot_table(index=["REF_AREA", "AGE", "TIME_PERIOD"], columns="ATTAINMENT_LEV", values="OBS_VALUE", aggfunc="first").reset_index()
w = w.rename(columns={"ISCED11A_6": "bachelor", "ISCED11A_7_8": "master", "ISCED11A_5T8": "tertiary", "ISCED11A_0T2": "below_upper_sec"})
w = w[w.bachelor.notna() & w.master.notna()]
w["premium_pct"] = (w.master / w.bachelor - 1) * 100
latest = w.sort_values("TIME_PERIOD").groupby(["REF_AREA", "AGE"]).tail(1)
c = latest[latest.AGE == "Y25T64"].sort_values("premium_pct")
c.to_csv(HERE / "agg_country.csv", index=False, float_format="%.2f")
L.append("master premium over bachelor, 25-64, full-time, latest year with both:\n" + c.round(1).to_string(index=False))
a = latest.pivot_table(index="REF_AREA", columns="AGE", values="premium_pct").round(1)
latest.to_csv(HERE / "agg_age.csv", index=False, float_format="%.2f")
L.append("\npremium by age group (latest year per country/age):\n" + a.to_string())
t = w[(w.AGE == "Y25T64") & w.REF_AREA.isin(["OECD", "EU25", "USA", "CHE", "ESP", "MEX", "DEU", "GBR", "FRA"])]
t.to_csv(HERE / "agg_trend.csv", index=False, float_format="%.2f")
L.append("\npremium over time, 25-64:\n" + t.pivot_table(index="TIME_PERIOD", columns="REF_AREA", values="premium_pct").round(1).to_string())
L.append("\ncountries in agg_country: " + str(len(c)))

# ---------------------------------------------------------------- oecd, by field of study
fd = rd("oecd_earn_field.csv")
fd = fd[(fd.SEX == "_T") & (fd.AGE == "Y25T64") & (fd.WORK_TIME_ARNGMNT == "FT") & fd.ATTAINMENT_LEV.isin(["ISCED11A_6", "ISCED11A_7_8"])]
fd["TIME_PERIOD"] = fd.TIME_PERIOD.astype(int)
f = fd.pivot_table(index=["REF_AREA", "EDUCATION_FIELD", "TIME_PERIOD"], columns="ATTAINMENT_LEV", values="OBS_VALUE", aggfunc="first").reset_index()
f = f.rename(columns={"ISCED11A_6": "bachelor", "ISCED11A_7_8": "master"})
f.to_csv(HERE / "agg_field.csv", index=False, float_format="%.2f")
for area in ["OECD", "EU25"]:
    x = f[f.REF_AREA == area]
    if len(x):
        L.append(f"\nby field, {area} (100 = average tertiary-educated worker), all years:\n" +
                 x.pivot_table(index="EDUCATION_FIELD", columns="TIME_PERIOD", values=["bachelor", "master"]).round(1).to_string())
L.append("\nfield coverage (countries with master value) by year:\n" +
         f[f.master.notna()].groupby("TIME_PERIOD").REF_AREA.nunique().to_string())

# ---------------------------------------------------------------- eurostat, by sector (all tertiary vs upper secondary)
es = rd("estat_earn_ses22_16_hourly_educ.csv")
es = es[(es.indic_se == "ERN") & (es.sex == "T") & es.unit.isin(["EUR", "PPS"])]
s = es.pivot_table(index=["geo", "nace_r2", "sizeclas", "unit"], columns="isced11", values="OBS_VALUE", aggfunc="first").reset_index()
s["tertiary_vs_upper_sec_pct"] = (s["ED5-8"] / s["ED3_4"] - 1) * 100
s.to_csv(HERE / "agg_sector.csv", index=False, float_format="%.2f")
for geo in ["EU27_2020", "CH", "ES", "DE", "FR"]:
    x = s[(s.geo == geo) & (s.unit == "EUR")]
    if len(x):
        L.append(f"\nhourly earnings, eur, {geo}, tertiary (5-8) vs upper secondary (3-4), by sector:\n" +
                 x[["nace_r2", "sizeclas", "ED3_4", "ED5-8", "TOTAL", "tertiary_vs_upper_sec_pct"]].sort_values(["sizeclas", "tertiary_vs_upper_sec_pct"]).round(1).to_string(index=False))
(HERE / "summary.txt").write_text("\n".join(L), encoding="utf-8")
print("\n".join(L))
