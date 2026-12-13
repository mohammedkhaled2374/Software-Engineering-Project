# Project Phase 1 Report — Quiz & LMS Portal

## 1. Project Overview
The **Quiz & LMS Portal** is a web-based learning and assessment application designed for Computer Science and Database Systems courses (including **CSAI 202 — Database Systems** and **CSAI 201 — Data Structures & Algorithms**).

* **Architecture:** HTML/CSS/JavaScript Frontend (`GUI/`) communicating via REST API with a **Python Flask** backend (`backend/app.py`) connected to a **MySQL** relational database (`quiz_lms_portal`).
* **Database Schema:** Normalized relational tables (`users`, `courses`, `enrollments`, `quizzes`, `questions`, `question_options`, `attempts`, and `attempt_answers`) with foreign key constraints and seeded test data (35+ tuples in major tables).

---

## 2. Application Screens & Functionality

### 2.1 Sign Up & Login Screen (`Sign Up / Login`)
* **Purpose:** Allows new students to register an account and existing users to sign in with their email and password.
* **Functionality:**
  * **Sign Up Form:** Takes *Full Name*, *Email Address*, and *Password*, creates a student account in `users`, enrolls the user in courses via `enrollments`, and directs the user to log in with their credentials.
  * **Login Form:** Verifies *Email Address* and *Password* against the database, starts the user session, and opens the **Take Quiz** view.
  * **Session Bar & Logout:** Displays the active user's name, email, and role, with quick navigation to **Take Quiz** or **Logout**.

### 2.2 Take a Quiz Screen (`Take Quiz`)
* **Purpose:** Provides quiz selection, attempt tracking, question answering, and submission.
* **Functionality:**
  * **Quiz Selector & Summary:** Lets the user choose an available quiz and displays total points, passing score, number of previous attempts on that quiz, best score, and a table of past attempts.
  * **Start Attempt:** Starts a new attempt (`Attempt #N`) and displays MCQ and True/False questions along with their point values and answer choices.
  * **Submit / Cancel:** Submits selected answers to the backend for automatic grading or cancels the active attempt.

### 2.3 Quiz Result & Retake Screen (`Quiz Result`)
* **Purpose:** Shows immediate grading results, attempt history metrics, and per-question review after submitting a quiz.
* **Functionality:**
  * **Score & Attempt Cards:** Displays *Your Score*, *Percentage*, *This Attempt*, *Total Attempts*, *Best Score*, and pass/fail status against the passing score.
  * **Retake & Navigation:** Provides **Try Again** to start the next attempt immediately or **Back to Quiz Selection** to pick another quiz.
  * **Answer Review:** Lists every question with the student's chosen answer, the correct answer, and awarded points.

### 2.4 Dashboard Screen (`Dashboard`)
* **Purpose:** Summarizes key portal metrics and recent assessment activity.
* **Functionality:**
  * **KPI Cards:** Displays total *Users*, *Courses*, *Quizzes*, *Attempts*, and *Average Score*.
  * **Recent Attempts Table:** Shows recent attempts with attempt number, student name, quiz title, status, and score.

### 2.5 Courses & Quizzes Screen (`Courses & Quizzes`)
* **Purpose:** Lists available courses and quizzes with scoring rules and direct quiz launch controls.
* **Functionality:**
  * Displays quiz title, associated course code and title, total points, and passing score, with a **Take Quiz** action button for each quiz.

### 2.6 Questions & Options Screen (`Questions & Options`)
* **Purpose:** Displays the stored question bank and answer options for inspection and verification.
* **Functionality:**
  * Lists each question by quiz, ID, points, and prompt, along with its options and correct answer indicator.

### 2.7 Attempts & Grading Screen (`Attempts & Grading`)
* **Purpose:** Displays all recorded quiz attempts and scores across students and quizzes.
* **Functionality:**
  * Lists attempt number, student name, quiz title, submission timestamp, and achieved score out of max score.

### 2.8 Sidebar Refresh Control (`Refresh from MySQL`)
* **Purpose:** Reloads live data from the MySQL database through the Flask API and refreshes the active view.

---

## 3. Phase 1 Deliverables Summary
1. **GUI Softcopy:** Complete frontend files (`index.html`, `style.css`, `app.js`) integrated with the Flask backend.
2. **Database Backup & Random Data:** Populated `quiz_lms_portal` across all tables with 35+ tuples in major tables, exported as a `.sql` backup file.
3. **Application SQL Queries:** Dedicated `.sql` file containing the core queries used by the application (authentication, quiz/question retrieval, attempt submission, grading, attempt counts, and reporting).
4. **Screen & Functionality Report:** This report documenting every screen and its features (attach screenshots of each screen when exporting to PDF/DOCX if desired).