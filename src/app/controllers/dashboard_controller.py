from flask import Blueprint, render_template, session
from app.controllers.decorators import login_required
from app.repositories.database import get_db

dashboard_bp = Blueprint("dashboard", __name__)

@dashboard_bp.route("/")
def home():
    from flask import redirect, url_for
    return redirect(url_for("dashboard.index") if session.get("uid") else url_for("auth.login"))

@dashboard_bp.route("/dashboard")
@login_required
def index():
    db = get_db()
    if session["role"] in ("instructor", "admin"):
        if session["role"] == "admin":
            courses = db.execute(
                "SELECT c.*,u.name instructor_name FROM courses c JOIN users u ON u.id=c.instructor_id ORDER BY c.id DESC"
            ).fetchall()
            quizzes = db.execute(
                "SELECT q.*,c.title course FROM quizzes q JOIN courses c ON c.id=q.course_id ORDER BY q.id DESC"
            ).fetchall()
        else:
            courses = db.execute(
                "SELECT * FROM courses WHERE instructor_id=? ORDER BY id DESC", (session["uid"],)
            ).fetchall()
            quizzes = db.execute(
                "SELECT q.*,c.title course FROM quizzes q JOIN courses c ON c.id=q.course_id "
                "WHERE q.creator_id=? ORDER BY q.id DESC", (session["uid"],)
            ).fetchall()
    else:
        courses = db.execute(
            "SELECT c.* FROM courses c JOIN enrollments e ON e.course_id=c.id "
            "WHERE e.student_id=? ORDER BY c.id DESC", (session["uid"],)
        ).fetchall()
        quizzes = db.execute(
            "SELECT q.*,c.title course FROM quizzes q JOIN courses c ON c.id=q.course_id "
            "JOIN enrollments e ON e.course_id=c.id WHERE e.student_id=? AND q.published=1 "
            "ORDER BY q.id DESC", (session["uid"],)
        ).fetchall()
    return render_template("dashboard.html", courses=courses, quizzes=quizzes)
