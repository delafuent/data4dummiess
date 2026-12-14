"""Exchange rates: ECB euro foreign exchange reference rates (eurofxref-hist.zip), saved to raw/_fx/ and
data/fx_rates.csv (date, CHF, USD, MXN = units of each currency per 1 EUR; ECB business days only).
Cross rates go through EUR: CHF per MXN = CHF_per_EUR / MXN_per_EUR, USD per MXN = USD_per_EUR / MXN_per_EUR."""
import io, zipfile
import pandas as pd
from common import get, RAW, DATA

d = RAW / "_fx"
d.mkdir(exist_ok=True)
url = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip"
r, e = get(url)
if r is None or r.status_code != 200:
    raise SystemExit(f"ECB download failed: {e or r.status_code}")
(d / "eurofxref-hist.zip").write_bytes(r.content)
with zipfile.ZipFile(io.BytesIO(r.content)) as z:
    df = pd.read_csv(z.open(z.namelist()[0]))
df.columns = [c.strip() for c in df.columns]
df = df[["Date", "CHF", "USD", "MXN"]].rename(columns={"Date": "date"})
df = df[df.date >= "2025-01-01"].sort_values("date")
for c in ("CHF", "USD", "MXN"):
    df[c] = pd.to_numeric(df[c], errors="coerce")
df["source"] = "ECB eurofxref-hist (units per 1 EUR)"
df.to_csv(DATA / "fx_rates.csv", index=False)
print(df.tail(8).to_string(index=False))
