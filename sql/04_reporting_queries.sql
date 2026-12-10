-- Low attendance list (example threshold: below 75%)
SELECT s.student_id, s.student_name, a.subject_id,
       a.classes_attended, a.classes_held,
       ROUND(a.classes_attended / NULLIF(a.classes_held,0) * 100, 2) attendance_pct
FROM students s JOIN attendance a ON a.student_id = s.student_id
WHERE a.classes_held > 0
  AND a.classes_attended / a.classes_held * 100 < 75
ORDER BY attendance_pct;

-- Pass rate by subject
SELECT m.subject_id, COUNT(*) students_evaluated,
       SUM(CASE WHEN m.is_absent='N' AND m.marks_obtained >= sub.pass_marks THEN 1 ELSE 0 END) students_passed,
       ROUND(100 * SUM(CASE WHEN m.is_absent='N' AND m.marks_obtained >= sub.pass_marks THEN 1 ELSE 0 END)
             / NULLIF(COUNT(*),0), 2) pass_rate_pct
FROM marks m JOIN subjects sub ON sub.subject_id=m.subject_id
GROUP BY m.subject_id ORDER BY pass_rate_pct DESC;

-- Top 10 students (simple average across available subject marks)
SELECT * FROM (
  SELECT s.student_id, s.student_name,
         ROUND(AVG(m.marks_obtained / NULLIF(m.max_marks,0) * 100),2) overall_percentage,
         DENSE_RANK() OVER (ORDER BY AVG(m.marks_obtained / NULLIF(m.max_marks,0)) DESC) rank_no
  FROM students s JOIN marks m ON m.student_id=s.student_id
  WHERE m.is_absent='N' AND m.marks_obtained IS NOT NULL
  GROUP BY s.student_id, s.student_name
) WHERE rank_no <= 10 ORDER BY rank_no, student_name;
