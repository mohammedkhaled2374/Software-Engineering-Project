"""Local, isolated submission benchmark. No external target or live data."""
import concurrent.futures
import http.client
import os
import secrets
import socket
import subprocess
import sys
import tempfile
import threading
import time
from datetime import datetime
import jwt

with tempfile.TemporaryDirectory() as folder:
    os.environ.update(DATABASE_PATH=os.path.join(folder,"load.db"),SECRET_KEY=secrets.token_hex(32))
    os.environ["PYTHONPATH"]=str(os.path.abspath("src"))
    sys.path.insert(0,os.environ["PYTHONPATH"])
    from app import create_app
    from app.repositories.database import get_db
    subprocess.run([sys.executable,"src/seed_demo.py"],check=True,stdout=subprocess.DEVNULL)
    app=create_app()
    cookies=[]
    with app.app_context():
        db=get_db()
        for i in range(200):
            uid=db.execute("INSERT INTO users(name,email,password_hash,role) VALUES('Fixture',?,'disabled','student')",(f"{i}@example.test",)).lastrowid
            db.execute("INSERT INTO enrollments(course_id,student_id) VALUES(1,?)",(uid,))
            db.execute("INSERT INTO attempts(student_id,quiz_id,status,started_at) VALUES(?,1,'in_progress',?)",(uid,datetime.utcnow().isoformat()))
            with app.test_client() as client:
                with client.session_transaction() as session:
                    session.update(uid=uid,role="student",_csrf_token="fixture",
                        jwt=jwt.encode(dict(sub=str(uid),role="student",exp=int(time.time())+300),app.secret_key,algorithm="HS256"))
                cookies.append(client.get_cookie("session").value)
        db.commit()
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        port=sock.getsockname()[1]
    server=subprocess.Popen([sys.executable,"-m","gunicorn","--threads","8","--bind",f"127.0.0.1:{port}","run:app"])
    barrier=threading.Barrier(200,timeout=25)
    def submit(cookie):
        conn=http.client.HTTPConnection("127.0.0.1",port,timeout=15)
        barrier.wait()
        start=time.perf_counter()
        conn.request("POST","/quiz/1/submit","_csrf_token=fixture&a1=Hyper+Text+Markup+Language",
            {"Cookie":"session="+cookie,"Content-Type":"application/x-www-form-urlencoded"})
        res=conn.getresponse()
        res.read()
        conn.close()
        assert res.status==302 and res.getheader("Location")=="/quiz/1/result"
        return (time.perf_counter()-start)*1000
    try:
        time.sleep(2)
        if "--jmeter" in sys.argv:
            import csv
            from pathlib import Path
            fixtures = Path(folder)/"sessions.csv"
            fixtures.write_text("\n".join(cookies)+"\n")
            log = Path(folder)/"run.csv"
            subprocess.run(["jmeter","-n","-t","tests/submissions.jmx","-l",str(log),
                "-j",str(Path(folder)/"run.log"),f"-Jlocalport={port}",f"-Jfixtures={fixtures}"],check=True)
            with log.open() as handle:
                rows=list(csv.DictReader(handle))
            assert len(rows)==200 and all(r["responseCode"]=="302" for r in rows)
            times=sorted(int(r["elapsed"]) for r in rows)
            Path("jmeter-results.csv").write_bytes(log.read_bytes())
        else:
            with concurrent.futures.ThreadPoolExecutor(200) as pool:
                times=sorted(pool.map(submit,cookies))
        with app.app_context():
            count=get_db().execute("SELECT COUNT(*) FROM attempts WHERE status='submitted' AND score=1").fetchone()[0]
            print(f"Correct submissions {count}/200, p95 {times[189]:.1f} ms, maximum {times[-1]:.1f} ms")
            assert count==200 and times[189]<1500
    finally:
        server.terminate()
        server.wait()
