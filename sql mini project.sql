

-- Create the database
CREATE DATABASE IF NOT EXISTS student_management;
USE student_management;

-- Drop existing objects for clean re-run
DROP VIEW IF EXISTS student_course_view;
DROP TRIGGER IF EXISTS check_marks_before_insert;
DROP PROCEDURE IF EXISTS search_student;
DROP PROCEDURE IF EXISTS search_student_advanced;
DROP FUNCTION IF EXISTS get_grade;
DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS courses;

-- Create the students table
CREATE TABLE students (
    roll_no INT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    course VARCHAR(50) NOT NULL,
    marks INT CHECK (marks >= 0 AND marks <= 100)
);

-- Insert sample data
INSERT INTO students (roll_no, name, course, marks) VALUES
(1, 'Aman Singh', 'BCA', 85),
(2, 'Priya Sharma', 'BBA', 92),
(3, 'Rohan Mehta', 'BSc IT', 76),
(4, 'Simran Kaur', 'BCA', 88),
(5, 'Arjun Patel', 'BCom', 79);

-- Create the courses table
CREATE TABLE courses (
    course_id INT AUTO_INCREMENT PRIMARY KEY,
    course_name VARCHAR(50) UNIQUE NOT NULL,
    duration VARCHAR(20),
    fees DECIMAL(10,2)
);

-- Insert course details
INSERT INTO courses (course_name, duration, fees) VALUES
('BCA', '3 Years', 180000.00),
('BBA', '3 Years', 160000.00),
('BSc IT', '3 Years', 200000.00),
('BCom', '3 Years', 150000.00);

-- Create a view showing student with course fee
CREATE OR REPLACE VIEW student_course_view AS
SELECT s.roll_no, s.name, s.course, c.fees, s.marks
FROM students s
JOIN courses c ON s.course = c.course_name;

-- Create a trigger to validate marks
DELIMITER $$
CREATE TRIGGER check_marks_before_insert
BEFORE INSERT ON students
FOR EACH ROW
BEGIN
    IF NEW.marks < 0 OR NEW.marks > 100 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Marks must be between 0 and 100';
    END IF;
END $$
DELIMITER ;

-- Stored Procedure: Search by Roll Number
DELIMITER $$
CREATE PROCEDURE search_student(IN roll INT)
BEGIN
    SELECT * FROM students WHERE roll_no = roll;
END $$
DELIMITER ;

--  Stored Procedure: Advanced Student Search (by roll, name, or course)
DELIMITER $$
CREATE PROCEDURE search_student_advanced(
    IN roll INT,
    IN student_name VARCHAR(100),
    IN course_name VARCHAR(50)
)
BEGIN
    SELECT *
    FROM students
    WHERE (roll_no = roll OR roll IS NULL)
       OR (name LIKE CONCAT('%', student_name, '%') OR student_name IS NULL)
       OR (course LIKE CONCAT('%', course_name, '%') OR course_name IS NULL);
END $$
DELIMITER ;

-- Function to calculate grade
DELIMITER $$
CREATE FUNCTION get_grade(m INT) RETURNS VARCHAR(10)
DETERMINISTIC
BEGIN
    DECLARE grade VARCHAR(10);
    IF m >= 90 THEN
        SET grade = 'A+';
    ELSEIF m >= 80 THEN
        SET grade = 'A';
    ELSEIF m >= 70 THEN
        SET grade = 'B';
    ELSEIF m >= 60 THEN
        SET grade = 'C';
    ELSE
        SET grade = 'F';
    END IF;
    RETURN grade;
END $$
DELIMITER ;

-- Example 1: Use get_grade() function
SELECT name, marks, get_grade(marks) AS Grade FROM students;

--  Example 2: View students with course fee
SELECT * FROM student_course_view;

--  Example 3: Search by Roll Number (Existing Procedure)
CALL search_student(2);

-- Example 4: Advanced Search
-- 🔹 Search by name
CALL search_student_advanced(NULL, 'Simran', NULL);

-- 🔹 Search by course
CALL search_student_advanced(NULL, NULL, 'BCA');

-- 🔹 Search by roll number
CALL search_student_advanced(5, NULL, NULL);

-- 
