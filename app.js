const API_BASE = "http://127.0.0.1:5000/api";
const SESSION_KEY = "csai202_flask_session_v1";

const state = {
  activeTab: "auth",
  currentUser: null,
  selectedQuizId: 1,
  activeQuizSession: null,
  lastResult: null,
  dashboard: { stats: null, recentAttempts: [] },
  users: [],
  quizzes: [],
  questions: [],
  options: [],
  questionsBank: { questions: [], options: [] },
  attempts: [],
  errorMessage: "",
  successMessage: ""
};

function restoreUserSession() {
  try {
    const raw = localStorage.getItem(SESSION_KEY);
    if (raw) {
      state.currentUser = JSON.parse(raw);
    }
  } catch (_) {}
}

function persistUserSession(user) {
  state.currentUser = user || null;
  if (user) {
    localStorage.setItem(SESSION_KEY, JSON.stringify(user));
  } else {
    localStorage.removeItem(SESSION_KEY);
  }
}

function escapeHtml(value) {
  return String(value ?? "")
    .replace(/&/g, "&")
    .replace(/</g, "<")
    .replace(/>/g, ">")
    .replace(/"/g, "")
    .replace(/'/g, "'");
}

async function apiRequest(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.error || `Request failed (${res.status})`);
  }
  return data;
}

function getMainContainer() {
  return document.querySelector("#content") || document.body;
}

function setStatusBadge(text) {
  const el = document.querySelector(".status-badge");
  if (el) el.textContent = text;
}

function renderAuthBar() {
  const container = getMainContainer();
  let bar = document.querySelector("#auth-session-bar");
  if (!bar) {
    bar = document.createElement("div");
    bar.id = "auth-session-bar";
    container.prepend(bar);
  }

  bar.style.cssText =
    "display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;padding:12px 16px;margin-bottom:18px;border:1px solid #cbd5e1;border-radius:10px;background:#f8fafc;";

  if (state.currentUser) {
    bar.innerHTML = `
      <div>
        <strong>Logged in:</strong> ${escapeHtml(state.currentUser.fullName)}
        <span style="color:#64748b;">(${escapeHtml(state.currentUser.email)} • ${escapeHtml(state.currentUser.role)})</span>
      </div>
      <div style="display:flex;gap:8px;">
        <button id="bar-quiz-btn" type="button" style="padding:7px 12px;cursor:pointer;border-radius:6px;border:none;background:#2563eb;color:#fff;">Take Quiz</button>
        <button id="bar-logout-btn" type="button" style="padding:7px 12px;cursor:pointer;border-radius:6px;border:1px solid #cbd5e1;background:#fff;">Logout</button>
      </div>
    `;
  } else {
    bar.innerHTML = `
      <div>
        <strong>MySQL + Flask Portal:</strong> Sign up first, then log in with your email and password.
      </div>
      <div>
        <button id="bar-auth-btn" type="button" style="padding:7px 12px;cursor:pointer;border-radius:6px;border:none;background:#2563eb;color:#fff;">Sign Up / Login</button>
      </div>
    `;
  }

  bar.querySelector("#bar-logout-btn")?.addEventListener("click", () => {
    persistUserSession(null);
    state.activeQuizSession = null;
    state.lastResult = null;
    state.activeTab = "auth";
    state.errorMessage = "";
    state.successMessage = "";
    render();
  });

  bar.querySelector("#bar-auth-btn")?.addEventListener("click", () => {
    state.activeTab = "auth";
    render();
  });

  bar.querySelector("#bar-quiz-btn")?.addEventListener("click", async () => {
    state.activeTab = "quiz";
    await loadQuizData(state.selectedQuizId);
    render();
  });
}

async function loadTabData(tab) {
  state.errorMessage = "";
  if (tab === "dashboard") {
    state.dashboard = await apiRequest("/dashboard");
  } else if (tab === "users") {
    const res = await apiRequest("/users");
    state.users = res.users || [];
  } else if (tab === "courses") {
    const res = await apiRequest("/quizzes");
    state.quizzes = res.quizzes || [];
  } else if (tab === "questions") {
    state.questionsBank = await apiRequest("/questions-bank");
  } else if (tab === "attempts") {
    const res = await apiRequest("/attempts");
    state.attempts = res.attempts || [];
  } else if (tab === "quiz") {
    await loadQuizData(state.selectedQuizId);
  }
}

async function loadQuizData(quizId) {
  const [quizzesRes, qRes, attemptsRes] = await Promise.all([
    apiRequest("/quizzes"),
    apiRequest(`/quizzes/${quizId}/questions`),
    state.currentUser
      ? apiRequest(`/attempts?userId=${state.currentUser.userId}&quizId=${quizId}`)
      : Promise.resolve({ attempts: [] })
  ]);
  state.quizzes = quizzesRes.quizzes || [];
  if (state.quizzes.length > 0 && !state.quizzes.some((q) => Number(q.quizId) === Number(quizId))) {
    quizId = state.quizzes[0].quizId;
    state.selectedQuizId = quizId;
  }
  state.questions = qRes.questions || [];
  state.options = qRes.options || [];
  state.attempts = attemptsRes.attempts || [];
}

function renderAuthView(container) {
  container.innerHTML = `
    <div class="page-header">
      <div>
        <h1>Sign Up & Login</h1>
        <p>Saved directly in MySQL via Python Flask</p>
      </div>
      <span class="status-badge">Auth</span>
    </div>

    ${
      state.errorMessage
        ? `<div style="padding:12px 16px;margin-bottom:16px;border-radius:8px;background:#fef2f2;border:1px solid #fecaca;color:#991b1b;">${escapeHtml(state.errorMessage)}</div>`
        : ""
    }
    ${
      state.successMessage
        ? `<div style="padding:12px 16px;margin-bottom:16px;border-radius:8px;background:#f0fdf4;border:1px solid #bbf7d0;color:#166534;">${escapeHtml(state.successMessage)}</div>`
        : ""
    }

    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:20px;">
      <div class="card">
        <h2 style="margin-top:0;font-size:18px;">1. Sign Up</h2>
        <form id="signup-form" style="display:flex;flex-direction:column;gap:12px;">
          <input name="fullName" type="text" placeholder="Full Name" required style="padding:10px;border:1px solid #cbd5e1;border-radius:6px;" />
          <input name="email" type="email" placeholder="Email Address" required style="padding:10px;border:1px solid #cbd5e1;border-radius:6px;" />
          <input name="password" type="password" placeholder="Create Password" required style="padding:10px;border:1px solid #cbd5e1;border-radius:6px;" />
          <button type="submit" style="padding:10px 14px;cursor:pointer;border-radius:6px;border:none;background:#0f172a;color:#fff;font-weight:600;">Create Account (Go to Login)</button>
        </form>
      </div>

      <div class="card">
        <h2 style="margin-top:0;font-size:18px;">2. Login</h2>
        <form id="login-form" style="display:flex;flex-direction:column;gap:12px;">
          <input id="login-email-input" name="email" type="email" placeholder="Email Address" required style="padding:10px;border:1px solid #cbd5e1;border-radius:6px;" />
          <input id="login-password-input" name="password" type="password" placeholder="Password" required style="padding:10px;border:1px solid #cbd5e1;border-radius:6px;" />
          <button type="submit" style="padding:10px 14px;cursor:pointer;border-radius:6px;border:none;background:#2563eb;color:#fff;font-weight:600;">Login</button>
        </form>
      </div>
    </div>
  `;

  container.querySelector("#signup-form")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    state.errorMessage = "";
    state.successMessage = "";
    const fd = new FormData(e.target);
    const email = String(fd.get("email") || "").trim();
    try {
      await apiRequest("/auth/signup", {
        method: "POST",
        body: JSON.stringify({
          fullName: String(fd.get("fullName") || "").trim(),
          email,
          password: String(fd.get("password") || "")
        })
      });
      persistUserSession(null);
      state.activeTab = "auth";
      state.successMessage = `Account created for ${email}. Now enter your email and password in Login.`;
      render();
      const loginEmail = container.querySelector("#login-email-input");
      if (loginEmail) loginEmail.value = email;
    } catch (err) {
      state.errorMessage = err.message;
      render();
    }
  });

  container.querySelector("#login-form")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    state.errorMessage = "";
    state.successMessage = "";
    const fd = new FormData(e.target);
    try {
      const res = await apiRequest("/auth/login", {
        method: "POST",
        body: JSON.stringify({
          email: String(fd.get("email") || "").trim(),
          password: String(fd.get("password") || "")
        })
      });
      persistUserSession(res.user);
      state.activeTab = "quiz";
      await loadQuizData(state.selectedQuizId);
      render();
    } catch (err) {
      state.errorMessage = err.message;
      render();
    }
  });
}

function renderQuizPlayer(container) {
  if (!state.currentUser) {
    state.errorMessage = "Please sign up or log in first to take the quiz.";
    renderAuthView(container);
    return;
  }

  const selectedQuiz =
    state.quizzes.find((q) => Number(q.quizId) === Number(state.selectedQuizId)) || state.quizzes[0];

  if (!selectedQuiz) {
    container.innerHTML = `<div class="card"><p>No quizzes found in database.</p></div>`;
    return;
  }

  const bestScore =
    state.attempts.length > 0 ? Math.max(...state.attempts.map((a) => Number(a.score) || 0)) : 0;

  if (state.lastResult && Number(state.lastResult.quizId) === Number(selectedQuiz.quizId)) {
    const res = state.lastResult;
    container.innerHTML = `
      <div class="page-header">
        <div>
          <h1>Quiz Result</h1>
          <p>${escapeHtml(res.quizTitle)}</p>
        </div>
        <span class="status-badge">${res.passed ? "Passed" : "Needs Practice"}</span>
      </div>

      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:14px;margin-bottom:20px;">
        <div class="card"><div style="font-size:13px;color:#64748b;">Your Score</div><div style="font-size:24px;font-weight:700;">${res.score} / ${res.maxScore}</div></div>
        <div class="card"><div style="font-size:13px;color:#64748b;">Percentage</div><div style="font-size:24px;font-weight:700;">${res.percentage}%</div></div>
        <div class="card"><div style="font-size:13px;color:#64748b;">This Attempt</div><div style="font-size:24px;font-weight:700;">#${res.attemptNumber}</div></div>
        <div class="card"><div style="font-size:13px;color:#64748b;">Total Attempts</div><div style="font-size:24px;font-weight:700;">${res.totalAttemptsForQuiz}</div></div>
        <div class="card"><div style="font-size:13px;color:#64748b;">Best Score</div><div style="font-size:24px;font-weight:700;">${res.bestScore} / ${res.maxScore}</div></div>
      </div>

      <div class="card" style="margin-bottom:20px;">
        <p style="margin:0 0 12px;">Status: <strong>${res.passed ? "Passed" : "Not Passed"}</strong> (Passing score: ${res.passingScore})</p>
        <div style="display:flex;gap:10px;flex-wrap:wrap;">
          <button id="retake-btn" type="button" style="padding:10px 16px;cursor:pointer;border-radius:6px;border:none;background:#2563eb;color:#fff;font-weight:600;">
            Try Again (Attempt #${res.totalAttemptsForQuiz + 1})
          </button>
          <button id="back-lobby-btn" type="button" style="padding:10px 16px;cursor:pointer;border-radius:6px;border:1px solid #cbd5e1;background:#fff;">
            Back to Quiz Selection
          </button>
        </div>
      </div>

      <div class="card">
        <h2 style="margin-top:0;font-size:18px;">Answer Review</h2>
        ${res.breakdown
          .map(
            (item, i) => `
          <div style="padding:10px 0;border-bottom:1px solid #e2e8f0;">
            <div><strong>Q${i + 1}:</strong> ${escapeHtml(item.prompt)}</div>
            <div style="margin-top:4px;font-size:14px;">
              Your answer: <strong>${escapeHtml(item.yourAnswer)}</strong> •
              Correct: <strong>${escapeHtml(item.correctAnswer)}</strong> •
              Points: <strong>${item.awardedPoints}/${item.maxPoints}</strong>
            </div>
          </div>`
          )
          .join("")}
      </div>
    `;

    container.querySelector("#retake-btn")?.addEventListener("click", () => {
      state.lastResult = null;
      state.activeQuizSession = {
        quizId: selectedQuiz.quizId,
        attemptNumber: state.attempts.length + 1,
        startedAt: new Date().toISOString().slice(0, 19).replace("T", " "),
        answers: {}
      };
      render();
    });

    container.querySelector("#back-lobby-btn")?.addEventListener("click", async () => {
      state.lastResult = null;
      await loadQuizData(selectedQuiz.quizId);
      render();
    });
    return;
  }

  if (state.activeQuizSession && Number(state.activeQuizSession.quizId) === Number(selectedQuiz.quizId)) {
    const session = state.activeQuizSession;
    container.innerHTML = `
      <div class="page-header">
        <div>
          <h1>${escapeHtml(selectedQuiz.title)}</h1>
          <p>Student: <strong>${escapeHtml(state.currentUser.fullName)}</strong> • Attempt <strong>#${session.attemptNumber}</strong></p>
        </div>
        <span class="status-badge">In Progress</span>
      </div>

      <form id="quiz-submit-form">
        ${state.questions
          .map((q, idx) => {
            const qOpts = state.options.filter((o) => Number(o.questionId) === Number(q.questionId));
            const chosen = Number(session.answers[q.questionId]) || null;
            return `
              <div class="card" style="margin-bottom:14px;">
                <div style="font-weight:700;margin-bottom:10px;">Question ${idx + 1} (${q.points} pts): ${escapeHtml(q.prompt)}</div>
                ${qOpts
                  .map(
                    (opt) => `
                  <label style="display:flex;align-items:center;gap:8px;padding:6px 8px;cursor:pointer;">
                    <input type="radio" name="q_${q.questionId}" value="${opt.optionId}" ${
                      chosen === Number(opt.optionId) ? "checked" : ""
                    } />
                    <span>${escapeHtml(opt.optionText)}</span>
                  </label>`
                  )
                  .join("")}
              </div>`;
          })
          .join("")}

        <div style="display:flex;gap:10px;margin-top:16px;">
          <button type="submit" style="padding:11px 18px;cursor:pointer;border-radius:6px;border:none;background:#16a34a;color:#fff;font-weight:600;">
            Submit Quiz & See Score
          </button>
          <button id="cancel-quiz-btn" type="button" style="padding:11px 16px;cursor:pointer;border-radius:6px;border:1px solid #cbd5e1;background:#fff;">
            Cancel
          </button>
        </div>
      </form>
    `;

    container.querySelectorAll("input[type='radio']").forEach((radio) => {
      radio.addEventListener("change", (ev) => {
        const qId = Number(ev.target.name.replace("q_", ""));
        state.activeQuizSession.answers[qId] = Number(ev.target.value);
      });
    });

    container.querySelector("#cancel-quiz-btn")?.addEventListener("click", () => {
      state.activeQuizSession = null;
      render();
    });

    container.querySelector("#quiz-submit-form")?.addEventListener("submit", async (ev) => {
      ev.preventDefault();
      try {
        const res = await apiRequest("/attempts/submit", {
          method: "POST",
          body: JSON.stringify({
            userId: state.currentUser.userId,
            quizId: selectedQuiz.quizId,
            startedAt: session.startedAt,
            answers: session.answers
          })
        });
        state.activeQuizSession = null;
        state.lastResult = res.result;
        await loadQuizData(selectedQuiz.quizId);
        render();
      } catch (err) {
        state.errorMessage = err.message;
        render();
      }
    });
    return;
  }

  container.innerHTML = `
    <div class="page-header">
      <div>
        <h1>Take a Quiz</h1>
        <p>Select a quiz to start, check your attempt history, or retake</p>
      </div>
      <span class="status-badge">Ready</span>
    </div>

    <div class="card" style="margin-bottom:20px;">
      <div style="display:flex;flex-wrap:wrap;gap:12px;align-items:center;">
        <select id="quiz-select" style="padding:10px;border:1px solid #cbd5e1;border-radius:6px;min-width:260px;">
          ${state.quizzes
            .map(
              (q) =>
                `<option value="${q.quizId}" ${
                  Number(q.quizId) === Number(selectedQuiz.quizId) ? "selected" : ""
                }>${escapeHtml(q.title)} (${escapeHtml(q.courseCode)})</option>`
            )
            .join("")}
        </select>
        <button id="start-quiz-btn" type="button" style="padding:10px 18px;cursor:pointer;border-radius:6px;border:none;background:#2563eb;color:#fff;font-weight:600;">
          Start Attempt #${state.attempts.length + 1}
        </button>
      </div>

      <div style="margin-top:14px;font-size:14px;color:#475569;">
        Total Points: <strong>${selectedQuiz.totalPoints}</strong> •
        Passing Score: <strong>${selectedQuiz.passingScore}</strong> •
        Your Attempts: <strong>${state.attempts.length}</strong> •
        Best Score: <strong>${bestScore}</strong>
      </div>
    </div>

    <div class="card">
      <h2 style="margin-top:0;font-size:18px;">Your Attempts History</h2>
      <table style="width:100%;border-collapse:collapse;text-align:left;">
        <thead>
          <tr style="border-bottom:1px solid #e2e8f0;">
            <th style="padding:8px;">Attempt #</th>
            <th style="padding:8px;">Quiz</th>
            <th style="padding:8px;">Submitted At</th>
            <th style="padding:8px;">Score</th>
          </tr>
        </thead>
        <tbody>
          ${
            state.attempts.length > 0
              ? state.attempts
                  .map(
                    (a) => `
                <tr style="border-bottom:1px solid #f1f5f9;">
                  <td style="padding:8px;">#${a.attemptNumber}</td>
                  <td style="padding:8px;">${escapeHtml(a.quizTitle)}</td>
                  <td style="padding:8px;">${escapeHtml(a.submittedAt || a.startedAt)}</td>
                  <td style="padding:8px;"><strong>${a.score}</strong> / ${a.maxScore}</td>
                </tr>`
                  )
                  .join("")
              : `<tr><td colspan="4" style="padding:10px;color:#64748b;">No attempts yet for this quiz.</td></tr>`
          }
        </tbody>
      </table>
    </div>
  `;

  container.querySelector("#quiz-select")?.addEventListener("change", async (ev) => {
    state.selectedQuizId = Number(ev.target.value);
    state.lastResult = null;
    await loadQuizData(state.selectedQuizId);
    render();
  });

  container.querySelector("#start-quiz-btn")?.addEventListener("click", () => {
    state.lastResult = null;
    state.activeQuizSession = {
      quizId: selectedQuiz.quizId,
      attemptNumber: state.attempts.length + 1,
      startedAt: new Date().toISOString().slice(0, 19).replace("T", " "),
      answers: {}
    };
    render();
  });
}

function renderDashboard(container) {
  const stats = state.dashboard.stats || {
    totalUsers: 0,
    totalCourses: 0,
    totalQuizzes: 0,
    totalAttempts: 0,
    averageScore: 0
  };

  container.innerHTML = `
    <div class="page-header">
      <div>
        <h1>Dashboard</h1>
        <p>Live metrics from MySQL via Python Flask</p>
      </div>
      <span class="status-badge">Ready</span>
    </div>

    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:16px;margin-bottom:22px;">
      <div class="card"><div style="font-size:13px;color:#64748b;">Users</div><div style="font-size:24px;font-weight:700;">${stats.totalUsers}</div></div>
      <div class="card"><div style="font-size:13px;color:#64748b;">Courses</div><div style="font-size:24px;font-weight:700;">${stats.totalCourses}</div></div>
      <div class="card"><div style="font-size:13px;color:#64748b;">Quizzes</div><div style="font-size:24px;font-weight:700;">${stats.totalQuizzes}</div></div>
      <div class="card"><div style="font-size:13px;color:#64748b;">Attempts</div><div style="font-size:24px;font-weight:700;">${stats.totalAttempts}</div></div>
      <div class="card"><div style="font-size:13px;color:#64748b;">Average Score</div><div style="font-size:24px;font-weight:700;">${stats.averageScore}</div></div>
    </div>

    <div class="card">
      <h2 style="margin-top:0;font-size:18px;">Recent Attempts</h2>
      <table style="width:100%;border-collapse:collapse;text-align:left;">
        <thead>
          <tr style="border-bottom:1px solid #e2e8f0;">
            <th style="padding:8px;">Attempt #</th>
            <th style="padding:8px;">Student</th>
            <th style="padding:8px;">Quiz</th>
            <th style="padding:8px;">Status</th>
            <th style="padding:8px;">Score</th>
          </tr>
        </thead>
        <tbody>
          ${(state.dashboard.recentAttempts || [])
            .map(
              (a) => `
            <tr style="border-bottom:1px solid #f1f5f9;">
              <td style="padding:8px;">#${a.attemptNumber}</td>
              <td style="padding:8px;">${escapeHtml(a.studentName)}</td>
              <td style="padding:8px;">${escapeHtml(a.quizTitle)}</td>
              <td style="padding:8px;">${escapeHtml(a.status)}</td>
              <td style="padding:8px;"><strong>${a.score}</strong> / ${a.maxScore}</td>
            </tr>`
            )
            .join("")}
        </tbody>
      </table>
    </div>
  `;
}

function renderUsersView(container) {
  container.innerHTML = `
    <div class="page-header"><div><h1>Users & Enrollments</h1><p>Users stored in MySQL</p></div><span class="status-badge">Ready</span></div>
    <div class="card">
      <table style="width:100%;border-collapse:collapse;text-align:left;">
        <thead><tr style="border-bottom:1px solid #e2e8f0;"><th style="padding:8px;">ID</th><th style="padding:8px;">Name</th><th style="padding:8px;">Email</th><th style="padding:8px;">Role</th><th style="padding:8px;">Courses</th></tr></thead>
        <tbody>
          ${state.users
            .map(
              (u) => `<tr style="border-bottom:1px solid #f1f5f9;"><td style="padding:8px;">${u.userId}</td><td style="padding:8px;">${escapeHtml(u.fullName)}</td><td style="padding:8px;">${escapeHtml(u.email)}</td><td style="padding:8px;">${escapeHtml(u.role)}</td><td style="padding:8px;">${u.enrolledCourses}</td></tr>`
            )
            .join("")}
        </tbody>
      </table>
    </div>
  `;
}

function renderCoursesView(container) {
  container.innerHTML = `
    <div class="page-header"><div><h1>Courses & Quizzes</h1><p>Quizzes loaded from MySQL</p></div><span class="status-badge">Ready</span></div>
    <div class="card">
      <table style="width:100%;border-collapse:collapse;text-align:left;">
        <thead><tr style="border-bottom:1px solid #e2e8f0;"><th style="padding:8px;">Title</th><th style="padding:8px;">Course</th><th style="padding:8px;">Points</th><th style="padding:8px;">Passing</th><th style="padding:8px;">Action</th></tr></thead>
        <tbody>
          ${state.quizzes
            .map(
              (q) => `<tr style="border-bottom:1px solid #f1f5f9;"><td style="padding:8px;">${escapeHtml(q.title)}</td><td style="padding:8px;">${escapeHtml(q.courseCode)} — ${escapeHtml(q.courseTitle)}</td><td style="padding:8px;">${q.totalPoints}</td><td style="padding:8px;">${q.passingScore}</td><td style="padding:8px;"><button type="button" class="start-specific-quiz" data-id="${q.quizId}" style="padding:6px 12px;cursor:pointer;">Take Quiz</button></td></tr>`
            )
            .join("")}
        </tbody>
      </table>
    </div>
  `;

  container.querySelectorAll(".start-specific-quiz").forEach((btn) => {
    btn.addEventListener("click", async () => {
      state.selectedQuizId = Number(btn.dataset.id);
      state.lastResult = null;
      state.activeTab = "quiz";
      await loadQuizData(state.selectedQuizId);
      render();
    });
  });
}

function renderQuestionsView(container) {
  const { questions = [], options = [] } = state.questionsBank;
  container.innerHTML = `
    <div class="page-header"><div><h1>Questions & Options</h1><p>Question bank from MySQL</p></div><span class="status-badge">Ready</span></div>
    <div class="card">
      ${questions
        .map((q) => {
          const opts = options.filter((o) => Number(o.questionId) === Number(q.questionId));
          return `<div style="padding:10px 0;border-bottom:1px solid #e2e8f0;">
            <div><strong>${escapeHtml(q.quizTitle)} — Q#${q.questionId} (${q.points} pts):</strong> ${escapeHtml(q.prompt)}</div>
            <ul style="margin:6px 0 0 20px;">${opts
              .map((o) => `<li>${escapeHtml(o.optionText)} ${o.isCorrect ? "<strong>(Correct)</strong>" : ""}</li>`)
              .join("")}</ul>
          </div>`;
        })
        .join("")}
    </div>
  `;
}

function renderAttemptsView(container) {
  container.innerHTML = `
    <div class="page-header"><div><h1>Attempts & Grading</h1><p>Recorded attempts in MySQL</p></div><span class="status-badge">Ready</span></div>
    <div class="card">
      <table style="width:100%;border-collapse:collapse;text-align:left;">
        <thead><tr style="border-bottom:1px solid #e2e8f0;"><th style="padding:8px;">Attempt #</th><th style="padding:8px;">Student</th><th style="padding:8px;">Quiz</th><th style="padding:8px;">Submitted</th><th style="padding:8px;">Score</th></tr></thead>
        <tbody>
          ${state.attempts
            .map(
              (a) => `<tr style="border-bottom:1px solid #f1f5f9;"><td style="padding:8px;">#${a.attemptNumber}</td><td style="padding:8px;">${escapeHtml(a.studentName)}</td><td style="padding:8px;">${escapeHtml(a.quizTitle)}</td><td style="padding:8px;">${escapeHtml(a.submittedAt || a.startedAt)}</td><td style="padding:8px;"><strong>${a.score}</strong> / ${a.maxScore}</td></tr>`
            )
            .join("")}
        </tbody>
      </table>
    </div>
  `;
}

function render() {
  const container = getMainContainer();

  if (state.activeTab === "auth") {
    renderAuthView(container);
  } else if (state.activeTab === "quiz") {
    renderQuizPlayer(container);
  } else if (state.activeTab === "users") {
    renderUsersView(container);
  } else if (state.activeTab === "courses") {
    renderCoursesView(container);
  } else if (state.activeTab === "questions") {
    renderQuestionsView(container);
  } else if (state.activeTab === "attempts") {
    renderAttemptsView(container);
  } else {
    renderDashboard(container);
  }

  renderAuthBar();

  document.querySelectorAll(".nav-item").forEach((el) => {
    el.classList.toggle("active", el.dataset.tab === state.activeTab);
  });

  setStatusBadge("Ready");
}

async function switchTab(tab) {
  state.activeTab = tab;
  try {
    await loadTabData(tab);
  } catch (err) {
    state.errorMessage = err.message;
  }
  render();
}

function bindEvents() {
  document.querySelectorAll(".nav-item").forEach((el) => {
    el.addEventListener("click", () => switchTab(el.dataset.tab));
  });

  document.querySelector("#refresh-db-btn")?.addEventListener("click", () => switchTab(state.activeTab));
}

document.addEventListener("DOMContentLoaded", async () => {
  restoreUserSession();
  bindEvents();
  await switchTab(state.activeTab);
});