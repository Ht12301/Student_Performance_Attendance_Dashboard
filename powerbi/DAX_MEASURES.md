# Power BI measures

Assumed model tables: `Students`, `Results`, and `Attendance`.

```DAX
Total Students = DISTINCTCOUNT(Students[STUDENT_ID])
Average Percentage = AVERAGE(Results[PERCENTAGE])
Passed Students = CALCULATE(DISTINCTCOUNT(Results[STUDENT_ID]), Results[RESULT_STATUS] = "PASS")
Pass Rate % = DIVIDE([Passed Students], [Total Students], 0) * 100
Average Attendance % = AVERAGE(Attendance[ATTENDANCE_PCT])
Low Attendance Students = CALCULATE(DISTINCTCOUNT(Attendance[STUDENT_ID]), Attendance[ATTENDANCE_PCT] < 75)
```

## Suggested report pages
1. Overview: KPI cards and class/semester slicers.
2. Performance: subject averages, grade distribution, pass/fail chart.
3. Attendance: attendance distribution and low-attendance table.
4. Toppers & Rankings: top 10 table and rank.
5. Data Quality: invalid marks, duplicates, missing/unmatched records.

Use Students and Subjects as dimensions, Marks and Attendance as fact tables. Check relationships and reconcile totals with SQL before presenting.
