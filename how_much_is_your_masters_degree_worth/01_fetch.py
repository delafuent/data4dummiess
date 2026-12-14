"""
how much is your master's degree worth? -- step 1: download open official data
oecd education at a glance (sdmx api, agency OECD.EDU.IMEP) and eurostat structure of earnings survey 2022.
writes raw/*.csv and download_date.txt. aborts a file above 100 MB.
run: python 01_fetch.py   (standard library only)
"""
import time, urllib.request
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
RAW = HERE / "raw"; RAW.mkdir(exist_ok=True)
UA = {"User-Agent": "data4dummiess-research/1.0"}
MAX = 100 * 1024 * 1024

# codes only (with labels each file is over 100 MB); labels come from the structure file below
OECD = "https://sdmx.oecd.org/public/rest/data/OECD.EDU.IMEP,DSD_EAG_LSO_EA@{},/all?dimensionAtObservation=AllDimensions&format=csvfile"
OECD_DSD = "https://sdmx.oecd.org/public/rest/datastructure/OECD.EDU.IMEP/DSD_EAG_LSO_EA/latest?references=children"
ESTAT = "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/{}?format=SDMX-CSV&labels=both"
FILES = {
    # oecd: relative earnings by attainment (base upper secondary / below upper secondary) and by field of study
    "oecd_earn_rel_upper.csv": OECD.format("DF_LSO_EARN_REL_UPPER"),
    "oecd_earn_rel_bel.csv": OECD.format("DF_LSO_EARN_REL_BEL"),
    "oecd_earn_field.csv": OECD.format("DF_LSO_EARN_FIELD"),
    "oecd_dsd_eag_lso_ea.xml": OECD_DSD,   # data structure + codelists (code -> english label)
    # eurostat ses 2022, by sex, economic activity (nace) and educational attainment (isced groups)
    "estat_earn_ses22_16_hourly_educ.csv": ESTAT.format("earn_ses22_16"),
    "estat_earn_ses22_23_monthly_educ.csv": ESTAT.format("earn_ses22_23"),
    "estat_earn_ses22_30_annual_educ.csv": ESTAT.format("earn_ses22_30"),
    "estat_earn_ses22_04_employees_educ.csv": ESTAT.format("earn_ses22_04"),
}

for name, url in FILES.items():
    f = RAW / name
    if f.exists():
        print("have", name); continue
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=300) as r, open(f.with_suffix(".part"), "wb") as out:
                n = 0
                while chunk := r.read(1 << 20):
                    n += len(chunk)
                    if n > MAX: raise SystemExit(f"{name}: over 100 MB, stopped")
                    out.write(chunk)
            f.with_suffix(".part").replace(f)
            print("got", name, n)
            break
        except SystemExit:
            f.with_suffix(".part").unlink(missing_ok=True); raise
        except Exception as e:
            print("  retry", name, attempt + 1, e); time.sleep(10 * (attempt + 1))
    else:
        raise SystemExit(f"failed: {name}")
    time.sleep(2)
(HERE / "download_date.txt").write_text(date.today().isoformat())
