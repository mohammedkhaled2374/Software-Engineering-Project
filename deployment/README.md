# Deployment and operations

The Compose demo binds only to localhost. It creates a dedicated named volume, seeds
it once, and runs Gunicorn plus a separate event worker. To start without the
launcher, copy .env.example to .env, set a private random SECRET_KEY and run
docker compose up --build. Stop with docker compose down. Keep the volume.

For an existing database, back it up first. Set DATABASE_PATH to the absolute path
of the copy and SECRET_KEY to a unique long random value before running src/run.py.
The factory creates missing tables and upgrades old password hashes upon successful login.
No old attempts or account hashes are distributed. Local demo uses instance/demo.db.

To test HTTPS locally with an existing certificate and private key, set both variables
above and run python deployment/https.py cert.pem key.pem. Visit https://localhost:8443
with a certificate valid for localhost trusted by your machine. Use a trusted TLS
terminator and COOKIE_SECURE=1 for deployment. Keep backend ports private, replace
demo users, and do not expose the Flask development server.

Customize APPEAL_DAYS (default 7). The window starts at grade notification creation.
Set SMTP_HOST, SMTP_PORT, SMTP_FROM and optionally SMTP_USER and SMTP_PASSWORD in
.env before Compose startup. STARTTLS is on by default. Configure real recipient
addresses on a staging system. The Compose worker checks every 15 seconds. Without
SMTP, notices stay in the application and the queue. Use a clean demo database when
switching to a real mail provider to avoid sending queued test notices.
Local mode refreshes events on page visits. For scheduled processing outside Compose,
run python -m flask --app src/run.py workspace tick with the same database and
environment variables, using a scheduler.

CI verifies the application but does not deploy externally. The GitHub audit, final
main-branch archive, live presentation and instructor-required security evidence
must be completed by the team. Never commit .env, keys or a live database.
