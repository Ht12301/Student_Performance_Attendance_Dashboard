import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(page_title="Student Performance Dashboard", page_icon="🎓", layout="wide")

DATA_DIR = Path(__file__).parent / "data"

@st.cache_data
def load_data():
    required = ["students.csv", "marks.csv", "attendance.csv"]
    missing = [name for name in required if not (DATA_DIR / name).exists()]
    if missing:
        raise FileNotFoundError("Missing data file(s): " + ", ".join(missing) + ". Upload the complete data folder.")
    students = pd.read_csv(DATA_DIR / "students.csv")
    marks = pd.read_csv(DATA_DIR / "marks.csv")
    attendance = pd.read_csv(DATA_DIR / "attendance.csv")

    students_required = {"student_id", "student_name", "class", "section"}
    marks_required = {"student_id", "subject", "marks", "max_marks"}
    attendance_required = {"student_id", "subject", "classes_attended", "total_classes"}
    for label, df, cols in [
        ("students.csv", students, students_required),
        ("marks.csv", marks, marks_required),
        ("attendance.csv", attendance, attendance_required),
    ]:
        absent = cols - set(df.columns)
        if absent:
            raise ValueError(f"{label} is missing columns: {', '.join(sorted(absent))}")
    marks["marks"] = pd.to_numeric(marks["marks"], errors="coerce")
    marks["max_marks"] = pd.to_numeric(marks["max_marks"], errors="coerce")
    attendance["classes_attended"] = pd.to_numeric(attendance["classes_attended"], errors="coerce")
    attendance["total_classes"] = pd.to_numeric(attendance["total_classes"], errors="coerce")
    marks = marks.dropna(subset=["marks", "max_marks"])
    attendance = attendance.dropna(subset=["classes_attended", "total_classes"])
    if (marks["max_marks"] <= 0).any() or (attendance["total_classes"] <= 0).any():
        raise ValueError("Maximum marks and total classes must be greater than zero.")
    marks["percentage"] = marks["marks"] / marks["max_marks"] * 100
    attendance["attendance_pct"] = attendance["classes_attended"] / attendance["total_classes"] * 100
    return students, marks, attendance

st.title("🎓 Student Performance & Attendance Dashboard")
st.caption("Demo dataset for dashboard deployment. Replace the CSV files with your own data using the same column names.")

try:
    students, marks, attendance = load_data()
except Exception as exc:
    st.error(f"Could not load dashboard data: {exc}")
    st.stop()

classes = ["All"] + sorted(students["class"].dropna().astype(str).unique().tolist())
sections = ["All"] + sorted(students["section"].dropna().astype(str).unique().tolist())
c1, c2, c3 = st.columns(3)
selected_class = c1.selectbox("Class", classes)
selected_section = c2.selectbox("Section", sections)
student_query = c3.text_input("Search student")

filtered_students = students.copy()
if selected_class != "All":
    filtered_students = filtered_students[filtered_students["class"].astype(str) == selected_class]
if selected_section != "All":
    filtered_students = filtered_students[filtered_students["section"].astype(str) == selected_section]
if student_query.strip():
    filtered_students = filtered_students[filtered_students["student_name"].str.contains(student_query.strip(), case=False, na=False)]

ids = filtered_students["student_id"].unique()
fmarks = marks[marks["student_id"].isin(ids)].merge(filtered_students, on="student_id", how="inner")
fatt = attendance[attendance["student_id"].isin(ids)].merge(filtered_students, on="student_id", how="inner")

avg_marks = fmarks["percentage"].mean() if not fmarks.empty else 0
avg_att = fatt["attendance_pct"].mean() if not fatt.empty else 0
low_att_count = fatt.groupby("student_id")["attendance_pct"].mean().lt(75).sum() if not fatt.empty else 0

k1, k2, k3, k4 = st.columns(4)
k1.metric("Students", f"{len(filtered_students)}")
k2.metric("Average marks", f"{avg_marks:.1f}%")
k3.metric("Average attendance", f"{avg_att:.1f}%")
k4.metric("Students below 75% attendance", f"{low_att_count}")

left, right = st.columns(2)
with left:
    st.subheader("Average marks by subject")
    if not fmarks.empty:
        chart = fmarks.groupby("subject", as_index=False)["percentage"].mean().set_index("subject")
        st.bar_chart(chart)
    else:
        st.info("No marks found for these filters.")
with right:
    st.subheader("Grade distribution")
    if not fmarks.empty:
        def grade(p):
            if p >= 90: return "A+"
            if p >= 80: return "A"
            if p >= 70: return "B"
            if p >= 60: return "C"
            if p >= 50: return "D"
            return "F"
        grade_data = fmarks.assign(grade=fmarks["percentage"].apply(grade))["grade"].value_counts().sort_index()
        st.bar_chart(grade_data)
    else:
        st.info("No grade data found.")

st.subheader("Student performance")
if not fmarks.empty:
    performance = fmarks.groupby(["student_id", "student_name", "class", "section"], as_index=False)["percentage"].mean()
    performance = performance.rename(columns={"percentage": "average_marks"}).sort_values("average_marks", ascending=False)
    st.dataframe(performance.round({"average_marks": 1}), use_container_width=True, hide_index=True)
    st.download_button("Download performance CSV", performance.to_csv(index=False).encode("utf-8"), "student_performance.csv", "text/csv")
else:
    st.info("No student performance rows to display.")

st.subheader("Attendance details")
if not fatt.empty:
    attendance_summary = fatt.groupby(["student_id", "student_name", "class", "section"], as_index=False)["attendance_pct"].mean()
    attendance_summary = attendance_summary.rename(columns={"attendance_pct": "attendance_percentage"}).sort_values("attendance_percentage")
    st.dataframe(attendance_summary.round({"attendance_percentage": 1}), use_container_width=True, hide_index=True)
    st.download_button("Download attendance CSV", attendance_summary.to_csv(index=False).encode("utf-8"), "attendance_summary.csv", "text/csv")
else:
    st.info("No attendance rows to display.")

with st.expander("Data format required"):
    st.write("Keep the three CSV files inside the data folder. Column names must match the sample files.")
    st.code("students.csv: student_id, student_name, class, section\nmarks.csv: student_id, subject, marks, max_marks\nattendance.csv: student_id, subject, classes_attended, total_classes")
