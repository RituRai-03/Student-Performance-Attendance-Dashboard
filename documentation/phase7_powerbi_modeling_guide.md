# Phase 7 — Power BI data preparation and model

**Status:** **DOCUMENTED ONLY.** Power BI Desktop was not opened in this environment. No `.pbix` file was created.

Use **cleaned** CSVs only. Do not re-clean in Power Query unless you spot a load error.

Recommended query names (match DAX in Phase 8): **Students**, **Attendance**, **Marks**.

---

## A. Import

1. Open **Power BI Desktop**.  
2. **Home → Get data → Text/CSV**.  
3. Select `data/cleaned/students.csv` → **Load** (or **Transform data** if you want to inspect first — preferred).  
4. Repeat for `attendance.csv` and `marks.csv`.  
5. If you already loaded: **Home → Transform data** to open Power Query.

## B. Power Query (light checks, not a second Python clean)

For **each** query:

1. Confirm header row is used (first row = column names).  
2. Rename the query (left pane): `students` → **Students**, etc.  
3. **Student_ID**: type **Text** (not Whole Number).  
4. **Semester**, **Classes_Held**, **Classes_Attended**, **Max_Marks**: Whole Number.  
5. **Attendance_Pct**, **Marks**: Decimal Number.  
6. **Marks** may contain blanks — that is correct (6 incomplete cells). Do **not** Replace Values blank → 0.  
7. **Home → Keep duplicates** on Students `Student_ID`: should be **0**. Same for Attendance. For Marks, duplicates on `Student_ID` + `Subject_Code` should be **0**.  
8. **Close & Apply**.

You should see ~150 + 150 + 750 rows in the status bar.

Do **not** import `student_summary.csv` into the model unless you want a shortcut table. The three-table model is the one to defend in viva (relationships, not a pre-joined dump).

## C. Model view

1. Click **Model view** (left sidebar).  
2. Drag to arrange: **Students** on the left (dimension), **Attendance** and **Marks** on the right (facts).

### Relationships to create

If auto-detect already created these, check them; do not add extras.

| From | To | Key | Cardinality | Cross-filter direction |
|------|-----|-----|-------------|------------------------|
| Students[Student_ID] | Attendance[Student_ID] | Student_ID | **One to one (1:1)** | **Both** (so attendance filters can slice student visuals) |
| Students[Student_ID] | Marks[Student_ID] | Student_ID | **One to many (1:\*)** | **Single** (Students filters Marks) |

**Why 1:1 for attendance?** One semester summary row per student.

**Why 1:\* for marks?** Five subject rows per student.

**Why Single on Marks?** Prevents a subject slicer from accidentally blanking attendance KPIs in confusing ways. If a subject slicer should also filter student cards, you may set Marks → Students to **Both** — only do that if you understand that subject filters then flow to Students. For this 3-page report, **Single** on Marks is safer; put subject charts on page 2 where the Marks table is the visual’s source.

Delete any relationship that is not on `Student_ID`. Do not relate Attendance to Marks directly (unnecessary; both hang off Students — a simple star).

### Star-schema idea (simple)

- **Dimension:** Students (who / department / section).  
- **Facts:** Attendance (one grain), Marks (another grain).  
- Two facts sharing one dimension is normal. It is not a snowflake.

## D. Date table — not required

There is **no date column** and no daily attendance. Semester is a constant **3**.

A calendar table is useful when you analyse by day, month, or year. It would add unused relationships here. **Do not mark a date table.** If a faculty member asks, say: “Semester-level snapshot, no transaction dates.”

## E. Optional hide

In Model view, hide **Email** if you will not plot it. Keep **Student_ID** visible for drill-through.

## Verify before DAX

- Three tables, two relationships.  
- Students 150, Attendance 150, Marks 750.  
- Blank Marks still blank.
