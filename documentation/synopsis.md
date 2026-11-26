# Project Synopsis

**Title:** Student Performance & Attendance Analysis  
**Domain:** Education / Data Analytics  
**Level:** B.Tech (2nd Year) Data Analytics Project  
**Duration:** 1 day (focused, presentable deliverable)

## 1. Problem Statement

Academic departments often hold student marks and attendance in separate files. Without a joined view, it is hard to see overall performance, subject weak spots, students below the 75% attendance rule, and students who need academic attention.

This project analyses a realistic (synthetic) student dataset using Python, Excel, Oracle SQL, and Power BI to answer those questions with tables, charts, and a small interactive dashboard.

## 2. Objectives

1. Analyse academic performance across subjects and departments.
2. Analyse attendance and list **all** students below the **75%** attendance threshold (this list stands on its own).
3. Check whether higher attendance tends to go with higher marks.
4. Flag **at-risk** students as a **separate, smaller group**: attendance **< 75%** and overall average **< 50**.

**Pass mark:** overall average **≥ 40** is a **simplified project analytical rule**, not an official college grading policy. It is only used so every tool (Python, SQL, Excel, Power BI) can be checked against the same number.

## 3. Scope (1-day)

**In scope**

- Synthetic data for about **150 students**, **3 departments**, **1 semester**, **5 subjects**.
- Three related files: Students, Attendance (semester summary), Marks (one row per student–subject).
- Python cleaning + exploratory analysis (Pandas, Matplotlib).
- Oracle SQL tables, ~10 analysis queries, one simple PL/SQL grade procedure.
- Excel checks (tables, formulas, PivotTables).
- Power BI 3-page report with DAX measures (built by the student from click-by-click instructions).

**Out of scope**

- Live college database, login portal, or web application.
- Daily period-wise attendance (too many rows for this deadline).
- Machine learning, prediction models, or APIs.
- Real personal data of students.

## 4. Proposed Solution (high level)

1. Design three CSV tables linked by `Student_ID`.
2. Generate believable synthetic data with a few **documented** data-quality errors.
3. Clean and analyse in Python; export cleaned CSVs.
4. Repeat key questions in Oracle SQL for verification.
5. Spot-check totals in Excel.
6. Model cleaned data in Power BI and present Overview, Academic, and At-Risk pages.

## 5. Tools

| Tool | Use in this project |
|------|---------------------|
| Python (Pandas, Matplotlib) | Cleaning, EDA, charts |
| Excel | Verification, PivotTables, conditional formatting |
| Oracle SQL / PL/SQL | Schema, queries, grade procedure |
| Power BI Desktop | Data model, DAX, 3-page dashboard |

## 6. Expected Outcomes

- Cleaned dataset and documented data dictionary.
- Answers to the eight analytical questions (see SRS).
- SQL script and Python notebooks that can be re-run.
- A Power BI report design the student can build in Desktop.
- Short documentation suitable for a lab/viva (synopsis, SRS, tests, insights).

## 7. Limitations (known from the start)

- Data is **synthetic**, not from a real college.
- Attendance is a **semester percentage**, not day-by-day.
- Correlation between attendance and marks is **descriptive**, not proof of cause.
- Power BI `.pbix` cannot be auto-generated here; instructions will be provided.

## 8. Approval checkpoint

Phase 1 delivers this synopsis, the SRS, and the dataset design. Dataset generation starts only after you approve Phase 1.
