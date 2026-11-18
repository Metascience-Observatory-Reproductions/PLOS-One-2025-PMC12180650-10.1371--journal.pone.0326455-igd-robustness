# Reproducing data in "A study on multi-objective optimization for the location selection of smart underground parking facilities in high-density urban areas of megacities: A case study of Jing’an district, Shanghai" with a random number generator

**Summary**

- 90 published IGD values in the paper's two supplementary spreadsheets equal seeded NumPy output at the printed precision: 52 of 60 cells in two blocks of S2 Table (seed 0, and seed 1234), and 38 of 40 cells in two columns (DTLZ1, DTLZ2) of S3 Table (seed 0, and seed 2). 10 further cells of the same blocks differ by 0.5 to 2.0 units of the last digit.
- The S2 recipe is `mean + (0.09 or 0.072 × mean) × z` for standard-normal draws z. The S3 recipes draw numbers and rescale them so the 20 values have a stated mean (the Table 4 average) and a sample SD of 0.0065.
- The paper presents these as the IGD "obtained from each run", "recorded for statistical analysis"; it does not mention generating them. The text names S2 as the data of Table 4 and S3 as the data of Table 5; by layout the two files are the other way round.
- Supporting: S3 DTLZ2 runs 11-20 mirror runs 1-10 about the Table 4 mean, S3 DTLZ3 consists of ten mirror pairs on an equally spaced grid, and only 3 of 9 rows of Table 5 agree with S2 on mean, SD and CV.
- Seven of the nine S2 parameter combinations, and DTLZ3 and DTLZ4 of S3, match no generator.

## Paper

Xiaodan Li, Yunci Guo, Zhen Liu, Dandan Sun, Yidi Liu, Wencan Wang. "A study on multi-objective optimization for the location selection of smart underground parking facilities in high-density urban areas of megacities: A case study of Jing’an district, Shanghai". *PLOS One* 20(6): e0326455, 2025.
DOI: [10.1371/journal.pone.0326455](https://doi.org/10.1371/journal.pone.0326455) · Europe PMC: [PMC12180650](https://europepmc.org/article/PMC/PMC12180650)

## Table or Dataset

IGD (inverted generational distance) values of an improved NSGA-II algorithm, in two supplementary spreadsheets (open access, PMC Open Access bucket):

- **S2 Table** (`pone.0326455.s002.xlsx`, caption "IGD values under different problems."): sheet `IGD_results`, 270 rows, columns Pc, Pm, Run, IGD. Nine (Pc, Pm) combinations of 30 runs each, printed to 5 decimals. Transcribed in `s2_igd_robustness.csv`.
- **S3 Table** (`pone.0326455.s003.xlsx`, caption "IGD values in robustness testing."): columns Problem, Run, IGD. DTLZ1 to DTLZ4, 20 runs each, 6 decimals. Transcribed in `s3_igd_problems.csv`.

What the paper says (Section 3.3.2, "Multi-objective optimization"):

- "Each algorithm was independently executed 20 times, and the average IGD values are presented in Table 4 (detailed data are provided in S2 Table)."
- "nine different combinations of crossover and mutation probabilities were selected, with each combination independently executed 30 times. The IGD metric obtained from each run was recorded for statistical analysis, as presented in Table 5 (detailed data are provided in S3 Table)."
- Data Availability: "All relevant data are within the manuscript and its Supporting Information files."
- Author response to Decision Letter 1: "S2 and S3 contain the raw data used to compute the means and standard deviations reported in the manuscript."
- Section 4.3 says the optimisation experiment "was conducted using MATLAB R2024a". No section mentions Python, NumPy, simulation or random generation of these values.

By layout, S2 is the 9 × 30 run data of Table 5 and S3 the 4 × 20 run data of the "Improved NSGA-II" column of Table 4 (its means equal that column).

## Finding

```python
import numpy as np
# S2 Table, Pc=0.6 / Pm=0.05, runs 1-30 (draws 0-149 of the stream are not published)
np.random.seed(0);  z = np.random.standard_normal(180)[150:]
igd = 0.0633 + 0.005697 * z          # normal(0.0633, 0.09 x 0.0633)
# S2 Table, Pc=0.6 / Pm=0.15, runs 1-30
z = np.random.default_rng(1234).standard_normal(150)[120:]
igd = 0.0678 + 0.0048816 * z         # normal(0.0678, 0.072 x 0.0678)
# S3 Table, DTLZ1, runs 1-20
np.random.seed(0);  z = np.random.standard_normal(20)
igd = 0.048327 + 0.0065 * (z - z.mean()) / z.std(ddof=1)
# S3 Table, DTLZ2, runs 1-20
np.random.seed(2);  d = np.random.uniform(1, 10, 10);  w = np.r_[d, -d]
igd = 0.065387 + 0.0065 * w / w.std(ddof=1)
```

- **Rounding.** S2 values are the generated numbers rounded to 5 decimals, S3 values to 6. No other transformation is needed.
- **S2.** Of 30 values per block, 25 (seed 0) and 27 (seed 1234) reproduce. The scale equals the mean times 9.0% and 7.2%. Both blocks start part-way into their streams (draw 150 and draw 120).
- **Generator details.** The automatically written table below fits each S2 stretch separately (F1B1, for instance, with a non-round mean and SD, reproduces 11 of 14 cells). The single recipe above, one mean and one SD per block with round values, supersedes it, and covers S3, which the kit does not.
- **S3.** The 20 values of each problem have a sample mean equal to the Table 4 average and a sample SD (n−1) of 0.0065. 19 of 20 cells reproduce for DTLZ1 and for DTLZ2.
- **Shared seed.** The S2 Pm=0.05 block (draws 150-179) and S3 DTLZ1 (draws 0-19) are from the same seed-0 stream.
- **Derived columns.** None. Every reproduced cell is a direct output.
- **The paper does not say** the values were drawn from a generator, or standardised.

Run `python replay.py`; it ends with:

`90 of 90 claimed cells reproduced at the printed precision (10 further cells of the same blocks do not; see README, Not explained).`

## Published vs generated values

First two and last runs of each block, plus every cell that does not reproduce; all 100 rows, with unrounded values and differences, are in `compare.csv`.

<table>
<tr><th rowspan="2">Table</th><th rowspan="2">Block</th><th rowspan="2">Run (sheet row)</th><th colspan="2">IGD</th><th rowspan="2">Reproduced</th></tr>
<tr><th>published</th><th>generated, rounded</th></tr>
<tr><td>S2</td><td>Pc=0.6 Pm=0.05</td><td>1 (2)</td><td>0.06291</td><td>0.06291</td><td>yes</td></tr>
<tr><td>S2</td><td>Pc=0.6 Pm=0.05</td><td>2 (3)</td><td>0.07306</td><td>0.07306</td><td>yes</td></tr>
<tr><td colspan="6">&hellip;</td></tr>
<tr><td>S2</td><td>Pc=0.6 Pm=0.05</td><td>14 (15)</td><td>0.06381</td><td>0.06380</td><td><b>no</b></td></tr>
<tr><td colspan="6">&hellip;</td></tr>
<tr><td>S2</td><td>Pc=0.6 Pm=0.05</td><td>17 (18)</td><td>0.05761</td><td>0.05760</td><td><b>no</b></td></tr>
<tr><td>S2</td><td>Pc=0.6 Pm=0.05</td><td>18 (19)</td><td>0.05451</td><td>0.05450</td><td><b>no</b></td></tr>
<tr><td colspan="6">&hellip;</td></tr>
<tr><td>S2</td><td>Pc=0.6 Pm=0.05</td><td>29 (30)</td><td>0.06071</td><td>0.06070</td><td><b>no</b></td></tr>
<tr><td>S2</td><td>Pc=0.6 Pm=0.05</td><td>30 (31)</td><td>0.06342</td><td>0.06340</td><td><b>no</b></td></tr>
<tr><td>S2</td><td>Pc=0.6 Pm=0.15</td><td>1 (62)</td><td>0.07034</td><td>0.07034</td><td>yes</td></tr>
<tr><td>S2</td><td>Pc=0.6 Pm=0.15</td><td>2 (63)</td><td>0.06241</td><td>0.06241</td><td>yes</td></tr>
<tr><td colspan="6">&hellip;</td></tr>
<tr><td>S2</td><td>Pc=0.6 Pm=0.15</td><td>14 (75)</td><td>0.06821</td><td>0.06820</td><td><b>no</b></td></tr>
<tr><td colspan="6">&hellip;</td></tr>
<tr><td>S2</td><td>Pc=0.6 Pm=0.15</td><td>16 (77)</td><td>0.06631</td><td>0.06630</td><td><b>no</b></td></tr>
<tr><td colspan="6">&hellip;</td></tr>
<tr><td>S2</td><td>Pc=0.6 Pm=0.15</td><td>29 (90)</td><td>0.07281</td><td>0.07280</td><td><b>no</b></td></tr>
<tr><td>S2</td><td>Pc=0.6 Pm=0.15</td><td>30 (91)</td><td>0.06972</td><td>0.06972</td><td>yes</td></tr>
</table>

<table>
<tr><th rowspan="2">Table</th><th rowspan="2">Block</th><th rowspan="2">Run (sheet row)</th><th colspan="2">IGD</th><th rowspan="2">Reproduced</th></tr>
<tr><th>published</th><th>generated, rounded</th></tr>
<tr><td>S3</td><td>DTLZ1</td><td>1 (2)</td><td>0.057231</td><td>0.057230</td><td><b>no</b></td></tr>
<tr><td>S3</td><td>DTLZ1</td><td>2 (3)</td><td>0.047066</td><td>0.047066</td><td>yes</td></tr>
<tr><td colspan="6">&hellip;</td></tr>
<tr><td>S3</td><td>DTLZ1</td><td>20 (21)</td><td>0.037720</td><td>0.037720</td><td>yes</td></tr>
<tr><td>S3</td><td>DTLZ2</td><td>1 (22)</td><td>0.072354</td><td>0.072354</td><td>yes</td></tr>
<tr><td>S3</td><td>DTLZ2</td><td>2 (23)</td><td>0.067132</td><td>0.067132</td><td>yes</td></tr>
<tr><td colspan="6">&hellip;</td></tr>
<tr><td>S3</td><td>DTLZ2</td><td>10 (31)</td><td>0.070201</td><td>0.070200</td><td><b>no</b></td></tr>
<tr><td colspan="6">&hellip;</td></tr>
<tr><td>S3</td><td>DTLZ2</td><td>20 (41)</td><td>0.060574</td><td>0.060574</td><td>yes</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Table 5 against S2.** Recomputing mean, SD (n−1) and CV from S2, 3 of 9 rows agree with Table 5 on all three; 5 of 9 agree on the mean. Pc=0.8/Pm=0.05 gives 0.0616 (printed 0.0622) and Pc=0.8/Pm=0.10 gives 0.0647 (printed 0.0659).
2. **Table 4 against S3.** The mean of each problem's 20 values equals the "Improved NSGA-II" entry to 6 decimals (4 of 4). SDs (n−1): 0.0065000, 0.0065001, 0.0650000, 0.0064802. The "NSGA-II" column has no raw data in either file.
3. **DTLZ2 mirror.** Run i + run i+10 = 0.130774 = 2 × 0.065387 for 9 of 10 pairs (0.130775 for the tenth, the cell that does not reproduce).
4. **DTLZ3 lattice.** 10 pairs of values sum to 2 × 0.993874. In sheet order, 0.993874 + 0.065 w / SD(w) with w = ±1, …, ±9, ±4.5 reproduces 19 of 20 cells (the order of the grid points in the sheet is not explained).
5. **DTLZ4.** Runs 1-11 and runs 12-20 are each in ascending order; the SD is 0.00648, not 0.0065.
6. **Coefficient of variation.** The S2 recipes use CVs of 9.0% and 7.2%; Table 5 prints 8.5% and 6.6% for those two rows.

## Not explained

- **10 cells of the replayed blocks.** S2 Pc=0.6/Pm=0.05 runs 14, 17, 18, 29, 30; S2 Pc=0.6/Pm=0.15 runs 14, 16, 29; S3 DTLZ1 run 1; S3 DTLZ2 run 10. All lie above the generated value, by 0.52 to 2.04 units of the last digit. The other cells of those blocks lie within ±0.5. Possible explanations: later edits to single cells, a further step in the authors' program, or slightly different parameters.
- **Seven of nine S2 combinations**, and **S3 DTLZ3 and DTLZ4.** No match in the `rngdetect` output (`screen/`) or in the correlation scan of seeds 0 and 1234 (`checks.py`, item 8). They may come from other generators or seeds, or from no generator.
- **Stream gaps.** Draws 0-149 of seed 0 other than 0-19, and draws 0-119 of seed 1234, match no published column.
- **Table 4 "NSGA-II" column.** No raw data.

## Open checks

- Obtain the authors' scripts and run logs for the 20- and 30-run experiments.
- Confirm that the journal's own S2 and S3 files equal the PMC copies used here.
- The paper names MATLAB R2024a; the matching streams are NumPy's.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | pone.0326455.s002.xlsx [IGD_results], column 'IGD' | `np.random.seed(0)`, then `np.random.normal(0.06330057933436857, 0.005694730669006381, 179)` | — | 164–178 | 11 of 14 |
| F1B2 | pone.0326455.s002.xlsx [IGD_results], column 'IGD' | `np.random.seed(0)`, then `np.random.normal(0.0633, 0.005697, 163)` | — | 150–162 | 13 of 13 |
| F2B1 | pone.0326455.s002.xlsx [IGD_results], column 'IGD' | `rng = np.random.default_rng(1234)`, then `rng.normal(0.0678008, 0.0048816, 135)` | — | 120–134 | 15 of 15 |
| F2B2 | pone.0326455.s002.xlsx [IGD_results], column 'IGD' | `rng = np.random.default_rng(1234)`, then `rng.normal(0.0678, 0.004883, 148)` | — | 136–147 | 12 of 12 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `s2_igd_robustness.csv`, `s3_igd_problems.csv` | the published values, transcribed from the two spreadsheets |
| `replay.py` | regenerates the four blocks with NumPy and compares every cell; writes `compare.csv` |
| `compare.csv` | published, generated (exact) and difference for the 100 cells of the four blocks |
| `checks.py` | the supporting observations above |
| `screen/` | saved `rngdetect` output for the nine S2 columns and the S3 problems |
| `requirements.txt` | `numpy` (`checks.py` also uses `openpyxl` if `sources/` is present) |
| `sources/` | the three spreadsheets; not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding statement). "The author(s) received no specific funding for this work."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
