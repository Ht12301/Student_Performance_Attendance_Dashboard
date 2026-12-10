import argparse
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
REPORTS = ROOT / "reports"


def load_csv(path):
    if not path.exists():
        raise FileNotFoundError(f"Missing input file: {path}")
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip().str.upper()
    return df


def run_etl(data_dir=DATA, output_dir=REPORTS, attendance_threshold=75):
    data_dir, output_dir = Path(data_dir), Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    students = load_csv(data_dir / "students_sample.csv")
    marks = load_csv(data_dir / "marks_sample.csv")
    attendance = load_csv(data_dir / "attendance_sample.csv")

    required = {
        "students": {"STUDENT_ID", "STUDENT_NAME"},
        "marks": {"STUDENT_ID", "SUBJECT_ID", "MARKS_OBTAINED", "MAX_MARKS"},
        "attendance": {"STUDENT_ID", "SUBJECT_ID", "CLASSES_HELD", "CLASSES_ATTENDED"},
    }
    for name, frame in [("students", students), ("marks", marks), ("attendance", attendance)]:
        missing = required[name] - set(frame.columns)
        if missing:
            raise ValueError(f"{name} is missing columns: {sorted(missing)}")

    duplicate_students = students[students.duplicated("STUDENT_ID", keep=False)].copy()
    students = students.drop_duplicates("STUDENT_ID", keep="first")
    marks["MARKS_OBTAINED"] = pd.to_numeric(marks["MARKS_OBTAINED"], errors="coerce")
    marks["MAX_MARKS"] = pd.to_numeric(marks["MAX_MARKS"], errors="coerce")
    invalid_marks = marks[
        marks["MARKS_OBTAINED"].isna() | marks["MAX_MARKS"].isna() |
        (marks["MARKS_OBTAINED"] < 0) | (marks["MAX_MARKS"] <= 0) |
        (marks["MARKS_OBTAINED"] > marks["MAX_MARKS"])
    ].copy()
    marks_clean = marks.drop(index=invalid_marks.index).copy()

    for col in ["CLASSES_HELD", "CLASSES_ATTENDED"]:
        attendance[col] = pd.to_numeric(attendance[col], errors="coerce")
    invalid_attendance = attendance[
        attendance[["CLASSES_HELD", "CLASSES_ATTENDED"]].isna().any(axis=1) |
        (attendance["CLASSES_HELD"] < 0) | (attendance["CLASSES_ATTENDED"] < 0) |
        (attendance["CLASSES_ATTENDED"] > attendance["CLASSES_HELD"])
    ].copy()
    attendance_clean = attendance.drop(index=invalid_attendance.index).copy()
    attendance_clean["ATTENDANCE_PCT"] = np.where(
        attendance_clean["CLASSES_HELD"] > 0,
        attendance_clean["CLASSES_ATTENDED"] / attendance_clean["CLASSES_HELD"] * 100,
        np.nan,
    )

    # Aggregate attendance by student + subject + term to avoid row multiplication.
    keys = ["STUDENT_ID", "SUBJECT_ID"]
    att_summary = attendance_clean.groupby(keys, as_index=False).agg(
        CLASSES_HELD=("CLASSES_HELD", "sum"),
        CLASSES_ATTENDED=("CLASSES_ATTENDED", "sum"),
    )
    att_summary["ATTENDANCE_PCT"] = np.where(
        att_summary["CLASSES_HELD"] > 0,
        att_summary["CLASSES_ATTENDED"] / att_summary["CLASSES_HELD"] * 100,
        np.nan,
    )

    analysis = marks_clean.merge(students, on="STUDENT_ID", how="left", validate="many_to_one")
    analysis = analysis.merge(att_summary, on=keys, how="left", validate="many_to_one")
    analysis["PERCENTAGE"] = analysis["MARKS_OBTAINED"] / analysis["MAX_MARKS"] * 100
    bins = [-0.001, 39.999, 59.999, 69.999, 79.999, 89.999, 100]
    analysis["GRADE"] = pd.cut(analysis["PERCENTAGE"], bins=bins, labels=["F", "E", "D", "C", "B", "A"]).astype("string")
    analysis["RESULT_STATUS"] = np.where(analysis["PERCENTAGE"] >= 40, "PASS", "FAIL")
    analysis["ATTENDANCE_FLAG"] = np.where(analysis["ATTENDANCE_PCT"] < attendance_threshold, "LOW", "OK")

    analysis.to_csv(output_dir / "student_performance_clean.csv", index=False)
    invalid_marks.to_csv(output_dir / "invalid_marks_report.csv", index=False)
    invalid_attendance.to_csv(output_dir / "invalid_attendance_report.csv", index=False)
    duplicate_students.to_csv(output_dir / "duplicate_students_report.csv", index=False)
    low_attendance = analysis[analysis["ATTENDANCE_PCT"] < attendance_threshold]
    low_attendance.to_csv(output_dir / "low_attendance_students.csv", index=False)

    summary = analysis.groupby("STUDENT_ID", as_index=False).agg(
        STUDENT_NAME=("STUDENT_NAME", "first"), OVERALL_PERCENTAGE=("PERCENTAGE", "mean"),
        AVERAGE_ATTENDANCE=("ATTENDANCE_PCT", "mean"),
    )
    summary["RANK"] = summary["OVERALL_PERCENTAGE"].rank(method="dense", ascending=False).astype(int)
    summary.sort_values(["RANK", "STUDENT_NAME"]).to_csv(output_dir / "student_rankings.csv", index=False)
    print(f"ETL complete: {len(analysis)} student-subject rows")
    print(f"Low attendance rows (<{attendance_threshold}%): {len(low_attendance)}")
    print(f"Invalid marks: {len(invalid_marks)} | Invalid attendance: {len(invalid_attendance)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Prepare student marks and attendance data")
    parser.add_argument("--attendance-threshold", type=float, default=75)
    parser.add_argument("--data-dir", default=str(DATA))
    parser.add_argument("--output-dir", default=str(REPORTS))
    args = parser.parse_args()
    run_etl(args.data_dir, args.output_dir, args.attendance_threshold)
