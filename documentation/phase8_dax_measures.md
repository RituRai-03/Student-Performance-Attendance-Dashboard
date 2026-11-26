# Phase 8 — DAX measures

**Status:** **DOCUMENTED ONLY** (not executed in Power BI Desktop).  
**Python targets** (cleaned data, Phase 4): use these to verify after you create the measures.

Create measures on a dedicated table:

1. **Home → Enter data** → one column `Name` with one row `_Measures` → Load.  
2. Rename the table `_Measures`.  
3. Right-click `_Measures` → **New measure**.  
4. Paste one measure at a time. Hide the dummy `Name` column.

Alternatively, right-click **Students → New measure**. Putting them on `_Measures` keeps the model tidy.

`AVERAGE(Marks[Marks])` in DAX **skips blanks**, like pandas. Do **not** use 0 for missing marks.

Student-level averages use `AVERAGEX(Students, ...)` so students with five mark rows are **not** counted five times in a campus mean.

---

## 1. Total Students

```dax
Total Students = DISTINCTCOUNT ( Students[Student_ID] )
```

Counts unique students, not mark rows.  
**Verify:** KPI = **150** (no slicer).

## 2. Average Attendance %

```dax
Average Attendance % = AVERAGE ( Attendance[Attendance_Pct] )
```

Mean of the semester attendance column (one row per student).  
**Verify:** about **79.88**. Format: Decimal / percentage only if you stored 0.80 — here the column is already 0–100, so format as **Decimal number, 2 decimals** and add “%” in the title, **or** divide by 100 and use Percentage format. Easiest: keep 79.88 as a number and title the card “Avg attendance %”.

## 3. Average Marks (student-level)

```dax
Average Marks =
AVERAGEX (
    Students,
    CALCULATE ( AVERAGE ( Marks[Marks] ) )
)
```

For each student, average of **valid** papers; then average those student averages.  
**Verify:** about **63.15**.  
If you used `AVERAGE(Marks[Marks])` alone you would weight students with more valid papers slightly differently; use the `AVERAGEX` version to match Python.

## 4. Pass Rate %

```dax
Pass Rate % =
VAR Passed =
    COUNTROWS (
        FILTER (
            Students,
            CALCULATE ( AVERAGE ( Marks[Marks] ) ) >= 40
        )
    )
VAR Total = [Total Students]
RETURN
    DIVIDE ( Passed, Total )
```

Share of students with overall average ≥ 40 (**project rule**).  
**Verify:** **91.33%** (137/150). Format **Percentage, 2 decimals**.

## 5. Students Below 75% Attendance

```dax
Students Below 75% Attendance =
CALCULATE (
    [Total Students],
    Attendance[Attendance_Pct] < 75
)
```

Full Q5 list size — **does not** require low marks.  
**Verify:** **22**.

## 6. At-Risk Students

```dax
At-Risk Students =
COUNTROWS (
    FILTER (
        Students,
        CALCULATE ( AVERAGE ( Attendance[Attendance_Pct] ) ) < 75
            && CALCULATE ( AVERAGE ( Marks[Marks] ) ) < 50
    )
)
```

Q6 subset only.  
**Verify:** **15**.

## 7. Low Attendance but Not At-Risk

```dax
Low Attendance Not At-Risk =
COUNTROWS (
    FILTER (
        Students,
        CALCULATE ( AVERAGE ( Attendance[Attendance_Pct] ) ) < 75
            && CALCULATE ( AVERAGE ( Marks[Marks] ) ) >= 50
    )
)
```

**Verify:** **7**. Also check `[Students Below 75% Attendance] = [At-Risk Students] + [Low Attendance Not At-Risk]`.

## 8. Highest Subject Average

```dax
Highest Subject Average =
MAXX (
    VALUES ( Marks[Subject_Name] ),
    CALCULATE ( AVERAGE ( Marks[Marks] ) )
)
```

**Verify:** about **69.83** (Professional Communication). This is **subject-level**, not a student score.

## 9. Lowest Subject Average

```dax
Lowest Subject Average =
MINX (
    VALUES ( Marks[Subject_Name] ),
    CALCULATE ( AVERAGE ( Marks[Marks] ) )
)
```

**Verify:** about **56.87** (Engineering Mathematics).

## 10. Students with Incomplete Marks

```dax
Students with Incomplete Marks =
COUNTROWS (
    FILTER (
        Students,
        CALCULATE ( COUNTROWS ( Marks ) ) > CALCULATE ( COUNT ( Marks[Marks] ) )
    )
)
```

`COUNT` skips blanks; `COUNTROWS` does not.  
**Verify:** **6**.

---

## Extra measures (useful on the report)

```dax
Fail Students =
COUNTROWS (
    FILTER (
        Students,
        CALCULATE ( AVERAGE ( Marks[Marks] ) ) < 40
    )
)
```

```dax
Student Overall Avg =
CALCULATE ( AVERAGE ( Marks[Marks] ) )
```

Use **Student Overall Avg** on a table visual that already has `Students[Student_ID]` (row context / filter context per student).

### Calculated column vs measure

- **Measure:** recalculates with slicers (use for all KPIs above).  
- **Calculated column:** stored per row. Only add a column if you must filter/slicer on the result as a **field** (for example `Grade` on the Students table).

Optional **Students** calculated column `Grade` (SRS table):

```dax
Grade =
VAR AvgScore = CALCULATE ( AVERAGE ( Marks[Marks] ) )
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( AvgScore ), BLANK (),
        AvgScore >= 90, "A+",
        AvgScore >= 80, "A",
        AvgScore >= 70, "B",
        AvgScore >= 60, "C",
        AvgScore >= 50, "D",
        AvgScore >= 40, "E",
        "F"
    )
```

Optional column `Low Attendance Flag`:

```dax
Low Attendance Flag =
IF ( RELATED ( Attendance[Attendance_Pct] ) < 75, "Below 75%", "OK" )
```

(`RELATED` works because Students → Attendance is 1:1.)

## Verification status

DAX: **NOT EXECUTED** in Desktop. Numbers to match: Phase 4 table in `phase4_eda_summary.md`.
