CREATE OR REPLACE PROCEDURE calculate_grade (
  p_percentage IN NUMBER,
  p_grade OUT VARCHAR2,
  p_result OUT VARCHAR2
) AS
BEGIN
  IF p_percentage IS NULL OR p_percentage < 0 OR p_percentage > 100 THEN
    RAISE_APPLICATION_ERROR(-20001, 'Invalid percentage');
  ELSIF p_percentage >= 90 THEN p_grade := 'A';
  ELSIF p_percentage >= 80 THEN p_grade := 'B';
  ELSIF p_percentage >= 70 THEN p_grade := 'C';
  ELSIF p_percentage >= 60 THEN p_grade := 'D';
  ELSIF p_percentage >= 40 THEN p_grade := 'E';
  ELSE p_grade := 'F';
  END IF;
  p_result := CASE WHEN p_percentage >= 40 THEN 'PASS' ELSE 'FAIL' END;
END;
/

-- Test procedure
SET SERVEROUTPUT ON;
DECLARE v_grade VARCHAR2(1); v_result VARCHAR2(4);
BEGIN
  calculate_grade(86, v_grade, v_result);
  DBMS_OUTPUT.PUT_LINE('Grade=' || v_grade || ', Result=' || v_result);
END;
/
