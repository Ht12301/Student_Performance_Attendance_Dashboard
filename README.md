# Student Performance & Attendance Dashboard

## Upload to GitHub and deploy on Streamlit Community Cloud

1. Extract this ZIP.
2. Upload `app.py`, `requirements.txt`, and the complete `data` folder to the **root of your GitHub repository**.
3. In Streamlit Community Cloud, choose that repository, branch `main`, and main file path `app.py`.
4. Deploy.

## Local run (Mac)
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Required structure
```text
repository/
├── app.py
├── requirements.txt
└── data/
    ├── students.csv
    ├── marks.csv
    └── attendance.csv
```

The CSVs contain sample/demo data. Replace them with your own data while keeping the exact column names listed below.

- `students.csv`: `student_id, student_name, class, section`
- `marks.csv`: `student_id, subject, marks, max_marks`
- `attendance.csv`: `student_id, subject, classes_attended, total_classes`

If dependency installation fails, confirm `requirements.txt` is at the repository root and contains one dependency per line.
