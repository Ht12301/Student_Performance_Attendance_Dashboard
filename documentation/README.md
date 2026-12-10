# Student Performance and Attendance Dashboard

Academic data analytics project using Python (Pandas/NumPy), Oracle SQL/PLSQL and Power BI.

## Project objective
Combine student marks and attendance, validate data, calculate grades, identify low-attendance students, and report class performance through a dashboard.

## Repository structure
```text
Student_Performance_Attendance_Dashboard/
├── data/                 # Synthetic demonstration CSVs
├── python/               # Python ETL and validation script
├── sql/                  # Oracle DDL, load notes, procedure, reports
├── powerbi/              # DAX measures and dashboard plan
├── reports/              # Generated clean data and exception reports
├── documentation/        # Project documentation
├── screenshots/          # Add dashboard screenshots
└── demo/                 # Add demo recording/link
```

## Requirements
- Python 3.9+
- pandas and numpy
- Oracle Database / Oracle SQL Developer (for SQL/PLSQL part)
- Power BI Desktop (for dashboard; `.pbix` is created in Power BI Desktop)

## Run Python ETL
From the repository root:
```bash
python3 -m pip install pandas numpy
python3 python/etl_student_dashboard.py
```
Optional attendance threshold:
```bash
python3 python/etl_student_dashboard.py --attendance-threshold 75
```
Generated files appear in `reports/`: cleaned student performance, invalid marks, invalid attendance, duplicate IDs, low attendance, and rankings.

## Oracle setup
1. Open Oracle SQL Developer and connect to your schema.
2. Run `sql/01_create_tables.sql`.
3. Run `sql/02_load_data.sql` to add subject master rows.
4. Import CSVs using SQL Developer's Import Data wizard. Map headers as follows:
   - `students_sample.csv` → `STUDENTS`
   - `marks_sample.csv` → `MARKS` (map `SUBJECT_ID`, `EXAM_ID`, `MARKS_OBTAINED`, `MAX_MARKS`, `IS_ABSENT`)
   - `attendance_sample.csv` → `ATTENDANCE` (map `TERM_CODE`, `CLASSES_HELD`, `CLASSES_ATTENDED`)
5. Run `sql/03_grade_procedure.sql`, then `sql/04_reporting_queries.sql`.

## Power BI
Import the cleaned CSV in `reports/student_performance_clean.csv` or connect to validated Oracle reporting tables. Create the report pages and measures described in `powerbi/DAX_MEASURES.md`. Save your completed report as `powerbi/Student_Performance_Dashboard.pbix`.

## Example grading and business rules
- A: 90–100; B: 80–89.99; C: 70–79.99; D: 60–69.99; E: 40–59.99; F: below 40.
- Example pass threshold: 40%.
- Example low-attendance threshold: below 75%.

These are demonstration rules from the project report. Confirm official college grading and attendance policies with your faculty guide before final submission.

## Important data note
All included student records are synthetic sample data for demonstration, not actual student results. Replace them only with faculty-approved data. Protect personal student information and do not publish it without permission.

## GitHub upload
Create a new GitHub repository, then from this folder run:
```bash
git init
git add .
git commit -m "Add student performance and attendance dashboard project"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```
Replace the remote URL with your own repository URL.

## Current limitations
The Power BI `.pbix` file is not generated automatically; create it in Power BI Desktop and place it in `powerbi/`. Add your own screenshots, final validation evidence for 20 records, and demo video before submission.
