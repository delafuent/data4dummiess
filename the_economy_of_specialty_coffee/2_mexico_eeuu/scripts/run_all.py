"""Run the whole MX/US pipeline in order, then build deliverables_mx_us.zip (output/ + scripts/ + data/, no raw/).
Usage:  python run_all.py            (full run: re-downloads; collection takes ~1-2 h because of the 3 s politeness delay)
        python run_all.py --offline  (re-extract from raw/ only: steps 03-05 + zip)
        python run_all.py --zip      (only rebuild the zip)"""
import subprocess, sys, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
STEPS = ["00_fetch_sources.py", "00c_build_sellers.py", "01_detect_platforms.py", "02_collect.py", "02b_fx.py",
         "03_extract.py", "04_finalize.py", "05_qc_report.py"]
if "--offline" in sys.argv:
    STEPS = ["03_extract.py", "04_finalize.py", "05_qc_report.py"]
if "--zip" in sys.argv:
    STEPS = []
for s in STEPS:
    print(f"==> {s}", flush=True)
    subprocess.run([sys.executable, s], cwd=HERE, check=True)

zp = ROOT / "deliverables_mx_us.zip"
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for sub in ("output", "scripts", "data"):
        for f in sorted((ROOT / sub).rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                z.write(f, f.relative_to(ROOT))
    for f in ("README.md", "requirements.txt"):
        if (ROOT / f).exists():
            z.write(ROOT / f, f)
print("zip:", zp, round(zp.stat().st_size / 1e6, 1), "MB")
