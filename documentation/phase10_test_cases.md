# Phase 10 — Test cases

**Rules:** Actual results are filled only when the test was run. Power BI, Excel, and live Oracle tests are **NOT EXECUTED** in this environment.

Python tests used `data/cleaned/` after Phase 3 and the executed Phase 4 notebook (26 Nov 2026).

Pass = overall ≥ 40 (project rule). Low attendance = % &lt; 75. At-risk = low attendance **and** overall &lt; 50.

| Test ID | Test name | Input / condition | Expected result | Actual result | Status |
|---------|-----------|-------------------|-----------------|---------------|--------|
| TC-01 | Student ID uniqueness (cleaned) | `students.csv` Student_ID | 150 unique IDs, 150 rows | 150 unique, 150 rows | **PASS** (Python) |
| TC-02 | Duplicate handling (raw vs clean) | Raw students 151 rows, STU143 twice | Clean keeps one STU143 | Raw 151, clean 150, STU143 count = 1 | **PASS** (Python) |
| TC-03 | Missing names | STU056, STU110 in cleaned students | Name = `Unknown` | Both `Unknown` | **PASS** (Python) |
| TC-04 | Missing marks retained | STU083-CS201, STU123-MA201, STU002-HS201, STU117-EC201 | Marks NaN, not 0 | 4 original NaNs still NaN | **PASS** (Python) |
| TC-05 | Invalid marks to NaN | STU026-MA201 was -5; STU105-CS201 was 112 | NaN after clean | Both NaN; 6 NaN marks total | **PASS** (Python) |
| TC-06 | Attendance cap | STU069 raw attended &gt; held | Attended ≤ held; % recalculated | 87/87, 100.00% | **PASS** (Python) |
| TC-07 | Attendance percentage formula | All cleaned attendance rows | Pct = round(Attended/Held×100, 2) | All rows match | **PASS** (Python Phase 4 check) |
| TC-08 | No orphan IDs | Attendance and marks vs students | Empty orphan sets | Empty | **PASS** (Python) |
| TC-09 | Five subject rows each | Marks grouped by Student_ID | 5 rows × 150 = 750 | min=5, 750 rows | **PASS** (Python) |
| TC-10 | Average marks | Mean of student overall averages (NaN skipped per student) | ~63.15 | **63.15** | **PASS** (Python EDA) |
| TC-11 | Pass rate | Overall ≥ 40 | 137 / 150 = 91.33% | 137, 91.33% | **PASS** (Python EDA) |
| TC-12 | Low attendance list | Attendance_Pct &lt; 75 | 22 students | **22**; IDs match Phase 4 list | **PASS** (Python EDA) |
| TC-13 | At-risk classification | &lt;75% and overall &lt; 50 | 15 students; subset of the 22 | **15**; 15+7=22 | **PASS** (Python EDA) |
| TC-14 | Incomplete-mark students | COUNT valid marks &lt; 5 | 6 IDs | STU002, STU026, STU083, STU105, STU117, STU123 | **PASS** (Python EDA) |
| TC-15 | Subject ranking | AVG(Marks) by subject | Lowest MA201, highest HS201 | 56.87 vs 69.83 | **PASS** (Python EDA) |
| TC-16 | SQL Q01–Q15 vs Python | Same rules after Oracle import | Same counts as Phase 4 | Not run on Oracle | **NOT EXECUTED** |
| TC-17 | DAX Total Students | No slicer | 150 | Not run in Desktop | **NOT EXECUTED** |
| TC-18 | DAX at-risk and low attendance | No slicer | 22 and 15, not equal | Not run in Desktop | **NOT EXECUTED** |
| TC-19 | Department slicer | Filter CSE | KPIs recompute for 63 students | Not run in Desktop | **NOT EXECUTED** |
| TC-20 | Drill-through | Right-click student → Student detail | Page filters to one ID, five mark rows | Not run in Desktop | **NOT EXECUTED** |
| TC-21 | Excel COUNTIF at-risk | `tblSummary` | 15 | Not run in Excel | **NOT EXECUTED** |
| TC-22 | Raw files unchanged | Raw students row count after Phase 3–4 | Still 151 | 151 | **PASS** (Python) |

## Cross-tool comparison (intended)

| Metric | Python (verified) | SQL | Excel | Power BI |
|--------|-------------------|-----|-------|----------|
| Students | 150 | expected 150 | expected 150 | expected 150 |
| Pass rate | 91.33% | not run | not run | not run |
| Below 75% | 22 | not run | not run | not run |
| At-risk | 15 | not run | not run | not run |

After you run SQL Developer, Excel formulas, and Power BI cards, fill TC-16 to TC-21 with the numbers you see. They must match Python or you document the rounding difference.
