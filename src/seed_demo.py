
from datetime import datetime, timedelta
import json

from app.services.auth_service import AuthService
generate_password_hash = AuthService.hash_password
from app import create_app
from app.repositories.database import get_db

app = create_app()

with app.app_context():
    db = get_db()

    # Instructor account
    db.execute(
        """
        INSERT OR IGNORE INTO users
        (name, email, password_hash, role)
        VALUES (?, ?, ?, ?)
        """,
        (
            "Demo Instructor",
            "instructor@quizzo.test",
            generate_password_hash("Instructor123"),
            "instructor"
        )
    )

    # First student
    db.execute(
        """
        INSERT OR IGNORE INTO users
        (name, email, password_hash, role)
        VALUES (?, ?, ?, ?)
        """,
        (
            "Demo Student",
            "student@quizzo.test",
            generate_password_hash("Student123"),
            "student"
        )
    )

    # Second student
    db.execute(
        """
        INSERT OR IGNORE INTO users
        (name, email, password_hash, role)
        VALUES (?, ?, ?, ?)
        """,
        (
            "Demo Student 2",
            "student2@quizzo.test",
            generate_password_hash("Student123"),
            "student"
        )
    )

    # Get users
    instructor = db.execute(
        "SELECT id FROM users WHERE email=?",
        ("instructor@quizzo.test",)
    ).fetchone()

    student = db.execute(
        "SELECT id FROM users WHERE email=?",
        ("student@quizzo.test",)
    ).fetchone()

    student2 = db.execute(
        "SELECT id FROM users WHERE email=?",
        ("student2@quizzo.test",)
    ).fetchone()

    # Create course if it does not exist
    db.execute(
        """
        INSERT OR IGNORE INTO courses
        (title, description, join_code, instructor_id)
        VALUES (?, ?, ?, ?)
        """,
        (
            "Programming 101",
            "A sample course for trying QuizzoGrade.",
            "QZ2026",
            instructor["id"]
        )
    )

    course = db.execute(
        "SELECT id FROM courses WHERE join_code='QZ2026'"
    ).fetchone()

    # Enroll both students
    db.execute(
        """
        INSERT OR IGNORE INTO enrollments
        (course_id, student_id)
        VALUES (?, ?)
        """,
        (course["id"], student["id"])
    )

    db.execute(
        """
        INSERT OR IGNORE INTO enrollments
        (course_id, student_id)
        VALUES (?, ?)
        """,
        (course["id"], student2["id"])
    )

    # Create sample question
    if not db.execute(
        "SELECT id FROM questions WHERE course_id=?",
        (course["id"],)
    ).fetchone():

        db.execute(
            """
            INSERT INTO questions
            (
                course_id, creator_id, question_text,
                question_type, topic, difficulty,
                options_json, correct_answer, points
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                course["id"],
                instructor["id"],
                "HTML stands for?",
                "mcq",
                "Web",
                "easy",
                json.dumps([
                    "Hyper Text Markup Language",
                    "High Transfer Machine Language"
                ]),
                "Hyper Text Markup Language",
                1
            )
        )

    question = db.execute(
        """
        SELECT id FROM questions
        WHERE course_id=?
        LIMIT 1
        """,
        (course["id"],)
    ).fetchone()

    # Create sample quiz
    if not db.execute(
        "SELECT id FROM quizzes WHERE course_id=?",
        (course["id"],)
    ).fetchone():

        start = (
            datetime.utcnow() - timedelta(days=1)
        ).isoformat()

        end = (
            datetime.utcnow() + timedelta(days=30)
        ).isoformat()

        cur = db.execute(
            """
            INSERT INTO quizzes
            (
                course_id, creator_id, title,
                duration_minutes, availability_start,
                availability_end, published
            )
            VALUES (?, ?, ?, ?, ?, ?, 1)
            """,
            (
                course["id"],
                instructor["id"],
                "Intro Quiz",
                15,
                start,
                end
            )
        )

        db.execute(
            """
            INSERT INTO quiz_questions
            (quiz_id, question_id, position)
            VALUES (?, ?, 1)
            """,
            (cur.lastrowid, question["id"])
        )

        db.execute("UPDATE quizzes SET feedback_policy='immediate' WHERE id=?", (cur.lastrowid,))
    db.commit()

    print("Demo data is ready.")
    print("Instructor: instructor@quizzo.test / Instructor123")
    print("Student 1: student@quizzo.test / Student123")
    print("Student 2: student2@quizzo.test / Student123")
