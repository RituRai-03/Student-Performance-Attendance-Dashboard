-- =============================================================================
-- Student Performance & Attendance Analysis
-- Oracle SQL / PL/SQL script (Oracle 12c+ / 19c / 21c / XE)
-- NOT MySQL, NOT PostgreSQL, NOT SQLite.
--
-- Source grain (cleaned CSVs):
--   STUDENTS   150 rows  PK Student_ID
--   ATTENDANCE 150 rows  PK Student_ID  FK -> STUDENTS
--   MARKS      750 rows  PK (Student_ID, Subject_Code)  FK -> STUDENTS
--
-- Project rules (must match Python / Power BI):
--   Pass          : overall average >= 40   -- PROJECT RULE, not college policy
--   Low attendance: attendance_pct < 75
--   At-risk       : attendance_pct < 75 AND overall average < 50
--   Overall avg   : AVG(marks) skips NULL  -- do not invent missing marks
--
-- How to run in Oracle SQL Developer:
--   1. Connect as a student schema user (not SYS).
--   2. Run this whole worksheet (F5) OR run statement-by-statement (Ctrl+Enter).
--   3. Import cleaned CSVs after CREATE TABLE (see comments in SECTION 2).
-- =============================================================================

-- -----------------------------------------------------------------------------
-- SECTION 0 — Optional reset (run only if you need to rebuild)
-- -----------------------------------------------------------------------------
-- Uncomment if re-running on a schema that already has these objects.
-- DROP TABLE marks CASCADE CONSTRAINTS;
-- DROP TABLE attendance CASCADE CONSTRAINTS;
-- DROP TABLE students CASCADE CONSTRAINTS;
-- DROP FUNCTION fn_assign_grade;
-- DROP PROCEDURE pr_classify_student;

-- -----------------------------------------------------------------------------
-- SECTION 1 — DDL (tables, keys, constraints)
-- -----------------------------------------------------------------------------

CREATE TABLE students (
    student_id    VARCHAR2(10)  NOT NULL,
    student_name  VARCHAR2(80)  NOT NULL,
    gender        CHAR(1)       NOT NULL,
    department    VARCHAR2(10)  NOT NULL,
    semester      NUMBER(1)     NOT NULL,
    section       CHAR(1)       NOT NULL,
    email         VARCHAR2(80)  NOT NULL,
    CONSTRAINT pk_students PRIMARY KEY (student_id),
    CONSTRAINT ck_students_gender CHECK (gender IN ('M', 'F')),
    CONSTRAINT ck_students_dept CHECK (department IN ('CSE', 'ECE', 'ME')),
    CONSTRAINT ck_students_sem CHECK (semester = 3),
    CONSTRAINT ck_students_section CHECK (section IN ('A', 'B', 'C'))
);

CREATE TABLE attendance (
    student_id        VARCHAR2(10)  NOT NULL,
    semester          NUMBER(1)     NOT NULL,
    classes_held      NUMBER(3)     NOT NULL,
    classes_attended  NUMBER(3)     NOT NULL,
    attendance_pct    NUMBER(5,2)   NOT NULL,
    CONSTRAINT pk_attendance PRIMARY KEY (student_id),
    CONSTRAINT fk_att_student FOREIGN KEY (student_id)
        REFERENCES students (student_id),
    CONSTRAINT ck_att_held CHECK (classes_held > 0),
    CONSTRAINT ck_att_attended CHECK (classes_attended >= 0),
    CONSTRAINT ck_att_cap CHECK (classes_attended <= classes_held),
    CONSTRAINT ck_att_pct CHECK (attendance_pct BETWEEN 0 AND 100),
    CONSTRAINT ck_att_sem CHECK (semester = 3)
);

CREATE TABLE marks (
    student_id    VARCHAR2(10)   NOT NULL,
    subject_code  VARCHAR2(10)   NOT NULL,
    subject_name  VARCHAR2(40)   NOT NULL,
    marks         NUMBER(5,1),          -- NULL allowed (incomplete / invalid)
    max_marks     NUMBER(3)      NOT NULL,
    CONSTRAINT pk_marks PRIMARY KEY (student_id, subject_code),
    CONSTRAINT fk_marks_student FOREIGN KEY (student_id)
        REFERENCES students (student_id),
    CONSTRAINT ck_marks_range CHECK (marks IS NULL OR (marks >= 0 AND marks <= 100)),
    CONSTRAINT ck_marks_max CHECK (max_marks = 100),
    CONSTRAINT ck_marks_subject CHECK (subject_code IN ('CS201', 'CS203', 'MA201', 'EC201', 'HS201'))
);

-- -----------------------------------------------------------------------------
-- SECTION 2 — Import cleaned CSVs (SQL Developer, beginner steps)
-- -----------------------------------------------------------------------------
-- Do this AFTER the CREATE TABLE statements succeed.
-- Files: data/cleaned/students.csv, attendance.csv, marks.csv
--
-- For each file:
--   1. In SQL Developer, expand your connection -> Tables.
--   2. Right-click the table (STUDENTS, then ATTENDANCE, then MARKS).
--   3. Choose Import Data...
--   4. Browse to the matching cleaned CSV.
--   5. Header row: Yes. Delimiter: comma.
--   6. Map columns by name (Student_ID -> STUDENT_ID, etc.).
--   7. Preview, then Finish.
-- Import STUDENTS first (parent), then ATTENDANCE and MARKS (children).
-- Empty Marks cells must import as NULL, not 0.
--
-- This environment did NOT run the import. Query results below are
-- EXPECTED outputs from the cleaned CSVs, verified in Python.

-- -----------------------------------------------------------------------------
-- SECTION 3 — Helpful views (overall average, flags)
-- AVG(marks) in Oracle ignores NULL, matching pandas mean() on valid marks.
-- -----------------------------------------------------------------------------

CREATE OR REPLACE VIEW vw_student_overall AS
SELECT
    s.student_id,
    s.student_name,
    s.gender,
    s.department,
    s.semester,
    s.section,
    a.classes_held,
    a.classes_attended,
    a.attendance_pct,
    AVG(m.marks) AS overall_avg,
    COUNT(*) AS subject_rows,
    COUNT(m.marks) AS valid_mark_count,
    CASE WHEN COUNT(m.marks) < COUNT(*) THEN 'Y' ELSE 'N' END AS incomplete_marks,
    CASE WHEN AVG(m.marks) >= 40 THEN 'Pass' ELSE 'Fail' END AS result_flag,
    CASE
        WHEN AVG(m.marks) >= 90 THEN 'A+'
        WHEN AVG(m.marks) >= 80 THEN 'A'
        WHEN AVG(m.marks) >= 70 THEN 'B'
        WHEN AVG(m.marks) >= 60 THEN 'C'
        WHEN AVG(m.marks) >= 50 THEN 'D'
        WHEN AVG(m.marks) >= 40 THEN 'E'
        ELSE 'F'
    END AS grade,
    CASE WHEN a.attendance_pct < 75 THEN 'Y' ELSE 'N' END AS low_attendance,
    CASE
        WHEN a.attendance_pct < 75 AND AVG(m.marks) < 50 THEN 'Y'
        ELSE 'N'
    END AS at_risk
FROM students s
JOIN attendance a ON a.student_id = s.student_id
JOIN marks m      ON m.student_id = s.student_id
GROUP BY
    s.student_id, s.student_name, s.gender, s.department, s.semester, s.section,
    a.classes_held, a.classes_attended, a.attendance_pct;

-- -----------------------------------------------------------------------------
-- SECTION 4 — Analytical queries
-- Expected numbers below were calculated in Python on cleaned CSVs
-- (Phase 4). They are targets after a correct import. They were NOT
-- executed on a live Oracle instance in this environment.
-- -----------------------------------------------------------------------------

-- Q01 Total students
-- Expected: 150
SELECT COUNT(*) AS total_students
FROM students;

-- Q02 Department-wise student count
-- Expected: CSE 63, ECE 48, ME 39
SELECT department, COUNT(*) AS student_count
FROM students
GROUP BY department
ORDER BY student_count DESC;

-- Q03 Average overall marks (student-level, then mean of those averages)
-- Expected about 63.15
SELECT ROUND(AVG(overall_avg), 2) AS avg_overall_marks
FROM vw_student_overall;

-- Q04 Average attendance
-- Expected about 79.88
SELECT ROUND(AVG(attendance_pct), 2) AS avg_attendance_pct
FROM attendance;

-- Q05 Subject-wise average marks (NULL marks excluded by AVG)
SELECT
    subject_code,
    subject_name,
    ROUND(AVG(marks), 2) AS subject_avg,
    COUNT(marks) AS n_valid_scores,
    COUNT(*) - COUNT(marks) AS n_missing
FROM marks
GROUP BY subject_code, subject_name
ORDER BY subject_avg;

-- Q06 Highest-performing subject
-- Expected: HS201 Professional Communication ~ 69.83
SELECT subject_code, subject_name, ROUND(AVG(marks), 2) AS subject_avg
FROM marks
GROUP BY subject_code, subject_name
HAVING AVG(marks) = (
    SELECT MAX(avg_m) FROM (
        SELECT AVG(marks) AS avg_m FROM marks GROUP BY subject_code
    )
);

-- Q07 Lowest-performing subject
-- Expected: MA201 Engineering Mathematics ~ 56.87
SELECT subject_code, subject_name, ROUND(AVG(marks), 2) AS subject_avg
FROM marks
GROUP BY subject_code, subject_name
HAVING AVG(marks) = (
    SELECT MIN(avg_m) FROM (
        SELECT AVG(marks) AS avg_m FROM marks GROUP BY subject_code
    )
);

-- Q08 Students below 75% attendance (full Q5 list, independent of marks)
-- Expected: 22 rows
SELECT student_id, student_name, department, attendance_pct, overall_avg, at_risk
FROM vw_student_overall
WHERE attendance_pct < 75
ORDER BY attendance_pct;

-- Q09 At-risk students (Q6 subset)
-- Expected: 15 rows
SELECT student_id, student_name, department, attendance_pct, overall_avg, grade
FROM vw_student_overall
WHERE attendance_pct < 75
  AND overall_avg < 50
ORDER BY overall_avg;

-- Q10 Low attendance but NOT at-risk
-- Expected: 7 rows
SELECT student_id, student_name, department, attendance_pct, overall_avg, grade
FROM vw_student_overall
WHERE attendance_pct < 75
  AND overall_avg >= 50
ORDER BY attendance_pct;

-- Q11 Student ranking (analytic function)
SELECT
    student_id,
    student_name,
    department,
    ROUND(overall_avg, 2) AS overall_avg,
    RANK() OVER (ORDER BY overall_avg DESC) AS campus_rank,
    RANK() OVER (PARTITION BY department ORDER BY overall_avg DESC) AS dept_rank
FROM vw_student_overall
ORDER BY campus_rank;

-- Q12 Department-wise performance
SELECT
    department,
    COUNT(*) AS students,
    ROUND(AVG(overall_avg), 2) AS avg_marks,
    ROUND(AVG(attendance_pct), 2) AS avg_attendance,
    ROUND(100 * AVG(CASE WHEN result_flag = 'Pass' THEN 1 ELSE 0 END), 2) AS pass_rate_pct
FROM vw_student_overall
GROUP BY department
ORDER BY department;

-- Q13 Pass / fail distribution (project rule)
-- Expected: Pass 137, Fail 13
SELECT result_flag, COUNT(*) AS student_count
FROM vw_student_overall
GROUP BY result_flag
ORDER BY result_flag DESC;

-- Q14 Students with incomplete marks
-- Expected: 6 IDs (STU002, STU026, STU083, STU105, STU117, STU123)
SELECT student_id, student_name, valid_mark_count, ROUND(overall_avg, 2) AS overall_avg
FROM vw_student_overall
WHERE incomplete_marks = 'Y'
ORDER BY student_id;

-- Q15 Grade distribution
-- Expected: A 8, B 40, C 49, D 30, E 10, F 13, A+ 0
SELECT grade, COUNT(*) AS student_count
FROM vw_student_overall
GROUP BY grade
ORDER BY CASE grade
    WHEN 'A+' THEN 1 WHEN 'A' THEN 2 WHEN 'B' THEN 3 WHEN 'C' THEN 4
    WHEN 'D' THEN 5 WHEN 'E' THEN 6 WHEN 'F' THEN 7
END;

-- Q16 Departments whose average marks are below the campus mean (HAVING)
SELECT department, ROUND(AVG(overall_avg), 2) AS avg_marks
FROM vw_student_overall
GROUP BY department
HAVING AVG(overall_avg) < (SELECT AVG(overall_avg) FROM vw_student_overall);

-- -----------------------------------------------------------------------------
-- SECTION 5 — PL/SQL: grade function + classify procedure
-- -----------------------------------------------------------------------------

CREATE OR REPLACE FUNCTION fn_assign_grade (p_avg NUMBER)
RETURN VARCHAR2
IS
BEGIN
    IF p_avg IS NULL THEN
        RETURN 'NA';
    ELSIF p_avg >= 90 THEN
        RETURN 'A+';
    ELSIF p_avg >= 80 THEN
        RETURN 'A';
    ELSIF p_avg >= 70 THEN
        RETURN 'B';
    ELSIF p_avg >= 60 THEN
        RETURN 'C';
    ELSIF p_avg >= 50 THEN
        RETURN 'D';
    ELSIF p_avg >= 40 THEN
        RETURN 'E';
    ELSE
        RETURN 'F';
    END IF;
END fn_assign_grade;
/

-- Classify one student: prints attendance group, result, grade.
-- Execution:
--   SET SERVEROUTPUT ON;
--   EXEC pr_classify_student('STU010');
CREATE OR REPLACE PROCEDURE pr_classify_student (
    p_student_id IN VARCHAR2
)
IS
    v_name       students.student_name%TYPE;
    v_dept       students.department%TYPE;
    v_att        attendance.attendance_pct%TYPE;
    v_avg        NUMBER;
    v_grade      VARCHAR2(2);
    v_result     VARCHAR2(10);
    v_low_att    VARCHAR2(3);
    v_at_risk    VARCHAR2(3);
BEGIN
    SELECT s.student_name, s.department, a.attendance_pct, o.overall_avg
    INTO v_name, v_dept, v_att, v_avg
    FROM students s
    JOIN attendance a ON a.student_id = s.student_id
    JOIN vw_student_overall o ON o.student_id = s.student_id
    WHERE s.student_id = p_student_id;

    v_grade   := fn_assign_grade(v_avg);
    v_result  := CASE WHEN v_avg >= 40 THEN 'Pass' ELSE 'Fail' END;
    v_low_att := CASE WHEN v_att < 75 THEN 'YES' ELSE 'NO' END;
    v_at_risk := CASE WHEN v_att < 75 AND v_avg < 50 THEN 'YES' ELSE 'NO' END;

    DBMS_OUTPUT.PUT_LINE('Student        : ' || p_student_id || ' - ' || v_name);
    DBMS_OUTPUT.PUT_LINE('Department     : ' || v_dept);
    DBMS_OUTPUT.PUT_LINE('Attendance %   : ' || TO_CHAR(v_att, '990.00'));
    DBMS_OUTPUT.PUT_LINE('Overall avg    : ' || TO_CHAR(v_avg, '990.00'));
    DBMS_OUTPUT.PUT_LINE('Grade          : ' || v_grade);
    DBMS_OUTPUT.PUT_LINE('Result (proj.) : ' || v_result);
    DBMS_OUTPUT.PUT_LINE('Low attendance : ' || v_low_att);
    DBMS_OUTPUT.PUT_LINE('At-risk        : ' || v_at_risk);
EXCEPTION
    WHEN NO_DATA_FOUND THEN
        DBMS_OUTPUT.PUT_LINE('No student found for ID ' || p_student_id);
END pr_classify_student;
/

-- Smoke-test the function (does not need imported data):
-- SELECT fn_assign_grade(88.5) AS grade FROM dual;  -- expected A
-- SELECT fn_assign_grade(39.9) AS grade FROM dual;  -- expected F
