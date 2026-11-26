# Software / Project Requirements Specification (SRS)

**Project:** Student Performance & Attendance Analysis  
**Document type:** Lightweight SRS for a B.Tech Data Analytics lab project  
**Version:** 1.1 (Phase 2 — approved design + two rule clarifications)

## 1. Introduction

### 1.1 Purpose

Define what this analytics project must do, what it will not do, and how success will be judged. The “system” is a **repeatable analysis pipeline** (CSV → Python → SQL → Excel → Power BI), not a software product with users logging in.

### 1.2 Intended audience

- Student (developer/analyst)
- Faculty evaluator / viva panel

### 1.3 Definitions

| Term | Meaning used in this project |
|------|------------------------------|
| Attendance % | `(Classes_Attended / Classes_Held) * 100`, stored and analysed at **semester** level |
| Overall marks | Average of a student’s valid subject marks (after cleaning) |
| Pass | Overall average marks **≥ 40** |
| Fail | Overall average marks **< 40** |
| Low attendance | Attendance % **< 75** — tracked as its **own** list/flag |
| Low marks | Overall average marks **< 50** |
| At-risk student | **Intersection only:** low attendance **AND** low marks. This is a subset of the low-attendance list, not a replacement for it. |
| Grade | Letter grade from overall average (see grading table) |

**Pass threshold — project rule, not college policy:**  
The cut-off **overall average ≥ 40 ⇒ Pass** is a **simplified analytical rule for this project**. It is **not** an official university/college ordinance, credit-rule, or exam-cell policy. It exists so Python, SQL, Excel, and DAX all use the **same** number and can be tested. A real campus may use subject-wise passing, grace marks, or a different percentage.

**Two separate attention lists (do not collapse them):**

1. **Below 75% attendance** — every student with attendance % < 75 (Q5).  
2. **At-risk** — only students with attendance % < 75 **and** overall average < 50 (Q6).  

A student can be below 75% attendance and **not** at-risk if their overall average is ≥ 50. Dashboards and SQL must show both groups.

### 1.4 Grading criteria (to be used in Python, SQL/PLSQL, and DAX)

| Overall average | Grade | Remark |
|-----------------|-------|--------|
| 90–100 | A+ | Outstanding |
| 80–89.99 | A | Excellent |
| 70–79.99 | B | Good |
| 60–69.99 | C | Average |
| 50–59.99 | D | Below average |
| 40–49.99 | E | Pass (needs support) |
| 0–39.99 | F | Fail |

Marks themselves are on a **0–100** scale per subject.

## 2. Overall description

### 2.1 Product perspective

Standalone academic project using files and desktop tools. No production database connection is required until the student runs the Oracle script locally (optional if Oracle XE is not installed; the `.sql` file is still a deliverable).

### 2.2 Users

| Role | Need |
|------|------|
| Analyst (student) | Clean data, run EDA, write SQL, build dashboard |
| Faculty | Read insights, check methods, ask viva questions |

### 2.3 Assumptions

- One semester snapshot (Semester 3) is enough for the story.
- Five common subjects are enough to compare “subject-wise” performance.
- Faculty will accept synthetic data if generation rules are documented.
- Oracle may be demonstrated with script + screenshots if a live instance is unavailable.

### 2.4 Constraints

- One-day build: keep volume ~150 students, not 10,000.
- Beginner–intermediate Python only (Pandas + Matplotlib).
- No ML, no web app, no extra APIs.

## 3. Functional requirements

| ID | Requirement | Maps to |
|----|-------------|---------|
| FR-01 | Load Students, Attendance, and Marks from CSV | Python |
| FR-02 | Detect missing values, duplicates, invalid marks, invalid attendance, inconsistent text | Python cleaning |
| FR-03 | Correct types, normalise text, handle invalid rows using documented rules | Python cleaning |
| FR-04 | Export cleaned CSVs to `data/cleaned/` | Python |
| FR-05 | Compute overall average marks, pass rate, grade distribution | Python, SQL, DAX |
| FR-06 | Compute average attendance and list **all** students with attendance < 75% (independent of marks) | Python, SQL, DAX |
| FR-07 | Compute subject-wise average marks; identify highest and lowest subjects | Python, SQL, DAX |
| FR-08 | Identify at-risk students using the rule in §1.3 | Python, SQL, DAX |
| FR-09 | Show attendance vs overall marks (scatter + simple correlation) | Python, Power BI |
| FR-10 | Provide Oracle DDL (PKs, FKs, constraints) and ~10 analysis queries | SQL |
| FR-11 | Provide one PL/SQL procedure that returns a grade from a marks value | PL/SQL |
| FR-12 | Provide Excel steps for table + Pivot verification | Excel |
| FR-13 | Provide Power BI model, DAX, and 3-page report instructions | Power BI |

## 4. Analytical questions (must be answered)

| # | Question | Primary output |
|---|----------|----------------|
| Q1 | What is the overall academic performance of students? | Mean/median overall marks, grade mix |
| Q2 | What is the average attendance percentage? | KPI + histogram |
| Q3 | Which subjects have the highest and lowest average marks? | Subject bar chart |
| Q4 | What percentage of students pass? | Pass rate KPI |
| Q5 | Which students have attendance below 75%? | Filtered table |
| Q6 | Which students have both low attendance and low marks? | At-risk table |
| Q7 | Is there a relationship between attendance and academic performance? | Scatter + correlation (descriptive) |
| Q8 | Which students and subjects require attention? | At-risk list + weakest subjects |

## 5. Non-functional requirements

| ID | Requirement |
|----|-------------|
| NFR-01 | Python scripts/notebooks must run on a typical student laptop with Pandas and Matplotlib. |
| NFR-02 | Cleaning rules must be written so a faculty member can re-check counts. |
| NFR-03 | SQL must use Oracle syntax (not MySQL/PostgreSQL). |
| NFR-04 | Charts must have titles, axis labels, and legends where needed. |
| NFR-05 | Documentation must stay short enough to read before a viva. |

## 6. Data requirements (summary)

Full field list is in `dataset_design.md`. Summary:

- **Students** — one row per student (grain: student).
- **Attendance** — one row per student for the semester (grain: student).
- **Marks** — one row per student per subject (grain: student × subject).
- Shared key: `Student_ID` (format `STU001` … `STU150`).

Intentional raw-data issues (few, documented in Phase 2): missing values, one duplicate, mixed department spelling, one invalid mark, one invalid attendance.

## 7. External interfaces

- Input: CSV files in `data/raw/`.
- Output: cleaned CSV in `data/cleaned/`, charts from notebooks, SQL script, Power BI report (student-built), Markdown docs.

No REST APIs.

## 8. Acceptance criteria (Phase 1 agreement)

The project is complete when:

1. Cleaned data exists and matches documented cleaning rules.
2. All eight analytical questions have a number or named list from **cleaned** data (not guessed).
3. Oracle script is present and internally consistent with the same business rules.
4. Excel and Power BI instructions use the **actual** table/column names.
5. Test cases exist; results are filled only after real runs.

## 9. Out of scope (explicit)

- Predicting next-semester marks.
- Face-recognition or biometric attendance.
- Role-based security in Power BI Service.
- Publishing to the Power BI cloud (Desktop file is enough).
