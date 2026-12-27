# QuizzoGrade — MVC Implementation Notes

## Architecture
The project is organized as a Flask MVC-style application with a repository/service separation:

- Views: Jinja templates in `app/templates`.
- Controllers: Flask blueprints in `app/controllers`.
- Models: domain entity definitions in `app/models` and relational data structure in `database/schema.sql`.
- Repositories: SQLite access and persistence in `app/repositories`.
- Services: authentication, quiz scheduling, and grading rules in `app/services`.
- Static assets: CSS and JavaScript in `app/static`.

## Implemented request flows
1. Authentication: login controller calls AuthService, which retrieves the user through UserRepository and verifies the Werkzeug password hash.
2. Dashboard: dashboard controller loads role-filtered courses and quizzes through SQL repository queries.
3. Course creation/enrollment: course controller validates fields, inserts a course or enrollment, and handles duplicate join codes/enrollments.
4. Question authoring: question controller validates question type, choices, difficulty, points, and answer before persistence.
5. Quiz creation: quiz controller validates course ownership, duration, schedule and question membership; QuizService stores the selected question order.
6. Quiz attempt: student must be enrolled and the quiz must be published and in its availability window. First access creates one attempt record.
7. Submission: server checks the attempt state and deadline, calculates scores through GradingService, and stores responses and final result.
8. Results: a result view displays the stored score and attempt status.

## Question grading behavior
- MCQ: normalized exact text comparison.
- True/False: normalized exact text comparison.
- Short answer: normalized exact text comparison; not semantic or fuzzy grading.
- Multiple select: exact set comparison after normalization.

## Verification status
- Python source files compile successfully with `py_compile`.
- SQLite schema executes successfully and creates the 11 relational tables.
- Automated Flask tests are included in `tests/test_app.py`.
- The current build environment used to assemble this archive did not have Flask/Werkzeug installed and had no package-index network access, so the Flask test suite could not be executed here. Install `requirements.txt` locally and run `pytest -q` to verify the application in your environment.

## Remaining work before production
- Add CSRF protection and rate limiting.
- Set a strong `SECRET_KEY` through environment variables.
- Adopt an explicit timezone policy for `datetime-local` quiz schedules.
- Add account registration/password reset and admin user management if required.
- Add editing/archiving/search for questions and courses.
- Add instructor analytics, manual grading, feedback release, appeals, notifications, focus-event recording, and CSV import/export.
- Add browser/device testing and update the formal Phase 4 report with actual test evidence and screenshots.
