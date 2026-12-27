from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from sqlite3 import IntegrityError
from app.controllers.decorators import roles_required
from app.repositories.database import get_db
from app.repositories.course_repository import CourseRepository

course_bp = Blueprint("courses", __name__)

@course_bp.route("/course/new", methods=["GET", "POST"])
@roles_required("instructor", "admin")
def course_new():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        code = request.form.get("code", "").strip().upper()
        if not code:
            import secrets
            code = secrets.token_hex(4).upper()
        if not title or not code:
            flash("Course title and join code are required.", "error")
            return render_template("course.html")
        db = get_db()
        try:
            db.execute(
                "INSERT INTO courses(title,description,join_code,instructor_id) VALUES(?,?,?,?)",
                (title, description, code, session["uid"])
            )
            db.commit()
            flash("Course created successfully.", "success")
            return redirect(url_for("dashboard.index"))
        except IntegrityError:
            db.rollback()
            flash("That join code is already in use. Choose another one.", "error")
    return render_template("course.html")

@course_bp.route("/course/join", methods=["POST"])
@roles_required("student")
def course_join():
    code = request.form.get("code", "").strip().upper()
    if not code:
        flash("Enter a course join code.", "error")
        return redirect(url_for("dashboard.index"))
    db = get_db()
    course = CourseRepository.get_by_join_code(code)
    if not course:
        flash("The join code is invalid.", "error")
    else:
        try:
            db.execute(
                "INSERT INTO enrollments(course_id,student_id) VALUES(?,?)",
                (course["id"], session["uid"])
            )
            db.commit()
            flash(f"You joined {course['title']} successfully.", "success")
        except IntegrityError:
            db.rollback()
            flash("You are already enrolled in this course.", "info")
    return redirect(url_for("dashboard.index"))
