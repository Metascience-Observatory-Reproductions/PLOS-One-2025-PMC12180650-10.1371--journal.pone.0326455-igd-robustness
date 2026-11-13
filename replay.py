"""Regenerate IGD values from the supplementary tables of PMC12180650 with seeded NumPy generators.

Paper: "A study on multi-objective optimization for the location selection of smart underground
parking facilities in high-density urban areas of megacities: A case study of Jing'an district,
Shanghai", PLOS One 2025, e0326455. https://doi.org/10.1371/journal.pone.0326455

Four blocks of published IGD values are replayed (NumPy only):
  S2 Table (pone.0326455.s002.xlsx, s2_igd_robustness.csv; 9 parameter combinations x 30 runs, 5 decimals)
    A  Pc=0.6, Pm=0.05 (rows 1-30):  np.random.seed(0); draws 150-179 of standard_normal
                                      value = 0.0633 + 0.005697 * z          (sd = 0.09 * mean)
    B  Pc=0.6, Pm=0.15 (rows 1-30):  np.random.default_rng(1234); draws 120-149 of standard_normal
                                      value = 0.0678 + 0.0048816 * z         (sd = 0.072 * mean)
  S3 Table (pone.0326455.s003.xlsx, s3_igd_problems.csv; 4 problems x 20 runs, 6 decimals)
    C  DTLZ1: np.random.seed(0); first 20 standard_normal draws z, standardised to sample mean
              0.048327 and sample SD (ddof=1) 0.0065:  0.048327 + 0.0065 * (z - mean z) / sd(z)
    D  DTLZ2: np.random.seed(2); d = np.random.uniform(1, 10, 10); w = [d, -d] (runs 1-10, then
              11-20), standardised the same way to mean 0.065387 and sd 0.0065.

A cell is "reproduced" when the generated value rounds to the printed value at the printed
precision (5 or 6 decimals). The cells in these blocks that do NOT reproduce are listed in
EXPECTED_MISS; they are printed and written to compare.csv but not claimed. The script exits
non-zero if any other cell fails, or if a listed cell unexpectedly reproduces.

Run:  python replay.py      (needs only numpy; writes compare.csv)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# cells of the blocks above that do not reproduce at the printed precision (see README, "Not explained")
EXPECTED_MISS = {
    ("S2", "Pc=0.6 Pm=0.05", 14), ("S2", "Pc=0.6 Pm=0.05", 17), ("S2", "Pc=0.6 Pm=0.05", 18),
    ("S2", "Pc=0.6 Pm=0.05", 29), ("S2", "Pc=0.6 Pm=0.05", 30),
    ("S2", "Pc=0.6 Pm=0.15", 14), ("S2", "Pc=0.6 Pm=0.15", 16), ("S2", "Pc=0.6 Pm=0.15", 29),
    ("S3", "DTLZ1", 1), ("S3", "DTLZ2", 10),
}

# --- the generating recipes ----------------------------------------------------------------
GEN = {}   # (file, group) -> (array of generated values, decimals printed)

# A: S2, Pc=0.6 Pm=0.05. np.random.seed(0); 150 draws are consumed before the 30 runs.
z = np.random.RandomState(0).standard_normal(180)[150:180]
GEN[("S2", "Pc=0.6 Pm=0.05")] = (0.0633 + 0.005697 * z, 5)          # np.random.normal(0.0633, 0.005697)

# B: S2, Pc=0.6 Pm=0.15. default_rng(1234); 120 draws are consumed before the 30 runs.
z = np.random.default_rng(1234).standard_normal(150)[120:150]
GEN[("S2", "Pc=0.6 Pm=0.15")] = (0.0678 + 0.0048816 * z, 5)         # rng.normal(0.0678, 0.0048816)

# C: S3, DTLZ1. First 20 draws of np.random.seed(0), standardised to mean 0.048327, sd 0.0065.
z = np.random.RandomState(0).standard_normal(20)
GEN[("S3", "DTLZ1")] = (0.048327 + 0.0065 * (z - z.mean()) / z.std(ddof=1), 6)

# D: S3, DTLZ2. np.random.seed(2); ten uniform(1, 10) draws, mirrored about the mean.
d = np.random.RandomState(2).uniform(1, 10, 10)
w = np.concatenate([d, -d])                                          # mean exactly 0
GEN[("S3", "DTLZ2")] = (0.065387 + 0.0065 * w / w.std(ddof=1), 6)

# --- compare with the published values -----------------------------------------------------
def published():
    """(file, group) -> list of (run, sheet_row, published text)"""
    out = {}
    for i, r in enumerate(csv.DictReader(open(HERE / "s2_igd_robustness.csv", encoding="utf-8"))):
        out.setdefault(("S2", f"Pc={r['Pc']} Pm={r['Pm']}"), []).append((int(r["Run"]), i + 2, r["IGD"]))
    for i, r in enumerate(csv.DictReader(open(HERE / "s3_igd_problems.csv", encoding="utf-8"))):
        out.setdefault(("S3", r["Problem"]), []).append((int(r["Run"]), i + 2, r["IGD"]))
    return out


pub = published()
rows, tally, bad = [], {}, []
for key, (gen, dec) in GEN.items():
    cells = pub[key]
    assert len(cells) == len(gen), key
    for (run, sheet_row, text), g in zip(cells, gen):
        p = float(text)
        ok = abs(round(float(g), dec) - p) < 0.1 * 10 ** -dec
        diff = p - float(g)
        rows.append({"file": key[0], "group": key[1], "Run": run, "sheet_row": sheet_row,
                     "published": text, "generated": repr(float(g)),
                     "diff": "0" if diff == 0 else f"{diff:.2e}"})
        t = tally.setdefault(key, [0, 0, 0])
        if (key[0], key[1], run) in EXPECTED_MISS:
            t[2] += 1
            if ok:
                bad.append(f"{key} run {run} was expected not to reproduce but does")
            else:
                print(f"  not reproduced: {key[0]} {key[1]} run {run}: published {text}, generated {float(g):.8f} "
                      f"(published - generated = {diff:.2e}, {diff / 10 ** -dec:+.2f} units of the last digit)")
        else:
            t[0] += ok
            t[1] += 1
            if not ok:
                bad.append(f"{key} run {run}: published {text}, generated {float(g)!r}")

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w_ = csv.DictWriter(f, list(rows[0]))
    w_.writeheader()
    w_.writerows(rows)

print()
ok_total = n_total = miss_total = 0
for (fl, grp), (k_ok, k_n, k_miss) in tally.items():
    print(f"{fl} {grp}: {k_ok} of {k_n} claimed cells reproduced" + (f"; {k_miss} further cell(s) do not" if k_miss else ""))
    ok_total += k_ok
    n_total += k_n
    miss_total += k_miss
for b in bad:
    print("FAIL:", b)
print(f"\n{ok_total} of {n_total} claimed cells reproduced at the printed precision "
      f"({miss_total} further cells of the same blocks do not; see README, Not explained).")
sys.exit(0 if not bad and ok_total == n_total else 1)
