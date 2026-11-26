"""
Student Performance & Attendance — Streamlit dashboard
Reads data/cleaned/ only. Does not write to data files.
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
CLEAN = ROOT / "data" / "cleaned"

NAVY = "#1F4E79"
BLUE = "#2E75B6"
TEAL = "#1B7F79"
ORANGE = "#ED7D31"
RED = "#C00000"
GREEN = "#548235"
GOLD = "#C9A227"
BG = "#F4F7FB"
CARD_BG = "#FFFFFF"

PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Segoe UI, Inter, sans-serif", color="#1B2A4A", size=13),
    margin=dict(l=40, r=24, t=56, b=40),
    hoverlabel=dict(bgcolor="white", font_size=12),
)


@st.cache_data
def load_tables() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    students = pd.read_csv(CLEAN / "students.csv")
    attendance = pd.read_csv(CLEAN / "attendance.csv")
    marks = pd.read_csv(CLEAN / "marks.csv")
    return students, attendance, marks


def assign_grade(avg: float) -> str:
    if pd.isna(avg):
        return "NA"
    if avg >= 90:
        return "A+"
    if avg >= 80:
        return "A"
    if avg >= 70:
        return "B"
    if avg >= 60:
        return "C"
    if avg >= 50:
        return "D"
    if avg >= 40:
        return "E"
    return "F"


def build_summary(students: pd.DataFrame, attendance: pd.DataFrame, marks: pd.DataFrame) -> pd.DataFrame:
    overall = marks.groupby("Student_ID", as_index=True)["Marks"].mean()
    valid_n = marks.groupby("Student_ID")["Marks"].apply(lambda s: int(s.notna().sum()))
    row_n = marks.groupby("Student_ID").size()

    df = students.merge(
        attendance[["Student_ID", "Classes_Held", "Classes_Attended", "Attendance_Pct"]],
        on="Student_ID",
        how="left",
    )
    df["Overall_Avg"] = df["Student_ID"].map(overall)
    df["Valid_Mark_Count"] = df["Student_ID"].map(valid_n)
    df["Subject_Rows"] = df["Student_ID"].map(row_n)
    df["Incomplete_Marks"] = df["Valid_Mark_Count"] < df["Subject_Rows"]
    df["Result"] = pd.Series("Fail", index=df.index)
    df.loc[df["Overall_Avg"] >= 40, "Result"] = "Pass"
    df.loc[df["Overall_Avg"].isna(), "Result"] = "Unknown"
    df["Grade"] = df["Overall_Avg"].map(assign_grade)
    df["Low_Attendance"] = df["Attendance_Pct"] < 75
    df["At_Risk"] = df["Low_Attendance"] & (df["Overall_Avg"] < 50)
    df["Low_Att_Not_At_Risk"] = df["Low_Attendance"] & ~df["At_Risk"]
    df["Attendance_Status"] = "75% or above"
    df.loc[df["Low_Att_Not_At_Risk"], "Attendance_Status"] = "Below 75% (not at-risk)"
    df.loc[df["At_Risk"], "Attendance_Status"] = "At-risk"
    return df


def inject_css() -> None:
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');
        html, body, [class*="css"]  {{
            font-family: 'DM Sans', Segoe UI, sans-serif;
        }}
        .stApp {{
            background: linear-gradient(180deg, #EAF0F8 0%, {BG} 180px, {BG} 100%);
        }}
        [data-testid="stSidebar"] {{
            background: linear-gradient(180deg, #14253F 0%, #1F4E79 100%);
        }}
        [data-testid="stSidebar"] * {{
            color: #F4F7FB !important;
        }}
        [data-testid="stSidebar"] .stSelectbox label,
        [data-testid="stSidebar"] .stMultiSelect label,
        [data-testid="stSidebar"] p {{
            color: #D6E4F5 !important;
        }}
        .hero {{
            background: linear-gradient(120deg, {NAVY} 0%, {BLUE} 58%, {TEAL} 100%);
            border-radius: 18px;
            padding: 1.35rem 1.6rem 1.2rem 1.6rem;
            color: white;
            margin-bottom: 1.1rem;
            box-shadow: 0 10px 28px rgba(31, 78, 121, 0.22);
        }}
        .hero h1 {{
            margin: 0 0 0.25rem 0;
            font-size: 1.7rem;
            font-weight: 700;
            letter-spacing: -0.02em;
        }}
        .hero p {{
            margin: 0;
            opacity: 0.92;
            font-size: 0.95rem;
        }}
        .kpi {{
            background: {CARD_BG};
            border-radius: 16px;
            padding: 0.95rem 1rem 0.85rem 1rem;
            border: 1px solid #E4EAF2;
            box-shadow: 0 6px 18px rgba(20, 37, 63, 0.06);
            min-height: 108px;
        }}
        .kpi .label {{
            font-size: 0.78rem;
            color: #5B6B82;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }}
        .kpi .value {{
            font-size: 1.55rem;
            font-weight: 700;
            color: {NAVY};
            margin-top: 0.2rem;
            line-height: 1.2;
        }}
        .kpi .hint {{
            font-size: 0.75rem;
            color: #7A889C;
            margin-top: 0.15rem;
        }}
        .kpi.warn .value {{ color: {ORANGE}; }}
        .kpi.risk .value {{ color: {RED}; }}
        .kpi.ok .value {{ color: {GREEN}; }}
        .section-title {{
            font-size: 1.05rem;
            font-weight: 700;
            color: {NAVY};
            margin: 0.4rem 0 0.7rem 0;
        }}
        .footnote {{
            color: #6B7A90;
            font-size: 0.8rem;
            margin-top: 1.2rem;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def kpi_card(label: str, value: str, hint: str = "", kind: str = "") -> str:
    cls = f"kpi {kind}".strip()
    hint_html = f'<div class="hint">{hint}</div>' if hint else ""
    return f'<div class="{cls}"><div class="label">{label}</div><div class="value">{value}</div>{hint_html}</div>'


def apply_filters(df: pd.DataFrame, departments: list[str], att_status: str) -> pd.DataFrame:
    out = df.copy()
    if departments:
        out = out[out["Department"].isin(departments)]
    if att_status == "Below 75%":
        out = out[out["Low_Attendance"]]
    elif att_status == "75% or above":
        out = out[~out["Low_Attendance"]]
    elif att_status == "At-risk":
        out = out[out["At_Risk"]]
    elif att_status == "Below 75% but not at-risk":
        out = out[out["Low_Att_Not_At_Risk"]]
    return out


def main() -> None:
    st.set_page_config(
        page_title="Student Performance & Attendance",
        page_icon="🎓",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_css()

    students, attendance, marks = load_tables()
    summary = build_summary(students, attendance, marks)
    marks = marks.copy()

    with st.sidebar:
        st.markdown("### Filters")
        st.caption("Slicers apply to KPIs, charts and the student table.")
        dept_options = sorted(summary["Department"].dropna().unique().tolist())
        departments = st.multiselect("Department", dept_options, default=dept_options)
        att_status = st.selectbox(
            "Attendance status",
            [
                "All students",
                "Below 75%",
                "75% or above",
                "At-risk",
                "Below 75% but not at-risk",
            ],
        )
        st.markdown("---")
        st.markdown("**Project rules**")
        st.caption(
            "Pass: overall average ≥ 40 (project rule, not college policy).\n\n"
            "Low attendance: attendance % < 75.\n\n"
            "At-risk: attendance % < 75 **and** overall average < 50.\n\n"
            "Averages skip missing/invalid marks. They are not filled with 0."
        )

    filtered = apply_filters(summary, departments, att_status)
    filtered_ids = set(filtered["Student_ID"])
    marks_f = marks[marks["Student_ID"].isin(filtered_ids)]

    n = len(filtered)
    avg_marks = filtered["Overall_Avg"].mean()
    avg_att = filtered["Attendance_Pct"].mean()
    pass_n = int((filtered["Result"] == "Pass").sum())
    pass_pct = (pass_n / n * 100) if n else 0.0
    low_n = int(filtered["Low_Attendance"].sum())
    risk_n = int(filtered["At_Risk"].sum())

    st.markdown(
        """
        <div class="hero">
            <h1>Student Performance & Attendance</h1>
            <p>Semester 3 academic analytics · cleaned project data · interactive filters</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    cards = [
        (c1, kpi_card("Total students", f"{n}", "Unique Student_ID", "")),
        (c2, kpi_card("Average marks", f"{avg_marks:.2f}" if pd.notna(avg_marks) else "—", "Valid papers only", "")),
        (c3, kpi_card("Average attendance", f"{avg_att:.2f}%" if pd.notna(avg_att) else "—", "Semester %", "")),
        (c4, kpi_card("Pass percentage", f"{pass_pct:.2f}%", f"{pass_n} of {n}  ·  rule ≥ 40", "ok")),
        (c5, kpi_card("Low attendance", f"{low_n}", "Attendance < 75%", "warn")),
        (c6, kpi_card("At-risk students", f"{risk_n}", "< 75% and avg < 50", "risk")),
    ]
    for col, html in cards:
        col.markdown(html, unsafe_allow_html=True)

    st.markdown('<div class="section-title">Performance overview</div>', unsafe_allow_html=True)
    r1c1, r1c2 = st.columns(2)

    dept_counts = (
        filtered.groupby("Department", as_index=False)
        .agg(Students=("Student_ID", "count"))
        .sort_values("Department")
    )
    fig_dept = px.bar(
        dept_counts,
        x="Department",
        y="Students",
        text="Students",
        color="Department",
        color_discrete_sequence=[NAVY, BLUE, TEAL],
        title="Department-wise student distribution",
    )
    fig_dept.update_traces(textposition="outside", cliponaxis=False)
    fig_dept.update_layout(**PLOTLY_LAYOUT, showlegend=False, yaxis_title="Students")
    r1c1.plotly_chart(fig_dept, use_container_width=True)

    subj = (
        marks_f.groupby("Subject_Name", as_index=False)["Marks"]
        .mean()
        .dropna(subset=["Marks"])
        .sort_values("Marks")
    )
    fig_subj = px.bar(
        subj,
        x="Marks",
        y="Subject_Name",
        orientation="h",
        text=subj["Marks"].map(lambda x: f"{x:.1f}"),
        title="Subject-wise average marks",
        color="Marks",
        color_continuous_scale=["#9DC3E6", NAVY],
    )
    fig_subj.update_traces(textposition="outside", cliponaxis=False)
    fig_subj.update_layout(
        **PLOTLY_LAYOUT,
        coloraxis_showscale=False,
        xaxis=dict(range=[0, 100], title="Average marks"),
        yaxis_title="",
    )
    r1c2.plotly_chart(fig_subj, use_container_width=True)

    r2c1, r2c2 = st.columns(2)

    scatter_df = filtered.dropna(subset=["Attendance_Pct", "Overall_Avg"]).copy()
    fig_sc = px.scatter(
        scatter_df,
        x="Attendance_Pct",
        y="Overall_Avg",
        color="Attendance_Status",
        hover_name="Student_Name",
        hover_data={
            "Student_ID": True,
            "Department": True,
            "Attendance_Pct": ":.2f",
            "Overall_Avg": ":.2f",
            "Grade": True,
            "Attendance_Status": False,
        },
        color_discrete_map={
            "At-risk": RED,
            "Below 75% (not at-risk)": ORANGE,
            "75% or above": BLUE,
        },
        title="Attendance vs overall marks",
    )
    fig_sc.add_vline(x=75, line_dash="dash", line_color=RED, annotation_text="75%")
    fig_sc.add_hline(y=50, line_dash="dot", line_color=ORANGE, annotation_text="Avg 50")
    fig_sc.update_traces(marker=dict(size=9, opacity=0.82))
    fig_sc.update_layout(
        **PLOTLY_LAYOUT,
        xaxis_title="Attendance %",
        yaxis_title="Overall average",
        xaxis=dict(range=[50, 102]),
        yaxis=dict(range=[20, 100]),
        legend_title="",
    )
    r2c1.plotly_chart(fig_sc, use_container_width=True)

    result_counts = (
        filtered["Result"]
        .value_counts()
        .reindex(["Pass", "Fail", "Unknown"])
        .fillna(0)
        .reset_index()
    )
    result_counts.columns = ["Result", "Students"]
    result_counts = result_counts[result_counts["Students"] > 0]
    fig_pf = px.pie(
        result_counts,
        names="Result",
        values="Students",
        hole=0.55,
        color="Result",
        color_discrete_map={"Pass": GREEN, "Fail": RED, "Unknown": GOLD},
        title="Pass vs fail (project rule ≥ 40)",
    )
    fig_pf.update_traces(textinfo="label+percent+value")
    fig_pf.update_layout(**PLOTLY_LAYOUT, legend_title="")
    r2c2.plotly_chart(fig_pf, use_container_width=True)

    cat_counts = (
        filtered["Attendance_Status"]
        .value_counts()
        .reindex(["At-risk", "Below 75% (not at-risk)", "75% or above"])
        .fillna(0)
        .reset_index()
    )
    cat_counts.columns = ["Attendance_Status", "Students"]
    fig_cat = px.bar(
        cat_counts,
        x="Attendance_Status",
        y="Students",
        text="Students",
        color="Attendance_Status",
        color_discrete_map={
            "At-risk": RED,
            "Below 75% (not at-risk)": ORANGE,
            "75% or above": BLUE,
        },
        title="Attendance category distribution",
    )
    fig_cat.update_traces(textposition="outside", cliponaxis=False)
    fig_cat.update_layout(**PLOTLY_LAYOUT, showlegend=False, xaxis_title="", yaxis_title="Students")
    st.plotly_chart(fig_cat, use_container_width=True)

    st.markdown('<div class="section-title">Student details</div>', unsafe_allow_html=True)
    t1, t2 = st.columns([2, 1])
    with t1:
        query = st.text_input("Search by name or Student ID", placeholder="e.g. STU143 or Ananya")
    with t2:
        only_incomplete = st.checkbox("Incomplete marks only", value=False)

    table = filtered.copy()
    if query.strip():
        q = query.strip().lower()
        table = table[
            table["Student_ID"].str.lower().str.contains(q, na=False)
            | table["Student_Name"].str.lower().str.contains(q, na=False)
        ]
    if only_incomplete:
        table = table[table["Incomplete_Marks"]]

    show = table[
        [
            "Student_ID",
            "Student_Name",
            "Department",
            "Section",
            "Attendance_Pct",
            "Overall_Avg",
            "Grade",
            "Result",
            "Valid_Mark_Count",
            "Incomplete_Marks",
            "Low_Attendance",
            "At_Risk",
        ]
    ].sort_values(["At_Risk", "Low_Attendance", "Overall_Avg"], ascending=[False, False, True])
    show = show.rename(
        columns={
            "Attendance_Pct": "Attendance %",
            "Overall_Avg": "Overall avg",
            "Valid_Mark_Count": "Valid papers",
            "Incomplete_Marks": "Incomplete",
            "Low_Attendance": "Below 75%",
            "At_Risk": "At-risk",
        }
    )

    def highlight_low_att(row: pd.Series) -> list[str]:
        if row.get("At-risk") is True:
            return ["background-color: #FDECEA; color: #5A1414"] * len(row)
        if row.get("Below 75%") is True:
            return ["background-color: #FFF4E8; color: #7A3E0B"] * len(row)
        return [""] * len(row)

    styled = (
        show.style.apply(highlight_low_att, axis=1)
        .format({"Attendance %": "{:.2f}", "Overall avg": "{:.2f}"}, na_rep="—")
    )
    st.dataframe(styled, use_container_width=True, hide_index=True, height=420)
    st.caption(
        f"{len(show)} students shown · orange = attendance below 75% · red = at-risk "
        "(below 75% and overall average below 50)."
    )
    st.markdown(
        '<p class="footnote">Source: data/cleaned (students, attendance, marks). '
        "Pass threshold is a simplified project rule, not official college policy. "
        "At-risk is a subset of the low-attendance list, not a replacement for it.</p>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
