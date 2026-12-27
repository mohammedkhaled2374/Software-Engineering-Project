-- PRAGMA foreign_keys = ON;

-- CREATE TABLE IF NOT EXISTS users (
--     id INTEGER PRIMARY KEY AUTOINCREMENT,
--     name TEXT NOT NULL,
--     email TEXT NOT NULL UNIQUE COLLATE NOCASE,
--     password_hash TEXT NOT NULL,
--     role TEXT NOT NULL CHECK(role IN ('instructor','student','admin')),
--     created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
-- );

-- CREATE TABLE IF NOT EXISTS courses (
--     id INTEGER PRIMARY KEY AUTOINCREMENT,
--     title TEXT NOT NULL,
--     description TEXT DEFAULT '',
--     join_code TEXT NOT NULL UNIQUE COLLATE NOCASE,
--     instructor_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
--     created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
-- );

-- CREATE TABLE IF NOT EXISTS enrollments (
--     id INTEGER PRIMARY KEY AUTOINCREMENT,
--     course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
--     student_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
--     enrolled_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
--     UNIQUE(course_id, student_id)
-- );

-- CREATE TABLE IF NOT EXISTS questions (
--     id INTEGER PRIMARY KEY AUTOINCREMENT,
--     course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
--     creator_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
--     question_text TEXT NOT NULL,
--     question_type TEXT NOT NULL CHECK(question_type IN ('mcq','multiple_select','true_false','short_answer')),
--     topic TEXT DEFAULT '',
--     difficulty TEXT NOT NULL DEFAULT 'easy' CHECK(difficulty IN ('easy','medium','hard')),
--     options_json TEXT NOT NULL DEFAULT '[]',
--     correct_answer TEXT NOT NULL,
--     points REAL NOT NULL DEFAULT 1 CHECK(points > 0),
--     archived INTEGER NOT NULL DEFAULT 0,
--     created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
-- );

-- CREATE TABLE IF NOT EXISTS quizzes (
--     id INTEGER PRIMARY KEY AUTOINCREMENT,
--     course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
--     creator_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
--     title TEXT NOT NULL,
--     duration_minutes INTEGER NOT NULL CHECK(duration_minutes > 0),
--     availability_start TEXT NOT NULL,
--     availability_end TEXT NOT NULL,
--     published INTEGER NOT NULL DEFAULT 0,
--     feedback_policy TEXT NOT NULL DEFAULT 'after_close',
--     created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
--     CHECK(availability_end > availability_start)
-- );

-- CREATE TABLE IF NOT EXISTS quiz_questions (
--     id INTEGER PRIMARY KEY AUTOINCREMENT,
--     quiz_id INTEGER NOT NULL REFERENCES quizzes(id) ON DELETE CASCADE,
--     question_id INTEGER NOT NULL REFERENCES questions(id) ON DELETE RESTRICT,
--     position INTEGER NOT NULL,
--     UNIQUE(quiz_id, question_id)
-- );

-- CREATE TABLE IF NOT EXISTS attempts (
--     id INTEGER PRIMARY KEY AUTOINCREMENT,
--     quiz_id INTEGER NOT NULL REFERENCES quizzes(id) ON DELETE CASCADE,
--     student_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
--     started_at TEXT NOT NULL,
--     submitted_at TEXT,
--     status TEXT NOT NULL DEFAULT 'in_progress' CHECK(status IN ('in_progress','submitted','expired')),
--     score REAL NOT NULL DEFAULT 0,
--     max_score REAL NOT NULL DEFAULT 0,
--     UNIQUE(quiz_id, student_id)
-- );

-- CREATE TABLE IF NOT EXISTS responses (
--     id INTEGER PRIMARY KEY AUTOINCREMENT,
--     attempt_id INTEGER NOT NULL REFERENCES attempts(id) ON DELETE CASCADE,
--     question_id INTEGER NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
--     answer_text TEXT DEFAULT '',
--     earned_points REAL NOT NULL DEFAULT 0,
--     UNIQUE(attempt_id, question_id)
-- );

-- CREATE TABLE IF NOT EXISTS notifications (
--     id INTEGER PRIMARY KEY AUTOINCREMENT,
--     user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
--     message TEXT NOT NULL,
--     read_flag INTEGER NOT NULL DEFAULT 0,
--     created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
-- );

-- CREATE TABLE IF NOT EXISTS focus_events (
--     id INTEGER PRIMARY KEY AUTOINCREMENT,
--     attempt_id INTEGER NOT NULL REFERENCES attempts(id) ON DELETE CASCADE,
--     event_type TEXT NOT NULL,
--     event_time TEXT NOT NULL
-- );

-- CREATE TABLE IF NOT EXISTS regrade_appeals (
--     id INTEGER PRIMARY KEY AUTOINCREMENT,
--     attempt_id INTEGER NOT NULL REFERENCES attempts(id) ON DELETE CASCADE,
--     student_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
--     message TEXT NOT NULL,
--     status TEXT NOT NULL DEFAULT 'pending',
--     instructor_response TEXT DEFAULT '',
--     created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
-- );

-- CREATE INDEX IF NOT EXISTS idx_courses_instructor ON courses(instructor_id);
-- CREATE INDEX IF NOT EXISTS idx_enrollments_student ON enrollments(student_id);
-- CREATE INDEX IF NOT EXISTS idx_questions_course ON questions(course_id);
-- CREATE INDEX IF NOT EXISTS idx_quizzes_course ON quizzes(course_id);
-- CREATE INDEX IF NOT EXISTS idx_attempts_student ON attempts(student_id);


PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('instructor','student','admin')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS courses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT DEFAULT '',
    join_code TEXT NOT NULL UNIQUE COLLATE NOCASE,
    instructor_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS enrollments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
    student_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    enrolled_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(course_id, student_id)
);

CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
    creator_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    question_text TEXT NOT NULL,
    question_type TEXT NOT NULL CHECK(question_type IN ('mcq','multiple_select','true_false','short_answer')),
    topic TEXT DEFAULT '',
    difficulty TEXT NOT NULL DEFAULT 'easy' CHECK(difficulty IN ('easy','medium','hard')),
    options_json TEXT NOT NULL DEFAULT '[]',
    correct_answer TEXT NOT NULL,
    points REAL NOT NULL DEFAULT 1 CHECK(points > 0),
    archived INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS quizzes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
    creator_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    duration_minutes INTEGER NOT NULL CHECK(duration_minutes > 0),
    availability_start TEXT NOT NULL,
    availability_end TEXT NOT NULL,
    published INTEGER NOT NULL DEFAULT 0,
    feedback_policy TEXT NOT NULL DEFAULT 'after_close' CHECK(feedback_policy IN ('immediate','after_close','manual')),
    feedback_released INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK(availability_end > availability_start)
);

CREATE TABLE IF NOT EXISTS quiz_questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    quiz_id INTEGER NOT NULL REFERENCES quizzes(id) ON DELETE CASCADE,
    question_id INTEGER NOT NULL REFERENCES questions(id) ON DELETE RESTRICT,
    position INTEGER NOT NULL,
    UNIQUE(quiz_id, question_id)
);

CREATE TABLE IF NOT EXISTS attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    quiz_id INTEGER NOT NULL REFERENCES quizzes(id) ON DELETE CASCADE,
    student_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    started_at TEXT NOT NULL,
    submitted_at TEXT,
    status TEXT NOT NULL DEFAULT 'in_progress' CHECK(status IN ('in_progress','submitted','expired')),
    score REAL NOT NULL DEFAULT 0,
    max_score REAL NOT NULL DEFAULT 0,
    UNIQUE(quiz_id, student_id)
);

CREATE TABLE IF NOT EXISTS responses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    attempt_id INTEGER NOT NULL REFERENCES attempts(id) ON DELETE CASCADE,
    question_id INTEGER NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
    answer_text TEXT DEFAULT '',
    earned_points REAL NOT NULL DEFAULT 0,
    UNIQUE(attempt_id, question_id)
);

CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    message TEXT NOT NULL,
    read_flag INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS focus_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    attempt_id INTEGER NOT NULL REFERENCES attempts(id) ON DELETE CASCADE,
    event_type TEXT NOT NULL,
    event_time TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS regrade_appeals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    attempt_id INTEGER NOT NULL REFERENCES attempts(id) ON DELETE CASCADE,
    student_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    message TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    instructor_response TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_courses_instructor ON courses(instructor_id);
CREATE INDEX IF NOT EXISTS idx_enrollments_student ON enrollments(student_id);
CREATE INDEX IF NOT EXISTS idx_questions_course ON questions(course_id);
CREATE INDEX IF NOT EXISTS idx_quizzes_course ON quizzes(course_id);
CREATE INDEX IF NOT EXISTS idx_attempts_student ON attempts(student_id);

CREATE TABLE IF NOT EXISTS reviews(
 response_id INTEGER PRIMARY KEY REFERENCES responses(id) ON DELETE CASCADE,
 feedback TEXT DEFAULT '', appeal TEXT DEFAULT '', decision TEXT DEFAULT '',
 opened TEXT, decided TEXT
);
CREATE TABLE IF NOT EXISTS deliveries(
 event TEXT PRIMARY KEY, notification_id INTEGER REFERENCES notifications(id),
 sent INTEGER DEFAULT 0
);
