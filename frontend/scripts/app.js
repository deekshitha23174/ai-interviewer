const state = {
  candidateId: null,
  resumeId: null,
  profile: null,
  sessionId: null,
  mode: "text",
  questionId: null,
  questionNumber: 1,
};

const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];

function showScreen(id) {
  $$(".screen").forEach((screen) => screen.classList.remove("active"));
  $(`#${id}`).classList.add("active");
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function toast(message) {
  const node = $("#toast");
  node.textContent = message;
  node.classList.add("show");
  setTimeout(() => node.classList.remove("show"), 2600);
}

async function api(path, options = {}) {
  const response = await fetch(path, options);
  let data;
  try { data = await response.json(); } catch { data = { detail: "Unexpected server response" }; }
  if (!response.ok) throw new Error(data.detail || "Something went wrong");
  return data;
}

$$("[data-next]").forEach((button) => button.addEventListener("click", () => showScreen(button.dataset.next)));
$$("[data-screen]").forEach((button) => button.addEventListener("click", () => showScreen(button.dataset.screen)));
$("#themeToggle").addEventListener("click", () => document.body.classList.toggle("dark"));

$("#candidateForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const name = $("#candidateName").value.trim();
  const role = $("#targetRole").value.trim();
  const error = $("#candidateError");
  error.textContent = "";
  if (name.length < 2) { error.textContent = "Please enter your name (at least 2 characters)."; return; }
  if (role.length < 2) { error.textContent = "Please enter a target job role."; return; }
  const submit = event.submitter;
  submit.disabled = true;
  try {
    const data = await api("/api/candidates", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, target_role: role }),
    });
    state.candidateId = data.candidate_id;
    showScreen("resume");
  } catch (err) {
    error.textContent = err.message;
  } finally {
    submit.disabled = false;
  }
});

const dropZone = $("#dropZone");
const resumeFile = $("#resumeFile");

dropZone.addEventListener("click", () => resumeFile.click());
dropZone.addEventListener("dragover", (event) => {
  event.preventDefault();
  dropZone.classList.add("dragging");
});
dropZone.addEventListener("dragleave", () => dropZone.classList.remove("dragging"));
dropZone.addEventListener("drop", (event) => {
  event.preventDefault();
  dropZone.classList.remove("dragging");
  if (event.dataTransfer.files[0]) uploadResume(event.dataTransfer.files[0]);
});
resumeFile.addEventListener("change", () => {
  if (resumeFile.files[0]) uploadResume(resumeFile.files[0]);
});

async function uploadResume(file) {
  const error = $("#resumeError");
  error.textContent = "";
  if (!file.name.toLowerCase().endsWith(".pdf")) {
    error.textContent = "Please choose a PDF resume.";
    return;
  }
  if (file.size > 5 * 1024 * 1024) {
    error.textContent = "This PDF exceeds the 5 MB limit.";
    return;
  }
  const form = new FormData();
  form.append("candidate_id", state.candidateId);
  form.append("file", file);
  dropZone.classList.add("hidden");
  $("#uploadProgress").classList.remove("hidden");
  try {
    const data = await api("/api/resumes/upload", { method: "POST", body: form });
    state.resumeId = data.resume_id;
    state.profile = data.profile;
    $("#uploadProgress").classList.add("hidden");
    renderProfile(data.profile);
  } catch (err) {
    $("#uploadProgress").classList.add("hidden");
    dropZone.classList.remove("hidden");
    error.textContent = err.message;
  }
}

function renderProfile(profile) {
  const review = $("#profileReview");
  const cards = [
    ["Summary", profile.summary || "No summary extracted"],
    ["Skills", (profile.skills || []).join(", ") || "Not identified"],
    ["Education", (profile.education || []).map((item) => item.qualification || item.field).filter(Boolean).join(", ") || "Not identified"],
    ["Projects", (profile.projects || []).map((item) => item.name || item).filter(Boolean).join(", ") || "Not identified"],
  ];
  review.innerHTML = cards.map(([title, value]) => `<article><h4>${escapeHtml(title)}</h4><p>${escapeHtml(value)}</p></article>`).join("");
  review.classList.remove("hidden");
  $("#continueSetup").classList.remove("hidden");
}

function escapeHtml(value) {
  const div = document.createElement("div");
  div.textContent = String(value);
  return div.innerHTML;
}

$("#continueSetup").addEventListener("click", () => showScreen("setup"));

$$(".choice-card").forEach((card) => card.addEventListener("click", () => {
  $$(".choice-card").forEach((item) => item.classList.remove("selected"));
  card.classList.add("selected");
  state.mode = card.dataset.mode;
}));

$("#startInterview").addEventListener("click", async () => {
  const button = $("#startInterview");
  button.disabled = true;
  button.textContent = "Creating interview…";
  try {
    const role = $("#targetRole").value.trim();
    const data = await api("/api/interviews", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        candidate_id: state.candidateId,
        resume_id: state.resumeId,
        target_role: role,
        mode: state.mode,
        difficulty: $("#difficulty").value,
        question_count: 5,
      }),
    });
    state.sessionId = data.session_id;
    const started = await api(`/api/interviews/${state.sessionId}/start`, { method: "POST" });
    state.questionId = started.current_question.question_id;
    $("#roomRole").textContent = role;
    $("#questionText").textContent = started.current_question.question_text;
    $("#questionCategory").textContent = started.current_question.category;
    $("#avatarStatus").textContent = state.mode === "video" ? "Video setup required" : "Text mode";
    $("#switchText").classList.toggle("hidden", state.mode !== "video");
    showScreen("interview");
  } catch (err) {
    toast(err.message);
  } finally {
    button.disabled = false;
    button.innerHTML = 'Start interview <span>→</span>';
  }
});

$("#answerText").addEventListener("input", () => {
  const words = $("#answerText").value.trim().split(/\s+/).filter(Boolean).length;
  $("#wordCount").textContent = `${words} word${words === 1 ? "" : "s"}`;
});

$("#answerForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const answer = $("#answerText").value.trim();
  if (!answer) {
    toast("Please enter an answer before submitting.");
    return;
  }
  const button = $("#submitAnswer");
  button.disabled = true;
  button.innerHTML = '<span class="spinner"></span> Processing';
  try {
    const data = await api(`/api/interviews/${state.sessionId}/answers`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question_id: state.questionId, answer_text: answer, input_mode: "text" }),
    });
    $("#answerText").value = "";
    $("#wordCount").textContent = "0 words";
    if (data.next_action === "follow_up") {
      state.questionNumber = Math.min(state.questionNumber, 5);
      $("#questionCategory").textContent = "Follow-up";
      $("#questionText").textContent = data.message;
      if (data.question_id) state.questionId = data.question_id;
      toast("Follow-up question added");
    } else if (data.next_action === "next_question") {
      state.questionNumber = Math.min(state.questionNumber + 1, 5);
      await refreshSessionQuestion();
    } else if (data.next_action === "complete") {
      showScreen("loading");
      setTimeout(() => loadReport(), 600);
    } else if (data.next_action === "already_submitted") {
      toast("This answer is already saved.");
    }
  } catch (err) {
    toast(err.message);
  } finally {
    button.disabled = false;
    button.innerHTML = 'Submit answer <span>→</span>';
  }
});

async function refreshSessionQuestion() {
  const data = await api(`/api/interviews/${state.sessionId}`);
  if (data.current_question) {
    state.questionId = data.current_question.question_id;
    $("#questionText").textContent = data.current_question.question_text;
    $("#questionCategory").textContent = data.current_question.category;
  }
  $("#progressText").textContent = `Question ${state.questionNumber} of 5`;
  $("#progressBar").style.width = `${state.questionNumber * 20}%`;
}

$("#endInterview").addEventListener("click", async () => {
  if (!confirm("End this interview now? Your report will be marked incomplete.")) return;
  try {
    await api(`/api/interviews/${state.sessionId}/end`, { method: "POST" });
    showScreen("loading");
    setTimeout(() => loadReport(), 600);
  } catch (err) {
    toast(err.message);
  }
});

$("#switchText").addEventListener("click", () => {
  state.mode = "text";
  $("#avatarStatus").textContent = "Text fallback active";
  $("#switchText").classList.add("hidden");
  toast("Switched to text mode");
});

async function loadReport() {
  try {
    const report = await api(`/api/interviews/${state.sessionId}/report`);
    renderReport(report);
    showScreen("results");
  } catch (err) {
    showScreen("interview");
    toast(err.message);
  }
}

function renderReport(report) {
  $("#resultTitle").textContent = `${report.candidate_name}, your practice report`;
  $("#resultMeta").textContent = `${report.target_role} · ${report.mode} mode · ${report.completion_status}`;
  $("#overallScore").textContent = Math.round(report.overall_score);
  $("#scoreBand").textContent = report.summary;
  const labels = {
    technical_correctness: "Technical correctness",
    relevance: "Relevance",
    explanation: "Explanation",
    reasoning: "Reasoning",
    practical_examples: "Practical examples",
  };
  $("#categoryScores").innerHTML = Object.entries(report.category_scores).map(([key, value]) => `
    <div class="category-score"><span>${labels[key] || key}</span><div class="category-track"><i style="width:${value}%"></i></div><strong>${Math.round(value)}</strong></div>
  `).join("");
  $("#strengths").innerHTML = report.strengths.map((item) => `<li>${escapeHtml(item)}</li>`).join("");
  $("#improvements").innerHTML = report.improvements.map((item) => `<li>${escapeHtml(item)}</li>`).join("");
  $("#recommendations").innerHTML = report.recommendations.map((item) => `<li>${escapeHtml(item)}</li>`).join("");
  $("#questionFeedback").innerHTML = report.question_feedback.map((item, index) => `
    <div class="feedback-item">
      <h4>Q${index + 1}: ${escapeHtml(item.question)}</h4>
      <p><strong>Your answer:</strong> ${escapeHtml(item.answer.slice(0, 260))}${item.answer.length > 260 ? "…" : ""}</p>
      <p><strong>Feedback:</strong> ${escapeHtml(item.feedback.improvement_suggestion || "Keep practising with specific examples.")}</p>
    </div>
  `).join("") || '<div class="feedback-item"><p>No answers were submitted in this incomplete session.</p></div>';
}

$("#retake").addEventListener("click", () => showScreen("candidate"));
