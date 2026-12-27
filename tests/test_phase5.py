import io
import json
from datetime import datetime,timedelta
import pytest
from werkzeug.datastructures import FileStorage
from app.services.assessment import questions,stats
from app.services.grading_service import grade_question,normalize
from app.services.quiz_service import quiz_window_state,build_question_options
from app.services.events import visible
from app.repositories.database import get_db
from test_app import make_app,csrf


def grade(kind,key,value):
    return grade_question(dict(question_type=kind,correct_answer=key,points=2),value)


def test_normalize():
    assert normalize("  A b  C ")=="a b c"


def test_mcq():
    assert grade("mcq","A","a")==2


def test_true_false():
    assert grade("true_false","True","False")==0


def test_multiple_order():
    assert grade("multiple_select",'["a","b"]',["b","a"])==2


def test_multiple_partial():
    assert grade("multiple_select",'["a","b"]',["b"])==0


def test_short():
    assert grade("short_answer","two words","two   Words")==2


def test_pattern():
    assert grade("short_answer","regex:a+","aaa")==2


def test_invalid_pattern():
    assert grade("short_answer","regex:(","abc")==0


def test_default_options():
    assert build_question_options(dict(question_type="true_false",options_json="[]"))==["True","False"]


def test_window():
    q=dict(availability_start="2025-01-01",availability_end="2026-01-01")
    assert [quiz_window_state(q,datetime(y,4,1)) for y in (2024,2025,2026)]==["not_started","open","closed"]


def test_manual_hidden():
    assert not visible(dict(feedback_policy="manual",feedback_released=0))


def test_late():
    assert visible(dict(feedback_policy="after_close",availability_end="2000-01-01"))


def test_histogram():
    assert stats([dict(score=i,max_score=10,answers=[]) for i in (0,5,10)])[:3]==(50,50,[1,0,1,0,1])


def test_import():
    for ext in ("csv","json"):
        with open("src/app/static/sample."+ext,"rb") as handle:
            assert len(list(questions(FileStorage(handle,filename=handle.name))))==2


def test_bad_key():
    with pytest.raises(ValueError):
        list(questions(FileStorage(io.BytesIO(b'text,type,options,answer\nQ,mcq,A|B,C'),filename="q.csv")))


def test_500_cases():
    for n in range(500):
        kind,key,right,wrong=[
            ("mcq",str(n),str(n),"none"),
            ("true_false","False" if n%8<4 else "True","False" if n%8<4 else "True","True" if n%8<4 else "False"),
            ("multiple_select",json.dumps(["a",str(n)]),[str(n),"a"],["a"]),
            ("short_answer",str(n),str(n),"")][n%4]
        ok=n%12<6
        assert grade(kind,key,right if ok else wrong)==(2 if ok else 0)


def login(app,teacher=False):
    c=app.test_client()
    c.post("/login",data=dict(_csrf_token=csrf(c),email="teacher@test.com" if teacher else "learner@test.com",
                              password="Teacher123" if teacher else "Learner123"))
    return c


def post(c,url,**fields):
    with c.session_transaction() as s:
        fields["_csrf_token"]=s["_csrf_token"]
    return c.post(url,data=fields)


def test_review_flow(tmp_path):
    app=make_app(tmp_path)
    student=login(app)
    teacher=login(app,True)
    student.get("/quiz/1")
    assert post(student,"/quiz/1/focus").status_code==204
    assert post(student,"/quiz/1/autosave",a1="4").json["ok"]
    assert b'checked' in student.get("/quiz/1").data
    post(student,"/quiz/1/submit",a1="3")
    assert b"Request regrade" in student.get("/workspace").data
    assert post(student,"/review/1",message="please review").status_code==302
    assert b"please review" in teacher.get("/workspace").data
    assert post(teacher,"/review/1",points=3,message="bad").status_code==400
    assert post(teacher,"/review/1",points=1.5,message="partial").status_code==302
    page=student.get("/workspace").data
    assert b"partial" in page and b"1.5 / 2" in page and b"Appeal resolved" in page
    assert post(student,"/quiz/1/autosave",a1="4").status_code==409


def test_manual_release_and_expiry(tmp_path):
    app=make_app(tmp_path)
    c=login(app)
    t=login(app,True)
    c.get("/quiz/1")
    post(c,"/quiz/1/autosave",a1="4")
    with app.app_context():
        db=get_db()
        db.execute("UPDATE quizzes SET feedback_policy='manual'")
        db.execute("UPDATE attempts SET started_at='2000-01-01'")
        db.commit()
    post(c,"/quiz/1/submit",a1="3")
    assert b"Waiting for release" in c.get("/workspace").data
    assert post(c,"/review/1",message="early").status_code==403
    t.get("/dashboard")
    post(t,"/quiz/1/release-feedback")
    assert b"2.0 / 2" in c.get("/workspace").data


def test_invalid_session(tmp_path):
    c=login(make_app(tmp_path))
    with c.session_transaction() as s:
        s["jwt"]="invalid"
    assert c.get("/dashboard").status_code==401


def test_lifecycle(tmp_path):
    app=make_app(tmp_path)
    c=login(app)
    t=login(app,True)
    t.get("/workspace")
    post(t,"/lifecycle/1",op="unpublish")
    assert c.get("/quiz/1").status_code==302
    post(t,"/lifecycle/1",op="publish")
    assert c.get("/quiz/1").status_code==200
    post(t,"/lifecycle/1",op="close")
    assert b"expired" in c.get("/workspace").data


def test_import_roster_random_draw(tmp_path):
    app=make_app(tmp_path)
    t=login(app,True)
    t.get("/dashboard")
    post(t,"/manage/1",op="remove",email="learner@test.com")
    assert b"0 enrolled" in t.get("/workspace").data
    post(t,"/manage/1",op="add",email="learner@test.com")
    assert b"1 enrolled" in t.get("/workspace").data
    with open("src/app/static/sample.csv","rb") as source:
        post(t,"/manage/1",op="import",file=(source,"example.csv"))
    assert b"Imported 2 questions" in t.get("/workspace").data
    post(t,"/quiz/new",course="1",title="Random",duration="10",start="2025-01-01",
         end="2030-01-01",draw="1",topic="Math",difficulty="medium",published="on")
    with app.app_context():
        assert get_db().execute("SELECT question_id FROM quiz_questions WHERE quiz_id=2").fetchone()[0]==3
    assert login(app).get("/quiz/2").status_code==200


def test_email_queue(tmp_path,monkeypatch):
    from unittest.mock import MagicMock
    from app.services.events import dispatch
    app=make_app(tmp_path)
    mock=MagicMock()
    monkeypatch.setattr("smtplib.SMTP",mock)
    monkeypatch.setenv("SMTP_HOST","mail.example.test")
    monkeypatch.setenv("SMTP_FROM","sender@example.test")
    c=login(app)
    c.get("/dashboard")
    with app.app_context():
        dispatch(get_db())
        dispatch(get_db())
        mock.return_value.__enter__.return_value.send_message.assert_called_once()
