from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"

st.set_page_config(page_title="Student Performance Dashboard", page_icon="🎓", layout="wide")

@st.cache_data
def load_data():
    students = pd.read_csv(DATA / "students_sample.csv")
    marks = pd.read_csv(DATA / "marks_sample.csv")
    attendance = pd.read_csv(DATA / "attendance_sample.csv")

    for frame in (students, marks, attendance):
        frame.columns = frame.columns.str.strip().str.upper()

    marks["MARKS_OBTAINED"] = pd.to_numeric(marks["MARKS_OBTAINED"], errors="coerce")
    marks["MAX_MARKS"] = pd.to_numeric(marks["MAX_MARKS"], errors="coerce")
    attendance["CLASSES_HELD"] = pd.to_numeric(attendance["CLASSES_HELD"], errors="coerce")
    attendance["CLASSES_ATTENDED"] = pd.to_numeric(attendance["CLASSES_ATTENDED"], errors="coerce")

    marks = marks[
        marks["MARKS_OBTAINED"].between(0, marks["MAX_MARKS"])
        & (marks["MAX_MARKS"] > 0)
    ].copy()
    attendance = attendance[
        (attendance["CLASSES_HELD"] > 0)
        & (attendance["CLASSES_ATTENDED"] >= 0)
        & (attendance["CLASSES_ATTENDED"] <= attendance["CLASSES_HELD"])
    ].copy()

    attendance["ATTENDANCE_PCT"] = (
        attendance["CLASSES_ATTENDED"] / attendance["CLASSES_HELD"] * 100
    )
    df = marks.merge(students, on="STUDENT_ID", how="left", validate="many_to_one")
    df = df.merge(
        attendance[["STUDENT_ID","SUBJECT_ID","ATTENDANCE_PCT","CLASSES_HELD","CLASSES_ATTENDED"]],
        on=["STUDENT_ID","SUBJECT_ID"], how="left", validate="one_to_one"
    )
    df["PERCENTAGE"] = df["MARKS_OBTAINED"] / df["MAX_MARKS"] * 100

    def grade(p):
        if pd.isna(p): return "N/A"
        if p >= 90: return "A"
        if p >= 80: return "B"
        if p >= 70: return "C"
        if p >= 60: return "D"
        if p >= 40: return "E"
        return "F"

    df["GRADE"] = df["PERCENTAGE"].apply(grade)
    df["RESULT_STATUS"] = df["PERCENTAGE"].apply(
        lambda p: "PASS" if pd.notna(p) and p >= 40 else "FAIL"
    )
    return df

st.title("🎓 Student Performance & Attendance Dashboard")
st.caption("Python • Pandas • Streamlit | Demonstration dataset")

with st.sidebar:
    st.header("Dashboard filters")
    threshold = st.slider("Low attendance threshold (%)", 0, 100, 75)
    if st.button("Refresh data"):
        st.cache_data.clear()
        st.rerun()

try:
    raw = load_data()
except Exception as error:
    st.error("Unable to read the input CSV files.")
    st.code(str(error))
    st.markdown(
        "Keep these three files inside the **data** folder next to `app.py`: "
        "`students_sample.csv`, `marks_sample.csv`, and `attendance_sample.csv`."
    )
    st.stop()

df = raw.copy()
with st.sidebar:
    for col, label in [("CLASS_NAME","Class"),("SECTION_NAME","Section"),("SUBJECT_ID","Subject")]:
        if col in df.columns:
            choices = sorted(df[col].dropna().astype(str).unique())
            selected = st.multiselect(label, choices, default=choices)
            if selected:
                df = df[df[col].astype(str).isin(selected)]

if df.empty:
    st.warning("No records match these filters. Select at least one class, section, and subject.")
    st.stop()

total = df["STUDENT_ID"].nunique()
average = df["PERCENTAGE"].mean()
pass_rate = (df["RESULT_STATUS"].eq("PASS").mean() * 100)
avg_att = df["ATTENDANCE_PCT"].mean()
low_count = df.loc[df["ATTENDANCE_PCT"] < threshold, "STUDENT_ID"].nunique()

a,b,c,d,e = st.columns(5)
a.metric("Total students", total)
b.metric("Average marks", f"{average:.1f}%")
c.metric("Pass rate", f"{pass_rate:.1f}%")
d.metric("Average attendance", f"{avg_att:.1f}%")
e.metric("Low attendance", low_count)

left, right = st.columns(2)
with left:
    st.subheader("Grade distribution")
    grades = df["GRADE"].value_counts().reindex(["A","B","C","D","E","F"], fill_value=0)
    st.bar_chart(grades)
with right:
    st.subheader("Average marks by subject")
    by_subject = df.groupby("SUBJECT_ID")["PERCENTAGE"].mean().sort_values(ascending=False)
    st.bar_chart(by_subject)

st.subheader("Top 10 students")
toppers = (
    df.groupby(["STUDENT_ID","STUDENT_NAME"], as_index=False)
      .agg(OVERALL_PERCENTAGE=("PERCENTAGE","mean"),
           AVERAGE_ATTENDANCE=("ATTENDANCE_PCT","mean"))
      .sort_values("OVERALL_PERCENTAGE", ascending=False)
      .head(10)
)
toppers.insert(0, "RANK", range(1, len(toppers)+1))
st.dataframe(toppers.round(2), use_container_width=True, hide_index=True)

st.subheader(f"Low-attendance records (below {threshold}%)")
low = df[df["ATTENDANCE_PCT"] < threshold]
if low.empty:
    st.success("No low-attendance students in this selection.")
else:
    st.dataframe(
        low[["STUDENT_ID","STUDENT_NAME","SUBJECT_ID","CLASSES_ATTENDED",
             "CLASSES_HELD","ATTENDANCE_PCT"]].round(2),
        use_container_width=True, hide_index=True
    )

st.subheader("Search student records")
query = st.text_input("Enter student ID or name")
view = df.copy()
if query.strip():
    match = (
        view["STUDENT_ID"].astype(str).str.contains(query, case=False, na=False)
        | view["STUDENT_NAME"].astype(str).str.contains(query, case=False, na=False)
    )
    view = view[match]
st.dataframe(view.round(2), use_container_width=True, hide_index=True)
st.download_button(
    "Download filtered data as CSV",
    data=view.to_csv(index=False).encode("utf-8"),
    file_name="student_performance_filtered.csv",
    mime="text/csv"
)

st.info("The included student records are synthetic sample data. Replace them with approved data before submission.")
