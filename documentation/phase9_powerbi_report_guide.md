# Phase 9 — Power BI 3-page report (click-by-click)

**Status:** **DOCUMENTED ONLY.** No `.pbix` was produced here. Build this in Power BI Desktop after Phases 7–8.

**Look:** light grey background, navy titles, limited colours (navy, teal, orange, red). No 3-D, no extra buttons.

**Canvas:** 16:9, 1280 × 720 (File → Options → Report settings, or Page → Canvas settings).

**Theme colours:** `#1F4E79` (navy), `#2E75B6`, `#C00000` (at-risk), `#ED7D31` (low attendance), `#548235` (pass/attendance).

**Slicers on every page (left ~160 px):** Department, Section.  
**Not needed:** Semester (always 3). Add Subject slicer **only on page 2**.

**Sync slicers:** View → Sync slicers → tick Department on all three pages.

---

## Shared header

On each page, **Insert → Text box**: title + subtitle “Semester 3 | Pass rule: overall ≥ 40 (project rule)”. Font Segoe UI / DIN, 20 pt title, 10 pt subtitle.

---

## PAGE 1 — Overview

**Rename page:** right-click tab → Rename → `Overview`.

**Question:** How is the cohort doing overall?

| Visual | Type | Fields / measures | Question answered |
|--------|------|-------------------|-------------------|
| KPI 1 | Card | `[Total Students]` | How many students? |
| KPI 2 | Card | `[Average Marks]` | Typical overall average? |
| KPI 3 | Card | `[Average Attendance %]` | Typical attendance? |
| KPI 4 | Card | `[Pass Rate %]` | What % pass (project rule)? |
| Grade mix | Clustered column | Axis: `Students[Grade]` (calculated column) or a disconnected grade table; Values: `[Total Students]` | How are grades spread? |
| Headcount | Donut or clustered column | Legend/Axis: `Students[Department]`; Values: `[Total Students]` | How is enrolment split? |
| Fail vs pass | Stacked bar | Axis: department; Legend: need a Result column **or** two measures | Who is failing? |

### Click-by-click — KPI row

1. **Insert → Card**. Drag `[Total Students]`. Format: category label “Total students”, value 0 decimals.  
2. Copy the card three times (Ctrl+C / Ctrl+V). Point each at `[Average Marks]`, `[Average Attendance %]`, `[Pass Rate %]`.  
3. Place four cards in a row under the title (equal width).

### Grade column chart

1. **Insert → Clustered column chart**.  
2. Axis: `Grade` (Students calculated column from Phase 8).  
3. Values: `[Total Students]`.  
4. Title: “Grade distribution (project table)”. Y-axis starts at 0. Data labels On.  
5. Expect: C tallest (49), A+ empty/zero, F = 13.

If `Grade` is not a column yet, create it (Phase 8) so the axis is a field. A measure cannot sit on Axis.

### Department donut

1. **Insert → Donut chart**.  
2. Legend: `Students[Department]`. Values: `[Total Students]`.  
3. Title: “Students by department”. Detail labels: category + percent of total.

### Slicers

1. **Insert → Slicer** → `Students[Department]` → Format as **Tile** or dropdown.  
2. Second slicer: `Students[Section]`.  
3. Click a department: all four KPIs and both charts must change.

**Targets with no slicer:** Students 150, avg marks ~63.15, avg attendance ~79.88, pass ~91.33%.

---

## PAGE 2 — Academic & subject analysis

**Rename:** `Academic`.

**Question:** Which subjects and departments are strong or weak, and who leads?

| Visual | Type | Fields | Question |
|--------|------|--------|----------|
| Subject averages | Clustered bar | Axis: `Marks[Subject_Name]`; Values: Average of `Marks[Marks]` **or** a measure `Subject Avg = AVERAGE(Marks[Marks])` | Highest / lowest subject? |
| KPI high/low | Two cards | `[Highest Subject Average]`, `[Lowest Subject Average]` | Same, as numbers |
| Marks histogram | Clustered column | Axis: `Marks[Marks]` (may look busy) **or** skip and use a box-style table of min/avg/max by subject | How are raw scores spread? |
| Dept performance | Clustered column | Axis: `Students[Department]`; Values: `[Average Marks]` | Do departments differ? |
| Top students | Table | Student_ID, Student_Name, Department, `[Student Overall Avg]`, `[Average Attendance %]` | Who is top? |
| Pass/fail | Stacked column | Axis: Department; Values: `[Total Students]` and `[Fail Students]` or a Result column | Pass mix by dept |

### Subject bar — clicks

1. Bar chart. Y-axis: `Subject_Name`. X-axis: `Average of Marks` (from Marks table).  
2. Sort descending by value (More options → Sort by).  
3. Title: “Subject-wise average (blanks skipped)”. X-axis 0–100.  
4. Expect: Professional Communication highest, Engineering Mathematics lowest.

**Do not** drop `Marks[Marks]` into a card without a student or subject filter — that is a pool of 744 valid cells, not 150 student averages. Campus mean belongs on `[Average Marks]`.

### Top students table

1. **Insert → Table**.  
2. Columns: `Student_ID`, `Student_Name`, `Department`, `[Student Overall Avg]`, Attendance_Pct (from Attendance).  
3. Click the overall avg header → sort descending.  
4. Format → Values → 2 decimals.  
5. **Filters pane → Filters on this visual → Top N** → Student_Name → Top 10 by `[Student Overall Avg]`.  
6. Top row should be **STU143** (~88.52). Keep a note that **STU105** may appear high with incomplete marks — add `[Students with Incomplete Marks]` as a page card.

### Subject slicer

Insert slicer on `Marks[Subject_Code]` or `Subject_Name`. Use it on this page only (Sync slicers: untick page 1 and 3) so Overview attendance KPIs do not go blank.

---

## PAGE 3 — Attendance & at-risk

**Rename:** `Attendance & At-Risk`.

**Question:** Who is below 75% attendance, who is at-risk, and who is only an attendance case?

| Visual | Type | Measure / field | Question |
|--------|------|-----------------|----------|
| Avg attendance | Card | `[Average Attendance %]` | Typical %? |
| Below 75% | Card | `[Students Below 75% Attendance]` | Q5 count |
| At-risk | Card | `[At-Risk Students]` | Q6 count |
| Low att, not at-risk | Card | `[Low Attendance Not At-Risk]` | The 7 students |
| Attendance histogram | Clustered column | Axis: `Attendance[Attendance_Pct]` (consider grouping) or a table | Spread of attendance |
| Scatter | Scatter | X: `Attendance[Attendance_Pct]`; Y: `[Student Overall Avg]`; Values: `Student_ID` | Relationship, not causation |
| Detail table | Table | ID, name, dept, attendance %, overall avg, Grade | Who exactly? |

### Cards

Four cards: 79.88 | 22 | 15 | 7. Title the red card “At-risk (subset)”. Title the orange card “Below 75% attendance (full list)”.

### Scatter

1. **Insert → Scatter chart**.  
2. X Axis: `Attendance[Attendance_Pct]`.  
3. Y Axis: `[Student Overall Avg]`.  
4. Values / Details: `Students[Student_ID]`.  
5. Analytics pane → X-axis constant line **75**; Y-axis constant line **50**.  
6. Title: “Attendance vs overall marks (each point = one student)”.  
7. Do **not** add a trend line and call it causation.

### Student table + drill-through setup

1. Table visual with: Student_ID, Student_Name, Department, Section, Attendance_Pct, `[Student Overall Avg]`, Grade.  
2. Filters on this visual: keep unfiltered on the page; add a **page-level** filter optional `Low Attendance Flag = Below 75%` only if you want this page to default to the 22. Prefer **no** page filter so KPIs stay campus-wide; users click the “Below 75%” card and use **Edit interactions** or a bookmark. Simplest viva path: add a slicer on `Low Attendance Flag`.

**Conditional formatting:** on Attendance_Pct in the table → Font color rules: &lt; 75 red.

---

## Drill-through page (required)

1. **New page** named `Student detail`.  
2. On the page (blank area) → **Visualizations → Format page → Page information → Allow drill-through** → add **Students[Student_ID]** as drill-through field.  
3. Keep the back button Power BI inserts.  
4. Add cards/table: name, department, attendance, overall avg, and a **Marks** table (Subject_Name + Marks) so one student shows five papers (blanks visible).  
5. On page 3, right-click a student in the table → **Drill through → Student detail**.

This is the drill-through feature to show in viva.

## Interactions

**Format → Edit interactions:** on Overview, clicking the department donut should filter KPIs (default cross-filter). On page 3, you may set the scatter to **filter** the table and the histogram to **filter** the table.

## Tooltips

On the scatter, tooltip fields: Student_Name, Department, Grade. No extra tooltip pages needed.

## Design checklist

- One title per visual, sentence case.  
- Same KPI card height on all pages.  
- Slicers left, aligned.  
- Whitespace between visuals (~8–12 px).  
- No wallpaper photos.

## Remaining manual work

Build and save `Student_Performance_Attendance.pbix` in `powerbi/`. Export 3 PNG screenshots into `documentation/screenshots/` for the report. Estimated Desktop time: **60–90 minutes** if DAX is already pasted.
