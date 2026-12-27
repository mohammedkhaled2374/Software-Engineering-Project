"""Run an existing installation over TLS with a matching certificate and key."""
import os
from pathlib import Path
import sys
root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/"src"))
if not os.getenv("SECRET_KEY") or not os.getenv("DATABASE_PATH"):
    raise SystemExit("Set SECRET_KEY and DATABASE_PATH for the existing installation first.")
os.environ["COOKIE_SECURE"]="1"
from run import app
app.run(host="127.0.0.1",port=8443,ssl_context=(sys.argv[1],sys.argv[2]),debug=False)
