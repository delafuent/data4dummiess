"""step 1: parse the google trends tables copied from trends.google.com (data/g*.txt) into one tidy csv.
each file: line 1 = terms, line 2 = first month, line 3 = monthly rows separated by | and values by ;"""
import pandas as pd, pathlib
HERE = pathlib.Path(__file__).parent
rows = []
for f in sorted((HERE / "data").glob("g*.txt")):
    lines = f.read_text().strip().split("\n")
    terms = lines[0].split("=", 1)[1].split(",")
    for i, v in enumerate(lines[2].split("|")):
        month = pd.Timestamp("2004-01-01") + pd.DateOffset(months=i)
        for t, x in zip(terms, v.split(";")):
            rows.append({"comparison": f.stem, "term": t, "month": month.strftime("%Y-%m"), "index": float(x)})
pd.DataFrame(rows).to_csv(HERE / "trends_monthly.csv", index=False)
print(len(rows), "rows")
