# Student Performance & Attendance Analysis  
## Final project report (B.Tech Data Analytics)

### 1. Title

Student Performance & Attendance Analysis

### 2. Abstract

This project analyses a synthetic but realistic semester-3 dataset of **150** students (CSE, ECE, ME) across five subjects. Data were generated with a fixed seed, cleaned in Python, explored with Pandas and Matplotlib, and prepared for Oracle SQL, Excel, and Power BI. Using the **project** pass rule (overall average ≥ 40), **91.33%** of students pass. **22** students have attendance below 75%; **15** of those are at-risk (attendance &lt; 75% and overall &lt; 50). Engineering Mathematics is the weakest subject (mean **56.87**). Missing marks were never invented. Live Oracle, Excel, and Power BI Desktop runs are specified in guides; they were **not** executed in the development environment that produced this report.

### 3. Problem statement

Marks and attendance often sit in separate files. Without a join, faculty cannot reliably list low-attendance students, at-risk students, weak subjects, or the attendance–marks pattern.

### 4. Objectives

1. Describe academic performance by subject and department.  
2. List students below 75% attendance.  
3. Describe the association between attendance and overall marks.  
4. List at-risk students with a documented rule, separately from the low-attendance list.

### 5. Scope

In: synthetic CSVs, Python cleaning + EDA, Oracle script, Excel/Power BI instructions, tests, viva notes.  
Out: web app, ML, daily attendance, live college database, official exam ordinances.

### 6. Dataset description

| Table | Cleaned rows | Grain |
|-------|----------------|-------|
| students | 150 | student |
| attendance | 150 | student, semester 3 |
| marks | 750 | student × subject |

Shared key: `Student_ID` (`STU001`–`STU150`). Subjects: CS201 Data Structures, CS203 Database Systems, MA201 Engineering Mathematics, EC201 Digital Electronics, HS201 Professional Communication.

### 7. Data dictionary summary

See `documentation/data_dictionary.md`. Main fields: Student_ID, Student_Name, Gender, Department, Semester, Section, Classes_Held, Classes_Attended, Attendance_Pct, Subject_Code, Subject_Name, Marks, Max_Marks.

### 8. Data-quality issues

Nine **planted** issues in `data/raw/` only (duplicates, missing names/marks, department/gender text, invalid marks, invalid attendance). Listed in `intentional_data_issues.md`. Raw files were not overwritten.

### 9. Cleaning methodology

`python/data_cleaning.ipynb` (executed, 17/17 checks passed): drop duplicate keys; fill unknown names; map department/gender; cap attended; recalculate %; set invalid marks to NaN. Details: `phase3_cleaning_validation.md`.

### 10. Python EDA methodology

`python/eda.ipynb` (executed, 10/10 checks passed): join cleaned tables; overall average = mean of valid marks; flags for incomplete, pass/fail, low attendance, at-risk; seven Matplotlib figures in `python/figures/`.

### 11. SQL analysis

`sql/student_analysis.sql` — Oracle DDL, view, 16 queries, `FN_ASSIGN_GRADE`, `PR_CLASSIFY_STUDENT`. **Not executed** on a database. Expected counts match Phase 4.

### 12. Excel analysis

`documentation/phase6_excel_guide.md` — tables, COUNTIF, PivotTables. **Not executed** in Excel.

### 13. Power BI data model

Students (1) → Attendance (1); Students (1) → Marks (\*). No date table. Guides: phases 7–9. **No .pbix** in the repo.

### 14. Dashboard description (to be built in Desktop)

Page 1 Overview KPIs; Page 2 subjects and top students; Page 3 attendance, at-risk, scatter, drill-through student detail.

### 15. Actual findings (Python)

- Mean overall **63.15**, mean attendance **79.88%**, pass **137/150**.  
- Low attendance **22**, at-risk **15**, low attendance only **7**.  
- Subject range **56.87–69.83**.  
- Grades: A 8, B 40, C 49, D 30, E 10, F 13, A+ 0.  
- r(attendance, marks) = **0.668** (association, not cause).  
- Incomplete marks: **6** students.

### 16. Recommendations

Two mentoring lists; MA201 support; do not rank incomplete records; keep the pass-threshold disclaimer on every dashboard.

### 17. Testing results

TC-01–TC-15 and TC-22 **PASS** in Python. TC-16–TC-21 **NOT EXECUTED** (Oracle / Excel / Power BI GUI).

### 18. Limitations

Synthetic data; mapped departments changed headcount vs 60/50/40; no live Oracle; no Desktop verification; simplified pass rule.

### 19. Future improvements

Real anonymised data; daily attendance; live SQL run; saved PBIX and screenshots; per-subject pass criteria if a college provides them.

### 20. Conclusion

The pipeline from raw CSV to cleaned tables and documented KPIs is reproducible in Python. The eight analytical questions have numeric answers on cleaned data. Completing Excel checks and the Power BI report on a student PC is the remaining practical work (about 2–3 hours).
