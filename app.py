import os
from datetime import datetime
from flask import Flask, jsonify, request
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)
CORS(app)

DB_CONFIG = {
    "host": os.environ.get("MYSQL_HOST", "127.0.0.1"),
    "port": int(os.environ.get("MYSQL_PORT", "3306")),
    "user": os.environ.get("MYSQL_USER", "root"),
    "password": os.environ.get("MYSQL_PASSWORD", ""),
    "database": os.environ.get("MYSQL_DATABASE", "quiz_lms_portal"),
}


def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)


def query_all(sql, params=None):
    conn = get_db_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql, params or ())
        rows = cursor.fetchall()
        cursor.close()
        return rows
    finally:
        conn.close()


def query_one(sql, params=None):
    conn = get_db_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql, params or ())
        row = cursor.fetchone()
        cursor.close()
        return row
    finally:
        conn.close()


def execute_write(sql, params=None):
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(sql, params or ())
        conn.commit()
        last_id = cursor.lastrowid
        cursor.close()
        return last_id
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


@app.errorhandler(Error)
def handle_mysql_error(err):
    return jsonify({"error": f"MySQL error: {err.msg}"}), 500


@app.get("/api/health")
def health():
    row = query_one("SELECT 1 AS ok")
    return jsonify({"status": "ok", "db": row["ok"] == 1})


@app.post("/api/auth/signup")
def signup():
    data = request.get_json(force=True) or {}
    full_name = (data.get("fullName") or "").strip()
    email = (data.get("email") or "").strip()
    password = data.get("password") or ""

    if not full_name or not email or not password:
        return jsonify({"error": "Full name, email, and password are required."}), 400

    existing = query_one(
        "SELECT user_id FROM users WHERE LOWER(TRIM(email)) = LOWER(TRIM(%s))",
        (email,),
    )
    if existing:
        return jsonify({"error": "This email is already registered. Please log in."}), 409

    today_str = datetime.now().strftime("%Y-%m-%d")
    user_id = execute_write(
        """
        INSERT INTO users (full_name, email, password_hash, role, enrollment_date)
        VALUES (%s, %s, %s, 'Student', %s)
        """,
        (full_name, email, password, today_str),
    )

    courses = query_all("SELECT course_id FROM courses")
    for course in courses:
        execute_write(
            """
            INSERT INTO enrollments (user_id, course_id, status, enrolled_at)
            VALUES (%s, %s, 'Active', %s)
            """,
            (user_id, course["course_id"], today_str),
        )

    user = query_one(
        """
        SELECT user_id AS userId, full_name AS fullName, email, role, enrollment_date AS enrollmentDate
        FROM users WHERE user_id = %s
        """,
        (user_id,),
    )
    return jsonify({"message": "Account created successfully.", "user": user}), 201


@app.post("/api/auth/login")
def login():
    data = request.get_json(force=True) or {}
    email = (data.get("email") or "").strip()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "Email and password are required."}), 400

    user = query_one(
        """
        SELECT user_id AS userId, full_name AS fullName, email, role, enrollment_date AS enrollmentDate
        FROM users
        WHERE LOWER(TRIM(email)) = LOWER(TRIM(%s))
          AND password_hash = %s
        LIMIT 1
        """,
        (email, password),
    )
    if not user:
        return jsonify({"error": "Wrong email or password."}), 401

    return jsonify({"user": user})


@app.get("/api/dashboard")
def dashboard():
    stats = query_one(
        """
        SELECT
          (SELECT COUNT(*) FROM users) AS totalUsers,
          (SELECT COUNT(*) FROM courses) AS totalCourses,
          (SELECT COUNT(*) FROM quizzes) AS totalQuizzes,
          (SELECT COUNT(*) FROM attempts) AS totalAttempts,
          ROUND(COALESCE((SELECT AVG(score) FROM attempts), 0), 1) AS averageScore
        """
    )
    recent_attempts = query_all(
        """
        SELECT
          a.attempt_id AS attemptId,
          a.attempt_number AS attemptNumber,
          a.user_id AS userId,
          u.full_name AS studentName,
          a.quiz_id AS quizId,
          q.title AS quizTitle,
          a.status,
          a.score,
          a.max_score AS maxScore,
          DATE_FORMAT(a.submitted_at, '%%Y-%%m-%%d %%H:%%i') AS submittedAt
        FROM attempts a
        JOIN users u ON u.user_id = a.user_id
        JOIN quizzes q ON q.quiz_id = a.quiz_id
        ORDER BY a.attempt_id DESC
        LIMIT 25
        """
    )
    return jsonify({"stats": stats, "recentAttempts": recent_attempts})


@app.get("/api/users")
def list_users():
    users = query_all(
        """
        SELECT
          u.user_id AS userId,
          u.full_name AS fullName,
          u.email,
          u.role,
          DATE_FORMAT(u.enrollment_date, '%%Y-%%m-%%d') AS enrollmentDate,
          COUNT(e.enrollment_id) AS enrolledCourses
        FROM users u
        LEFT JOIN enrollments e ON e.user_id = u.user_id
        GROUP BY u.user_id, u.full_name, u.email, u.role, u.enrollment_date
        ORDER BY u.user_id
        """
    )
    return jsonify({"users": users})


@app.get("/api/quizzes")
def list_quizzes():
    quizzes = query_all(
        """
        SELECT
          qz.quiz_id AS quizId,
          qz.course_id AS courseId,
          c.code AS courseCode,
          c.title AS courseTitle,
          qz.title,
          qz.total_points AS totalPoints,
          qz.passing_score AS passingScore,
          qz.time_limit_minutes AS timeLimitMinutes,
          qz.is_published AS isPublished
        FROM quizzes qz
        JOIN courses c ON c.course_id = qz.course_id
        WHERE qz.is_published = TRUE
        ORDER BY qz.quiz_id
        """
    )
    return jsonify({"quizzes": quizzes})


@app.get("/api/quizzes/<int:quiz_id>/questions")
def quiz_questions(quiz_id):
    questions = query_all(
        """
        SELECT
          question_id AS questionId,
          quiz_id AS quizId,
          prompt,
          question_type AS questionType,
          points
        FROM questions
        WHERE quiz_id = %s
        ORDER BY question_id
        """,
        (quiz_id,),
    )
    options = query_all(
        """
        SELECT
          qo.option_id AS optionId,
          qo.question_id AS questionId,
          qo.option_text AS optionText,
          qo.is_correct AS isCorrect
        FROM question_options qo
        JOIN questions q ON q.question_id = qo.question_id
        WHERE q.quiz_id = %s
        ORDER BY qo.question_id, qo.option_id
        """,
        (quiz_id,),
    )
    return jsonify({"questions": questions, "options": options})


@app.get("/api/questions-bank")
def questions_bank():
    questions = query_all(
        """
        SELECT
          q.question_id AS questionId,
          q.quiz_id AS quizId,
          qz.title AS quizTitle,
          q.prompt,
          q.question_type AS questionType,
          q.points
        FROM questions q
        JOIN quizzes qz ON qz.quiz_id = q.quiz_id
        ORDER BY q.quiz_id, q.question_id
        """
    )
    options = query_all(
        """
        SELECT
          option_id AS optionId,
          question_id AS questionId,
          option_text AS optionText,
          is_correct AS isCorrect
        FROM question_options
        ORDER BY question_id, option_id
        """
    )
    return jsonify({"questions": questions, "options": options})


@app.get("/api/attempts")
def list_attempts():
    user_id = request.args.get("userId", type=int)
    quiz_id = request.args.get("quizId", type=int)

    sql = """
        SELECT
          a.attempt_id AS attemptId,
          a.quiz_id AS quizId,
          a.user_id AS userId,
          u.full_name AS studentName,
          qz.title AS quizTitle,
          a.attempt_number AS attemptNumber,
          DATE_FORMAT(a.started_at, '%%Y-%%m-%%d %%H:%%i') AS startedAt,
          DATE_FORMAT(a.submitted_at, '%%Y-%%m-%%d %%H:%%i') AS submittedAt,
          a.status,
          a.score,
          a.max_score AS maxScore
        FROM attempts a
        JOIN users u ON u.user_id = a.user_id
        JOIN quizzes qz ON qz.quiz_id = a.quiz_id
        WHERE 1=1
    """
    params = []
    if user_id:
        sql += " AND a.user_id = %s"
        params.append(user_id)
    if quiz_id:
        sql += " AND a.quiz_id = %s"
        params.append(quiz_id)
    sql += " ORDER BY a.attempt_id DESC"

    attempts = query_all(sql, params)
    return jsonify({"attempts": attempts})


@app.post("/api/attempts/submit")
def submit_attempt():
    data = request.get_json(force=True) or {}
    user_id = data.get("userId")
    quiz_id = data.get("quizId")
    answers = data.get("answers") or {}  # { questionId: optionId }
    started_at_str = data.get("startedAt")

    if not user_id or not quiz_id:
        return jsonify({"error": "userId and quizId are required."}), 400

    quiz = query_one(
        """
        SELECT quiz_id, title, total_points, passing_score
        FROM quizzes WHERE quiz_id = %s
        """,
        (quiz_id,),
    )
    if not quiz:
        return jsonify({"error": "Quiz not found."}), 404

    questions = query_all(
        """
        SELECT question_id, prompt, points
        FROM questions WHERE quiz_id = %s ORDER BY question_id
        """,
        (quiz_id,),
    )

    options = query_all(
        """
        SELECT qo.option_id, qo.question_id, qo.option_text, qo.is_correct
        FROM question_options qo
        JOIN questions q ON q.question_id = qo.question_id
        WHERE q.quiz_id = %s
        """,
        (quiz_id,),
    )

    options_by_id = {int(o["option_id"]): o for o in options}
    correct_by_question = {}
    for o in options:
        if o["is_correct"]:
            correct_by_question[int(o["question_id"])] = o

    earned_score = 0
    max_score = 0
    breakdown = []

    for q in questions:
        qid = int(q["question_id"])
        q_points = int(q["points"] or 0)
        max_score += q_points

        raw_selected = answers.get(str(qid)) if str(qid) in answers else answers.get(qid)
        selected_oid = int(raw_selected) if raw_selected is not None else None
        chosen_opt = options_by_id.get(selected_oid) if selected_oid else None
        correct_opt = correct_by_question.get(qid)

        is_correct = bool(chosen_opt and chosen_opt["is_correct"])
        awarded = q_points if is_correct else 0
        earned_score += awarded

        breakdown.append(
            {
                "questionId": qid,
                "prompt": q["prompt"],
                "yourAnswer": chosen_opt["option_text"] if chosen_opt else "No answer selected",
                "correctAnswer": correct_opt["option_text"] if correct_opt else "—",
                "isCorrect": is_correct,
                "awardedPoints": awarded,
                "maxPoints": q_points,
            }
        )

    next_attempt_row = query_one(
        """
        SELECT COALESCE(MAX(attempt_number), 0) + 1 AS nextNum
        FROM attempts WHERE user_id = %s AND quiz_id = %s
        """,
        (user_id, quiz_id),
    )
    attempt_number = int(next_attempt_row["nextNum"])

    now_dt = datetime.now()
    submitted_at_str = now_dt.strftime("%Y-%m-%d %H:%M:%S")
    start_dt_str = started_at_str if started_at_str else submitted_at_str

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO attempts (
              quiz_id, user_id, attempt_number, started_at, submitted_at, status, score, max_score
            )
            VALUES (%s, %s, %s, %s, %s, 'Graded', %s, %s)
            """,
            (quiz_id, user_id, attempt_number, start_dt_str, submitted_at_str, earned_score, max_score),
        )
        attempt_id = cursor.lastrowid

        for item in breakdown:
            qid = item["questionId"]
            raw_selected = answers.get(str(qid)) if str(qid) in answers else answers.get(qid)
            selected_oid = int(raw_selected) if raw_selected is not None else None
            cursor.execute(
                """
                INSERT INTO attempt_answers (
                  attempt_id, question_id, selected_option_id, awarded_points
                )
                VALUES (%s, %s, %s, %s)
                """,
                (attempt_id, qid, selected_oid, item["awardedPoints"]),
            )

        conn.commit()
        cursor.close()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    summary_row = query_one(
        """
        SELECT COUNT(*) AS totalAttempts, COALESCE(MAX(score), 0) AS bestScore
        FROM attempts WHERE user_id = %s AND quiz_id = %s
        """,
        (user_id, quiz_id),
    )

    percentage = round((earned_score / max_score) * 100) if max_score > 0 else 0
    passing_score = int(quiz["passing_score"] or 0)

    result = {
        "attemptId": attempt_id,
        "quizId": int(quiz_id),
        "quizTitle": quiz["title"],
        "attemptNumber": attempt_number,
        "totalAttemptsForQuiz": int(summary_row["totalAttempts"]),
        "score": earned_score,
        "maxScore": max_score,
        "bestScore": int(summary_row["bestScore"]),
        "percentage": percentage,
        "passed": earned_score >= passing_score,
        "passingScore": passing_score,
        "breakdown": breakdown,
    }
    return jsonify({"result": result}), 201


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)