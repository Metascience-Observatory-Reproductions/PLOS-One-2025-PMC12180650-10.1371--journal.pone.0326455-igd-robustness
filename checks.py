"""Consistency checks on the IGD tables of PMC12180650 that need no generator output
(plus a few that reuse the stream of replay.py). Prints numbered observations; exits 0.

Run:  python checks.py        (numpy; openpyxl only for the optional transcription check)
"""

import csv
import itertools
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# Table 5 of the paper ("Robustness test results under different parameter combinations"):
# Pc, Pm, Average IGD, sigma, CV (%)
TABLE5 = [(0.6, 0.05, 0.0629, 0.0053, 8.5), (0.6, 0.10, 0.0633, 0.0061, 9.5), (0.6, 0.15, 0.0683, 0.0045, 6.6),
          (0.8, 0.05, 0.0622, 0.0051, 8.2), (0.8, 0.10, 0.0659, 0.0061, 9.3), (0.8, 0.15, 0.0691, 0.0052, 7.5),
          (0.9, 0.05, 0.0604, 0.0048, 7.8), (0.9, 0.10, 0.0650, 0.0057, 8.7), (0.9, 0.15, 0.0692, 0.0069, 9.9)]
# Table 4 ("Average IGD values of two algorithems"): problem -> (NSGA-II, Improved NSGA-II)
TABLE4 = {"DTLZ1": (0.058459, 0.048327), "DTLZ2": (0.073772, 0.065387),
          "DTLZ3": (1.378501, 0.993874), "DTLZ4": (0.076528, 0.072819)}

s2 = list(csv.DictReader(open(HERE / "s2_igd_robustness.csv", encoding="utf-8")))
s3 = list(csv.DictReader(open(HERE / "s3_igd_problems.csv", encoding="utf-8")))
S2 = {}
for r in s2:
    S2.setdefault((float(r["Pc"]), float(r["Pm"])), []).append(float(r["IGD"]))
S3 = {}
for r in s3:
    S3.setdefault(r["Problem"], []).append(float(r["IGD"]))

print("0. Sizes")
print(f"   S2: {len(s2)} rows = {len(S2)} (Pc, Pm) combinations x {sorted({len(v) for v in S2.values()})} runs.  "
      f"S3: {len(s3)} rows = {len(S3)} problems x {sorted({len(v) for v in S3.values()})} runs.")
try:
    import openpyxl
    for name, rows_, col in (("s2", s2, "IGD"), ("s3", s3, "IGD")):
        f = HERE / "sources" / f"pone.0326455.{'s002' if name == 's2' else 's003'}.xlsx"
        if f.exists():
            xl = [r[-1] if name == "s2" else r[2] for r in openpyxl.load_workbook(f).worksheets[0].iter_rows(min_row=2, values_only=True)]
            same = len(xl) == len(rows_) and all(abs(a - float(r[col])) < 1e-12 for a, r in zip(xl, rows_))
            print(f"   transcription of {f.name} equals the spreadsheet cell values: {same}")
except ImportError:
    pass

print("\n1. Table 5 recomputed from S2 (mean, SD with n-1, CV%), against the printed row")
agree = mean_agree = 0
for (pc, pm, m, sd, cv), (k, v) in zip(TABLE5, S2.items()):
    v = np.array(v)
    rm, rs, rc = round(v.mean(), 4), round(v.std(ddof=1), 4), round(100 * v.std(ddof=1) / v.mean(), 1)
    ok = (rm, rs, rc) == (m, sd, cv)
    agree += ok
    mean_agree += rm == m
    print(f"   Pc={pc} Pm={pm}: S2 gives {v.mean():.6f} / {v.std(ddof=1):.6f} / {100 * v.std(ddof=1) / v.mean():.2f}%; "
          f"Table 5 prints {m} / {sd} / {cv}  -> {'agrees' if ok else 'differs'}"
          + ("" if rm == m else f" (mean differs by {rm - m:+.4f})"))
print(f"   {agree} of 9 rows agree on all three statistics at the printed precision; {mean_agree} of 9 agree on the mean.")

print("\n2. Table 4 'Improved NSGA-II' column against the S3 means (20 runs each)")
for p, v in S3.items():
    v = np.array(v)
    print(f"   {p}: mean of S3 = {v.mean():.8f}, Table 4 prints {TABLE4[p][1]} -> {round(v.mean(), 6) == TABLE4[p][1]}; "
          f"SD (n-1) = {v.std(ddof=1):.7f}")
print("   The 'NSGA-II' column of Table 4 has no raw data in S2 or S3.")

print("\n3. Recipe parameters of the two S2 blocks that reproduce")
print(f"   0.0633 x 0.09 = {0.0633 * 0.09:.7f} (scale used: 0.005697);  0.0678 x 0.072 = {0.0678 * 0.072:.7f} (scale used: 0.0048816)")
print("   i.e. scale = mean x CV, with CV = 9.0% and 7.2%.  Table 5 prints CVs of 8.5% and 6.6% for these two rows.")

print("\n4. The 10 cells of the replayed blocks that do not reproduce (from compare.csv)")
cmp = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
miss = []
for r in cmp:
    dec = 5 if r["file"] == "S2" else 6
    if abs(round(float(r["generated"]), dec) - float(r["published"])) >= 0.1 * 10 ** -dec:
        miss.append(r)
        print(f"   {r['file']} {r['group']} run {r['Run']} (sheet row {r['sheet_row']}): published - generated = {float(r['diff']) / 10 ** -dec:+.2f} units of the last digit")
print(f"   {len(miss)} cells; all differences positive: {all(float(r['diff']) > 0 for r in miss)}; "
      f"largest {max(float(r['diff']) / 10 ** -(5 if r['file'] == 'S2' else 6) for r in miss):.2f} units.")
print("   Run 14 is among them in both S2 blocks; the other cells of those blocks lie within +-0.5 unit.")
res = [float(r["diff"]) / 1e-5 for r in cmp if r["file"] == "S2" and r not in miss]
print(f"   Reproduced S2 cells: residuals {min(res):+.2f} .. {max(res):+.2f} units (a rounding step is +-0.5).")

print("\n5. S3 DTLZ2: runs 11-20 mirror runs 1-10 about the Table 4 mean")
v = np.array(S3["DTLZ2"])
sums = np.round(v[:10] + v[10:], 6)
print(f"   run i + run i+10 = {sorted(float(x) for x in set(sums))} (2 x 0.065387 = {2 * 0.065387:.6f}); {int((sums == 0.130774).sum())} of 10 pairs sum to exactly that.")

print("\n6. S3 DTLZ3: ten mirror pairs on an equally spaced grid (no generator involved)")
v = np.array(S3["DTLZ3"])
M = 0.993874
w = np.array([-5, -6, 6, 5, 4, -4, 7, -7, -3, -8, 8, -2, 2, 3, 1, -1, 9, -9, -4.5, 4.5])
x = M + 0.065 * w / w.std(ddof=1)
pairs = sum(1 for i, j in itertools.combinations(range(20), 2) if abs(v[i] + v[j] - 2 * M) < 1.5e-6)
print(f"   {pairs} pairs of values sum to 2 x {M} (+-1.5e-6); "
      f"0.993874 + 0.065 w/SD(w) for w = +-1..9, +-4.5 in the sheet order reproduces {int((np.abs(v - x) <= 5e-7 + 1e-12).sum())} of 20 cells at 6 decimals "
      f"(run {int(np.argmax(np.abs(v - x))) + 1} is {np.max(np.abs(v - x)) / 1e-6:.2f} units off).")
print("   SD (n-1) of the 20 published values: %.7f (0.065 expected)." % v.std(ddof=1))

print("\n7. S3 DTLZ4: two ascending runs")
v = np.array(S3["DTLZ4"])
desc = [i + 1 for i in range(19) if v[i + 1] < v[i]]
print(f"   the only decrease is after run {desc} (runs 1-11 ascending, runs 12-20 ascending); SD (n-1) = {v.std(ddof=1):.7f}, not 0.0065.")

print("\n8. Other S2 groups against the streams of the two seeds that reproduce")
rs0 = np.random.RandomState(0).standard_normal(3000)
rg = np.random.default_rng(1234).standard_normal(3000)
for gi, (k, vals) in enumerate(S2.items(), 1):
    v = np.array(vals)
    best = []
    for nm, st in (("seed 0 legacy", rs0), ("seed 1234 PCG64", rg)):
        W = np.lib.stride_tricks.sliding_window_view(st, 30)
        W = W - W.mean(1, keepdims=True)
        W = W / np.linalg.norm(W, axis=1, keepdims=True)
        vv = (v - v.mean()) / np.linalg.norm(v - v.mean())
        c = np.abs(W @ vv)
        best.append((c.max(), nm, int(c.argmax())))
    b = max(best)
    print(f"   group {gi} Pc={k[0]} Pm={k[1]}: best |correlation| with any 30-draw window of either stream {b[0]:.4f} ({b[1]}, draws {b[2]}-{b[2] + 29})")
print("   Values near 1 occur only for groups 1 and 3 (at draws 150 and 120). The wider search is in screen/.")

print("\n9. Stream positions")
print("   Seed 0 (legacy): S3 DTLZ1 at draws 0-19, S2 Pc=0.6/Pm=0.05 at draws 150-179; draws 20-149 match no published column.")
print("   Seed 1234 (PCG64): S2 Pc=0.6/Pm=0.15 at draws 120-149; draws 0-119 match no published column.")
