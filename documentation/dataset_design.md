# Dataset Design (Phase 1)

Phase 1 plan, updated after approval. Raw CSVs are generated in Phase 2 with seed **42**.

**Rule clarifications**

- Pass (overall average ≥ 40) is a **project analytical rule**, not an official college policy.
- **Low attendance** (attendance % < 75) and **at-risk** (attendance % < 75 **and** overall average < 50) are two different groups. Always count them separately.

## 1. Size (chosen for a 1-day project)

| Item | Value | Why |
|------|--------|-----|
| Students | **150** | Enough for charts and % rates; small enough to inspect in Excel |
| Departments | 3 | CSE, ECE, ME |
| Semester | 3 only | One snapshot; avoids a date dimension unless we truly need it |
| Gender | M / F | Simple demographic slice |
| Subjects | 5 | Enough for “highest / lowest subject” |
| Attendance rows | 150 | One semester summary per student |
| Marks rows | 750 | 150 × 5 |

**Not used:** daily attendance (~150 × 90 days). That would slow Excel/Power BI and add little for the eight questions.

## 2. Relational model

```
STUDENTS (1) ──── (1) ATTENDANCE
    │
    │ (1)
    │
    └── (many) MARKS
```

- Power BI / SQL: **Students** is the dimension; **Attendance** is a 1:1 fact-style table; **Marks** is a 1:many fact table.
- Star-schema view: `dim_student` + `fact_attendance` + `fact_marks`. Attendance can stay a separate table (1:1) rather than being merged, so SQL JOINs stay visible for the viva.

No date table is required (no daily dates). If Power BI needs a semester label, it will come from a column on Students, not a calendar table.

## 3. Table: Students (`students.csv`)

Grain: **one row per student**. Primary key: `Student_ID`.

| Column | Type | Rules | Example |
|--------|------|--------|---------|
| Student_ID | VARCHAR2(10) | PK, `STU001`–`STU150` | STU042 |
| Student_Name | VARCHAR2(80) | Not null (after clean) | Ananya Sharma |
| Gender | CHAR(1) | M or F after clean | F |
| Department | VARCHAR2(10) | CSE, ECE, or ME after clean | CSE |
| Semester | NUMBER(1) | Always 3 | 3 |
| Section | CHAR(1) | A, B, or C | B |
| Email | VARCHAR2(80) | `{id}@college.edu` | stu042@college.edu |

**Counts (planned):** CSE 60, ECE 50, ME 40 (uneven on purpose so department charts are not identical).

## 4. Table: Attendance (`attendance.csv`)

Grain: **one row per student per semester**. PK: `Student_ID` (also FK → Students).

| Column | Type | Rules | Example |
|--------|------|--------|---------|
| Student_ID | VARCHAR2(10) | PK/FK | STU042 |
| Semester | NUMBER(1) | 3 | 3 |
| Classes_Held | NUMBER(3) | 80–90 | 86 |
| Classes_Attended | NUMBER(3) | 0 to Classes_Held | 71 |
| Attendance_Pct | NUMBER(5,2) | Computed: Attended/Held×100 | 82.56 |

`Attendance_Pct` will be **recalculated in Python** from Held and Attended so we can show a data-quality check if the raw file is slightly off.

## 5. Table: Marks (`marks.csv`)

Grain: **one student + one subject**. PK: (`Student_ID`, `Subject_Code`). FK: `Student_ID` → Students.

| Column | Type | Rules | Example |
|--------|------|--------|---------|
| Student_ID | VARCHAR2(10) | FK | STU042 |
| Subject_Code | VARCHAR2(10) | See list | CS201 |
| Subject_Name | VARCHAR2(40) | Matches code | Data Structures |
| Marks | NUMBER(5,1) | Valid range 0–100 after clean | 74.0 |
| Max_Marks | NUMBER(3) | Always 100 | 100 |

### Subject list (same for all departments — simpler for 1 day)

| Code | Name |
|------|------|
| CS201 | Data Structures |
| CS203 | Database Systems |
| MA201 | Engineering Mathematics |
| EC201 | Digital Electronics |
| HS201 | Professional Communication |

Using the same five subjects for CSE/ECE/ME is a **deliberate simplification** so subject comparison is fair. This will be listed as a limitation.

## 6. How values will be generated (logical, not pure random)

Generation script (Phase 2) will:

1. Create 150 IDs and Indian-style names.
2. Draw a **student ability** value and an **attendance tendency** that are **positively correlated** (higher attendance students tend to score higher), plus noise.
3. Convert tendency → `Classes_Attended` given `Classes_Held`.
4. Convert ability + subject difficulty → marks:
   - MA201 slightly harder (lower mean)
   - HS201 slightly easier (higher mean)
   - Others near the middle
5. Plant **known groups** so Q5–Q8 are demonstrable:
   - ~18–25 students with attendance **< 75%**
   - ~12–18 **at-risk** (attendance < 75% **and** overall < 50)
   - A few high-attendance / low-marks and low-attendance / high-marks exceptions (so the scatter is not a perfect line)

Exact counts will be reported **after generation**, not guessed in the insights document.

## 7. Intentional data-quality issues (raw files only)

Kept **small** so cleaning is visible in a viva without wasting the day.

| ID | Issue | Where | Planned volume |
|----|--------|--------|----------------|
| DQ-01 | Missing `Marks` | marks.csv | 4 cells |
| DQ-02 | Missing `Student_Name` | students.csv | 2 rows |
| DQ-03 | Duplicate student row | students.csv | 1 extra copy of one ID |
| DQ-04 | Duplicate marks row | marks.csv | 1 extra student–subject pair |
| DQ-05 | Inconsistent department text | students.csv | mix of `CSE`, `cse`, `Cse `, `Computer Science` (about 6 rows) |
| DQ-06 | Extra spaces / mixed case in names | students.csv | a few rows |
| DQ-07 | Invalid marks (`-5` or `112`) | marks.csv | 2 rows |
| DQ-08 | Invalid attendance (`Classes_Attended` > `Classes_Held`, or `Attendance_Pct` > 100) | attendance.csv | 2 rows |
| DQ-09 | Gender as `Male` / `f` instead of M/F | students.csv | 3 rows |

**Cleaning policy (to implement in Phase 3):**

| Issue | Action |
|-------|--------|
| Duplicate Student_ID / student–subject | Keep first row; drop extras |
| Missing name | Fill as `Unknown` **or** drop if ID cannot be used — **prefer fill `Unknown`** so attendance/marks still join |
| Missing marks | Leave as null in a QA report; for **analysis averages**, exclude that subject attempt (do not invent marks) |
| Invalid marks (<0 or >100) | Set to null (same as missing for averages) |
| Attended > Held | Cap Attended at Held, then recompute % |
| Department variants | Map to CSE / ECE / ME |
| Gender | Map to M / F |

These rules will be repeated in the cleaning notebook so SQL/DAX use **cleaned** data only.

## 8. Derived fields (cleaned / analysis layer — not in raw CSVs)

| Field | Source | Rule |
|-------|--------|------|
| Attendance_Pct_Clean | Attendance | Attended / Held × 100 |
| Overall_Avg | Marks | Mean of valid subject marks |
| Result | Overall_Avg | Pass if ≥ 40 else Fail (**project rule only**) |
| Grade | Overall_Avg | Table in SRS §1.4 |
| Low_Attendance_Flag | Attendance | Y if % < 75 (Q5 — full low-attendance list) |
| At_Risk_Flag | Both | Y if Low_Attendance_Flag **and** Overall_Avg < 50 (Q6 — subset) |

Phase 2 does **not** export a cleaned summary file. The three raw CSVs are the source files. A cleaned summary may be added in Phase 3.

## 9. Phase 2 files (created)

```
data/raw/students.csv
data/raw/attendance.csv
data/raw/marks.csv
python/generate_raw_data.py
documentation/data_dictionary.md
documentation/intentional_data_issues.md
documentation/phase2_raw_validation.md
```

Random seed will be fixed (for example `42`) so regenerating CSVs produces the same IDs and the same planted errors.

## 10. What will *not* be in the dataset

- Phone numbers, photos, real emails of real people
- Fee / scholarship data
- Faculty table (not needed for the eight questions)
- Multiple years or multiple campuses
