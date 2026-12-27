import os
import smtplib
from email.message import EmailMessage
from datetime import datetime


def notify(db, event, uid, message):
    if db.execute("SELECT 1 FROM deliveries WHERE event=?", (event,)).fetchone():
        return
    cur = db.execute("INSERT INTO notifications(user_id,message) VALUES(?,?)",(uid,message))
    db.execute("INSERT INTO deliveries(event,notification_id) VALUES(?,?)",(event,cur.lastrowid))


def visible(q):
    return (q["feedback_policy"] == "immediate" or
            (q["feedback_policy"] == "manual" and q["feedback_released"]) or
            (q["feedback_policy"] == "after_close" and datetime.utcnow() >= datetime.fromisoformat(q["availability_end"])))


def dispatch(db):
    if not os.getenv("SMTP_HOST"):
        return
    rows = db.execute("""SELECT event,email,message FROM deliveries d JOIN notifications n
        ON n.id=d.notification_id JOIN users u ON n.user_id=u.id WHERE sent=0""").fetchall()
    if not rows:
        return
    with smtplib.SMTP(os.environ["SMTP_HOST"], int(os.getenv("SMTP_PORT","587")),timeout=10) as server:
        if os.getenv("SMTP_TLS","1")=="1":
            import ssl
            server.starttls(context=ssl.create_default_context())
        if os.getenv("SMTP_USER"):
            server.login(os.environ["SMTP_USER"],os.environ["SMTP_PASSWORD"])
        for row in rows:
            mail = EmailMessage()
            mail["Subject"] = "QuizzoGrade update"
            mail["From"], mail["To"] = os.environ["SMTP_FROM"], row["email"]
            mail.set_content(row["message"])
            server.send_message(mail)
            db.execute("UPDATE deliveries SET sent=1 WHERE event=?", (row["event"],))
            db.commit()
