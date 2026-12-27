import json
import re
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash
from app import create_app
from app.repositories.database import get_db

def make_app(tmp_path):
    db_file = tmp_path / "test.db"
    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "test-secret",
        "DATABASE": str(db_file),
    })
    with app.app_context():
        db = get_db()
        db.execute("INSERT INTO users(name,email,password_hash,role) VALUES(?,?,?,?)",
                   ("Teacher", "teacher@test.com", generate_password_hash("Teacher123"), "instructor"))
        db.execute("INSERT INTO users(name,email,password_hash,role) VALUES(?,?,?,?)",
                   ("Learner", "learner@test.com", generate_password_hash("Learner123"), "student"))
        db.execute("INSERT INTO courses(title,description,join_code,instructor_id) VALUES(?,?,?,1)",
                   ("Test Course", "Course description", "TEST1"))
        db.execute("INSERT INTO enrollments(course_id,student_id) VALUES(1,2)")
        db.execute(
            "INSERT INTO questions(course_id,creator_id,question_text,question_type,options_json,correct_answer,points) "
            "VALUES(1,1,?,?,?,?,?)",
            ("2 + 2?", "mcq", json.dumps(["3", "4"]), "4", 2)
        )
        start = (datetime.utcnow() - timedelta(hours=1)).isoformat()
        end = (datetime.utcnow() + timedelta(hours=1)).isoformat()
        db.execute(
            "INSERT INTO quizzes(course_id,creator_id,title,duration_minutes,availability_start,availability_end,published) "
            "VALUES(1,1,?,?,?,?,1)", ("Test Quiz", 10, start, end)
        )
        db.execute("UPDATE quizzes SET feedback_policy='immediate'")
        db.execute("INSERT INTO quiz_questions(quiz_id,question_id,position) VALUES(1,1,1)")
        db.commit()
    return app

def csrf(client):
    page = client.get("/login", follow_redirects=True)
    match = re.search(rb'name="_csrf_token" value="([^"]+)"', page.data)
    assert match
    return match.group(1).decode()


def test_login_and_role_protection(tmp_path):
    app = make_app(tmp_path)
    client = app.test_client()
    assert client.get("/dashboard").status_code == 302
    token = csrf(client)
    response = client.post("/login", data={"_csrf_token": token, "email":"teacher@test.com","password":"Teacher123"})
    assert response.status_code == 302
    assert client.get("/question/new").status_code == 200
    client.post("/logout", data={"_csrf_token": csrf(client)})
    client.post("/login", data={"_csrf_token": csrf(client), "email":"learner@test.com","password":"Learner123"})
    assert client.get("/question/new").status_code == 302

def test_student_can_take_and_submit_once(tmp_path):
    app = make_app(tmp_path)
    client = app.test_client()
    client.post("/login", data={"_csrf_token": csrf(client), "email":"learner@test.com","password":"Learner123"})
    page = client.get("/quiz/1")
    assert page.status_code == 200
    assert b"2 + 2?" in page.data
    response = client.post("/quiz/1/submit", data={"_csrf_token": csrf(client), "a1":"4"})
    assert response.status_code == 302
    result = client.get("/quiz/1/result")
    assert result.status_code == 200
    assert b"2.00" in result.data
    second = client.post("/quiz/1/submit", data={"_csrf_token": csrf(client), "a1":"4"})
    assert second.status_code == 302
