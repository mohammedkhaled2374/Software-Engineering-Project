# QuizzoGrade — Phase 4 Core Functionality Implementation Report

**Course:** CSAI 203 — Introduction to Software Engineering  
**Project:** QuizzoGrade — Online Quiz & Auto-Grading System  
**Deliverable:** Phase 4 — Core Functionality Implementation

## 1. Phase 4 scope

The course brief requires a runnable prototype, at least 10 functional requirements implemented from the Phase 2 SRS, a visible MVC code structure, a requirements-to-implementation report, individual Git branches and commits, pull requests, merged work on `main`/`master`, and a ZIP matching the final GitHub branch.

This report distinguishes implemented behavior from partial and pending work. Do not present a partial item as completed during the evaluation.

## 2. Technology stack actually present in this archive

- Python 3
- Flask
- Jinja2 templates
- HTML, CSS, JavaScript
- SQLite (the supplied schema and repository layer use SQLite)
- pytest test suite

**Important alignment note:** The Phase 3 design listed PostgreSQL/MySQL as alternatives. This submitted code uses SQLite. Either update the design/implementation documentation to justify SQLite for the prototype, or migrate the implementation and schema to the database selected by the team. Do not claim MySQL is used by this archive.

## 3. Architecture and project structure

The application uses Flask Blueprints as controllers, Jinja templates as views, domain entities and a relational schema as the model/data representation, and separate service and repository modules.

```text
QuizzoGrade_MVC/
├── app/
│   ├── controllers/       # Flask Blueprints and access decorators
│   ├── models/            # Domain entities
│   ├── repositories/      # SQLite connection and query access
│   ├── services/          # Authentication, quiz and grading logic
│   ├── templates/         # Jinja2 views
│   └── static/            # CSS and JavaScript
├── database/schema.sql
├── tests/test_app.py
├── config.py
├── run.py
├── seed_demo.py
└── PHASE4_IMPLEMENTATION_REPORT.md
```

Request flow: Browser/View → Controller Blueprint → Service/Repository → SQLite → Controller → View.

The application factory `create_app(test_config=None)` supports test-specific configuration. A repository layer exists for user and course data, but **not every SQL statement in the current codebase has been moved behind repositories**. The repository pattern is therefore partial, not project-wide.

## 4. Requirements traceability

Statuses below describe the code in this archive, not the intended design.

| SRS requirement | Status in this archive | Implementation evidence / remaining gap |
|---|---|---|
| FR-01 Authentication and RBAC | **Implemented (prototype scope)** | Login/logout, password hashing, session role checks and protected routes. Registration, password reset and account administration are not included. |
| FR-02 Course creation and enrollment | **Implemented (prototype scope)** | Instructor creates a course with a unique join code; student joins; duplicate enrollment is constrained. Course editing and roster removal are not included. |
| FR-03 Question bank repository | **Partial** | Instructor can add questions with topic and difficulty. Search, edit and archive workflows are not exposed in the UI. |
| FR-04 Question types | **Implemented (prototype scope)** | MCQ, multiple-select, True/False and short-answer creation and answer forms. |
| FR-05 Quiz builder | **Implemented (prototype scope)** | Instructor selects questions, configures duration and availability, and publishes a quiz. Rule-based random selection is not implemented. |
| FR-06 Timed quiz engine | **Implemented (prototype scope)** | Server records attempt start time and validates the deadline at submission; browser displays a countdown. |
| FR-07 Automated grading | **Implemented (prototype scope)** | Exact normalized grading for objective and short-answer types; multiple-select requires an exact set match. Regex/fuzzy grading is not implemented. |
| FR-08 Submission validation/finalization | **Implemented (prototype scope)** | Checks enrollment and active attempt, saves responses, calculates score and prevents a second finalization. |
| FR-09 Question/choice shuffling | **Partial** | Quiz question order can be randomized during quiz creation. Per-student choice shuffling and persisted per-attempt shuffle maps are not implemented. |
| FR-10 Draft autosave | **Not implemented** | The current quiz form submits answers at finalization only. No 15-second local/server draft autosave is present. |
| FR-11 Student test-taking portal | **Partial** | Student can answer and submit questions. Question drawer/navigation, flagging, progress indicators and a dedicated confirmation dialog are not implemented. |
| FR-12–FR-20 | **Not implemented in this archive** | Grading policy/release controls, manual overrides, appeals, analytics, imports, notifications and focus-event workflows are not delivered as complete user-facing features. |

### Minimum Phase 4 requirement warning

The code provides a working vertical slice for the core quiz workflow, but the traceability review above does **not establish 10 fully completed SRS functional requirements**. FR-03, FR-09 and FR-11 are partial, and FR-10 is absent. The team must implement and verify at least 10 complete requirements before claiming the Phase 4 minimum has been met. The number of requirements must be counted using the team's official SRS wording and demonstrable behavior.

## 5. Security and reliability measures

- Passwords are stored as Werkzeug password hashes.
- Role-based route decorators protect instructor/student actions.
- SQLite foreign-key enforcement is enabled.
- Server-side quiz deadline checks are authoritative; JavaScript is only the visible countdown.
- CSRF tokens are added to POST forms and validated before state-changing requests.
- Session cookies use HttpOnly and SameSite=Lax settings.

Before any public deployment, configure a strong random `SECRET_KEY`, enable HTTPS and secure cookies, add login rate limiting, review authorization for every route, and define a timezone policy. The fallback development secret is not suitable for production.

## 6. Running the prototype on Windows

From the `QuizzoGrade_MVC` directory:

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python seed_demo.py
python run.py
```

Open `http://127.0.0.1:5000/`.

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Demo accounts:

- Instructor: `instructor@quizzo.test` / `Instructor123`
- Student: `student@quizzo.test` / `Student123`
- Course join code: `QZ2026`

These credentials are for local demonstration only. Do not use them in a deployed system.

## 7. Testing and verification

Run:

```powershell
pytest -q
```

The included tests cover login/role protection and a student quiz attempt/submission flow. Add tests for invalid credentials, CSRF rejection, unauthorized course access, quiz windows, expired attempts, duplicate submissions, every question type, and grading edge cases before final evaluation.

**Verification limitation:** This archive was reviewed and modified, but the Flask test suite was not executed in the assembly environment because Flask was not installed and package installation was unavailable there. The team must run the commands above on its development machine and record the actual test output. Do not state that all tests passed unless they have been run successfully.

## 8. GitHub collaboration evidence checklist

Complete this section with real repository evidence before submission:

- [ ] Repository shared with the assigned TA.
- [ ] Every member has an individual retained feature branch.
- [ ] Each member has regular, descriptive commits.
- [ ] Each member opened a pull request with a clear summary.
- [ ] All required PRs were reviewed and merged into `main`/`master`.
- [ ] Branches were retained after merge.
- [ ] Submitted ZIP matches the exact final `main`/`master` commit.
- [ ] Add PR links, branch names, commit hashes and screenshots to the final evidence appendix.

## 9. Work remaining

1. Complete at least three more full SRS requirements (prioritize FR-10 autosave, FR-09 per-attempt question/option shuffle, and FR-03 search/edit/archive or another complete requirement).
2. Complete and test all route-level authorization checks.
3. Add question bank management and student quiz navigation/flagging.
4. Add remaining Phase 5 features only when required by the final SRS scope.
5. Run tests locally and capture real screenshots/test output.
6. Reconcile the Phase 3 ER diagram and data dictionary with the actual SQLite schema or migrate the code to the database chosen in the final design.

## 10. Conclusion

This archive provides a runnable Flask MVC-style prototype for authentication, course enrollment, question authoring, quiz creation, timed attempts, submission and automatic grading. It is a foundation for Phase 4, but the traceability table intentionally identifies incomplete requirements. The team must close those gaps and provide GitHub collaboration and test evidence before declaring the Phase 4 deliverable complete.
