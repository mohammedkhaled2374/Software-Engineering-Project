SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

CREATE DATABASE IF NOT EXISTS quiz_lms_portal CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE quiz_lms_portal;

DROP TABLE IF EXISTS attempt_answers;
DROP TABLE IF EXISTS attempts;
DROP TABLE IF EXISTS question_options;
DROP TABLE IF EXISTS questions;
DROP TABLE IF EXISTS quizzes;
DROP TABLE IF EXISTS enrollments;
DROP TABLE IF EXISTS courses;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
  user_id INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(120) NOT NULL,
  email VARCHAR(150) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role ENUM('Student', 'Instructor', 'Admin') NOT NULL DEFAULT 'Student',
  enrollment_date DATE NOT NULL
);

CREATE TABLE courses (
  course_id INT AUTO_INCREMENT PRIMARY KEY,
  code VARCHAR(25) NOT NULL UNIQUE,
  title VARCHAR(150) NOT NULL,
  instructor_id INT NOT NULL,
  term VARCHAR(30) NOT NULL,
  CONSTRAINT fk_courses_instructor FOREIGN KEY (instructor_id) REFERENCES users(user_id)
);

CREATE TABLE enrollments (
  enrollment_id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  course_id INT NOT NULL,
  status ENUM('Active', 'Completed', 'Dropped') NOT NULL DEFAULT 'Active',
  enrolled_at DATE NOT NULL,
  CONSTRAINT fk_enrollments_user FOREIGN KEY (user_id) REFERENCES users(user_id),
  CONSTRAINT fk_enrollments_course FOREIGN KEY (course_id) REFERENCES courses(course_id)
);

CREATE TABLE quizzes (
  quiz_id INT AUTO_INCREMENT PRIMARY KEY,
  course_id INT NOT NULL,
  title VARCHAR(180) NOT NULL,
  total_points INT NOT NULL,
  passing_score INT NOT NULL,
  time_limit_minutes INT NOT NULL DEFAULT 20,
  is_published BOOLEAN NOT NULL DEFAULT TRUE,
  CONSTRAINT fk_quizzes_course FOREIGN KEY (course_id) REFERENCES courses(course_id)
);

CREATE TABLE questions (
  question_id INT AUTO_INCREMENT PRIMARY KEY,
  quiz_id INT NOT NULL,
  prompt TEXT NOT NULL,
  question_type ENUM('MCQ', 'TrueFalse') NOT NULL DEFAULT 'MCQ',
  points INT NOT NULL DEFAULT 10,
  CONSTRAINT fk_questions_quiz FOREIGN KEY (quiz_id) REFERENCES quizzes(quiz_id)
);

CREATE TABLE question_options (
  option_id INT AUTO_INCREMENT PRIMARY KEY,
  question_id INT NOT NULL,
  option_text VARCHAR(255) NOT NULL,
  is_correct BOOLEAN NOT NULL DEFAULT FALSE,
  CONSTRAINT fk_options_question FOREIGN KEY (question_id) REFERENCES questions(question_id)
);

CREATE TABLE attempts (
  attempt_id INT AUTO_INCREMENT PRIMARY KEY,
  quiz_id INT NOT NULL,
  user_id INT NOT NULL,
  attempt_number INT NOT NULL DEFAULT 1,
  started_at DATETIME NOT NULL,
  submitted_at DATETIME NULL,
  status ENUM('InProgress', 'Submitted', 'Graded') NOT NULL DEFAULT 'Graded',
  score INT NOT NULL DEFAULT 0,
  max_score INT NOT NULL DEFAULT 0,
  CONSTRAINT fk_attempts_quiz FOREIGN KEY (quiz_id) REFERENCES quizzes(quiz_id),
  CONSTRAINT fk_attempts_user FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE attempt_answers (
  attempt_answer_id INT AUTO_INCREMENT PRIMARY KEY,
  attempt_id INT NOT NULL,
  question_id INT NOT NULL,
  selected_option_id INT NULL,
  awarded_points INT NOT NULL DEFAULT 0,
  CONSTRAINT fk_answers_attempt FOREIGN KEY (attempt_id) REFERENCES attempts(attempt_id),
  CONSTRAINT fk_answers_question FOREIGN KEY (question_id) REFERENCES questions(question_id),
  CONSTRAINT fk_answers_option FOREIGN KEY (selected_option_id) REFERENCES question_options(option_id)
);

-- 1) Users (36 rows)
INSERT INTO users (user_id, full_name, email, password_hash, role, enrollment_date) VALUES
(1, 'Dr. Hany El-Sayed', 'hany.elsayed@zewailcity.edu.eg', '123', 'Instructor', '2024-09-01'),
(2, 'Dr. Salma Mahmoud', 'salma.mahmoud@zewailcity.edu.eg', '123', 'Instructor', '2024-09-01'),
(3, 'System Admin', 'admin.portal@zewailcity.edu.eg', '123', 'Admin', '2024-08-15'),
(4, 'Youssef Ibrahim', 'youssef.ibrahim04@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(5, 'Mariam Adel', 'mariam.adel05@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(6, 'Kareem Ashraf', 'kareem.ashraf06@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(7, 'Salma Tamer', 'salma.tamer07@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(8, 'Ziad Hossam', 'ziad.hossam08@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(9, 'Farida Sherif', 'farida.sherif09@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(10, 'Mostafa Wael', 'mostafa.wael10@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(11, 'Habiba Magdy', 'habiba.magdy11@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(12, 'Seif El-Din Nabil', 'seif.nabil12@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(13, 'Jana Walid', 'jana.walid13@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(14, 'Adham Ramez', 'adham.ramez14@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(15, 'Laila Ehab', 'laila.ehab15@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(16, 'Marwan Hatem', 'marwan.hatem16@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(17, 'Rana Bassem', 'rana.bassem17@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(18, 'Fares Yasser', 'fares.yasser18@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(19, 'Nada Khaled', 'nada.khaled19@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(20, 'Ali Osama', 'ali.osama20@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(21, 'Malak Amr', 'malak.amr21@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(22, 'Eyad Mohamed', 'eyad.mohamed22@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(23, 'Hana Ahmed', 'hana.ahmed23@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(24, 'Tarek Mahmoud', 'tarek.mahmoud24@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(25, 'Dina Hassan', 'dina.hassan25@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(26, 'Hazem Samir', 'hazem.samir26@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(27, 'Ganna Reda', 'ganna.reda27@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(28, 'Yassin Karam', 'yassin.karam28@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(29, 'Yasmin Gamal', 'yasmin.gamal29@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(30, 'Omar Fathy', 'omar.fathy30@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(31, 'Nadia Saeed', 'nadia.saeed31@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(32, 'Karim Adel', 'karim.adel32@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(33, 'Mona Samy', 'mona.samy33@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(34, 'Amr Zaki', 'amr.zaki34@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(35, 'Sara Nader', 'sara.nader35@zewailcity.edu.eg', '123', 'Student', '2025-09-15'),
(36, 'Hossam Emad', 'hossam.emad36@zewailcity.edu.eg', '123', 'Student', '2025-09-15');

-- 2) Courses (4 rows)
INSERT INTO courses (course_id, code, title, instructor_id, term) VALUES
(1, 'CSAI 202', 'Database Systems', 1, 'Fall 2026'),
(2, 'CSAI 201', 'Data Structures & Algorithms', 2, 'Fall 2026'),
(3, 'CSAI 203', 'Introduction to Software Engineering', 1, 'Fall 2026'),
(4, 'CSAI 205', 'Computer Architecture & Organization', 2, 'Fall 2026');

-- 3) Enrollments (36 rows)
INSERT INTO enrollments (enrollment_id, user_id, course_id, status, enrolled_at) VALUES
(1, 4, 1, 'Active', '2026-09-16'), (2, 5, 1, 'Active', '2026-09-16'), (3, 6, 1, 'Active', '2026-09-16'),
(4, 7, 1, 'Active', '2026-09-16'), (5, 8, 1, 'Active', '2026-09-16'), (6, 9, 1, 'Active', '2026-09-16'),
(7, 10, 1, 'Active', '2026-09-16'), (8, 11, 1, 'Active', '2026-09-16'), (9, 12, 1, 'Active', '2026-09-16'),
(10, 13, 1, 'Active', '2026-09-16'), (11, 14, 1, 'Active', '2026-09-16'), (12, 15, 1, 'Active', '2026-09-16'),
(13, 16, 1, 'Active', '2026-09-16'), (14, 17, 1, 'Active', '2026-09-16'), (15, 18, 1, 'Active', '2026-09-16'),
(16, 19, 1, 'Active', '2026-09-16'), (17, 20, 1, 'Active', '2026-09-16'), (18, 21, 1, 'Active', '2026-09-16'),
(19, 22, 2, 'Active', '2026-09-16'), (20, 23, 2, 'Active', '2026-09-16'), (21, 24, 2, 'Active', '2026-09-16'),
(22, 25, 2, 'Active', '2026-09-16'), (23, 26, 2, 'Active', '2026-09-16'), (24, 27, 2, 'Active', '2026-09-16'),
(25, 28, 3, 'Active', '2026-09-17'), (26, 29, 3, 'Active', '2026-09-17'), (27, 30, 3, 'Active', '2026-09-17'),
(28, 31, 3, 'Active', '2026-09-17'), (29, 32, 3, 'Active', '2026-09-17'), (30, 33, 3, 'Active', '2026-09-17'),
(31, 34, 4, 'Active', '2026-09-17'), (32, 35, 4, 'Active', '2026-09-17'), (33, 36, 4, 'Active', '2026-09-17'),
(34, 4, 2, 'Completed', '2026-09-17'), (35, 5, 3, 'Active', '2026-09-17'), (36, 6, 4, 'Active', '2026-09-17');

-- 4) Quizzes (4 rows)
INSERT INTO quizzes (quiz_id, course_id, title, total_points, passing_score, time_limit_minutes, is_published) VALUES
(1, 1, 'Relational Model & Normalization Quiz', 90, 50, 20, TRUE),
(2, 1, 'SQL Joins, Transactions & ACID Quiz', 90, 50, 25, TRUE),
(3, 2, 'Trees, Graphs & Complexity Quiz', 90, 50, 20, TRUE),
(4, 3, 'Software Design & Architecture Quiz', 90, 50, 20, TRUE);

-- 5) Questions (36 rows)
INSERT INTO questions (question_id, quiz_id, prompt, question_type, points) VALUES
(1, 1, 'Which normal form removes partial functional dependencies on a composite primary key?', 'MCQ', 10),
(2, 1, 'Which normal form removes transitive dependencies between non-key attributes?', 'MCQ', 10),
(3, 1, 'In 1NF, attributes must contain atomic values.', 'TrueFalse', 10),
(4, 1, 'A candidate key can uniquely identify a tuple in a relation.', 'TrueFalse', 10),
(5, 1, 'Which key enforces referential integrity between two tables?', 'MCQ', 10),
(6, 1, 'Boyce-Codd Normal Form (BCNF) requires every determinant to be a superkey.', 'TrueFalse', 10),
(7, 1, 'Which operation projects a subset of columns from a relation?', 'MCQ', 10),
(8, 1, 'Redundant data in unnormalized tables can cause update anomalies.', 'TrueFalse', 10),
(9, 1, 'Which symbol denotes relational selection in relational algebra?', 'MCQ', 10),
(10, 2, 'Which SQL clause filters groups after GROUP BY aggregation?', 'MCQ', 10),
(11, 2, 'Which join keeps unmatched rows from the left table with NULLs on the right?', 'MCQ', 10),
(12, 2, 'Atomicity ensures all operations of a transaction succeed or none apply.', 'TrueFalse', 10),
(13, 2, 'Which isolation anomaly reads uncommitted data from another transaction?', 'MCQ', 10),
(14, 2, 'Durability guarantees committed changes survive system crashes.', 'TrueFalse', 10),
(15, 2, 'Which index structure is standard in relational engines for ordered range lookups?', 'MCQ', 10),
(16, 2, 'TRUNCATE is a DML statement that can always be rolled back like DELETE.', 'TrueFalse', 10),
(17, 2, 'Which SQL keyword removes duplicate rows from a query result set?', 'MCQ', 10),
(18, 2, 'A deadlock occurs when two transactions wait indefinitely for each other locks.', 'TrueFalse', 10),
(19, 3, 'What is the average-case time complexity of binary search?', 'MCQ', 10),
(20, 3, 'Which data structure follows Last-In, First-Out (LIFO)?', 'MCQ', 10),
(21, 3, 'Inorder traversal of a Binary Search Tree visits keys in non-decreasing order.', 'TrueFalse', 10),
(22, 3, 'Which algorithm finds shortest paths from a source with non-negative edge weights?', 'MCQ', 10),
(23, 3, 'A queue is ideal for Breadth-First Search (BFS) traversal.', 'TrueFalse', 10),
(24, 3, 'What is the worst-case time complexity of merge sort?', 'MCQ', 10),
(25, 3, 'A min-heap guarantees the minimum element is at the root.', 'TrueFalse', 10),
(26, 3, 'Which data structure supports FIFO ordering?', 'MCQ', 10),
(27, 3, 'Hash table average-case lookup time is O(1) with a good hash function.', 'TrueFalse', 10),
(28, 4, 'In MVC, which layer encapsulates domain data and business rules?', 'MCQ', 10),
(29, 4, 'A monolithic architecture deploys components together as a single unit.', 'TrueFalse', 10),
(30, 4, 'Which UML diagram captures message exchanges between objects over time?', 'MCQ', 10),
(31, 4, 'High cohesion and low coupling improve software maintainability.', 'TrueFalse', 10),
(32, 4, 'Which design pattern ensures a single shared instance of a class?', 'MCQ', 10),
(33, 4, 'Unit testing verifies small isolated parts of code such as functions or methods.', 'TrueFalse', 10),
(34, 4, 'Which requirement style describes functional system behaviors and user actions?', 'MCQ', 10),
(35, 4, 'Refactoring changes internal structure without altering external behavior.', 'TrueFalse', 10),
(36, 4, 'Which artifact maps database tables, columns, and foreign key relationships?', 'MCQ', 10);

-- 6) Question Options (108 rows)
INSERT INTO question_options (option_id, question_id, option_text, is_correct)
SELECT
  (q.question_id - 1) * 3 + n.idx AS option_id,
  q.question_id,
  CASE
    WHEN q.question_type = 'TrueFalse' AND n.idx = 1 THEN 'True'
    WHEN q.question_type = 'TrueFalse' AND n.idx = 2 THEN 'False'
    WHEN q.question_type = 'TrueFalse' AND n.idx = 3 THEN 'Depends on DBMS'
    WHEN q.question_id = 1 AND n.idx = 1 THEN '2NF'
    WHEN q.question_id = 1 AND n.idx = 2 THEN '1NF'
    WHEN q.question_id = 1 AND n.idx = 3 THEN '3NF'
    WHEN q.question_id = 2 AND n.idx = 1 THEN '3NF'
    WHEN q.question_id = 2 AND n.idx = 2 THEN '2NF'
    WHEN q.question_id = 2 AND n.idx = 3 THEN '1NF'
    WHEN q.question_id = 5 AND n.idx = 1 THEN 'Foreign Key'
    WHEN q.question_id = 5 AND n.idx = 2 THEN 'Super Key'
    WHEN q.question_id = 5 AND n.idx = 3 THEN 'Alternate Key'
    WHEN q.question_id = 7 AND n.idx = 1 THEN 'Projection (Pi)'
    WHEN q.question_id = 7 AND n.idx = 2 THEN 'Selection (Sigma)'
    WHEN q.question_id = 7 AND n.idx = 3 THEN 'Cartesian Product'
    WHEN q.question_id = 9 AND n.idx = 1 THEN 'Sigma'
    WHEN q.question_id = 9 AND n.idx = 2 THEN 'Pi'
    WHEN q.question_id = 9 AND n.idx = 3 THEN 'Rho'
    ELSE CONCAT('Option ', n.idx, ' for Q', q.question_id)
  END AS option_text,
  CASE WHEN n.idx = 1 THEN TRUE ELSE FALSE END AS is_correct
FROM questions q
CROSS JOIN (
  SELECT 1 AS idx UNION ALL SELECT 2 UNION ALL SELECT 3
) n
ORDER BY option_id;

-- 7) Attempts (40 rows)
INSERT INTO attempts (attempt_id, quiz_id, user_id, attempt_number, started_at, submitted_at, status, score, max_score)
SELECT
  seq.n AS attempt_id,
  ((seq.n - 1) MOD 4) + 1 AS quiz_id,
  ((seq.n - 1) MOD 33) + 4 AS user_id,
  IF(seq.n > 33, 2, 1) AS attempt_number,
  DATE_ADD('2026-11-01 09:00:00', INTERVAL seq.n HOUR) AS started_at,
  DATE_ADD('2026-11-01 09:15:00', INTERVAL seq.n HOUR) AS submitted_at,
  'Graded' AS status,
  ((seq.n * 7) MOD 4) * 10 AS score,
  90 AS max_score
FROM (
  SELECT a.d + b.d * 10 + 1 AS n
  FROM (SELECT 0 d UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4 UNION ALL SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8 UNION ALL SELECT 9) a
  CROSS JOIN (SELECT 0 d UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3) b
  WHERE a.d + b.d * 10 < 40
) seq;

-- 8) Attempt Answers (120 rows)
INSERT INTO attempt_answers (attempt_answer_id, attempt_id, question_id, selected_option_id, awarded_points)
SELECT
  (att.attempt_id - 1) * 3 + q_slot.slot AS attempt_answer_id,
  att.attempt_id,
  ((att.quiz_id - 1) * 9) + q_slot.slot AS question_id,
  ((((att.quiz_id - 1) * 9) + q_slot.slot - 1) * 3) + IF(((att.attempt_id + q_slot.slot) MOD 2) = 0, 1, 2) AS selected_option_id,
  IF(((att.attempt_id + q_slot.slot) MOD 2) = 0, 10, 0) AS awarded_points
FROM attempts att
CROSS JOIN (SELECT 1 AS slot UNION ALL SELECT 2 UNION ALL SELECT 3) q_slot
ORDER BY attempt_answer_id;

SET FOREIGN_KEY_CHECKS = 1;