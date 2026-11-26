# Viva questions and short answers

Answers match **this** repository (150 students, cleaned CSVs, project pass rule ≥ 40).

## Project fundamentals

**1. Why this project?**  
Colleges already store marks and attendance separately. Joining them shows who is below 75% attendance and who is academically at-risk, with simple tools a 2nd-year student can defend.

**2. What is the problem statement?**  
Find performance patterns, attendance problems, and students who need attention from semester-level student, attendance, and marks tables.

**3. What are the objectives?**  
Subject-wise performance; attendance vs 75%; relationship between attendance and marks (descriptive); at-risk list using a written rule.

**4. What is the dataset?**  
Synthetic, seed 42, 150 students, CSE/ECE/ME, semester 3, five shared subjects, three CSVs linked by Student_ID.

**5. What are the limitations?**  
Synthetic data; semester % not daily attendance; same five subjects for all departments; pass ≥ 40 is a project rule; Oracle/Excel/Power BI GUI not executed in the agent environment; correlation ≠ causation.

**6. Why 150 students?**  
Large enough for percentages and charts, small enough to open in Excel in one day.

## Python

**7. What is Pandas?**  
A Python library for tables (DataFrames): load CSV, filter, group, join, export.

**8. What is a DataFrame?**  
A named-column table in memory, like an Excel sheet with a row index.

**9. How did you handle missing values?**  
Names → `Unknown`. Marks → left NaN. Averages use `mean()`, which skips NaN.

**10. Why keep invalid marks as NaN?**  
A fake 0 would look like a real fail and pull the average down. The SRS says do not invent marks.

**11. What is EDA?**  
Exploratory data analysis: summaries, lists, and charts to answer questions before modelling. This project stops at EDA (no ML).

**12. What is correlation?**  
A number (here Pearson **0.668**) showing how two numeric columns move together. It does not prove one causes the other.

**13. Mean vs median?**  
Mean overall marks **63.15**, median **64.85**. Median is the middle value and is less pulled by extremes.

**14. How did you find duplicates?**  
`duplicated(subset=['Student_ID'])` and `(Student_ID, Subject_Code)` for marks; kept first row.

## SQL / Oracle

**15. Primary key?**  
A column (or pair) that uniquely identifies a row: `STUDENT_ID`; marks use `(STUDENT_ID, SUBJECT_CODE)`.

**16. Foreign key?**  
A column that must exist in the parent: attendance and marks `STUDENT_ID` reference `STUDENTS`.

**17. JOIN?**  
Combining rows from two tables on a key, e.g. students to attendance on Student_ID.

**18. WHERE vs HAVING?**  
WHERE filters rows before grouping; HAVING filters groups after GROUP BY (e.g. subject average = MAX).

**19. GROUP BY?**  
Collapse rows that share a key (department, subject) and compute COUNT/AVG.

**20. Subquery?**  
A SELECT inside another SELECT, used for highest/lowest subject.

**21. Analytic function?**  
`RANK() OVER (ORDER BY overall_avg DESC)` numbers rows without collapsing them.

**22. PL/SQL?**  
Oracle’s procedural language. `FN_ASSIGN_GRADE` returns A+–F; `PR_CLASSIFY_STUDENT` prints flags for one ID.

## Excel

**23. PivotTable?**  
A drag-and-drop summary: rows = Department, values = Count of Student_ID.

**24. PivotChart?**  
A chart tied to a PivotTable so totals update with filters.

**25. Conditional formatting?**  
Colour rules, e.g. attendance &lt; 75 highlighted red.

**26. Why Excel?**  
Quick second check of COUNTA/COUNTIF against Python during a viva, not a second full system.

## Power BI

**27. Power Query?**  
The transform editor (Get Data). Here: set types, confirm no extra duplicates, keep blank marks.

**28. DAX?**  
Formula language for measures (and columns) after the model is loaded.

**29. Measure vs calculated column?**  
Measure recalculates with slicers (KPIs). Column is stored per row (Grade on the axis of a chart).

**30. Relationship?**  
A join in Model view on Student_ID.

**31. Cardinality?**  
Students–Attendance **1:1**; Students–Marks **1:\***.

**32. Star schema?**  
Facts (attendance, marks) around a dimension (students). No date table because there are no dates.

**33. Drill-through?**  
Right-click a student → Student detail page filtered to that ID and five papers.

**34. Why slicers?**  
Interactive filters (department) so one report serves CSE, ECE, and ME.

## Analytical interpretation

**35. How is at-risk defined?**  
Attendance % &lt; 75 **and** overall average &lt; 50. Separate from the full &lt;75% list.

**36. Why 75%?**  
Common academic-eligibility threshold used here as a **project** cut-off, documented in the SRS.

**37. Is correlation causation?**  
No. r = 0.668; some low scorers still have high attendance.

**38. How did you validate?**  
Cleaning checks (17 PASS), EDA checks (10 PASS), test cases TC-01–TC-15 and TC-22. SQL/DAX/Excel GUI pending on your machine.

**39. What would you improve?**  
Daily attendance, real (anonymised) college data, live Oracle run, published `.pbix`, subject-wise pass rules.

**40. Why not machine learning?**  
The brief is a 1-day analytics project with explainable rules a viva panel can recompute by hand.
