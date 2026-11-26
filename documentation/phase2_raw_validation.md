# Phase 2 — Raw data validation

**Overall:** ALL CHECKS PASSED

This is **generation QA**, not EDA. No charts and no insights beyond counts needed to prove the files are usable.

## Designed analytical counts (clean tables)

| Metric | Value | Note |
|--------|-------|------|
| Mean overall marks | 63.14 | Before planted errors |
| Mean attendance % | 79.79 | Before planted errors |
| Pass (overall ≥ 40, **project rule**) | 137 | Not official college policy |
| Fail (overall < 40) | 13 | Project rule |
| Below 75% attendance | 22 | Q5 list |
| At-risk (<75% and overall < 50) | 15 | Q6 subset |
| Below 75% but not at-risk | 7 | Must stay visible |
| Corr(attendance, overall marks) | 0.7 | Should be positive |

## Check results

| Check | Status | Expected | Actual | Notes |
|-------|--------|----------|--------|-------|
| clean_student_rows | **PASS** | 150 | 150 |  |
| clean_attendance_rows | **PASS** | 150 | 150 |  |
| clean_marks_rows | **PASS** | 750 | 750 |  |
| unique_student_ids | **PASS** | 150 | 150 |  |
| id_format | **PASS** | STU001-STU150 | ok |  |
| dept_cse | **PASS** | 60 | 60 |  |
| dept_ece | **PASS** | 50 | 50 |  |
| dept_me | **PASS** | 40 | 40 |  |
| attendance_ids_match_students | **PASS** | 1:1 all IDs | 150 |  |
| marks_ids_subset_students | **PASS** | all students have marks | 150 |  |
| five_subjects_each | **PASS** | 5 | 5 |  |
| no_orphan_attendance | **PASS** | 0 | 0 |  |
| no_orphan_marks | **PASS** | 0 | 0 |  |
| clean_marks_range_0_100 | **PASS** | 0-100 | 27.9 to 97.3 |  |
| clean_attendance_pct_matches_formula | **PASS** | Attended/Held*100 | match |  |
| clean_attended_le_held | **PASS** | True | True |  |
| low_attendance_count_18_25 | **PASS** | 18-25 | 22 |  |
| at_risk_count_12_18 | **PASS** | 12-18 | 15 |  |
| at_risk_is_subset_of_low_attendance | **PASS** | True | True |  |
| low_attendance_not_equal_at_risk | **PASS** | low_att > at_risk | low_att=22, at_risk=15 |  |
| raw_students_has_duplicate | **PASS** | 151 | 151 |  |
| raw_marks_has_duplicate | **PASS** | 751 | 751 |  |
| raw_attendance_rowcount | **PASS** | 150 | 150 |  |
| raw_unique_student_ids_still_150 | **PASS** | 150 | 150 |  |
| raw_missing_names | **PASS** | 2 | 2 |  |
| raw_missing_marks | **PASS** | 4 | 4 |  |
| raw_invalid_mark_count | **PASS** | 2 | 2 |  |
| raw_attended_gt_held | **PASS** | 1 | 1 |  |
| raw_attendance_pct_gt_100 | **PASS** | 1 | 1 |  |
| clean_attendance_marks_positive_corr | **PASS** | > 0.3 | 0.7 |  |

## How to re-run

```text
python python/generate_raw_data.py
```

The script overwrites the three raw CSVs and this report. Seed is fixed at 42.
