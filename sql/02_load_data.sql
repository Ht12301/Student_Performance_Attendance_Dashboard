-- Load CSVs using SQL Developer: right-click table > Import Data.
-- Import students_sample.csv into STUDENTS, marks_sample.csv into MARKS,
-- and attendance_sample.csv into ATTENDANCE after creating SUBJECTS.
-- Run these subject records before importing marks/attendance:
INSERT INTO subjects(subject_id, subject_name, max_marks, pass_marks) VALUES ('DBMS','DBMS',100,40);
INSERT INTO subjects(subject_id, subject_name, max_marks, pass_marks) VALUES ('Python','Python',100,40);
INSERT INTO subjects(subject_id, subject_name, max_marks, pass_marks) VALUES ('Mathematics','Mathematics',100,40);
COMMIT;
-- CSV column mappings are documented in README.md.
