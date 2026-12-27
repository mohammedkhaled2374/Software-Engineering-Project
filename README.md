# QuizzoGrade | CSAI 203 · Team 11

Mohamed Khaled (202506853), Youssef Alaa (202506246), Manar Mohamed (202510611).

Flask MVC course quizzes with timed attempts, grading, review and analytics.
Start here for Phase 5. Phase 4 reports and the original Arabic notes are historical.

## Run from the extracted root
Install Python 3.12. For a local demo run the following in a terminal.

    python -m venv .venv
    .venv\Scripts\activate
    python -m pip install -r requirements.txt
    python start.py

On Linux/macOS activate with `source .venv/bin/activate`. Open http://127.0.0.1:5000.
For Docker Desktop with Compose v2, run `python start.py --docker` and open
http://127.0.0.1:8000. This option only needs Python's standard library on the host.
Both launchers generate .env on first use. Stop with Ctrl+C. Local and Docker
demos use separate storage. Never put demo credentials on a public server.

| Account | Password |
|---|---|
| instructor@quizzo.test | Instructor123 |
| student@quizzo.test | Student123 |
| student2@quizzo.test | Student123 |

Use separate browsers or private windows. Open Intro Quiz, select Hyper Text Markup Language,
wait 16 seconds and reload. Submit once for 1/1. Open My progress, expand the question,
request review and switch to Review centre as instructor. Expand the item, set 0.5 and
write a reason. Refresh My progress for 0.5/1 and the decision. Attempts persist, so use
the second student or create a fresh quiz to repeat. All schedules use UTC.

## Verification

- `python -m pytest -q` runs 24 checks on disposable fixtures. The older test helper now follows redirects for CSRF and explicitly sets immediate release for the score assertion.
- `docker compose ps` should show healthy web and running events. Run `docker compose exec web python -m pytest -q`.
- Linux with Gunicorn supports `python load_check.py` for the 200-client burst. Add `--jmeter` with Java and JMeter 5.6.3 on PATH for a 60-second ramp. This writes jmeter-results.csv locally. Both use a temporary SQLite database, pre-authenticated fixtures and an isolated localhost server.
- The GitHub workflow tests pushes and pull requests, builds the image and checks the login page. Check the green run on your own commit before submitting.

## Reference

[Final report](FinalReport.pdf) · [SRS](docs/CSAI203_SRS_Team11_202506853.pdf) · [Design](docs/CSAI203_Design_Team11_202506853.pdf) · [Measurements](docs/evidence/) · [Deployment](deployment/README.md) · [Arabic walkthrough](docs/AR.md)

Source lives in src/app. The registered quiz controller is quiz_controller.py.
auto_save.py is a preserved Phase 4 file and is not registered separately.
Use src/database/schema.sql and src/seed_demo.py to inspect the schema and fixtures.
Treat existing questions used in live assessments as immutable. Create a new question
for a changed key or weight because the original data model references the bank by ID.
