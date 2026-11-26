# Intentional data-quality issues (raw files only)

These errors exist **only** in `data/raw/`. They are planted so Phase 3 cleaning can be demonstrated.
They are **not** present in the in-memory clean tables used to design attendance/marks logic.

Random seed: **42**.

| ID | Issue | File | Affected keys | Detail |
|----|-------|------|---------------|--------|
| DQ-01 | Missing Marks | `marks.csv` | STU083-CS201, STU123-MA201, STU002-HS201, STU117-EC201 | Marks cell empty |
| DQ-02 | Missing Student_Name | `students.csv` | STU056, STU110 | Student_Name left blank |
| DQ-03 | Duplicate student row | `students.csv` | STU143 | Entire row copied once |
| DQ-04 | Duplicate marks row | `marks.csv` | STU131-CS203 | Same Student_ID + Subject_Code twice |
| DQ-05 | Inconsistent department text | `students.csv` | STU055, STU116, STU023, STU126, STU078, STU042 | cse | Cse | Computer Science | ece | ECE | Mechanical |
| DQ-06 | Extra spaces / mixed case in names | `students.csv` | STU136, STU088, STU095 | leading spaces, ALL CAPS, trailing spaces |
| DQ-07 | Invalid marks | `marks.csv` | STU026-MA201=-5, STU105-CS201=112 | Value outside 0-100 |
| DQ-08 | Invalid attendance | `attendance.csv` | STU069, STU115 | STU069: Attended > Held; STU115: Attendance_Pct stored as 105.50 |
| DQ-09 | Inconsistent gender values | `students.csv` | STU052, STU135, STU054 | Male | f | female instead of M/F |

## Designed groups (from **clean** tables, before issues were planted)

Use these as the intended analytical populations. After cleaning, Phase 3/4 may differ slightly if missing/invalid marks change a student’s overall average.

- Students with attendance **< 75%** (Q5, separate list): **22**
- Of those, **at-risk** (Q6, <75% **and** overall < 50): **15**
- Low attendance but **not** at-risk (overall ≥ 50): **7**

### Low attendance IDs

STU010, STU012, STU018, STU030, STU035, STU040, STU053, STU060, STU064, STU072, STU080, STU081, STU084, STU089, STU092, STU098, STU103, STU119, STU137, STU148, STU149, STU150

### At-risk IDs (subset of the list above)

STU010, STU012, STU018, STU035, STU040, STU053, STU064, STU072, STU080, STU081, STU098, STU119, STU137, STU148, STU150

### Low attendance, not at-risk

STU030, STU060, STU084, STU089, STU092, STU103, STU149
