"""Local demo launcher. Uses a dedicated, persistent SQLite file."""
import os
import secrets
import subprocess
import sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
env = Path(".env")
if not env.exists():
    env.write_text(Path(".env.example").read_text().replace("SECRET_KEY=", "SECRET_KEY="+secrets.token_hex(32)))
if "--docker" in sys.argv:
    subprocess.run(["docker","compose","up","--build"], check=True)
else:
    for line in env.read_text().splitlines():
        if line and not line.startswith("#") and "=" in line:
            key,value=line.split("=",1)
            os.environ.setdefault(key,value)
    os.environ.setdefault("DATABASE_PATH",str(Path("instance/demo.db").resolve()))
    print("QuizzoGrade demo at http://127.0.0.1:5000")
    if not Path(os.environ["DATABASE_PATH"]).exists():
        subprocess.run([sys.executable,"src/seed_demo.py"],check=True)
    sys.path.insert(0,str(Path("src").resolve()))
    from run import app
    app.run(port=5000)
