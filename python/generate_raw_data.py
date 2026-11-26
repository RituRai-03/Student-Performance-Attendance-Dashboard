"""
Phase 2 — Generate reproducible RAW CSV files (with documented data-quality issues).

Run from the project root:
    python python/generate_raw_data.py

Outputs:
    data/raw/students.csv
    data/raw/attendance.csv
    data/raw/marks.csv
    documentation/intentional_data_issues.md
    documentation/phase2_raw_validation.md
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
N_STUDENTS = 150
SEMESTER = 3

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
DOC_DIR = ROOT / "documentation"

SUBJECTS = [
    ("CS201", "Data Structures", 0.0),
    ("CS203", "Database Systems", 0.5),
    ("MA201", "Engineering Mathematics", -6.0),
    ("EC201", "Digital Electronics", -1.5),
    ("HS201", "Professional Communication", 7.0),
]

FIRST_NAMES = [
    "Aarav", "Ananya", "Rohan", "Ishita", "Vikram", "Priya", "Aditya", "Sneha",
    "Karan", "Meera", "Rahul", "Diya", "Arjun", "Kavya", "Nikhil", "Pooja",
    "Sahil", "Riya", "Manish", "Neha", "Harsh", "Tanvi", "Yash", "Anjali",
    "Dev", "Shreya", "Amit", "Nisha", "Kunal", "Isha", "Ravi", "Simran",
    "Varun", "Aisha", "Gaurav", "Pallavi", "Siddharth", "Kritika", "Mohit", "Tanya",
]
LAST_NAMES = [
    "Sharma", "Patel", "Singh", "Gupta", "Reddy", "Nair", "Khan", "Mehta",
    "Joshi", "Iyer", "Das", "Verma", "Chopra", "Rao", "Mishra", "Kapoor",
    "Bose", "Jain", "Malhotra", "Pillai",
]


def student_id(i: int) -> str:
    return f"STU{i:03d}"


def build_clean_tables(rng: np.random.Generator) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict]:
    ids = [student_id(i) for i in range(1, N_STUDENTS + 1)]

    departments = ["CSE"] * 60 + ["ECE"] * 50 + ["ME"] * 40
    rng.shuffle(departments)

    sections = rng.choice(["A", "B", "C"], size=N_STUDENTS)
    genders = rng.choice(["M", "F"], size=N_STUDENTS)
    names = [
        f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
        for _ in range(N_STUDENTS)
    ]

    students = pd.DataFrame(
        {
            "Student_ID": ids,
            "Student_Name": names,
            "Gender": genders,
            "Department": departments,
            "Semester": SEMESTER,
            "Section": sections,
            "Email": [f"{sid.lower()}@college.edu" for sid in ids],
        }
    )

    # Controlled groups (indices 0..149), shuffled so departments mix.
    order = rng.permutation(N_STUDENTS)
    at_risk_idx = order[:15]  # low attendance AND low marks
    low_att_ok_idx = order[15:22]  # low attendance, overall >= 50
    high_att_low_idx = order[22:30]  # attendance >= 75, overall < 50
    normal_idx = order[30:]

    target_att = np.zeros(N_STUDENTS)
    target_avg = np.zeros(N_STUDENTS)

    for i in at_risk_idx:
        target_att[i] = rng.uniform(55.0, 72.0)
        target_avg[i] = rng.uniform(34.0, 48.0)

    for i in low_att_ok_idx:
        target_att[i] = rng.uniform(58.0, 73.0)
        target_avg[i] = rng.uniform(55.0, 74.0)

    for i in high_att_low_idx:
        target_att[i] = rng.uniform(80.0, 94.0)
        target_avg[i] = rng.uniform(36.0, 48.0)

    for i in normal_idx:
        # Positively related attendance and marks, with noise.
        z = rng.normal(0.0, 1.0)
        target_att[i] = float(np.clip(82 + 6 * z, 75.5, 97.0))
        target_avg[i] = float(np.clip(68 + 8 * z + rng.normal(0, 3), 51.0, 91.0))

    held = rng.integers(80, 91, size=N_STUDENTS)
    attended = np.minimum(
        held,
        np.maximum(0, np.round(held * target_att / 100.0).astype(int)),
    )
    # Keep low-attendance groups strictly below 75% after rounding.
    for i in list(at_risk_idx) + list(low_att_ok_idx):
        max_ok = int(np.floor(0.7499 * held[i]))
        if attended[i] > max_ok:
            attended[i] = max_ok
        if attended[i] / held[i] * 100 >= 75:
            attended[i] = max(0, max_ok)
    for i in list(high_att_low_idx) + list(normal_idx):
        min_ok = int(np.ceil(0.75 * held[i]))
        if attended[i] < min_ok:
            attended[i] = min(held[i], min_ok)

    att_pct = np.round(attended / held * 100.0, 2)

    attendance = pd.DataFrame(
        {
            "Student_ID": ids,
            "Semester": SEMESTER,
            "Classes_Held": held,
            "Classes_Attended": attended,
            "Attendance_Pct": att_pct,
        }
    )

    mark_rows = []
    offsets = np.array([s[2] for s in SUBJECTS])
    offset_mean = offsets.mean()

    for i, sid in enumerate(ids):
        desired = target_avg[i]
        noise = rng.normal(0.0, 2.2, size=len(SUBJECTS))
        raw = desired + (offsets - offset_mean) + noise
        raw = raw - raw.mean() + desired
        raw = np.clip(np.round(raw, 1), 0.0, 100.0)
        # Re-centre if clip moved the mean outside the intended band.
        if i in at_risk_idx or i in high_att_low_idx:
            if raw.mean() >= 50:
                raw = np.clip(raw - (raw.mean() - 47.0), 0, 100)
        if i in low_att_ok_idx or i in normal_idx:
            if raw.mean() < 50:
                raw = np.clip(raw + (52.0 - raw.mean()), 0, 100)
        for (code, name, _), mark in zip(SUBJECTS, raw):
            mark_rows.append(
                {
                    "Student_ID": sid,
                    "Subject_Code": code,
                    "Subject_Name": name,
                    "Marks": float(np.round(mark, 1)),
                    "Max_Marks": 100,
                }
            )

    marks = pd.DataFrame(mark_rows)

    overall = marks.groupby("Student_ID")["Marks"].mean()
    low_att_ids = attendance.loc[attendance["Attendance_Pct"] < 75, "Student_ID"].tolist()
    at_risk_ids = [
        sid
        for sid in low_att_ids
        if overall[sid] < 50
    ]
    low_att_not_risk = [sid for sid in low_att_ids if sid not in at_risk_ids]
    high_att_low_marks = [
        sid
        for sid in ids
        if attendance.set_index("Student_ID").loc[sid, "Attendance_Pct"] >= 75
        and overall[sid] < 50
    ]

    groups = {
        "low_attendance_ids": sorted(low_att_ids),
        "at_risk_ids": sorted(at_risk_ids),
        "low_attendance_not_at_risk_ids": sorted(low_att_not_risk),
        "high_attendance_low_marks_ids": sorted(high_att_low_marks),
    }
    return students, attendance, marks, groups


def inject_quality_issues(
    rng: np.random.Generator,
    students: pd.DataFrame,
    attendance: pd.DataFrame,
    marks: pd.DataFrame,
    groups: dict,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, list[dict]]:
    """Plant the 9 documented issues. Prefer IDs outside the at-risk set."""
    issues: list[dict] = []
    students = students.copy()
    attendance = attendance.copy()
    marks = marks.copy()

    protected = set(groups["at_risk_ids"]) | set(groups["low_attendance_ids"])
    safe_ids = [s for s in students["Student_ID"] if s not in protected]
    rng.shuffle(safe_ids)
    pick = iter(safe_ids)

    # DQ-02 missing names (2)
    name_ids = [next(pick), next(pick)]
    for sid in name_ids:
        students.loc[students["Student_ID"] == sid, "Student_Name"] = np.nan
    issues.append(
        {
            "id": "DQ-02",
            "issue": "Missing Student_Name",
            "file": "students.csv",
            "rows": name_ids,
            "detail": "Student_Name left blank",
        }
    )

    # DQ-03 duplicate student
    dup_stu = next(pick)
    extra_stu = students.loc[students["Student_ID"] == dup_stu].copy()
    students = pd.concat([students, extra_stu], ignore_index=True)
    issues.append(
        {
            "id": "DQ-03",
            "issue": "Duplicate student row",
            "file": "students.csv",
            "rows": [dup_stu],
            "detail": "Entire row copied once",
        }
    )

    # DQ-05 department text (6 rows, 3 variant types)
    dept_ids = [next(pick) for _ in range(6)]
    students.loc[students["Student_ID"] == dept_ids[0], "Department"] = "cse"
    students.loc[students["Student_ID"] == dept_ids[1], "Department"] = "Cse "
    students.loc[students["Student_ID"] == dept_ids[2], "Department"] = "Computer Science"
    students.loc[students["Student_ID"] == dept_ids[3], "Department"] = "ece"
    students.loc[students["Student_ID"] == dept_ids[4], "Department"] = "ECE "
    students.loc[students["Student_ID"] == dept_ids[5], "Department"] = "Mechanical"
    issues.append(
        {
            "id": "DQ-05",
            "issue": "Inconsistent department text",
            "file": "students.csv",
            "rows": dept_ids,
            "detail": "cse | Cse | Computer Science | ece | ECE | Mechanical",
        }
    )

    # DQ-06 name spacing / case (3)
    space_ids = [next(pick) for _ in range(3)]
    students.loc[students["Student_ID"] == space_ids[0], "Student_Name"] = (
        "  " + students.loc[students["Student_ID"] == space_ids[0], "Student_Name"].iloc[0]
    )
    students.loc[students["Student_ID"] == space_ids[1], "Student_Name"] = students.loc[
        students["Student_ID"] == space_ids[1], "Student_Name"
    ].iloc[0].upper()
    students.loc[students["Student_ID"] == space_ids[2], "Student_Name"] = (
        students.loc[students["Student_ID"] == space_ids[2], "Student_Name"].iloc[0] + "  "
    )
    issues.append(
        {
            "id": "DQ-06",
            "issue": "Extra spaces / mixed case in names",
            "file": "students.csv",
            "rows": space_ids,
            "detail": "leading spaces, ALL CAPS, trailing spaces",
        }
    )

    # DQ-09 gender (3)
    gen_ids = [next(pick), next(pick), next(pick)]
    students.loc[students["Student_ID"] == gen_ids[0], "Gender"] = "Male"
    students.loc[students["Student_ID"] == gen_ids[1], "Gender"] = "f"
    students.loc[students["Student_ID"] == gen_ids[2], "Gender"] = "female"
    issues.append(
        {
            "id": "DQ-09",
            "issue": "Inconsistent gender values",
            "file": "students.csv",
            "rows": gen_ids,
            "detail": "Male | f | female instead of M/F",
        }
    )

    # DQ-01 missing marks (4 cells) — keep original numbering from design: missing marks is DQ-01 in design
    # We document using design IDs in the markdown writer.

    miss_pairs = [
        (next(pick), "CS201"),
        (next(pick), "MA201"),
        (next(pick), "HS201"),
        (next(pick), "EC201"),
    ]
    for sid, code in miss_pairs:
        marks.loc[
            (marks["Student_ID"] == sid) & (marks["Subject_Code"] == code),
            "Marks",
        ] = np.nan
    issues.append(
        {
            "id": "DQ-01",
            "issue": "Missing Marks",
            "file": "marks.csv",
            "rows": [f"{s}-{c}" for s, c in miss_pairs],
            "detail": "Marks cell empty",
        }
    )

    # DQ-04 duplicate marks
    dup_mark_id = next(pick)
    extra_mark = marks.loc[
        (marks["Student_ID"] == dup_mark_id) & (marks["Subject_Code"] == "CS203")
    ].copy()
    marks = pd.concat([marks, extra_mark], ignore_index=True)
    issues.append(
        {
            "id": "DQ-04",
            "issue": "Duplicate marks row",
            "file": "marks.csv",
            "rows": [f"{dup_mark_id}-CS203"],
            "detail": "Same Student_ID + Subject_Code twice",
        }
    )

    # DQ-07 invalid marks
    inv_low_id, inv_high_id = next(pick), next(pick)
    marks.loc[
        (marks["Student_ID"] == inv_low_id) & (marks["Subject_Code"] == "MA201"),
        "Marks",
    ] = -5.0
    marks.loc[
        (marks["Student_ID"] == inv_high_id) & (marks["Subject_Code"] == "CS201"),
        "Marks",
    ] = 112.0
    issues.append(
        {
            "id": "DQ-07",
            "issue": "Invalid marks",
            "file": "marks.csv",
            "rows": [f"{inv_low_id}-MA201=-5", f"{inv_high_id}-CS201=112"],
            "detail": "Value outside 0-100",
        }
    )

    # DQ-08 invalid attendance
    att_over_id = next(pick)
    att_pct_id = next(pick)
    attendance.loc[attendance["Student_ID"] == att_over_id, "Classes_Attended"] = (
        int(attendance.loc[attendance["Student_ID"] == att_over_id, "Classes_Held"].iloc[0]) + 4
    )
    attendance.loc[attendance["Student_ID"] == att_pct_id, "Attendance_Pct"] = 105.50
    issues.append(
        {
            "id": "DQ-08",
            "issue": "Invalid attendance",
            "file": "attendance.csv",
            "rows": [att_over_id, att_pct_id],
            "detail": f"{att_over_id}: Attended > Held; {att_pct_id}: Attendance_Pct stored as 105.50",
        }
    )

    # Stable row order except extras appended at end
    students = students.reset_index(drop=True)
    attendance = attendance.sort_values("Student_ID").reset_index(drop=True)
    marks = marks.reset_index(drop=True)
    return students, attendance, marks, issues


def validate(
    clean_students: pd.DataFrame,
    clean_attendance: pd.DataFrame,
    clean_marks: pd.DataFrame,
    groups: dict,
    raw_students: pd.DataFrame,
    raw_attendance: pd.DataFrame,
    raw_marks: pd.DataFrame,
) -> dict:
    checks = []

    def add(name: str, ok: bool, expected, actual, notes: str = ""):
        checks.append(
            {
                "check": name,
                "status": "PASS" if ok else "FAIL",
                "expected": expected,
                "actual": actual,
                "notes": notes,
            }
        )

    add("clean_student_rows", len(clean_students) == N_STUDENTS, N_STUDENTS, len(clean_students))
    add("clean_attendance_rows", len(clean_attendance) == N_STUDENTS, N_STUDENTS, len(clean_attendance))
    add("clean_marks_rows", len(clean_marks) == N_STUDENTS * 5, N_STUDENTS * 5, len(clean_marks))

    unique_ids = set(clean_students["Student_ID"])
    add("unique_student_ids", unique_ids == set(student_id(i) for i in range(1, 151)), 150, len(unique_ids))
    add(
        "id_format",
        clean_students["Student_ID"].str.match(r"^STU\d{3}$").all(),
        "STU001-STU150",
        "ok" if clean_students["Student_ID"].str.match(r"^STU\d{3}$").all() else "bad format",
    )

    dept_counts = clean_students["Department"].value_counts().to_dict()
    add("dept_cse", dept_counts.get("CSE") == 60, 60, dept_counts.get("CSE"))
    add("dept_ece", dept_counts.get("ECE") == 50, 50, dept_counts.get("ECE"))
    add("dept_me", dept_counts.get("ME") == 40, 40, dept_counts.get("ME"))

    add(
        "attendance_ids_match_students",
        set(clean_attendance["Student_ID"]) == unique_ids,
        "1:1 all IDs",
        len(set(clean_attendance["Student_ID"]) & unique_ids),
    )
    add(
        "marks_ids_subset_students",
        set(clean_marks["Student_ID"]) == unique_ids,
        "all students have marks",
        len(set(clean_marks["Student_ID"])),
    )
    marks_per = clean_marks.groupby("Student_ID").size()
    add("five_subjects_each", (marks_per == 5).all(), 5, int(marks_per.min()) if len(marks_per) else 0)

    orphans_att = set(raw_attendance["Student_ID"]) - unique_ids
    orphans_marks = set(raw_marks["Student_ID"]) - unique_ids
    add("no_orphan_attendance", len(orphans_att) == 0, 0, len(orphans_att))
    add("no_orphan_marks", len(orphans_marks) == 0, 0, len(orphans_marks))

    clean_mark_ok = clean_marks["Marks"].between(0, 100).all()
    add("clean_marks_range_0_100", bool(clean_mark_ok), "0-100", f"{clean_marks['Marks'].min()} to {clean_marks['Marks'].max()}")

    recalc = np.round(
        clean_attendance["Classes_Attended"] / clean_attendance["Classes_Held"] * 100.0, 2
    )
    att_match = np.allclose(recalc, clean_attendance["Attendance_Pct"].astype(float), atol=0.011)
    add("clean_attendance_pct_matches_formula", bool(att_match), "Attended/Held*100", "match" if att_match else "mismatch")
    add(
        "clean_attended_le_held",
        (clean_attendance["Classes_Attended"] <= clean_attendance["Classes_Held"]).all(),
        True,
        bool((clean_attendance["Classes_Attended"] <= clean_attendance["Classes_Held"]).all()),
    )

    n_low = len(groups["low_attendance_ids"])
    n_risk = len(groups["at_risk_ids"])
    add("low_attendance_count_18_25", 18 <= n_low <= 25, "18-25", n_low)
    add("at_risk_count_12_18", 12 <= n_risk <= 18, "12-18", n_risk)
    add(
        "at_risk_is_subset_of_low_attendance",
        set(groups["at_risk_ids"]).issubset(set(groups["low_attendance_ids"])),
        True,
        True,
    )
    add(
        "low_attendance_not_equal_at_risk",
        n_low > n_risk,
        "low_att > at_risk",
        f"low_att={n_low}, at_risk={n_risk}",
    )

    add("raw_students_has_duplicate", len(raw_students) == N_STUDENTS + 1, 151, len(raw_students))
    add("raw_marks_has_duplicate", len(raw_marks) == N_STUDENTS * 5 + 1, 751, len(raw_marks))
    add("raw_attendance_rowcount", len(raw_attendance) == N_STUDENTS, 150, len(raw_attendance))
    add("raw_unique_student_ids_still_150", raw_students["Student_ID"].nunique() == 150, 150, int(raw_students["Student_ID"].nunique()))

    missing_names = int(raw_students["Student_Name"].isna().sum())
    add("raw_missing_names", missing_names == 2, 2, missing_names)
    missing_marks = int(raw_marks["Marks"].isna().sum())
    add("raw_missing_marks", missing_marks == 4, 4, missing_marks)
    invalid_marks = int(
        ((raw_marks["Marks"] < 0) | (raw_marks["Marks"] > 100)).fillna(False).sum()
    )
    add("raw_invalid_mark_count", invalid_marks == 2, 2, invalid_marks)

    over_held = int((raw_attendance["Classes_Attended"] > raw_attendance["Classes_Held"]).sum())
    add("raw_attended_gt_held", over_held == 1, 1, over_held)
    pct_over = int((raw_attendance["Attendance_Pct"] > 100).sum())
    add("raw_attendance_pct_gt_100", pct_over == 1, 1, pct_over)

    overall_clean = clean_marks.groupby("Student_ID")["Marks"].mean()
    corr = float(
        np.corrcoef(
            clean_attendance.set_index("Student_ID").loc[overall_clean.index, "Attendance_Pct"],
            overall_clean,
        )[0, 1]
    )
    add("clean_attendance_marks_positive_corr", corr > 0.3, "> 0.3", round(corr, 3))

    return {
        "checks": checks,
        "all_passed": all(c["status"] == "PASS" for c in checks),
        "clean_low_attendance": n_low,
        "clean_at_risk": n_risk,
        "clean_low_attendance_not_at_risk": len(groups["low_attendance_not_at_risk_ids"]),
        "clean_pass_count": int((overall_clean >= 40).sum()),
        "clean_fail_count": int((overall_clean < 40).sum()),
        "clean_mean_overall": round(float(overall_clean.mean()), 2),
        "clean_mean_attendance": round(float(clean_attendance["Attendance_Pct"].mean()), 2),
        "clean_corr_att_marks": round(corr, 3),
        "dept_counts": dept_counts,
        "groups": groups,
    }


def write_issues_md(issues: list[dict], groups: dict) -> str:
    lines = [
        "# Intentional data-quality issues (raw files only)",
        "",
        "These errors exist **only** in `data/raw/`. They are planted so Phase 3 cleaning can be demonstrated.",
        "They are **not** present in the in-memory clean tables used to design attendance/marks logic.",
        "",
        "Random seed: **42**.",
        "",
        "| ID | Issue | File | Affected keys | Detail |",
        "|----|-------|------|---------------|--------|",
    ]
    for item in sorted(issues, key=lambda x: x["id"]):
        rows = ", ".join(item["rows"])
        lines.append(
            f"| {item['id']} | {item['issue']} | `{item['file']}` | {rows} | {item['detail']} |"
        )
    lines += [
        "",
        "## Designed groups (from **clean** tables, before issues were planted)",
        "",
        "Use these as the intended analytical populations. After cleaning, Phase 3/4 may differ slightly if missing/invalid marks change a student’s overall average.",
        "",
        f"- Students with attendance **< 75%** (Q5, separate list): **{len(groups['low_attendance_ids'])}**",
        f"- Of those, **at-risk** (Q6, <75% **and** overall < 50): **{len(groups['at_risk_ids'])}**",
        f"- Low attendance but **not** at-risk (overall ≥ 50): **{len(groups['low_attendance_not_at_risk_ids'])}**",
        "",
        "### Low attendance IDs",
        "",
        ", ".join(groups["low_attendance_ids"]),
        "",
        "### At-risk IDs (subset of the list above)",
        "",
        ", ".join(groups["at_risk_ids"]),
        "",
        "### Low attendance, not at-risk",
        "",
        ", ".join(groups["low_attendance_not_at_risk_ids"]),
        "",
    ]
    return "\n".join(lines)


def write_validation_md(report: dict) -> str:
    lines = [
        "# Phase 2 — Raw data validation",
        "",
        f"**Overall:** {'ALL CHECKS PASSED' if report['all_passed'] else 'SOME CHECKS FAILED'}",
        "",
        "This is **generation QA**, not EDA. No charts and no insights beyond counts needed to prove the files are usable.",
        "",
        "## Designed analytical counts (clean tables)",
        "",
        "| Metric | Value | Note |",
        "|--------|-------|------|",
        f"| Mean overall marks | {report['clean_mean_overall']} | Before planted errors |",
        f"| Mean attendance % | {report['clean_mean_attendance']} | Before planted errors |",
        f"| Pass (overall ≥ 40, **project rule**) | {report['clean_pass_count']} | Not official college policy |",
        f"| Fail (overall < 40) | {report['clean_fail_count']} | Project rule |",
        f"| Below 75% attendance | {report['clean_low_attendance']} | Q5 list |",
        f"| At-risk (<75% and overall < 50) | {report['clean_at_risk']} | Q6 subset |",
        f"| Below 75% but not at-risk | {report['clean_low_attendance_not_at_risk']} | Must stay visible |",
        f"| Corr(attendance, overall marks) | {report['clean_corr_att_marks']} | Should be positive |",
        "",
        "## Check results",
        "",
        "| Check | Status | Expected | Actual | Notes |",
        "|-------|--------|----------|--------|-------|",
    ]
    for c in report["checks"]:
        lines.append(
            f"| {c['check']} | **{c['status']}** | {c['expected']} | {c['actual']} | {c['notes']} |"
        )
    lines += [
        "",
        "## How to re-run",
        "",
        "```text",
        "python python/generate_raw_data.py",
        "```",
        "",
        "The script overwrites the three raw CSVs and this report. Seed is fixed at 42.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    rng = np.random.default_rng(SEED)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    DOC_DIR.mkdir(parents=True, exist_ok=True)

    clean_students, clean_attendance, clean_marks, groups = build_clean_tables(rng)
    raw_students, raw_attendance, raw_marks, issues = inject_quality_issues(
        rng, clean_students, clean_attendance, clean_marks, groups
    )

    raw_students.to_csv(RAW_DIR / "students.csv", index=False)
    raw_attendance.to_csv(RAW_DIR / "attendance.csv", index=False)
    raw_marks.to_csv(RAW_DIR / "marks.csv", index=False)

    report = validate(
        clean_students,
        clean_attendance,
        clean_marks,
        groups,
        raw_students,
        raw_attendance,
        raw_marks,
    )
    report_out = {k: v for k, v in report.items() if k != "groups"}

    (DOC_DIR / "intentional_data_issues.md").write_text(
        write_issues_md(issues, groups), encoding="utf-8"
    )
    (DOC_DIR / "phase2_raw_validation.md").write_text(
        write_validation_md(report), encoding="utf-8"
    )

    failed = [c for c in report["checks"] if c["status"] != "PASS"]
    print("Wrote:", RAW_DIR / "students.csv")
    print("Wrote:", RAW_DIR / "attendance.csv")
    print("Wrote:", RAW_DIR / "marks.csv")
    print("Validation passed:" if report["all_passed"] else "Validation FAILED:")
    if failed:
        for c in failed:
            print(" ", c)
    else:
        print(" All checks PASS")
    print(
        f"Low attendance={report['clean_low_attendance']} | "
        f"At-risk={report['clean_at_risk']} | "
        f"Low-att not at-risk={report['clean_low_attendance_not_at_risk']}"
    )


if __name__ == "__main__":
    main()
