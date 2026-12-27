from app.services.assessment import invalid_pattern
import json
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, abort
from app.controllers.decorators import roles_required
from app.repositories.database import get_db

question_bp = Blueprint("questions", __name__)

@question_bp.route("/question/new", methods=["GET", "POST"])
@roles_required("instructor", "admin")
def question_new():
    db = get_db()
    if session["role"] == "admin":
        courses = db.execute("SELECT * FROM courses ORDER BY title").fetchall()
    else:
        courses = db.execute(
            "SELECT * FROM courses WHERE instructor_id=? ORDER BY title", (session["uid"],)
        ).fetchall()

    if request.method == "POST":
        course_id = request.form.get("course", type=int)
        question_text = request.form.get("text", "").strip()
        question_type = request.form.get("type", "mcq")
        topic = request.form.get("topic", "").strip()
        difficulty = request.form.get("difficulty", "easy")
        points = request.form.get("points", type=float, default=1)
        options = [line.strip() for line in request.form.get("options", "").splitlines() if line.strip()]
        answer = request.form.get("answer", "").strip()
        error = None

        if not any(c["id"] == course_id for c in courses):
            error = "Choose a course you manage."
        elif not question_text or points is None or not 0 < points <= 100000:
            error = "Question text and positive points are required."
        elif question_type not in ("mcq", "multiple_select", "true_false", "short_answer"):
            error = "Invalid question type."
        elif difficulty not in ("easy", "medium", "hard"):
            error = "Choose a valid difficulty."

        if not error and question_type == "true_false":
            options = ["True", "False"]
            if answer.casefold() not in ("true", "false"):
                error = "True/False answer must be True or False."
        elif not error and question_type == "mcq":
            if len(options) < 2:
                error = "Add at least two answer choices."
            elif answer not in options:
                error = "The correct answer must exactly match one of the choices."
        elif not error and question_type == "multiple_select":
            if len(options) < 2:
                error = "Add at least two answer choices."
            selected = [x.strip() for x in answer.split(",") if x.strip()]
            if not selected or any(x not in options for x in selected):
                error = "For multiple select, enter correct choices separated by commas."
            else:
                answer = json.dumps(selected)
        elif not error and question_type == "short_answer" and invalid_pattern(answer):
            error = "Invalid regular expression."
        elif not error and question_type == "short_answer" and not answer:
            error = "Enter the expected answer."

        if error:
            flash(error, "error")
        else:
            db.execute(
                "INSERT INTO questions(course_id,creator_id,question_text,question_type,topic,difficulty,options_json,correct_answer,points) "
                "VALUES(?,?,?,?,?,?,?,?,?)",
                (course_id, session["uid"], question_text, question_type, topic, difficulty,
                 json.dumps(options), answer, points)
            )
            db.commit()
            flash("Question saved successfully.", "success")
            return redirect(url_for("dashboard.index"))

    return render_template("question.html", courses=courses)
@question_bp.route("/questions", methods=["GET"])
@roles_required("instructor", "admin")
def question_bank():

    db = get_db()

    if session["role"] == "admin":
        courses = db.execute(
            "SELECT * FROM courses ORDER BY title"
        ).fetchall()

    else:
        courses = db.execute(
            "SELECT * FROM courses WHERE instructor_id=? ORDER BY title",
            (session["uid"],)
        ).fetchall()

    course_ids = [course["id"] for course in courses]

    search = request.args.get("search", "").strip()
    selected_course = request.args.get("course", type=int)
    question_type = request.args.get("type", "")
    difficulty = request.args.get("difficulty", "")
    show_archived = request.args.get("archived", "0") == "1"

    questions = []

    if course_ids:

        query = """
            SELECT questions.*, courses.title AS course_title
            FROM questions
            JOIN courses ON questions.course_id = courses.id
            WHERE questions.course_id IN ({})
        """.format(",".join("?" for _ in course_ids))

        params = list(course_ids)

        if selected_course in course_ids:
            query += " AND questions.course_id = ?"
            params.append(selected_course)
        else:
            selected_course = None

        if search:
            query += " AND (questions.question_text LIKE ? OR questions.topic LIKE ?)"
            params.extend([f"%{search}%", f"%{search}%"])

        if question_type in ("mcq", "multiple_select", "true_false", "short_answer"):
            query += " AND questions.question_type = ?"
            params.append(question_type)
        else:
            question_type = ""

        if difficulty in ("easy", "medium", "hard"):
            query += " AND questions.difficulty = ?"
            params.append(difficulty)
        else:
            difficulty = ""

        query += " AND questions.archived = ?"
        params.append(1 if show_archived else 0)

        query += " ORDER BY questions.created_at DESC"

        questions = db.execute(query, params).fetchall()

    return render_template(
        "question_bank.html",
        questions=questions,
        courses=courses,
        search=search,
        selected_course=selected_course,
        question_type=question_type,
        difficulty=difficulty,
        show_archived=show_archived
    )


@question_bp.route("/question/<int:question_id>/edit", methods=["GET", "POST"])
@roles_required("instructor", "admin")
def question_edit(question_id):

    db = get_db()

    if session["role"] == "admin":
        courses = db.execute(
            "SELECT * FROM courses ORDER BY title"
        ).fetchall()

        question = db.execute(
            "SELECT * FROM questions WHERE id=?",
            (question_id,)
        ).fetchone()

    else:
        courses = db.execute(
            "SELECT * FROM courses WHERE instructor_id=? ORDER BY title",
            (session["uid"],)
        ).fetchall()

        question = db.execute(
            """SELECT questions.*
               FROM questions
               JOIN courses ON questions.course_id = courses.id
               WHERE questions.id=? AND courses.instructor_id=?""",
            (question_id, session["uid"])
        ).fetchone()

    if not question:
        abort(404)

    if request.method == "POST":

        course_id = request.form.get("course", type=int)
        question_text = request.form.get("text", "").strip()
        question_type = request.form.get("type", "mcq")
        topic = request.form.get("topic", "").strip()
        difficulty = request.form.get("difficulty", "easy")
        points = request.form.get("points", type=float)
        options = [
            x.strip()
            for x in request.form.get("options", "").splitlines()
            if x.strip()
        ]
        answer = request.form.get("answer", "").strip()

        error = None

        if not any(c["id"] == course_id for c in courses):
            error = "Choose a course you manage."

        elif not question_text or points is None or not 0 < points <= 100000:
            error = "Question text and positive points are required."

        elif question_type not in (
            "mcq", "multiple_select", "true_false", "short_answer"
        ):
            error = "Invalid question type."

        elif difficulty not in ("easy", "medium", "hard"):
            error = "Choose a valid difficulty."

        if not error and question_type == "true_false":
            options = ["True", "False"]

            if answer.casefold() not in ("true", "false"):
                error = "Answer must be True or False."

        elif not error and question_type == "mcq":

            if len(options) < 2:
                error = "Add at least two choices."

            elif answer not in options:
                error = "Correct answer must match a choice."

        elif not error and question_type == "multiple_select":

            selected = [
                x.strip() for x in answer.split(",") if x.strip()
            ]

            if len(options) < 2:
                error = "Add at least two choices."

            elif not selected or any(x not in options for x in selected):
                error = "Enter valid correct choices separated by commas."

            else:
                answer = json.dumps(selected)

        elif not error and question_type == "short_answer" and invalid_pattern(answer):
            error = "Invalid regular expression."
        elif not error and question_type == "short_answer" and not answer:
            error = "Enter the expected answer."

        if error:
            flash(error, "error")

        else:
            db.execute(
                """UPDATE questions
                   SET course_id=?, question_text=?, question_type=?,
                       topic=?, difficulty=?, options_json=?,
                       correct_answer=?, points=?
                   WHERE id=?""",
                (
                    course_id, question_text, question_type,
                    topic, difficulty, json.dumps(options),
                    answer, points, question_id
                )
            )

            db.commit()

            flash("Question updated successfully.", "success")

            return redirect(url_for("questions.question_bank"))

    try:
        options_text = "\n".join(json.loads(question["options_json"] or "[]"))
    except (ValueError, TypeError):
        options_text = ""

    answer_text = question["correct_answer"]

    if question["question_type"] == "multiple_select":
        try:
            answer_text = ", ".join(json.loads(answer_text))
        except (ValueError, TypeError):
            pass

    return render_template(
        "question_edit.html",
        question=question,
        courses=courses,
        options_text=options_text,
        answer_text=answer_text
    )

@question_bp.route("/question/<int:question_id>/archive", methods=["POST"])
@roles_required("instructor", "admin")
def question_archive(question_id):

    db = get_db()

    if session["role"] == "admin":
        question = db.execute(
            "SELECT * FROM questions WHERE id=?",
            (question_id,)
        ).fetchone()

    else:
        question = db.execute(
            """
            SELECT questions.*
            FROM questions
            JOIN courses ON questions.course_id = courses.id
            WHERE questions.id=? AND courses.instructor_id=?
            """,
            (question_id, session["uid"])
        ).fetchone()

    if not question:
        abort(404)

    if question["archived"]:
        flash("This question is already archived.", "error")
    else:
        db.execute(
            "UPDATE questions SET archived=1 WHERE id=?",
            (question_id,)
        )
        db.commit()

        flash("Question archived successfully.", "success")

    return redirect(url_for("questions.question_bank"))