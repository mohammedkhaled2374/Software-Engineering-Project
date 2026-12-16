# QuizzoGrade — Phase 4 Implementation Report (Draft)
**CSAI 203 Software Engineering | Zewail City of Science, Technology and Innovation**

> Draft based on the provided Phase 2/3 project materials and starter source package. Replace with actual implementation details, screenshots, real GitHub branches/commits/PRs, and executed test results before submitting.

## 1. Introduction
QuizzoGrade is a web-based academic assessment platform for course management, question authoring, timed quizzes, student submissions, and automated grading.

## 2. Architecture and MVC
The implementation is a monolithic three-tier web app: browser presentation, Flask application logic, and SQLite persistence. HTML templates are Views, route handlers are Controllers, and database schema/data plus grading helper represent Model/service logic. The starter routes currently reside in `app.py`; splitting them into controller modules is recommended for clearer MVC.

## 3. Implemented baseline
- Login with hashed passwords and instructor/student role checks
- Instructor course creation and join-code enrollment
- Question bank creation with type/topic/difficulty/choices/answer/points
- Quiz assembly, duration, availability fields and publication flag
- Student quiz page and final submission
- Basic exact-answer grading and stored score
- Duplicate submitted attempt prevention
- Relational database schema

## 4. SRS traceability (starter status)
| FR | Requirement | Status in starter |
|---|---|---|
| 01 | Authentication/RBAC | Partial: login, hash, roles |
| 02 | Course creation/enrollment | Basic |
| 03 | Question bank | Create only; edit/archive/search pending |
| 04 | Question types | Data fields present; specialized UI/grading partial |
| 05 | Quiz builder | Basic question selection |
| 06 | Timed quiz | Client countdown only; server enforcement pending |
| 07 | Automated grading | Exact-match baseline |
| 08 | Submission validation | Basic submit and duplicate guard |
| 09 | Question/choice shuffling | Basic order shuffle option |
| 10 | Draft autosave | Pending |
| 11 | Student test portal | Basic |
| 12 | Feedback release | Pending |
| 13 | Manual grade adjustment | Pending |
| 14 | Regrade appeals | Schema only |
| 15 | Analytics | Pending |
| 16 | Bulk import | Pending |
| 17 | Notifications | Schema only |
| 18 | Focus event logging | Schema only |
| 19 | Student progress tracker | Pending |
| 20 | Lifecycle/availability | Fields present; enforcement pending |

## 5. Database
The schema includes users, courses, enrollments, questions, quizzes, quiz_questions, attempts, responses, notifications, focus_events, and regrade_appeals (11 tables). Verify this against the detailed Phase 3 data dictionary before finalizing.

## 6. Team contributions
Planned division: Mohamed Khaled—question bank/types/builder/grading; Youssef Alaa—auth/courses/timing/submission; Manar Mohamed—student portal/frontend/availability/integration. Replace this plan with real contribution evidence.

## 7. Testing
Execute and document valid/invalid login, role restrictions, course create, valid/invalid join code, question and quiz creation, student submission, scoring, duplicate submit, publish behavior, and availability. Add screenshots and actual pass/fail evidence. No tests are marked passed in this draft.

## 8. Limitations and future work
Implement server-side timer enforcement, proper multiple-select and short-answer grading, autosave, feedback release, manual grading, appeals, analytics, import, notifications, focus logging, progress, security hardening, full MVC separation and automated tests.

## 9. Conclusion
The package provides an initial runnable Phase 4 baseline. The final submission should accurately reflect the finished code, test evidence, and GitHub repository.
