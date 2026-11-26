# Phase 5 — Oracle SQL / PL/SQL summary

**Script:** `sql/student_analysis.sql`  
**Dialect:** Oracle (VARCHAR2, NUMBER, CREATE OR REPLACE, analytic RANK, DBMS_OUTPUT)  
**Live Oracle execution in this environment:** **NOT RUN**

Python Phase 4 numbers are the verification target after you import `data/cleaned/*.csv`.

## Tables and constraints

| Table | Grain | PK | FK | Notable checks |
|-------|-------|----|----|----------------|
| STUDENTS | 1 row / student | STUDENT_ID | — | gender M/F, dept CSE/ECE/ME, semester = 3 |
| ATTENDANCE | 1 row / student | STUDENT_ID | → STUDENTS | attended ≤ held, pct 0–100 |
| MARKS | 1 row / student × subject | (STUDENT_ID, SUBJECT_CODE) | → STUDENTS | marks NULL **or** 0–100; max_marks = 100 |

`MARKS.MARKS` is nullable on purpose (6 incomplete cells).

View `VW_STUDENT_OVERALL` computes overall average with `AVG(marks)` (NULLs ignored), plus low-attendance and at-risk flags as **separate** columns.

## Import (SQL Developer)

1. Run SECTION 1 (CREATE TABLE) in a non-SYS schema.  
2. Right-click **STUDENTS → Import Data** → `data/cleaned/students.csv` (header = yes).  
3. Repeat for ATTENDANCE, then MARKS. Parent first.  
4. Empty mark cells must stay **NULL**, not 0.  
5. Run the view, then Q01–Q16.

## Queries (expected results from Python, not from Oracle)

| ID | Question | Expected (cleaned data) |
|----|----------|-------------------------|
| Q01 | Total students | 150 |
| Q02 | Department counts | CSE 63, ECE 48, ME 39 |
| Q03 | Mean of student overall averages | 63.15 |
| Q04 | Mean attendance % | 79.88 |
| Q05 | Subject averages | MA201 56.87 … HS201 69.83 |
| Q06 | Highest subject | HS201 Professional Communication |
| Q07 | Lowest subject | MA201 Engineering Mathematics |
| Q08 | Attendance &lt; 75% | 22 |
| Q09 | At-risk | 15 |
| Q10 | Low attendance, not at-risk | 7 |
| Q11 | RANK() campus and department | ranking query |
| Q12 | Department performance | see Phase 4 table |
| Q13 | Pass / fail | Pass 137, Fail 13 |
| Q14 | Incomplete marks | 6 IDs listed in Phase 4 |
| Q15 | Grade mix | A 8, B 40, C 49, D 30, E 10, F 13, A+ 0 |
| Q16 | Dept below campus mean (HAVING) | depends on import rounding |

## PL/SQL

| Object | Purpose |
|--------|---------|
| `FN_ASSIGN_GRADE(p_avg)` | Returns A+…F using the SRS table |
| `PR_CLASSIFY_STUDENT(p_student_id)` | Prints result, grade, low-attendance, at-risk |

```sql
SET SERVEROUTPUT ON;
EXEC pr_classify_student('STU010');
SELECT fn_assign_grade(88.5) FROM dual;  -- A
SELECT fn_assign_grade(39.9) FROM dual;  -- F
```

## Verification status

| Item | Status |
|------|--------|
| SQL file created, Oracle syntax | COMPLETED BUT NOT EXECUTED on a database |
| CSV import | DOCUMENTED ONLY |
| Query expected values | Cross-checked with Python EDA |
| PL/SQL compile | NOT EXECUTED |

## Limitations

- No Oracle XE connection was available here.  
- Do not treat the “Expected” column as a live DBMS result.  
- After import, compare Q01–Q15 to Phase 4. Rounding of `NUMBER` vs Python float may differ at the 2nd decimal.
