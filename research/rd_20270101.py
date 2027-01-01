#!/usr/bin/env python3
"""Can a common calibration error erase the seasonal eclipse contrast?

Propagate the two reported depth uncertainties under declared correlation scenarios using Var(difference)=s1²+s2²−2ρs1s2.
Boundary: Correlation values are sensitivity assumptions, not measured covariance. The two seasonal aggregate depths are not the full eight-eclipse analysis.

Run from any directory: python research/rd_20270101.py
Prints JSON; requires only the Python standard library.
"""
import csv
import hashlib
import io
import json
import math
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "data/spitzer_occultation_depths.csv"
EXPECTED_GIT_BLOB = "f404cb980d895505f2843bea72210f263c287de1"
payload = (ROOT / SOURCE).read_bytes()
blob = hashlib.sha1(f"blob {len(payload)}\0".encode() + payload).hexdigest()
if blob != EXPECTED_GIT_BLOB:
    raise SystemExit(f"Input revision mismatch: {blob} != {EXPECTED_GIT_BLOB}")
raw = payload.decode("utf-8-sig")

def read_csv():
    return list(csv.DictReader(io.StringIO(raw)))

def read_json():
    return json.loads(raw)

r=read_csv()
d=[float(x["occultation_depth_ppm"]) for x in r]
e=[float(x["occultation_depth_err_ppm"]) for x in r]
out=[]
for rho in (-.5,0,.25,.5,.75):
    se=math.sqrt(e[0]**2+e[1]**2-2*rho*e[0]*e[1])
    out.append([rho,round(d[1]-d[0],2),round(se,2),round((d[1]-d[0])/se,3)])
headline=f"The observed seasonal eclipse-depth contrast is {d[1]-d[0]:.0f} ppm; conditional significance ranges from {min(x[3] for x in out):.2f} to {max(x[3] for x in out):.2f}σ across the assumed covariance grid."

columns = ["Assumed ρ","Difference (ppm)","Error (ppm)","Conditional z"]
assert out and all(len(r) == len(columns) for r in out)
result = {
    "input": SOURCE,
    "input_git_blob": blob,
    "input_sha256": hashlib.sha256(payload).hexdigest(),
    "question": "Can a common calibration error erase the seasonal eclipse contrast?",
    "method": "Propagate the two reported depth uncertainties under declared correlation scenarios using Var(difference)=s1²+s2²−2ρs1s2.",
    "headline": headline,
    "columns": columns,
    "rows": out,
    "boundary": "Correlation values are sensitivity assumptions, not measured covariance. The two seasonal aggregate depths are not the full eight-eclipse analysis.",
}
print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
