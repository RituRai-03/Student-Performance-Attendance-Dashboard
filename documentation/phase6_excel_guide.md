# Phase 6 — Excel verification guide

**Status:** **DOCUMENTED ONLY.** Excel Desktop was not driven in this environment. Follow the clicks on a Windows PC with Microsoft Excel.

**Use:** `data/cleaned/students.csv`, `attendance.csv`, `marks.csv`, and (after Phase 4) `student_summary.csv`.

`student_summary.csv` already has Overall_Avg, Result, Grade, Low_Attendance, At_Risk. You can verify Python with PivotTables instead of rebuilding every formula. Do **not** use `data/raw/`.

Pass ≥ 40 is a **project rule**, not college policy. Keep **below 75% attendance** and **at-risk** as two lists.

---

## 1. Import CSVs

1. Open Excel → **Blank workbook**.  
2. **Data → Get Data → From File → From Text/CSV**.  
3. Select `data/cleaned/students.csv` → **Load**.  
4. Repeat for `attendance.csv`, `marks.csv`, `student_summary.csv`.  
5. Each query becomes a sheet. Rename sheets: `Students`, `Attendance`, `Marks`, `Summary`.

Alternative: File → Open → pick the CSV → Excel’s text wizard → comma delimiter → **My data has headers**.

## 2. Convert to Excel Tables

For each sheet:

1. Click any cell in the data.  
2. **Insert → Table** (or Ctrl+T).  
3. Tick **My table has headers** → OK.  
4. **Table Design** → Table Name: `tblStudents`, `tblAttendance`, `tblMarks`, `tblSummary`.

Tables make formulas and PivotTables stable when you sort/filter.

## 3. Verify data types

1. Select the `Marks` column in `tblMarks`.  
2. **Home → Number** → Number, 1 decimal. Blanks must stay blank (not 0).  
3. `Attendance_Pct` → Number, 2 decimals.  
4. `Student_ID` must stay **Text** (`STU001` not a number).  
5. If Excel converted IDs to numbers, **Data → Text to Columns** → Text.

Spot-check: `tblMarks` should have **750** rows; **6** blank Marks cells.

## 4. Filters

1. Click `tblSummary`.  
2. Use the header drop-down on `Low_Attendance` → **TRUE** only.  
   You should see **22** rows (Q5).  
3. Clear filter. Filter `At_Risk` = TRUE → **15** rows (Q6).  
4. Filter `Low_Attendance` = TRUE **and** `At_Risk` = FALSE → **7** rows.

## 5. Conditional formatting

On `tblSummary`:

1. Select `Attendance_Pct` → **Home → Conditional Formatting → Highlight Cells Rules → Less Than** → `75` → Light Red Fill.  
2. Select `Overall_Avg` → Less Than `50` → Yellow fill (low marks).  
3. Select `At_Risk` → **Equal to** `TRUE` → dark red / white text.  
4. Select `Incomplete_Marks` → Equal to `TRUE` → orange (six students).

## 6. Formulas (spot-check Python)

On a new sheet named `Checks`, type:

| Cell | Formula | What it should show |
|------|---------|---------------------|
| B1 | `=COUNTA(tblStudents[Student_ID])` | 150 |
| B2 | `=AVERAGE(tblAttendance[Attendance_Pct])` | about **79.88** |
| B3 | `=AVERAGE(tblSummary[Overall_Avg])` | about **63.15** |
| B4 | `=COUNTIF(tblSummary[Result],"Pass")/COUNTA(tblSummary[Student_ID])` | about **91.33%** (format %) |
| B5 | `=COUNTIF(tblSummary[Low_Attendance],TRUE)` | **22** |
| B6 | `=COUNTIF(tblSummary[At_Risk],TRUE)` | **15** |
| B7 | `=COUNTIFS(tblSummary[Low_Attendance],TRUE,tblSummary[At_Risk],FALSE)` | **7** |
| B8 | `=COUNTIF(tblSummary[Incomplete_Marks],TRUE)` | **6** |
| B9 | `=AVERAGEIF(tblMarks[Subject_Code],"MA201",tblMarks[Marks])` | about **56.87** (Excel skips blanks) |
| B10 | `=AVERAGEIF(tblMarks[Subject_Code],"HS201",tblMarks[Marks])` | about **69.83** |

Do **not** use `=AVERAGE` on Marks after filling blanks with 0.

Optional grade formula (if you rebuild Summary yourself):

```excel
=IFS([@Overall_Avg]>=90,"A+",[@Overall_Avg]>=80,"A",[@Overall_Avg]>=70,"B",[@Overall_Avg]>=60,"C",[@Overall_Avg]>=50,"D",[@Overall_Avg]>=40,"E",TRUE,"F")
```

## 7. PivotTables

Click `tblSummary` → **Insert → PivotTable** → New Worksheet.

### 7.1 Department-wise student count

- Rows: `Department`  
- Values: `Student_ID` → **Count**  
- Expect CSE 63, ECE 48, ME 39.

### 7.2 Pass/fail

- Rows: `Result`  
- Values: Count of `Student_ID`  
- Expect Pass 137, Fail 13.

### 7.3 Grade distribution

- Rows: `Grade`  
- Values: Count of `Student_ID`  
- Expect A 8, B 40, C 49, D 30, E 10, F 13 (A+ = 0).

### 7.4 Subject-wise average (use `tblMarks`)

- Rows: `Subject_Name`  
- Values: `Marks` → **Average**  
- PivotTable Options: empty cells stay empty.  
- Lowest: Engineering Mathematics; highest: Professional Communication.

### 7.5 Low attendance vs at-risk

Build two PivotTables from `tblSummary`, or use:

- Filters: `Low_Attendance` = TRUE, count students → 22  
- Filters: `At_Risk` = TRUE, count → 15  

Do not replace the first with the second.

## 8. PivotCharts

1. Click a PivotTable → **PivotTable Analyze → PivotChart**.  
2. Department counts → **Clustered Column**.  
3. Subject averages → **Bar**.  
4. Grade counts → **Column**.  
5. Turn off 3-D charts. Add a chart title that states the question (“Which subject has the lowest average?”).

## What this phase is for

Excel is a **second calculator** for viva: show COUNTA = 150 and COUNTIF at-risk = 15 matching Python. It is not a second full EDA.

## Verification status

Excel work: **NOT EXECUTED** here. Expected values above come from the executed Phase 4 notebook.
