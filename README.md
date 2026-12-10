# Student Dashboard — Streamlit Fix Package

This is a clean, self-contained Streamlit version. It does not depend on the previous ETL
script or report files. The included sample CSVs let you test it immediately.

## macOS setup (MacBook)

1. Extract this ZIP.
2. Open Terminal and move into the extracted folder. Example:

   ```bash
   cd ~/Downloads/Student_Dashboard_Streamlit_Fix
   ```

3. Create and activate a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

4. Install packages:

   ```bash
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```

5. Run the app:

   ```bash
   python -m streamlit run app.py
   ```

6. If the browser does not open automatically, visit:

   http://localhost:8501

## Windows

```powershell
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

## Common fixes

- `streamlit: command not found`: use `python -m streamlit run app.py`.
- `No module named streamlit`: activate `.venv`, then run `python -m pip install -r requirements.txt`.
- `No module named pandas`: run `python -m pip install -r requirements.txt` in the same terminal/environment.
- Port already in use: `python -m streamlit run app.py --server.port 8502`.
- Browser blank/not opening: manually open `http://localhost:8501`.
- CSV missing: do not separate the `data` folder from `app.py`.

## Features

KPI cards, grade distribution, subject averages, top 10 students, attendance risk table,
class/section/subject filters, student search, and CSV export.

## Data note

Sample records are fictional. The example grade bands are A: 90+, B: 80+, C: 70+,
D: 60+, E: 40+, F: below 40. Confirm the faculty-approved grading policy before use.
