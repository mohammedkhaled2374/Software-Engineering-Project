import csv
import os
import sqlite3
import regex
from datetime import datetime,timedelta
from flask import Blueprint, session, abort, request, redirect, render_template, flash
from app.controllers.decorators import login_required, roles_required
from app.repositories.database import get_db
from app.services.assessment import questions, stats
from app.services.events import notify, visible, dispatch
from app.controllers.quiz_controller import _finish_attempt

bp = Blueprint("workspace",__name__)


def refresh():
    db = get_db()
    for a in db.execute("SELECT * FROM attempts WHERE status='in_progress'").fetchall():
        q = db.execute("SELECT * FROM quizzes WHERE id=?", (a["quiz_id"],)).fetchone()
        if datetime.utcnow() >= min(datetime.fromisoformat(q["availability_end"]),datetime.fromisoformat(a["started_at"])+timedelta(minutes=q["duration_minutes"])):
            items = db.execute("SELECT * FROM questions WHERE id IN (SELECT question_id FROM quiz_questions WHERE quiz_id=?)",(q["id"],)).fetchall()
            _finish_attempt(db,q,a,items)
    db.execute("BEGIN IMMEDIATE")
    for q in db.execute("SELECT * FROM quizzes"):
        if q["published"]:
            for e in db.execute("SELECT student_id FROM enrollments WHERE course_id=?", (q["course_id"],)):
                notify(db,f"publish-{q['id']}-{e[0]}",e[0],"New quiz: "+q["title"])
        if visible(q):
            for a in db.execute("SELECT * FROM attempts WHERE quiz_id=? AND status!='in_progress'",(q["id"],)):
                notify(db,f"grade-{a['id']}",a["student_id"],"Result available: "+q["title"])
    db.commit()


@bp.cli.command("tick")
def tick():
    refresh()
    dispatch(get_db())


@bp.post("/quiz/<int:qid>/focus")
@roles_required("student")
def focus(qid):
    db = get_db()
    a = db.execute("""SELECT a.id FROM attempts a JOIN quizzes q ON q.id=a.quiz_id
        WHERE quiz_id=? AND student_id=? AND status='in_progress' AND published=1
        AND datetime(availability_end)>datetime('now') AND datetime(started_at,'+'||duration_minutes||' minutes')>datetime('now')""",(qid,session["uid"])).fetchone()
    if not a:
        abort(409)
    db.execute("INSERT INTO focus_events(attempt_id,event_type,event_time) VALUES(?,'focus lost',CURRENT_TIMESTAMP)",(a[0],))
    db.commit()
    return "",204


def answers(db, aid):
    return db.execute("""SELECT r.*, q.question_text,q.correct_answer,q.points,v.feedback,v.appeal,v.decision
        FROM responses r JOIN questions q ON q.id=r.question_id LEFT JOIN reviews v ON v.response_id=r.id
        WHERE r.attempt_id=? ORDER BY r.id""",(aid,)).fetchall()


@bp.get("/workspace")
@login_required
def hub():
    db,uid = get_db(),session["uid"]
    staff = session["role"] != "student"
    all_access = session["role"] == "admin"
    courses = []
    if staff:
        for c in db.execute("SELECT * FROM courses WHERE instructor_id=? OR ?",(uid,all_access)):
            roster = db.execute("SELECT u.* FROM users u JOIN enrollments e ON e.student_id=u.id WHERE course_id=?", (c["id"],)).fetchall()
            courses.append(dict(c, roster=roster))
    groups = []
    for q in db.execute("SELECT * FROM quizzes ORDER BY id DESC"):
        if staff and not all_access and q["creator_id"]!=uid:
            continue
        attempts = []
        for a in db.execute("""SELECT a.*,u.name FROM attempts a JOIN users u ON u.id=a.student_id
            WHERE quiz_id=? AND (student_id=? OR ?) ORDER BY a.id DESC""",(q["id"],uid,staff)):
            show = a["status"]!="in_progress" and (staff or visible(q))
            events = db.execute("SELECT event_time FROM focus_events WHERE attempt_id=?", (a["id"],)).fetchall() if staff else []
            attempts.append(dict(a,show=show,answers=answers(db,a["id"]) if show else [],events=events))
        if staff or attempts:
            groups.append(dict(q,entries=attempts,summary=stats([a for a in attempts if a["show"]]) if staff else None))
    alerts = db.execute("SELECT * FROM notifications WHERE user_id=? ORDER BY id DESC",(uid,)).fetchall()
    return render_template("workspace.html",groups=groups,courses=courses,staff=staff,alerts=alerts,days=os.getenv("APPEAL_DAYS","7"))


@bp.post("/manage/<int:cid>")
@roles_required("instructor","admin")
def manage(cid):
    db,f = get_db(),request.form
    c = db.execute("SELECT * FROM courses WHERE id=?", (cid,)).fetchone()
    if not c or (session["role"]!="admin" and c["instructor_id"]!=session["uid"]):
        abort(403)
    op = f["op"]
    if op=="edit" and f["title"].strip():
        db.execute("UPDATE courses SET title=?,description=? WHERE id=?",(f["title"].strip(),f["description"],cid))
    elif op in ("add","remove"):
        user = db.execute("SELECT id FROM users WHERE email=? AND role='student'",(f["email"].strip(),)).fetchone()
        if not user:
            flash("No student account with this email.","error")
            return redirect("/workspace")
        db.execute("INSERT OR IGNORE INTO enrollments(course_id,student_id) VALUES(?,?)" if op=="add" else "DELETE FROM enrollments WHERE course_id=? AND student_id=?",(cid,user[0]))
    elif op=="import":
        try:
            batch = list(questions(request.files["file"]))
            db.executemany("""INSERT INTO questions(course_id,creator_id,question_text,question_type,topic,difficulty,options_json,correct_answer,points)
            VALUES(?,?,?,?,?,?,?,?,?)""",[(cid,session["uid"],*row) for row in batch])
            flash(f"Imported {len(batch)} questions.","success")
        except (ValueError,TypeError,AttributeError,KeyError,csv.Error,regex.error,sqlite3.Error,OverflowError):
            db.rollback()
            flash("Import rejected. Check all rows against the sample files.","error")
    else:
        abort(400)
    db.commit()
    return redirect("/workspace")


@bp.post("/lifecycle/<int:qid>")
@roles_required("instructor","admin")
def lifecycle(qid):
    db = get_db()
    q = db.execute("SELECT * FROM quizzes WHERE id=?",(qid,)).fetchone()
    if not q or (session["role"]!="admin" and q["creator_id"]!=session["uid"]):
        abort(403)
    op = request.form["op"]
    if op=="close":
        db.execute("UPDATE quizzes SET availability_end=? WHERE id=?",(datetime.utcnow().isoformat(),qid))
    elif op in ("publish","unpublish"):
        db.execute("UPDATE quizzes SET published=? WHERE id=?",(op=="publish",qid))
    else:
        abort(400)
    db.commit()
    return redirect("/workspace")


@bp.post("/review/<int:rid>")
@login_required
def review(rid):
    db,f = get_db(),request.form
    db.execute("BEGIN IMMEDIATE")
    a = db.execute("""SELECT a.*,q.creator_id,q.feedback_policy,q.feedback_released,q.availability_end,q.title,t.points
      FROM responses r JOIN attempts a ON r.attempt_id=a.id JOIN quizzes q ON q.id=a.quiz_id
      JOIN questions t ON t.id=r.question_id WHERE r.id=? AND a.status!='in_progress'""",(rid,)).fetchone()
    if not a:
        abort(404)
    db.execute("INSERT OR IGNORE INTO reviews(response_id) VALUES(?)",(rid,))
    v = db.execute("SELECT * FROM reviews WHERE response_id=?",(rid,)).fetchone()
    msg = f.get("message","").strip()
    if session["role"]=="student":
        if a["student_id"]!=session["uid"] or not visible(a):
            abort(403)
        release = db.execute("""SELECT created_at FROM notifications n JOIN deliveries d ON d.notification_id=n.id
            WHERE event=?""",(f"grade-{a['id']}",)).fetchone()
        if not release or datetime.utcnow() > datetime.fromisoformat(release[0])+timedelta(days=int(os.getenv("APPEAL_DAYS","7"))):
            abort(403)
        if not msg or v["appeal"]:
            abort(409)
        db.execute("UPDATE reviews SET appeal=?,opened=CURRENT_TIMESTAMP WHERE response_id=?",(msg,rid))
        notify(db,f"appeal-{rid}",a["creator_id"],"Appeal received: "+a["title"])
    else:
        if session["role"]!="admin" and a["creator_id"]!=session["uid"]:
            abort(403)
        points = f.get("points",type=float)
        if points is None or not 0<=points<=a["points"]:
            abort(400)
        db.execute("UPDATE responses SET earned_points=? WHERE id=?",(points,rid))
        db.execute("UPDATE attempts SET score=(SELECT SUM(earned_points) FROM responses WHERE attempt_id=?) WHERE id=?",(a["id"],a["id"]))
        db.execute("UPDATE reviews SET feedback=? WHERE response_id=?",(msg,rid))
        if v["appeal"] and not v["decision"]:
            if not msg:
                abort(400)
            db.execute("UPDATE reviews SET decision=?,decided=CURRENT_TIMESTAMP WHERE response_id=?",(msg,rid))
            notify(db,f"decision-{rid}",a["student_id"],"Appeal resolved: "+a["title"])
    db.commit()
    return redirect("/workspace")
