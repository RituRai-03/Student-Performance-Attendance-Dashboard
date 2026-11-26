# Student Performance & Attendance Analysis

B.Tech (2nd year) data analytics project: academic performance, semester attendance, and a documented **at-risk** rule on a 150-student synthetic dataset.

Phases 1–4 (definition, data, cleaning, Python EDA) are implemented and **executed**. Oracle SQL, Excel, and Power BI are supplied as scripts and click-by-click guides (Desktop not run in the repo environment).

## Problem

Marks and attendance are stored apart. This project joins them to answer: overall performance, attendance vs 75%, weak subjects, pass rate, and who needs attention.

## Objectives

1. Subject-wise and department-wise performance  
2. Students below **75%** attendance (own list)  
3. Association between attendance and marks (not causation)  
4. **At-risk** students: attendance &lt; 75% **and** overall average &lt; 50  

**Pass (overall ≥ 40) is a project analytical rule, not official college policy.**

## Tools

Python (Pandas, Matplotlib) · Excel · Oracle SQL/PLSQL · Power BI Desktop

## Dataset

| File | Cleaned rows |
|------|----------------|
| `data/cleaned/students.csv` | 150 |
| `data/cleaned/attendance.csv` | 150 |
| `data/cleaned/marks.csv` | 750 (5 subjects × 150) |

Departments after cleaning: CSE 63, ECE 48, ME 39. Semester 3 only. Generator: `python/generate_raw_data.py` (seed **42**). Do not regenerate unless you intend to replace raw files.

## Folder structure

```text
data/raw/                 original CSVs (do not edit)
data/cleaned/             cleaned CSVs + student_summary.csv
python/                   generate_raw_data.py, data_cleaning.ipynb, eda.ipynb, figures/
sql/student_analysis.sql
powerbi/dashboard_instructions.md
documentation/            synopsis, SRS, guides, tests, report, viva
README.md
```

## Workflow

Raw CSV → Python clean → Python EDA → (optional) Oracle import → Excel spot-check → Power BI report.

### Python

From the **project root**:

```text
python python/generate_raw_data.py          # only if you must rebuild raw data
jupyter notebook python/data_cleaning.ipynb
jupyter notebook python/eda.ipynb
```

Requires: `pandas`, `matplotlib`, `notebook` (and `numpy`).

### Oracle SQL

Open `sql/student_analysis.sql` in SQL Developer. Create tables, import **cleaned** CSVs (students first), run queries. Expected counts are in `documentation/phase5_sql_summary.md`. **Not executed** against a live database in this repo.

### Excel

Follow `documentation/phase6_excel_guide.md` using cleaned CSVs / `student_summary.csv`. **Not executed** here.

### Power BI

1. `documentation/phase7_powerbi_modeling_guide.md`  
2. `documentation/phase8_dax_measures.md`  
3. `documentation/phase9_powerbi_report_guide.md`  

Save your file as `powerbi/Student_Performance_Attendance.pbix` locally. **No PBIX is committed.**

## Actual insights (Python EDA)

- Average marks **63.15**, average attendance **79.88%**, pass rate **91.33%** (137/150)  
- Below 75% attendance: **22**; at-risk: **15**; low attendance only: **7**  
- Lowest subject: Engineering Mathematics **56.87**; highest: Professional Communication **69.83**  
- Attendance vs marks Pearson **r = 0.668** (association only)  
- **6** students have incomplete marks (NaN not filled)  

Charts: `python/figures/`.

## Dashboard screenshots

*Add PNGs under `documentation/screenshots/` after you build the report in Power BI Desktop.*

## Testing

See `documentation/phase10_test_cases.md`. Python cases TC-01–TC-15 and TC-22 passed. SQL/Excel/Power BI GUI cases are NOT EXECUTED until you run them.

## Limitations

Synthetic data; semester-level attendance; simplified pass rule; Oracle/Excel/Power BI not live-verified here.

## Conclusion

The project delivers a reproducible Python analysis and a full instruction pack to reproduce KPIs in SQL, Excel, and Power BI with the same business rules.

More: `documentation/final_project_report.md` · viva: `documentation/viva_questions.md`
