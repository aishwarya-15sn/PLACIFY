/* Placify front-end: dependency-free single-page app */
const $ = (s, r = document) => r.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const S = { token: localStorage.getItem("placify_token"), user: null, quiz: null, iv: null, photoUrls: [] };

async function api(path, method = "GET", body) {
  const r = await fetch("/api" + path, { method, headers: { "Content-Type": "application/json", ...(S.token ? { Authorization: "Bearer " + S.token } : {}) }, body: body ? JSON.stringify(body) : undefined });
  const d = await r.json().catch(() => ({}));
  if (r.status === 401 && S.token) { logout(); }
  if (!r.ok) throw new Error(d.error || "Request failed");
  return d;
}
function toast(m) { const t = $("#toast"); t.textContent = m; t.classList.add("on"); clearTimeout(toast.t); toast.t = setTimeout(() => t.classList.remove("on"), 2600); }
function logout() { localStorage.removeItem("placify_token"); S.token = null; S.user = null; location.hash = ""; render(); }
const tone = v => v >= 70 ? "t" : v >= 40 ? "a" : "c";
const bar = (v, cls) => `<div class="bar ${cls ?? tone(v)}"><b style="width:${Math.max(0, Math.min(100, v))}%"></b></div>`;
const date = ts => new Date(ts * 1000).toLocaleDateString(undefined, { day: "numeric", month: "short" });
const busy = async (btn, fn) => { btn.disabled = true; const t = btn.textContent; try { await fn(); } catch (e) { toast(e.message); } finally { btn.disabled = false; btn.textContent = t; } };

/* ---------- charts ---------- */
function dial(score, comps) {
  const colors = ["#2B3FD9", "#0E8F7E", "#6E48CF", "#D98E0B", "#D9433F"];
  let rings = "";
  comps.forEach((c, i) => {
    const r = 118 - i * 17, C = 2 * Math.PI * r;
    rings += `<circle cx="140" cy="140" r="${r}" fill="none" stroke="var(--line)" stroke-width="10"/>
      <circle cx="140" cy="140" r="${r}" fill="none" stroke="${colors[i]}" stroke-width="10" stroke-linecap="round" stroke-dasharray="${C * Math.min(100, c.value) / 100} ${C}" transform="rotate(-90 140 140)"><title>${esc(c.label)}: ${c.value}</title></circle>`;
  });
  return `<svg class="dial" viewBox="0 0 280 280" role="img" aria-label="Readiness ${score} out of 100">${rings}
    <text x="140" y="146" text-anchor="middle" font-size="50" fill="var(--ink)">${score}</text><text x="140" y="168" text-anchor="middle" font-size="13" fill="var(--mute)" style="font-family:var(--sans)">of 100</text></svg>`;
}
function line(points, w = 520, h = 140) {
  if (points.length < 2) return `<div class="empty small">Not enough activity yet. Complete a quiz or interview to start your trend line.</div>`;
  const xs = i => 14 + i * (w - 28) / (points.length - 1), ys = v => h - 16 - v / 100 * (h - 32);
  const d = points.map((p, i) => `${i ? "L" : "M"}${xs(i).toFixed(1)} ${ys(p).toFixed(1)}`).join(" ");
  return `<svg viewBox="0 0 ${w} ${h}" width="100%" role="img" aria-label="Readiness trend"><path d="M14 ${ys(70)} H${w - 14}" stroke="var(--line)" stroke-dasharray="4 4"/><text x="${w - 14}" y="${ys(70) - 4}" text-anchor="end" font-size="11" fill="var(--mute)">target 70</text>
  <path d="${d}" fill="none" stroke="var(--blue)" stroke-width="2.5"/>${points.map((p, i) => `<circle cx="${xs(i)}" cy="${ys(p)}" r="3.5" fill="var(--blue)"/>`).join("")}</svg>`;
}
function radar(skills) {
  const s = skills.slice(0, 8); if (s.length < 3) return "";
  const cx = 170, cy = 150, R = 105, n = s.length, ang = i => -Math.PI / 2 + i * 2 * Math.PI / n;
  const pt = (i, v) => [cx + R * v / 100 * Math.cos(ang(i)), cy + R * v / 100 * Math.sin(ang(i))];
  const poly = vals => vals.map((v, i) => pt(i, v).join(",")).join(" ");
  const grid = [35, 70, 100].map(g => `<polygon points="${poly(s.map(() => g))}" fill="none" stroke="var(--line)"/>`).join("");
  const labels = s.map((k, i) => { const [x, y] = pt(i, 122); return `<text x="${x}" y="${y}" font-size="11" fill="var(--mute)" text-anchor="${x < cx - 8 ? "end" : x > cx + 8 ? "start" : "middle"}" dominant-baseline="middle">${esc(k.name.replace(/ \(.*\)/, "").slice(0, 16))}</text>`; }).join("");
  return `<svg viewBox="0 0 340 300" width="100%" role="img" aria-label="Skill radar">${grid}<polygon points="${poly(s.map(() => 70))}" fill="none" stroke="var(--teal)" stroke-dasharray="4 3"/><polygon points="${poly(s.map(k => k.level))}" fill="var(--blue)" fill-opacity=".22" stroke="var(--blue)" stroke-width="2"/>${labels}</svg>`;
}

/* ---------- shell ---------- */
const NAV = [["dashboard", "Dashboard"], ["resume", "Resume"], ["match", "Job match"], ["careers", "All careers"], ["assess", "Assessments"], ["gap", "Skill gaps"], ["plan", "Study plan"], ["interview", "Interview"], ["profile", "Profile"]];
function shell(route, html) {
  return `<div class="shell"><nav class="side" aria-label="Main"><div class="brand"><i>P</i>lacify</div>
  ${NAV.map(([k, l]) => `<a href="#/${k}" class="${route === k ? "on" : ""}">${l}</a>`).join("")}
  <div class="who">${esc(S.user.name)}<br>${esc(S.user.email)}<br><button class="ghost sm" id="logout">Log out</button></div></nav><main id="main">${html}</main></div>`;
}
function authView(mode = "login") {
  return `<div class="auth"><div class="brand" style="color:var(--ink);padding:0 0 6px;font-size:40px"><i>P</i>lacify</div>
  <p class="mute" style="margin-bottom:18px">One place to see where you stand for your target role, what to study next, and whether it is working.</p>
  <div class="panel"><h2>${mode === "login" ? "Log in" : "Create your account"}</h2><form id="authform">
  ${mode === "register" ? `<label for="n">Full name</label><input id="n" autocomplete="name" placeholder="Enter your full name" required>` : ""}
  <label for="e">Email</label><input id="e" type="email" autocomplete="email" placeholder="Enter your email address" required><label for="p">Password</label><input id="p" type="password" autocomplete="${mode === "login" ? "current-password" : "new-password"}" placeholder="${mode === "login" ? "Enter your password" : "Create a password (at least 6 characters)"}" minlength="6" required>
  <div class="err" id="err" role="alert"></div><div class="row sp" style="margin-top:10px"><button>${mode === "login" ? "Log in" : "Create account"}</button><button type="button" class="ghost" id="swap">${mode === "login" ? "New here? Sign up" : "Have an account? Log in"}</button></div></form>
  ${mode === "login" ? `<p class="small mute" style="margin-top:14px">Demo: run <code>python run.py --seed</code>, then use demo@placify.dev / demo1234.</p>` : ""}</div></div>`;
}

/* ---------- views ---------- */
const V = {};
V.dashboard = async () => {
  const d = await api("/dashboard");
  return `<div class="head"><div><h1>Hello, ${esc(S.user.name.split(" ")[0])}</h1><p>Placement readiness for <b>${esc(d.role_title)}</b>. Your score blends role skills, resume, interviews, aptitude and consistency.</p></div></div>
  <div class="panel hero"><div>${dial(d.score, d.components)}</div><div><div class="row" style="align-items:baseline"><span class="big">${d.score}</span><h2>${esc(d.label)}</h2></div>
    ${d.components.map(c => `<div class="metric"><span>${esc(c.label)} <span class="mute small">${Math.round(c.weight * 100)}%</span></span>${bar(c.value)}<span>${c.value}</span></div>`).join("")}</div></div>
  <div class="grid2"><div class="panel"><h3>Do this next</h3>${d.next_actions.length ? d.next_actions.map(a => `<a class="act" href="${a.link}"><b>${esc(a.title)}</b><span>${esc(a.why)}</span></a>`).join("") : `<div class="empty">You are on track. Keep practising.</div>`}</div>
  <div class="panel"><h3>Readiness trend</h3>${line(d.history.map(h => h.score))}</div></div>
  <div class="panel"><h3>Biggest gaps for your role</h3>${d.top_gaps.length ? d.top_gaps.map(g => `<div class="metric"><span>${esc(g.name)}</span>${bar(g.level)}<span>${g.level}</span></div>`).join("") + `<a href="#/gap">See the full gap analysis</a>` : `<div class="empty">No gaps. Nice.</div>`}</div>`;
};

V.resume = async () => {
  const r = await api("/resume");
  const a = r?.analysis;

  return `
    <div class="head">
      <div>
        <h1>Resume</h1>
        <p>Upload a PDF or paste resume text. Placify checks ATS-readiness, impact language and detected skills.</p>
      </div>
    </div>

    <div class="panel">
      <label for="pdfResume">Upload PDF resume</label>
      <input id="pdfResume" type="file" accept=".pdf,application/pdf">

      <div class="row" style="margin-top:12px">
        <button id="uploadPdf" type="button">Upload and analyse PDF</button>
      </div>

      <hr style="margin:20px 0;border-color:var(--line)">

      <label for="rt">Or paste resume text</label>
      <textarea id="rt" placeholder="Paste your resume here...">${esc(r?.text || "")}</textarea>

      <div class="row" style="margin-top:12px">
        <button id="ra" type="button">Analyse resume text</button>
        <label class="btn ghost" style="margin:0;border:1px solid var(--line);color:inherit;background:transparent;font-weight:600;cursor:pointer">
          Load .txt file
          <input id="rf" type="file" accept=".txt,.md" hidden>
        </label>
      </div>
    </div>

    ${a ? resumeResult(a) : ""}
  `;
};

function resumeResult(a) {
  const mx = { "Structure": 25, "Contact & links": 15, "Impact language": 25, "Skills coverage": 20, "Length & density": 15 };
  return `<div class="grid2"><div class="panel"><h3>ATS score</h3><div class="big">${a.ats_score}<span class="mute small"> / 100</span></div>
  ${Object.entries(a.breakdown).map(([k, v]) => `<div class="metric"><span>${k}</span>${bar(100 * v / mx[k])}<span>${v}/${mx[k]}</span></div>`).join("")}</div>
  <div class="panel"><h3>What to fix</h3>${a.suggestions.length ? `<ul>${a.suggestions.map(s => `<li>${esc(s)}</li>`).join("")}</ul>` : "<p>No major issues found.</p>"}
  <p class="small mute">${a.word_count} words, ${a.bullets} bullets, ${a.quantified_bullets} with numbers.</p></div></div>
  <div class="panel"><h3>Skills detected (${Object.keys(a.skills).length})</h3>${Object.values(a.skills).map(s => `<span class="chip">${esc(s.name)}</span>`).join("") || "<p>None detected.</p>"}</div>`;
}

V.match = async () => {
  const hist = await api("/matches");
  return `<div class="head"><div><h1>Job match</h1><p>AI matches your resume to your selected ESCO occupation by default. Optionally paste a company JD or keywords to override ESCO. Your resume is sent to Google Gemini for analysis.</p></div></div>
  <div class="panel"><label for="jt">Role / company (optional)</label><input id="jt" placeholder="e.g. Backend Engineer, Acme"><label for="jd">Company job description (optional)</label><textarea id="jd" placeholder="Leave blank to use ESCO, or paste a company JD..."></textarea><label for="jkw">Specific keywords (optional)</label><input id="jkw" placeholder="e.g. ARM, Embedded C, UART"><p class="small mute">Priority: company JD → keywords → ESCO target role. Only the LLM performs matching. Your resume and requirements are sent to Google Gemini.</p>
  <div class="row" style="margin-top:12px"><button id="jm">Match my resume</button></div></div><div id="mres"></div>
  ${hist.length ? `<div class="panel"><h3>Previous matches</h3><table class="tbl"><tr><th>Role</th><th>Score</th><th>Date</th></tr>${hist.map(h => `<tr><td>${esc(h.title)}</td><td>${h.score}%</td><td>${date(h.created)}</td></tr>`).join("")}</table></div>` : ""}`;
};


V.careers = async () => {
  return `
    <div class="head">
      <div>
        <h1>Engineering careers</h1>
        <p>Explore ESCO occupations from PLACIFY’s eight supported engineering domains.</p>
      </div>
    </div>

    <div class="panel">
      <label for="careerQuery">Search engineering occupations</label>
      <div class="row">
        <input
          id="careerQuery"
          placeholder="e.g. Embedded Engineer, VLSI Engineer, Robotics Engineer"
        >
        <button id="careerSearch">Search</button>
      </div>
      <div id="careerResults" style="margin-top:16px">
        <p class="mute">Search within the eight supported engineering domains.</p>
      </div>
    </div>`;
};


function matchResult(m) {
  return `<div class="panel"><p class="small mute">AI analysis source: ${esc(m.source === "esco" ? "ESCO occupation skills" : m.source === "keywords" ? "Your keywords" : "Your company JD")}. This is an estimate, not an employer ATS score.</p><div class="row" style="align-items:baseline"><span class="big">${m.score}%</span><h2>${esc(m.verdict)}</h2></div>
  <div class="metric"><span>Skill coverage</span>${bar(m.skill_coverage)}<span>${m.skill_coverage}</span></div><div class="metric"><span>Text similarity</span>${bar(m.text_similarity * 2)}<span>${m.text_similarity}</span></div></div>
  <div class="grid2"><div class="panel"><h3>You have</h3>${m.matched.map(x => `<span class="chip ok">${esc(x.name)}</span>`).join("") || "<p class='mute'>No required skills matched.</p>"}</div>
  <div class="panel"><h3>Missing from your resume</h3>${m.missing.map(x => `<span class="chip bad">${esc(x.name)}</span>`).join("") || "<p class='mute'>Nothing missing.</p>"}</div></div>
  ${m.tips.length ? `<div class="panel"><h3>How to improve this match</h3><ul>${m.tips.map(t => `<li>${esc(t)}</li>`).join("")}</ul></div>` : ""}
  ${m.gap?.length ? `<div class="panel"><h3>Where you stand on this job's skills</h3>${m.gap.map(g => `<div class="metric"><span>${esc(g.name)}</span>${bar(g.level)}<span>${g.level}</span></div>`).join("")}<p class="small mute">Grey-zero bars are untested or missing. <a href="#/assess">Take an assessment</a> to measure them.</p></div>` : ""}`;
}

V.assess = async (arg) => {
  if (S.quiz) return quizView();
  const t = await api("/assessment/topics");
  const groups = {}; t.forEach(x => (groups[x.category] ||= []).push(x));
  return `<div class="head"><div><h1>Assessments</h1><p>Short adaptive quizzes. Question difficulty adjusts to your current level, and every result updates your skill profile.</p></div></div>
  <div class="grid3" style="margin-bottom:18px"><button class="topic" data-start="role"><b>Role diagnostic</b><span class="small mute">Mixed questions across your target role's skills</span></button>
  <button class="topic" data-start="aptitude"><b>Aptitude mix</b><span class="small mute">Quant, logical and verbal</span></button></div>
  ${Object.entries(groups).map(([c, items]) => `<div class="panel"><h3>${esc(c)}</h3><div class="grid3">${items.map(x => `<button class="topic" data-start="${x.skill}"><b>${esc(x.name)}</b><span class="small mute">${x.proficiency == null ? "Not tested yet" : "Proficiency " + x.proficiency + "%"}</span>${x.proficiency == null ? "" : bar(x.proficiency)}</button>`).join("")}</div></div>`).join("")}`;
};
async function startQuiz(topic) {
  const q = await api("/assessment/start", "POST", { topic, n: 8 });
  S.quiz = { ...q, i: 0, answers: {}, started: Date.now() }; render();
}
function quizView() {
  const q = S.quiz, cur = q.questions[q.i], last = q.i === q.questions.length - 1;
  const hasCode = cur.question.includes("\n");
  return `<div class="head"><div><h1>${esc(q.label)}</h1><p>Question ${q.i + 1} of ${q.questions.length}</p></div><button class="ghost sm" id="qquit">Quit quiz</button></div>
  <div class="panel">${bar(100 * q.i / q.questions.length, "")}<div style="margin-top:16px">${hasCode ? `<pre class="q">${esc(cur.question)}</pre>` : `<h2>${esc(cur.question)}</h2>`}</div>
  <div role="radiogroup">${cur.options.map((o, k) => `<button class="opt ${q.answers[cur.id] === k ? "sel" : ""}" role="radio" aria-checked="${q.answers[cur.id] === k}" data-pick="${k}">${esc(o)}</button>`).join("")}</div>
  <div class="row sp" style="margin-top:14px"><button class="ghost" id="qprev" ${q.i ? "" : "disabled"}>Back</button><button id="qnext">${last ? "Submit answers" : "Next question"}</button></div></div>`;
}
function quizResult(r) {
  return `<div class="head"><div><h1>Result: ${r.score}%</h1><p>${r.correct} of ${r.total} correct. Your skill profile has been updated.</p></div><button id="qdone">Back to assessments</button></div>
  <div class="panel"><h3>Skill updates</h3>${r.skills.map(s => `<div class="metric"><span>${esc(s.name)}</span>${bar(s.proficiency)}<span>${s.proficiency}</span></div><div class="small mute" style="margin:-4px 0 8px 162px">${s.correct}/${s.total} this quiz</div>`).join("")}</div>
  <div class="panel"><h3>Review</h3>${r.review.map(x => `<div style="margin-bottom:18px"><b>${esc(x.question.split("\n")[0])}</b>${x.question.includes("\n") ? `<pre class="q">${esc(x.question)}</pre>` : ""}${x.options.map((o, k) => `<div class="opt ${k === x.correct ? "right" : k === x.chosen ? "wrong" : ""}" style="margin:4px 0">${esc(o)}${k === x.chosen ? " (your answer)" : ""}</div>`).join("")}<p class="small mute">${esc(x.explanation)}</p></div>`).join("")}</div>`;
}

V.gap = async () => {
  const g = await api("/gap");
  return `<div class="head"><div><h1>Skill gaps</h1><p>For <b>${esc(g.role_title)}</b>. Target proficiency is ${g.target_level}. Verified means measured by an assessment; claimed means it is on your resume but untested.</p></div><div class="big">${g.coverage}%</div></div>
  <div class="grid2"><div class="panel"><h3>Profile vs target</h3>${radar(g.skills)}<p class="small mute">Solid line is you; dashed line is the target.</p></div>
  <div class="panel"><h3>Fix first</h3>${g.critical.length ? g.critical.map(s => `<div class="act"><b>${esc(s.name)}</b><span>${s.level}% now, ${g.target_level}% needed. ${s.status === "verified" ? "" : s.testable ? "<a href='#/assess/" + s.skill + "'>Test it</a>" : ""}</span></div>`).join("") : "<div class='empty'>No critical gaps.</div>"}<a href="#/plan">Build a study plan from these gaps</a></div></div>
  <div class="panel"><h3>All required skills</h3><table class="tbl"><tr><th>Skill</th><th>Importance</th><th>Level</th><th>Status</th></tr>${g.skills.map(s => `<tr><td>${esc(s.name)}</td><td>${"●".repeat(s.weight)}</td><td style="width:34%">${bar(s.level)}</td><td><span class="chip ${s.status === "verified" ? "ok" : s.status === "claimed" ? "warn" : "bad"}">${s.status}</span></td></tr>`).join("")}</table></div>`;
};

V.plan = async () => {
  const p = await api("/plan");
  return `<div class="head"><div><h1>Study plan</h1><p>Built from your skill gaps, available hours and placement date (set both in Profile). Regenerating keeps tasks you have completed.</p></div><button id="pg">${p.total ? "Regenerate plan" : "Generate my plan"}</button></div>
  ${p.total ? `<div class="panel"><div class="row sp"><b>${p.done} of ${p.total} tasks done</b><span>${p.progress}%</span></div>${bar(p.progress, "")}</div>` : `<div class="panel empty">No plan yet. Generate one to get week-by-week tasks.</div>`}
  ${p.weeks.map(w => `<div class="week"><h3>Week ${w.week} <span class="mute small">about ${Math.round(w.minutes / 60 * 10) / 10} h</span></h3>${w.tasks.map(t => `<div class="task ${t.done ? "done" : ""}"><input type="checkbox" data-task="${t.id}" ${t.done ? "checked" : ""} aria-label="Mark done"><span>${t.url ? `<a href="${esc(t.url)}" ${t.url.startsWith("http") ? 'target="_blank" rel="noopener"' : ""}>${esc(t.title)}</a>` : esc(t.title)} <span class="mute small">${t.minutes} min</span></span></div>`).join("")}</div>`).join("")}`;
};

V.interview = async () => {
  const [hist, meta] = await Promise.all([api("/interview/history"), api("/interview/meta")]);
  const q = S.iv;
  const picker = `<div class="panel"><h3>Choose a round</h3><div class="row">${[["", "Mixed (for my role)"], ["hr", "HR"], ["behavioral", "Behavioural"], ["technical", "Technical"]].map(([k, l]) => `<button class="ghost" data-iv="${k}">${l}</button>`).join("")}
  <select id="ivs" style="width:auto"><option value="">Pick a technical topic</option>${meta.technical_skills.map(s => `<option value="${s}">${esc(meta.skill_names[s])}</option>`).join("")}</select></div></div>`;
  const qp = !q ? picker : `<div class="panel"><div class="row sp"><span class="chip">${esc(q.kind)}${q.skill_name ? " / " + esc(q.skill_name) : ""}</span><button class="ghost sm" id="ivskip">Different question</button></div><h2 style="margin:10px 0">${esc(q.question)}</h2>
  <textarea id="ans" style="min-height:160px" placeholder="Type your answer as you would say it aloud (aim for 90-200 words)..."></textarea><div class="row" style="margin-top:12px"><button id="ivsub">Get feedback</button><span class="small mute" id="wc">0 words</span></div></div><div id="ivfb"></div>`;
  return `<div class="head"><div><h1>Interview practice</h1><p>Answer in writing and get rubric-based feedback on keyword coverage, structure, length and clarity.${meta.llm ? " AI coaching is on." : ""}</p></div></div>${qp}
  ${hist.length ? `<div class="panel"><h3>Recent answers</h3><table class="tbl"><tr><th>Question</th><th>Type</th><th>Score</th></tr>${hist.slice(0, 8).map(h => `<tr><td>${esc(h.question)}</td><td>${esc(h.kind)}</td><td>${Math.round(h.score)}</td></tr>`).join("")}</table></div>` : ""}`;
};
const ivFeedback = r => `<div class="panel fb"><div class="row" style="align-items:baseline"><span class="big">${r.score}</span><h2>${r.score >= 75 ? "Strong answer" : r.score >= 50 ? "Decent, can be sharper" : "Needs work"}</h2></div>
  ${r.strengths.length ? `<h3>What worked</h3><ul>${r.strengths.map(s => `<li>${esc(s)}</li>`).join("")}</ul>` : ""}${r.improvements.length ? `<h3>How to improve</h3><ul>${r.improvements.map(s => `<li>${esc(s)}</li>`).join("")}</ul>` : ""}
  ${r.ai_feedback ? `<h3>AI coach</h3><p style="white-space:pre-wrap">${esc(r.ai_feedback)}</p>` : ""}<button id="ivnext">Next question</button></div>`;



V.profile = async () => {
  S.photoUrls.forEach(URL.revokeObjectURL);
  S.photoUrls = [];
  const [domains, u, photos] = await Promise.all([api("/domains"), api("/me"), api("/photos")]);
  S.user = u;
  const photoCards = await Promise.all(photos.map(async p => {
    const response = await fetch("/api/photos/" + p.id, { headers: { Authorization: "Bearer " + S.token } });
    if (!response.ok) throw new Error("Could not load a saved photo.");
    const src = URL.createObjectURL(await response.blob());
    S.photoUrls.push(src);
    return `<article class="photo-card"><img src="${src}" alt="${esc(p.filename)}"><div class="row sp"><span class="small">${esc(p.filename)}</span><button class="ghost sm" data-delete-photo="${p.id}" type="button">Remove</button></div></article>`;
  }));
  const selectedDomain = u.target_domain || "";
  const roles = selectedDomain
    ? await api("/roles?domain=" + encodeURIComponent(selectedDomain))
    : [];
  const branches = [
    "Computer Science and Engineering",
    "Information Science and Engineering",
    "Electronics and Communication Engineering",
    "Electrical and Electronics Engineering",
    "Electrical Engineering",
    "Electronics and Instrumentation Engineering",
    "Electronics and Telecommunication Engineering",
    "Telecommunication Engineering",
    "Instrumentation and Control Engineering",
    "Mechanical Engineering",
    "Civil Engineering",
    "Chemical Engineering",
    "Aerospace Engineering",
    "Aeronautical Engineering",
    "Automobile Engineering",
    "Mechatronics Engineering",
    "Industrial Engineering",
    "Manufacturing Engineering",
    "Biomedical Engineering",
    "Biotechnology",
    "Artificial Intelligence and Machine Learning",
    "Artificial Intelligence and Data Science",
    "Computer Science and Business Systems",
    "Computer Engineering",
    "Information Technology",
    "Robotics and Automation",
    "Other"
  ];
  const currentBranch = u.branch || "";
  const isKnownBranch = branches.includes(currentBranch);
  const branchIsOther = currentBranch && !isKnownBranch;
  return `
    <div class="head"><div><h1>Profile</h1>
      ${sessionStorage.getItem("placify_profile_required") === "1" ? '<div role="alert" style="margin-top:12px;padding:12px 14px;border:1px solid #e0a33a;border-radius:8px;background:#352817;color:#ffe0a3;font-weight:600">Please enter all required details in your Profile to visit other sections.</div>' : ''}
    </div></div>
    <form class="panel" id="pf">
      <div class="grid2">
        <div>
          <label for="f_name">Name <span style="color:#ff4d4f">*</span></label>
          <input id="f_name" value="${esc(u.name)}" placeholder="Enter your full name" autocomplete="name" required>
          <label for="f_college">College</label>
          <input id="f_college" value="${esc(u.college)}" placeholder="Enter your college name">
          <label for="f_branch">Engineering branch <span style="color:#ff4d4f">*</span></label>
          <select id="f_branch" required>
            <option value="">Select your engineering branch</option>
            ${branches.map(b => `<option value="${esc(b)}" ${(isKnownBranch ? currentBranch === b : b === "Other") ? "selected" : ""}>${esc(b)}</option>`).join("")}
          </select>
          <div id="branchOtherWrap" style="${branchIsOther ? "" : "display:none"}">
            <label for="f_branch_other">Enter your branch name <span style="color:#ff4d4f">*</span></label>
            <input id="f_branch_other" value="${branchIsOther ? esc(currentBranch) : ""}" placeholder="Enter your engineering branch name" ${branchIsOther ? "required" : ""}>
          </div>
          <label for="f_grad_year">Graduation year <span style="color:#ff4d4f">*</span></label>
          <input id="f_grad_year" type="number" min="2020" max="2100" value="${u.grad_year ?? ""}" placeholder="Enter your graduation year (e.g. 2027)" required>
          <label for="f_cgpa">CGPA (out of 10) <span style="color:#ff4d4f">*</span></label>
          <input id="f_cgpa" type="number" min="0" max="10" step="0.01" placeholder="Enter CGPA out of 10 (e.g. 8.63)" value="${u.cgpa ?? ""}" required>
          <small class="mute">Enter a value from 0 to 10 only.</small>
          <label for="f_tenth">10th Percentage (%)</label>
          <input id="f_tenth" type="number" min="0" max="100" step="0.01" value="${u.tenth ?? ""}" placeholder="Enter 10th percentage (optional)">
          <label for="f_twelfth">12th Percentage (%)</label>
          <input id="f_twelfth" type="number" min="0" max="100" step="0.01" value="${u.twelfth ?? ""}" placeholder="Enter 12th percentage (optional)">
        </div>
        <div>
          <label for="f_target_domain">Target domain <span style="color:#ff4d4f">*</span></label>
          <select id="f_target_domain" required>
            <option value="">Select your target engineering domain</option>
            ${domains.map(d => `<option value="${esc(d.key)}" ${d.key === selectedDomain ? "selected" : ""}>${esc(d.name)}</option>`).join("")}
          </select>
          <label for="f_target_role">Specific target role <span style="color:#ff4d4f">*</span></label>
          <select id="f_target_role" required ${selectedDomain ? "" : "disabled"}>
            <option value="">${selectedDomain ? "Select your specific target role" : "Select a target domain first"}</option>
            ${roles.map(r => `<option value="${esc(r.key)}" ${r.key === u.target_role ? "selected" : ""}>${esc(r.title)}</option>`).join("")}
          </select>
          <p class="small mute" id="rb">Select a domain to load specific engineering roles.</p>
          <label for="f_placement_date">Placement season starts <span style="color:#ff4d4f">*</span></label>
          <input id="f_placement_date" type="date" value="${esc(u.placement_date)}" aria-label="Select placement season start date" title="Select your placement season start date" required>
          <small class="mute">Select the date your placement season starts.</small>
          <label for="f_hours_per_day">Study hours per day <span style="color:#ff4d4f">*</span></label>
          <input id="f_hours_per_day" type="number" min="0.5" max="12" step="0.5" value="${u.hours_per_day ?? ""}" placeholder="Enter available study hours per day" required>
        </div>
      </div>
      <section class="profile-photos" aria-labelledby="profilePhotosTitle">
        <h3 id="profilePhotosTitle">Profile photo <span class="small mute">(optional)</span></h3>
        <p class="small mute">One passport-style JPG or PNG photo only. Maximum size: 1 MB.</p>
        ${photoCards.length
          ? `<div class="photo-grid" style="margin-top:14px">${photoCards.slice(0, 1).join("")}</div>
             <p class="small mute">Remove the current photo before uploading another.</p>`
          : `<label for="profilePhoto">Choose a photo</label>
             <div class="row">
               <input id="profilePhoto" type="file" accept="image/jpeg,image/png,.jpg,.jpeg,.png">
               <button id="uploadPhoto" type="button">Upload photo</button>
             </div>
             <p class="small mute">No photo added. You can skip this and add one later.</p>`}
      </section>
      <div class="row" style="margin-top:16px"><button type="submit">Save profile</button></div>
    </form>`;
};

/* ---------- router & events ---------- */
async function render() {
  const app = $("#app");
  if (!S.token) { app.innerHTML = authView(render.mode); return bindAuth(); }
  if (!S.user) { try { S.user = await api("/me"); } catch { return render(); } }
  if (!S.user.profile_completed && location.hash !== "#/profile") {
    sessionStorage.setItem("placify_profile_required", "1");
    location.hash = "#/profile";
    return render();
  }
  if (S.user.profile_completed && (!location.hash || location.hash === "#/" || location.hash === "#/")) {
    location.hash = "#/dashboard";
  }
  const [route, arg] = (location.hash.replace("#/", "") || "dashboard").split("/");
  const view = V[route] || V.dashboard;
  app.innerHTML = shell(route, `<div class="empty">Loading...</div>`);
  if (route === "assess" && arg && !S.quiz) { try { await startQuiz(arg); return; } catch (e) { toast(e.message); } }
  try { $("#main").innerHTML = await view(arg); } catch (e) { $("#main").innerHTML = `<div class="panel"><h3>Could not load this page</h3><p>${esc(e.message)}</p></div>`; }
  $("#logout").onclick = logout; document.title = "Placify";
}
function bindAuth() {
  $("#swap").onclick = () => { render.mode = render.mode === "register" ? "login" : "register"; render(); };
  $("#authform").onsubmit = async ev => {
    ev.preventDefault(); const reg = render.mode === "register";
    try { const d = await api(reg ? "/register" : "/login", "POST", { name: $("#n")?.value, email: $("#e").value, password: $("#p").value }); S.token = d.token; S.user = d.user; localStorage.setItem("placify_token", d.token); location.hash = d.user.profile_completed ? "#/dashboard" : "#/profile"; render(); }
    catch (e) { $("#err").textContent = e.message; }
  };
}
document.addEventListener("click", async ev => {
  const t = ev.target.closest("button, input[data-task]"); if (!t) return;
  if (t.id === "ra") busy(t, async () => { t.textContent = "Analysing..."; await api("/resume", "POST", { text: $("#rt").value }); toast("Resume analysed"); await render(); });
  if (t.id === "uploadPhoto") {
    const file = $("#profilePhoto").files[0];
    if (!file) return toast("Choose a photo to upload.");
    if (file.size > 1024 * 1024) return toast("Photo must be 1 MB or smaller.");
    if (!["image/jpeg", "image/png"].includes(file.type)) return toast("Choose a JPG or PNG photo.");
    const savedPhotos = await api("/photos");
    if (savedPhotos.length >= 1) return toast("Only one profile photo is allowed. Remove the current photo first.");
    let bitmap;
    try { bitmap = await createImageBitmap(file); }
    catch { return toast("Could not read this image. Choose a valid JPG or PNG."); }
    const aspectRatio = bitmap.width / bitmap.height;
    bitmap.close();
    if (Math.abs(aspectRatio - 7 / 9) > 0.02) return toast("Choose a portrait photo with passport-style 35:45 proportions.");
    await busy(t, async () => {
      t.textContent = "Uploading...";
      const response = await fetch("/api/photos", { method: "POST", headers: { "Content-Type": file.type, "X-File-Name": encodeURIComponent(file.name), Authorization: "Bearer " + S.token }, body: file });
      const result = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(result.error || "Photo upload failed.");
      toast("Photo added to your profile.");
      await render();
    });
  }
  if (t.dataset.deletePhoto) busy(t, async () => {
    await api("/photos/" + t.dataset.deletePhoto, "DELETE");
    toast("Photo removed.");
    await render();
  });
  
    if (t.id === "uploadPdf") {
    const file = $("#pdfResume").files[0];

    if (!file) {
      toast("Please select a PDF resume first.");
      return;
    }

    if (file.type !== "application/pdf" && !file.name.toLowerCase().endsWith(".pdf")) {
      toast("Please select a PDF file.");
      return;
    }

    if (file.size > 5 * 1024 * 1024) {
      toast("PDF must be 5 MB or smaller.");
      return;
    }

    await busy(t, async () => {
      t.textContent = "Uploading...";

      const response = await fetch("/api/resume/pdf", {
        method: "POST",
        headers: {
          "Content-Type": "application/pdf",
          ...(S.token ? { Authorization: "Bearer " + S.token } : {})
        },
        body: file
      });

      const result = await response.json().catch(() => ({}));

      if (!response.ok) {
        throw new Error(result.error || "PDF upload failed.");
      }

      toast("PDF resume analysed successfully.");
      await render();
    });
  }

  if (t.id === "careerSearch") {
    const input = $("#careerQuery");
    const results = $("#careerResults");
    const query = input.value.trim();

    if (query.length < 2) {
      results.innerHTML = '<p class="mute">Enter at least two characters.</p>';
      return;
    }

    await busy(t, async () => {
      results.innerHTML = '<p class="mute">Searching...</p>';

      const items = await api(
        "/occupations?q=" + encodeURIComponent(query)
      );

      if (!items.length) {
        results.innerHTML = '<p class="empty">No occupations found.</p>';
        return;
      }


      results.innerHTML = items.map(item => `
        <div class="act" style="margin-bottom:10px">
          <b>${esc(item.title)}</b>
          <p class="small mute">${esc(item.domain_name || "Engineering")}</p>
          <p>${esc(item.description || "No description available.")}</p>
          <details>
            <summary>Alternative titles</summary>
            <p class="small">${esc(
              (item.alternative_titles || "").replace(/\n/g, ", ")
            )}</p>
          </details>
          <button
            type="button"
            class="career-skills-btn"
            data-career-uri="${esc(item.uri)}"
          >View Skills</button>
          <div class="career-skills" hidden></div>
        </div>
      `).join("");

    });
  }

  
  if (t.classList.contains("career-skills-btn")) {
    const card = t.closest(".act");
    const skillsBox = card.querySelector(".career-skills");
    const uri = t.dataset.careerUri;

    await busy(t, async () => {
      skillsBox.hidden = false;
      skillsBox.innerHTML = '<p class="mute">Loading skills...</p>';

      const result = await api(
        "/occupation-skills?uri=" + encodeURIComponent(uri)
      );

      skillsBox.innerHTML = `
        <h3>${esc(result.occupation)} — Skills (${result.skill_count})</h3>
        <ul>
          ${result.skills.map(skill => `
            <li>${esc(skill.name)}</li>
          `).join("")}
        </ul>
      `;
    });

    return;
  }


  if (t.id === "jm") busy(t, async () => { t.textContent = "Matching..."; const r = await api("/match", "POST", { jd: $("#jd").value, keywords: $("#jkw").value, title: $("#jt").value }); $("#mres").innerHTML = matchResult(r); $("#mres").scrollIntoView({ behavior: "smooth" }); });
  if (t.dataset.start) busy(t, () => startQuiz(t.dataset.start));
  if (t.dataset.pick != null) { const q = S.quiz; q.answers[q.questions[q.i].id] = +t.dataset.pick; $("#main").innerHTML = quizView(); }
  if (t.id === "qprev") { S.quiz.i--; $("#main").innerHTML = quizView(); }
  if (t.id === "qnext") {
    const q = S.quiz;
    if (q.i < q.questions.length - 1) { q.i++; $("#main").innerHTML = quizView(); }
    else busy(t, async () => { const r = await api("/assessment/submit", "POST", { topic: q.topic, answers: Object.fromEntries(q.questions.map(x => [x.id, q.answers[x.id] ?? null])) }); S.quiz = null; $("#main").innerHTML = quizResult(r); });
  }
  if (t.id === "qquit" || t.id === "qdone") { S.quiz = null; if (location.hash === "#/assess") render(); else location.hash = "#/assess"; }
  if (t.id === "pg") busy(t, async () => { t.textContent = "Building..."; await api("/plan", "POST"); await render(); toast("Plan generated"); });
  if (t.dataset.task) { try { await api(`/plan/task/${t.dataset.task}/toggle`, "POST"); await render(); } catch (e) { toast(e.message); } }
  if (t.dataset.iv != null) loadIv(t.dataset.iv, "");
  if (t.id === "ivskip" || t.id === "ivnext") loadIv("", "");
  if (t.id === "ivsub") busy(t, async () => { t.textContent = "Scoring..."; const r = await api("/interview/evaluate", "POST", { id: S.iv.id, answer: $("#ans").value }); $("#ivfb").innerHTML = ivFeedback(r); t.disabled = true; $("#ivfb").scrollIntoView({ behavior: "smooth" }); });
});
async function loadIv(kind, skill) { try { S.iv = await api(`/interview/next?kind=${encodeURIComponent(kind)}&skill=${encodeURIComponent(skill)}`); await render(); } catch (e) { toast(e.message); } }
document.addEventListener("change", ev => {
  if (ev.target.id === "ivs" && ev.target.value) loadIv("technical", ev.target.value);
  if (ev.target.id === "rf") { const f = ev.target.files[0]; if (f) f.text().then(x => $("#rt").value = x); }
});
document.addEventListener("input", ev => { if (ev.target.id === "ans") $("#wc").textContent = (ev.target.value.trim().split(/\s+/).filter(Boolean).length) + " words"; });
document.addEventListener("change", async ev => {
  if (ev.target.id === "f_branch") {
    const isOther = ev.target.value === "Other";
    const wrap = $("#branchOtherWrap");
    const other = $("#f_branch_other");
    wrap.style.display = isOther ? "" : "none";
    other.required = isOther;
    if (!isOther) other.value = "";
    else other.focus();
    return;
  }
  if (ev.target.id !== "f_target_domain") return;
  const roleSelect = $("#f_target_role");
  roleSelect.disabled = true;
  roleSelect.innerHTML = '<option value="">Loading specific roles...</option>';
  try {
    const roles = await api("/roles?domain=" + encodeURIComponent(ev.target.value));
    roleSelect.innerHTML = '<option value="">Select your specific target role</option>' +
      roles.map(r => `<option value="${esc(r.key)}">${esc(r.title)}</option>`).join("");
    if (!roles.length) roleSelect.innerHTML = '<option value="">No specific roles available for this domain</option>';
    roleSelect.disabled = !roles.length;
  } catch (e) {
    roleSelect.innerHTML = '<option value="">Could not load roles. Please try again.</option>';
    toast(e.message);
  }
});
document.addEventListener("submit", async ev => {
  if (ev.target.id !== "pf") return; ev.preventDefault();const b = {};

[
  "name",
  "college",
  "branch",
  "grad_year",
  "cgpa",
  "tenth",
  "twelfth",
  "target_domain",
  "target_role",
  "placement_date",
  "hours_per_day"
].forEach(k => {
  b[k] = $("#f_" + k).value;
});
  if (b.branch === "Other") {
    b.branch = $("#f_branch_other").value.trim();
    if (!b.branch) {
      $("#f_branch_other").focus();
      $("#f_branch_other").reportValidity();
      return;
    }
  }

  try {
    if (b.cgpa.trim() === "" || !Number.isFinite(Number(b.cgpa)) || Number(b.cgpa) < 0 || Number(b.cgpa) > 10) {
      $("#f_cgpa").setCustomValidity("Please enter CGPA out of 10 (valid range: 0–10).");
      $("#f_cgpa").reportValidity();
      $("#f_cgpa").focus();
      return;
    }
    $("#f_cgpa").setCustomValidity("");
    S.user = await api("/profile", "PUT", b);
    if (!S.user.profile_completed) throw new Error("Please enter all necessary fields first. Complete every required field and select a valid target role.");
    sessionStorage.removeItem("placify_profile_required");
    toast("Profile saved. Welcome to your dashboard!");
    location.hash = "#/dashboard";
    await render();
  } catch (e) { toast(e.message); }
});
window.addEventListener("hashchange", () => { if (!location.hash.startsWith("#/assess")) S.quiz = null; if (location.hash !== "#/interview") S.iv = null; render(); });
render();
