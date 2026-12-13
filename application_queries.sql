USE quiz_lms_portal;
INSERT INTO users (full_name, email, password_hash, role, enrollment_date)
VALUES ('Student Name', 'student@zewailcity.edu.eg', '123', 'Student', CURRENT_DATE());
INSERT INTO enrollments (user_id, course_id, status, enrolled_at)
VALUES (37, 1, 'Active', CURRENT_DATE());
SELECT user_id, full_name, email, role, enrollment_date
FROM users
WHERE LOWER(TRIM(email)) = LOWER(TRIM('student@zewailcity.edu.eg'))
  AND password_hash = '123'
LIMIT 1;
SELECT
  u.user_id,
  u.full_name,
  u.email,
  u.role,
  u.enrollment_date,
  COUNT(e.enrollment_id) AS enrolled_courses
FROM users u
LEFT JOIN enrollments e ON e.user_id = u.user_id
GROUP BY u.user_id, u.full_name, u.email, u.role, u.enrollment_date
ORDER BY u.user_id;
SELECT
  qz.quiz_id,
  qz.title,
  qz.total_points,
  qz.passing_score,
  qz.time_limit_minutes,
  c.code AS course_code,
  c.title AS course_title
FROM quizzes qz
JOIN courses c ON c.course_id = qz.course_id
WHERE qz.is_published = TRUE
ORDER BY qz.quiz_id;
SELECT
  q.question_id,
  q.prompt,
  q.question_type,
  q.points,
  qo.option_id,
  qo.option_text,
  qo.is_correct
FROM questions q
JOIN question_options qo ON qo.question_id = q.question_id
WHERE q.quiz_id = 1
ORDER BY q.question_id, qo.option_id;
SELECT COALESCE(MAX(attempt_number), 0) + 1 AS next_attempt_number
FROM attempts
WHERE user_id = 4 AND quiz_id = 1;
INSERT INTO attempts (quiz_id, user_id, attempt_number, started_at, submitted_at, status, score, max_score)
VALUES (1, 4, 2, NOW(), NOW(), 'Graded', 80, 90);
INSERT INTO attempt_answers (attempt_id, question_id, selected_option_id, awarded_points)
VALUES (41, 1, 1, 10);
SELECT
  COUNT(*) AS total_attempts,
  COALESCE(MAX(score), 0) AS best_score
FROM attempts
WHERE user_id = 4 AND quiz_id = 1;
SELECT
  (SELECT COUNT(*) FROM users) AS total_users,
  (SELECT COUNT(*) FROM courses) AS total_courses,
  (SELECT COUNT(*) FROM quizzes) AS total_quizzes,
  (SELECT COUNT(*) FROM attempts) AS total_attempts,
  ROUND(COALESCE((SELECT AVG(score) FROM attempts), 0), 1) AS average_score;
SELECT
  a.attempt_id,
  a.attempt_number,
  u.full_name AS student_name,
  c.code AS course_code,
  qz.title AS quiz_title,
  a.status,
  a.score,
  a.max_score,
  a.submitted_at
FROM attempts a
JOIN users u ON u.user_id = a.user_id
JOIN quizzes qz ON qz.quiz_id = a.quiz_id
JOIN courses c ON c.course_id = qz.course_id
ORDER BY a.attempt_id DESC;