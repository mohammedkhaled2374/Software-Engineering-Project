import json
from datetime import datetime, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from sqlite3 import IntegrityError
from app.controllers.decorators import login_required, roles_required
from app.repositories.database import get_db
from app.services.quiz_service import (
    quiz_window_state,
    build_question_options,
    create_quiz_questions,
    get_attempt_questions
)
from app.services.grading_service import grade_question

quiz_bp = Blueprint("quizzes", __name__)

@quiz_bp.route("/quiz/new", methods=["GET", "POST"])
@roles_required("instructor", "admin")
def quiz_new():
    db = get_db()
    if session["role"] == "admin":
        courses = db.execute("SELECT * FROM courses ORDER BY title").fetchall()
        questions = db.execute(
            "SELECT q.* FROM questions q WHERE q.archived=0 ORDER BY q.id DESC"
        ).fetchall()
    else:
        courses = db.execute(
            "SELECT * FROM courses WHERE instructor_id=? ORDER BY title", (session["uid"],)
        ).fetchall()
        questions = db.execute(
            "SELECT q.* FROM questions q JOIN courses c ON c.id=q.course_id "
            "WHERE c.instructor_id=? AND q.archived=0 ORDER BY q.id DESC", (session["uid"],)
        ).fetchall()

    now = datetime.utcnow()
    if request.method == "POST":
        course_id = request.form.get("course", type=int)
        title = request.form.get("title", "").strip()
        duration = request.form.get("duration", type=int)
        start_text = request.form.get("start", "")
        end_text = request.form.get("end", "")
        feedback_policy = request.form.get("feedback_policy", "after_close")
        try:
            start = datetime.fromisoformat(start_text)
            end = datetime.fromisoformat(end_text)
        except (TypeError, ValueError):
            start = end = None

        managed_course_ids = {c["id"] for c in courses}
        available_questions = [q for q in questions if q["course_id"] == course_id]
        draw = request.form.get("draw", type=int)
        selected = list(dict.fromkeys(request.form.getlist("questions")))
        if draw is not None:
            import random
            pool = [q for q in available_questions if all(not request.form.get(k) or
                    q[k].casefold()==request.form[k].strip().casefold() for k in ("topic","difficulty"))]
            if not 1 <= draw <= len(pool):
                flash("Not enough matching questions.", "error")
                return redirect(request.path)
            selected = [str(q["id"]) for q in random.sample(pool,draw)]
        if not set(selected) <= {str(q["id"]) for q in available_questions}:
            flash("Select questions from this course only.", "error")
        elif course_id not in managed_course_ids:
            flash("Choose a course you manage.", "error")
        elif not title or not duration or not 1 <= duration <= 525600:
            flash("Enter a title and a duration of at least one minute.", "error")
        elif not start or not end or start.tzinfo or end.tzinfo or end <= start:
            flash("The end date must be later than the start date.", "error")
        elif feedback_policy not in ("immediate", "after_close", "manual"):
            flash("Choose a valid feedback release policy.", "error")
        elif not available_questions:
            flash("Add at least one question to this course before building a quiz.", "error")
        else:
            cur = db.execute(
                "INSERT INTO quizzes(course_id,creator_id,title,duration_minutes,availability_start,availability_end,published,shuffle_questions,feedback_policy,feedback_released) "
                "VALUES(?,?,?,?,?,?,?,?,?,0)",
                (course_id, session["uid"], title, duration, start.isoformat(), end.isoformat(),
                 int(bool(request.form.get("published"))),
                 int(bool(request.form.get("shuffle"))), feedback_policy)
            )
            create_quiz_questions(db, cur.lastrowid, selected, available_questions, bool(request.form.get("shuffle")))
            db.commit()
            flash("Quiz created successfully.", "success")
            return redirect(url_for("dashboard.index"))

    start_default = now.strftime("%Y-%m-%dT%H:%M")
    end_default = (now + timedelta(days=5)).strftime("%Y-%m-%dT%H:%M")
    return render_template("quiz.html", courses=courses, questions=questions,
                           now=start_default, end=end_default)

@quiz_bp.route("/quiz/<int:quiz_id>")
@login_required
def take(quiz_id):
    db = get_db()
    quiz = db.execute(
        "SELECT q.*, c.title course FROM quizzes q JOIN courses c ON c.id=q.course_id WHERE q.id=?",
        (quiz_id,)
    ).fetchone()
    if not quiz:
        flash("Quiz not found.", "error")
        return redirect(url_for("dashboard.index"))

    if session["role"] == "student":
        enrolled = db.execute(
            "SELECT 1 FROM enrollments WHERE course_id=? AND student_id=?",
            (quiz["course_id"], session["uid"])
        ).fetchone()
        if not quiz["published"] or not enrolled:
            flash("This quiz is not available to your account.", "error")
            return redirect(url_for("dashboard.index"))
        state = quiz_window_state(quiz)
        if state != "open":
            flash("This quiz is not currently open.", "error")
            return redirect(url_for("dashboard.index"))

        attempt = db.execute(
            "SELECT * FROM attempts WHERE quiz_id=? AND student_id=?",
            (quiz_id, session["uid"])
        ).fetchone()
        if attempt and attempt["status"] != "in_progress":
            flash("You have already submitted this quiz.", "info")
            return redirect(url_for("quizzes.result", quiz_id=quiz_id))
        if not attempt:
            started = datetime.utcnow()
            try:
                cur = db.execute(
                    "INSERT INTO attempts(quiz_id,student_id,started_at,status) VALUES(?,?,?,'in_progress')",
                    (quiz_id, session["uid"], started.isoformat())
                )
                db.commit()
                attempt = db.execute("SELECT * FROM attempts WHERE id=?", (cur.lastrowid,)).fetchone()
            except IntegrityError:
                db.rollback()
                attempt = db.execute(
                    "SELECT * FROM attempts WHERE quiz_id=? AND student_id=?", (quiz_id, session["uid"])
                ).fetchone()

        deadline = datetime.fromisoformat(attempt["started_at"]) + timedelta(minutes=quiz["duration_minutes"])
        deadline = min(deadline, datetime.fromisoformat(quiz["availability_end"]))
        remaining_seconds = max(0, int((deadline - datetime.utcnow()).total_seconds()))
        if remaining_seconds <= 0:
            expired_questions = db.execute(
                "SELECT q.* FROM questions q JOIN quiz_questions qq ON qq.question_id=q.id "
                "WHERE qq.quiz_id=? ORDER BY qq.position", (quiz_id,)
            ).fetchall()
            _finish_attempt(db, quiz, attempt, expired_questions)
            flash("The time limit has ended. Your attempt was submitted.", "info")
            return redirect(url_for("quizzes.result", quiz_id=quiz_id))

    elif session["role"] == "instructor" and quiz["creator_id"] != session["uid"]:
        flash("You cannot access this quiz.", "error")
        return redirect(url_for("dashboard.index"))
    questions = db.execute(
        "SELECT q.* FROM questions q JOIN quiz_questions qq ON qq.question_id=q.id "
        "WHERE qq.quiz_id=? ORDER BY qq.position", (quiz_id,)
    ).fetchall()

    if session["role"] == "student":
        # Save a unique question/option order for this attempt.
        # Refreshing the page loads the same saved order.
        questions = get_attempt_questions(
            db,
            attempt["id"],
            quiz_id,
            shuffle_questions=bool(quiz["shuffle_questions"]),
            shuffle_options=bool(quiz["shuffle_questions"])
        )

    # Load answers saved by autosave so they are restored after refresh.
    saved_rows = db.execute(
        "SELECT question_id, answer_text FROM responses WHERE attempt_id=?",
        (attempt["id"],)
    ).fetchall() if session["role"] == "student" else []
    saved_answers = {}
    for row in saved_rows:
        saved_value = row["answer_text"]
        matching_question = next((q for q in questions if q["id"] == row["question_id"]), None)
        if matching_question and matching_question["question_type"] == "multiple_select":
            try:
                saved_value = json.loads(saved_value or "[]")
            except (TypeError, ValueError):
                saved_value = []
        saved_answers[row["question_id"]] = saved_value

    question_data = []
    for question in questions:
        item = dict(question)
        item.pop("correct_answer", None)
        item["options"] = item.get("options", build_question_options(question))
        question_data.append(item)
    if session["role"] != "student":
        remaining_seconds = quiz["duration_minutes"] * 60
    return render_template("take.html", quiz=quiz, questions=question_data,
                           remaining_seconds=remaining_seconds,
                           saved_answers=saved_answers)


@quiz_bp.route("/quiz/<int:quiz_id>/autosave", methods=["POST"])
@roles_required("student")
def autosave(quiz_id):
    """Persist the student's current answers without grading the attempt."""
    db = get_db()
    db.execute("BEGIN IMMEDIATE")
    quiz = db.execute(
        "SELECT * FROM quizzes WHERE id=? AND published=1", (quiz_id,)
    ).fetchone()
    if not quiz:
        return jsonify({"ok": False, "message": "Quiz is unavailable."}), 404

    enrolled = db.execute(
        "SELECT 1 FROM enrollments WHERE course_id=? AND student_id=?",
        (quiz["course_id"], session["uid"])
    ).fetchone()
    if not enrolled:
        return jsonify({"ok": False, "message": "You are not enrolled in this course."}), 403

    attempt = db.execute(
        "SELECT * FROM attempts WHERE quiz_id=? AND student_id=?",
        (quiz_id, session["uid"])
    ).fetchone()
    if not attempt or attempt["status"] != "in_progress":
        return jsonify({"ok": False, "message": "No active attempt was found."}), 409

    deadline = datetime.fromisoformat(attempt["started_at"]) + timedelta(minutes=quiz["duration_minutes"])
    deadline = min(deadline, datetime.fromisoformat(quiz["availability_end"]))
    if datetime.utcnow() >= deadline:
        return jsonify({"ok": False, "message": "The quiz time has ended."}), 409

    questions = db.execute(
        "SELECT q.* FROM questions q JOIN quiz_questions qq ON qq.question_id=q.id "
        "WHERE qq.quiz_id=? ORDER BY qq.position", (quiz_id,)
    ).fetchall()

    for question in questions:
        field_name = "a" + str(question["id"])
        if question["question_type"] == "multiple_select":
            answer = json.dumps(request.form.getlist(field_name))
        else:
            answer = request.form.get(field_name, "").strip()
        db.execute(
            "INSERT INTO responses(attempt_id,question_id,answer_text,earned_points) "
            "VALUES(?,?,?,0) ON CONFLICT(attempt_id,question_id) DO UPDATE SET answer_text=excluded.answer_text",
            (attempt["id"], question["id"], answer)
        )

    db.commit()
    return jsonify({"ok": True, "message": "Answers saved."})


@quiz_bp.route("/quiz/<int:quiz_id>/submit", methods=["POST"])
@roles_required("student")
def submit(quiz_id):
    db = get_db()
    db.execute("BEGIN IMMEDIATE")
    quiz = db.execute("SELECT * FROM quizzes WHERE id=? AND published=1", (quiz_id,)).fetchone()
    if not quiz:
        flash("Quiz is unavailable.", "error")
        return redirect(url_for("dashboard.index"))
    enrolled = db.execute(
        "SELECT 1 FROM enrollments WHERE course_id=? AND student_id=?",
        (quiz["course_id"], session["uid"])
    ).fetchone()
    if not enrolled:
        flash("You are not enrolled in this course.", "error")
        return redirect(url_for("dashboard.index"))
    attempt = db.execute(
        "SELECT * FROM attempts WHERE quiz_id=? AND student_id=?",
        (quiz_id, session["uid"])
    ).fetchone()
    if not attempt or attempt["status"] != "in_progress":
        flash("This attempt has already been submitted or was not started.", "error")
        return redirect(url_for("dashboard.index"))
    questions = db.execute(
        "SELECT q.* FROM questions q JOIN quiz_questions qq ON qq.question_id=q.id "
        "WHERE qq.quiz_id=? ORDER BY qq.position", (quiz_id,)
    ).fetchall()
    score, maximum = _finish_attempt(db, quiz, attempt, questions, request.form)
    flash("Quiz submitted successfully.", "success")
    return redirect(url_for("quizzes.result", quiz_id=quiz_id))

@quiz_bp.route("/quiz/<int:quiz_id>/result")
@roles_required("student", "instructor", "admin")
def result(quiz_id):
    db = get_db()
    quiz = db.execute(
        "SELECT id,title,creator_id,availability_end,feedback_policy,feedback_released "
        "FROM quizzes WHERE id=?", (quiz_id,)
    ).fetchone()
    if not quiz:
        flash("Quiz not found.", "error")
        return redirect(url_for("dashboard.index"))

    if session["role"] == "student":
        attempt = db.execute(
            "SELECT a.*, q.title quiz_title, q.creator_id, u.name student_name "
            "FROM attempts a JOIN quizzes q ON q.id=a.quiz_id "
            "JOIN users u ON u.id=a.student_id "
            "WHERE a.quiz_id=? AND a.student_id=?",
            (quiz_id, session["uid"])
        ).fetchone()
    else:
        if session["role"] == "instructor" and quiz["creator_id"] != session["uid"]:
            flash("You cannot view this result.", "error")
            return redirect(url_for("dashboard.index"))
        attempt = db.execute(
            "SELECT a.*, q.title quiz_title, q.creator_id, u.name student_name "
            "FROM attempts a JOIN quizzes q ON q.id=a.quiz_id "
            "JOIN users u ON u.id=a.student_id "
            "WHERE a.quiz_id=? AND a.status IN ('submitted','expired') "
            "ORDER BY a.submitted_at DESC LIMIT 1", (quiz_id,)
        ).fetchone()

    if not attempt or attempt["status"] == "in_progress":
        flash("No submitted result was found.", "info")
        return redirect(url_for("dashboard.index"))

    policy = quiz["feedback_policy"] or "after_close"
    is_staff = session["role"] in ("instructor", "admin")
    after_close_ready = datetime.utcnow() >= datetime.fromisoformat(quiz["availability_end"])
    feedback_visible = (
        is_staff or policy == "immediate"
        or (policy == "after_close" and after_close_ready)
        or (policy == "manual" and bool(quiz["feedback_released"]))
    )

    return render_template(
        "result.html", attempt=attempt, quiz=quiz, is_staff=is_staff,
        feedback_visible=feedback_visible, after_close_ready=after_close_ready
    )


@quiz_bp.route("/quiz/<int:quiz_id>/release-feedback", methods=["POST"])
@roles_required("instructor", "admin")
def release_feedback(quiz_id):
    db = get_db()
    quiz = db.execute("SELECT * FROM quizzes WHERE id=?", (quiz_id,)).fetchone()
    if not quiz:
        flash("Quiz not found.", "error")
        return redirect(url_for("dashboard.index"))
    if session["role"] == "instructor" and quiz["creator_id"] != session["uid"]:
        flash("You cannot release feedback for this quiz.", "error")
        return redirect(url_for("dashboard.index"))

    db.execute("UPDATE quizzes SET feedback_released=1 WHERE id=?", (quiz_id,))
    db.commit()
    flash("Feedback has been released to students.", "success")
    return redirect(url_for("quizzes.result", quiz_id=quiz_id))


def _finish_attempt(db, quiz, attempt, questions, form=None):
    if not db.in_transaction:
        db.execute("BEGIN IMMEDIATE")
    attempt = db.execute("SELECT * FROM attempts WHERE id=?", (attempt["id"],)).fetchone()
    if attempt["status"] != "in_progress":
        db.commit()
        return float(attempt["score"]), float(attempt["max_score"])
    started = datetime.fromisoformat(attempt["started_at"])
    deadline = started + timedelta(minutes=quiz["duration_minutes"])
    deadline = min(deadline, datetime.fromisoformat(quiz["availability_end"]))
    now = datetime.utcnow()
    expired = now >= deadline
    score = 0.0
    maximum = 0.0
    for question in questions:
        if expired or form is None:
            saved = db.execute(
                "SELECT answer_text FROM responses WHERE attempt_id=? AND question_id=?",
                (attempt["id"], question["id"])
            ).fetchone()
            answer = saved["answer_text"] if saved else ("[]" if question["question_type"] == "multiple_select" else "")
        elif question["question_type"] == "multiple_select":
            answer_values = (form.getlist("a" + str(question["id"])) if form else [])
            answer = json.dumps(answer_values)
        else:
            answer = (form.get("a" + str(question["id"]), "") if form else "").strip()
        maximum += float(question["points"])
        earned = grade_question(question, answer)
        score += earned
        db.execute(
            "INSERT INTO responses(attempt_id,question_id,answer_text,earned_points) VALUES(?,?,?,?) ON CONFLICT(attempt_id,question_id) DO UPDATE SET answer_text=excluded.answer_text,earned_points=excluded.earned_points",
            (attempt["id"], question["id"], answer, earned)
        )
    status = "expired" if expired else "submitted"
    db.execute(
        "UPDATE attempts SET submitted_at=?,status=?,score=?,max_score=? WHERE id=? AND status='in_progress'",
        (now.isoformat(), status, score, maximum, attempt["id"])
    )
    db.commit()
    return score, maximum
