# Phase 3 — Cleaning validation

**Notebook:** `python/data_cleaning.ipynb`  
**Executed:** yes (from project root, 26 Nov 2026)  
**Overall:** **ALL 17 CHECKS PASSED**

Raw files in `data/raw/` were **not** overwritten (students.csv still has 151 rows).

## Cleaning rules used (no invented marks)

| Issue | Action taken |
|-------|----------------|
| Duplicate student / marks key | Keep first row, drop extra |
| Missing name | Fill `Unknown` |
| Name spaces / ALL CAPS | Strip + Title Case |
| Department variants | Map to `CSE` / `ECE` / `ME` |
| Gender variants | Map to `M` / `F` |
| Attended > Held | Cap attended at held, then recalculate `%` |
| Wrong stored `%` | Recalculate **every** row: `round(Attended/Held*100, 2)` |
| Missing marks | Leave **NaN** |
| Marks &lt; 0 or &gt; 100 | Set to **NaN** (not 0, not average) |

## Detection vs documentation

All **9** planted issues were found. No extra planted issues were assumed.

| ID | Found | Handling |
|----|-------|----------|
| DQ-01 | STU083-CS201, STU123-MA201, STU002-HS201, STU117-EC201 blank | Left NaN |
| DQ-02 | STU056, STU110 blank names | `Unknown` |
| DQ-03 | STU143 duplicated | One row kept |
| DQ-04 | STU131-CS203 duplicated | One row kept |
| DQ-05 | STU055, STU116, STU023, STU126, STU078, STU042 odd department text | Canonical codes |
| DQ-06 | STU136, STU088, STU095 spaces/caps | Strip + Title Case |
| DQ-07 | STU026-MA201 = -5, STU105-CS201 = 112 | Set to NaN |
| DQ-08 | STU069 attended &gt; held; STU115 stored 105.50 | STU069 attended capped to 87/87 = 100%; STU115 % recalculated to **78.75** (63/80) |
| DQ-09 | STU052, STU135, STU054 | M/F |

## After-cleaning checks (actual run)

| Check | Status | Actual |
|-------|--------|--------|
| Unique student IDs / 150 rows | PASS | 150 |
| No duplicate student IDs | PASS | 0 |
| Attendance 150 rows, 1:1 with students | PASS | 150 / 150 |
| No orphan attendance IDs | PASS | 0 |
| No orphan marks IDs | PASS | 0 |
| Every student has marks | PASS | True |
| 5 subject rows each (750 rows) | PASS | min=5, rows=750 |
| Marks are NaN or 0–100 | PASS | True |
| No remaining invalid marks | PASS | True |
| Classes_Held &gt; 0 | PASS | True |
| Attended ≤ Held | PASS | True |
| Attendance_Pct matches formula | PASS | True |
| Attendance_Pct in 0–100 | PASS | True |
| Departments only CSE/ECE/ME | PASS | CSE, ECE, ME |
| Gender only M/F | PASS | F, M |
| No blank names | PASS | True |
| NaN marks remaining | PASS | **6** (4 missing + 2 invalid) |

## Before vs after (actual)

| Metric | Before (raw) | After (cleaned) |
|--------|--------------|-----------------|
| students rows | 151 | 150 |
| unique student IDs | 150 | 150 |
| duplicate student IDs | 1 | 0 |
| names filled as Unknown | 2 missing | 2 Unknown |
| non-standard department rows | 6 | 0 |
| non-standard gender rows | 3 | 0 |
| attendance rows | 150 | 150 |
| attended &gt; held | 1 | 0 |
| attendance % &gt; 100 | 1 | 0 |
| marks rows | 751 | 750 |
| duplicate mark keys | 1 | 0 |
| missing marks (NaN) | 4 | 6 |
| marks &lt; 0 or &gt; 100 | 2 | 0 |

## Note on department counts

After mapping free-text departments, unique-student counts are **CSE 63, ECE 48, ME 39** (not the original 60/50/40). That is expected: labels such as `Computer Science` and `Mechanical` were mapped to canonical codes without guessing the student’s “true” original department. Phase 4 should use these cleaned counts.

## How to re-run

From the project root:

```text
jupyter notebook python/data_cleaning.ipynb
```

or:

```text
jupyter nbconvert --to notebook --execute python/data_cleaning.ipynb --output data_cleaning.ipynb --output-dir python
```

## Cleaned outputs

- `data/cleaned/students.csv`
- `data/cleaned/attendance.csv`
- `data/cleaned/marks.csv`
- `data/cleaned/cleaning_summary.csv` (before/after table)
