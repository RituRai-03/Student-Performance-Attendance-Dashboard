# Phase 4 — EDA summary

**Notebook:** `python/eda.ipynb`  
**Executed:** yes, from project root  
**Data:** `data/cleaned/` only  
**Validation:** **ALL 10 CHECKS PASSED**

Missing marks: **not filled**. Student overall average = mean of valid papers. Six students have 4 valid papers.

## Actual metrics

| Metric | Value |
|--------|--------|
| Total students | **150** |
| Departments | CSE **63**, ECE **48**, ME **39** |
| Average attendance % | **79.88** |
| Average overall marks | **63.15** (median **64.85**) |
| Pass (overall ≥ 40, project rule) | **137** (**91.33%**) |
| Fail | **13** |
| Below 75% attendance (Q5) | **22** |
| At-risk (Q6 subset) | **15** |
| Low attendance, not at-risk | **7** |
| Incomplete marks | **6** (`STU002, STU026, STU083, STU105, STU117, STU123`) |
| Lowest subject | Engineering Mathematics **56.87** (MA201) |
| Highest subject | Professional Communication **69.83** (HS201) |
| Pearson corr(attendance, overall marks) | **0.668** |

### Grade distribution (SRS table)

| A+ | A | B | C | D | E | F |
|----|---|---|---|---|---|---|
| 0 | 8 | 40 | 49 | 30 | 10 | 13 |

### Department performance

| Department | Students | Avg marks | Avg attendance % | Pass rate % |
|------------|----------|-----------|------------------|-------------|
| CSE | 63 | 62.53 | 79.69 | 90.48 |
| ECE | 48 | 63.89 | 79.45 | 93.75 |
| ME | 39 | 63.24 | 80.72 | 89.74 |

### Subject averages (valid scores only)

| Subject | Average |
|---------|---------|
| Engineering Mathematics | 56.87 |
| Digital Electronics | 61.71 |
| Data Structures | 63.07 |
| Database Systems | 63.68 |
| Professional Communication | 69.83 |

Top overall: **STU143 Ananya Rao (CSE) 88.52** with 91.76% attendance.  
**STU105** is also near the top (**88.45**) but on **four** valid papers only — flag as incomplete.

## Charts created

Saved in `python/figures/`:

1. `01_department_distribution.png`
2. `02_subject_averages.png`
3. `03_overall_marks_distribution.png`
4. `04_attendance_distribution.png`
5. `05_attendance_vs_marks.png`
6. `06_grade_distribution.png`
7. `07_low_attendance_vs_atrisk.png`

Also wrote `data/cleaned/student_summary.csv` (one row per student, flags included) for Excel checks.

## Insights (from these numbers only)

1. High pass rate (**91.33%**) is expected because the pass cut-off is **40** (project rule, not college policy).
2. Mean attendance **79.88%** still leaves **22** students under 75%.
3. At-risk (**15**) is not the same list as low attendance (**22**); **7** students need attendance follow-up without the “low marks” label.
4. MA201 is the weakest paper (**56.87**); HS201 is strongest (**69.83**).
5. Attendance and marks are positively associated (**r = 0.668**). That is **not** proof that attendance causes marks; some fails have attendance above 80%.
6. No A+ grades; the mass of the class is grade **C**.
7. Six incomplete mark records must stay visible in any ranking.
8. Department mean marks are close (~62.5–63.9); CSE is largest after Phase 3 label mapping.

## How to re-run

```text
jupyter notebook python/eda.ipynb
```
