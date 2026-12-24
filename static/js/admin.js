/* Admin Studio Client Controller — Login, Content Editing, Photo Upload, Messages */

(() => {
  "use strict";

  const toastEl = document.getElementById("toast");
  const toastText = document.getElementById("toast-text");
  let toastTimer = null;

  function showToast(msg) {
    if (!toastEl || !toastText) return;
    toastText.textContent = msg;
    toastEl.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toastEl.classList.remove("show"), 3400);
  }

  /* Theme toggle on /admin */
  const themeBtn = document.getElementById("admin-theme-toggle");
  if (themeBtn) {
    themeBtn.addEventListener("click", () => {
      const next =
        document.documentElement.getAttribute("data-theme") === "light"
          ? "dark"
          : "light";
      document.documentElement.setAttribute("data-theme", next);
      try {
        localStorage.setItem("portfolio-theme", next);
      } catch {}
    });
  }

  /* Login Form */
  const loginForm = document.getElementById("login-form");
  if (loginForm) {
    loginForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const status = document.getElementById("login-status");
      const btn = document.getElementById("login-btn");
      const pw = document.getElementById("admin-password").value;
      status.className = "form-status";
      btn.disabled = true;
      try {
        const res = await fetch("/admin/login", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ password: pw }),
        });
        const data = await res.json().catch(() => ({}));
        if (res.ok && data.ok) {
          window.location.reload();
        } else {
          status.className = "form-status show error";
          status.textContent = data.error || "Login failed.";
        }
      } catch {
        status.className = "form-status show error";
        status.textContent = "Network error. Please try again.";
      } finally {
        btn.disabled = false;
      }
    });
    return;
  }

  /* Authenticated Dashboard */
  const BOOT = window.ADMIN_BOOTSTRAP;
  if (!BOOT) return;

  const CSRF = BOOT.csrfToken;
  let state = JSON.parse(JSON.stringify(BOOT.data || {}));

  const apiHeaders = (isJson = true) => {
    const h = { "X-CSRF-Token": CSRF };
    if (isJson) h["Content-Type"] = "application/json";
    return h;
  };

  /* Tabs */
  const tabs = document.querySelectorAll("[data-tab]");
  const panels = document.querySelectorAll("[data-panel]");
  tabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      const target = tab.getAttribute("data-tab");
      tabs.forEach((t) => t.classList.toggle("active", t === tab));
      panels.forEach((p) =>
        p.classList.toggle("active", p.getAttribute("data-panel") === target)
      );
      if (target === "messages") loadMessages();
    });
  });

  /* Helpers */
  const $ = (id) => document.getElementById(id);
  const esc = (s) =>
    String(s ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");

  /* Populate Form Fields */
  function populateFields() {
    $("f-full-name").value = state.full_name || "";
    $("f-brand-name").value = state.brand_name || "";
    $("f-first-line").value = state.first_line_name || "";
    $("f-last-line").value = state.last_line_name || "";
    $("f-brand-mark").value = state.brand_mark || "";
    $("f-greeting").value = state.greeting || "";
    $("f-availability").value = state.availability || "";
    $("f-roles").value = (state.roles || []).join("\n");
    $("f-hero-summary").value = state.hero_summary || "";
    $("f-email").value = state.email || "";
    $("f-github-handle").value = state.github_handle || "";
    $("f-github-url").value = state.github_url || "";
    $("f-linkedin-url").value = state.linkedin_url || "";

    $("f-about-heading").value = state.about_heading || "";
    $("f-about-paragraphs").value = (state.about_paragraphs || []).join("\n\n");
    $("f-career-objective").value = state.career_objective || "";

    const edu = state.education || {};
    $("f-edu-degree").value = edu.degree || "";
    $("f-edu-college").value = edu.college || "";
    $("f-edu-year").value = edu.academic_year || "";
    $("f-edu-status").value = edu.status || "";
    $("f-edu-desc").value = edu.description || "";
    $("f-edu-coursework").value = (edu.coursework || []).join(", ");
    $("f-edu-focus").value = (edu.focus_areas || []).join("\n");

    const res = state.resume || {};
    $("f-resume-heading").value = res.heading || "";
    $("f-resume-updated").value = res.updated_label || "";
    $("f-resume-summary").value = res.summary || "";

    const con = state.contact || {};
    $("f-avail-heading").value = con.availability_heading || "";
    $("f-avail-text").value = con.availability_text || "";

    renderSkills();
    renderProjects();
  }

  /* Collect Form Fields back into State */
  function collectFields() {
    state.full_name = $("f-full-name").value.trim();
    state.brand_name = $("f-brand-name").value.trim();
    state.first_line_name = $("f-first-line").value.trim();
    state.last_line_name = $("f-last-line").value.trim();
    state.brand_mark = $("f-brand-mark").value.trim();
    state.greeting = $("f-greeting").value.trim();
    state.availability = $("f-availability").value.trim();
    state.roles = $("f-roles")
      .value.split("\n")
      .map((x) => x.trim())
      .filter(Boolean);
    state.hero_summary = $("f-hero-summary").value.trim();
    state.email = $("f-email").value.trim();
    state.github_handle = $("f-github-handle").value.trim();
    state.github_url = $("f-github-url").value.trim();
    state.linkedin_url = $("f-linkedin-url").value.trim();

    state.about_heading = $("f-about-heading").value.trim();
    state.about_paragraphs = $("f-about-paragraphs")
      .value.split(/\n\s*\n/)
      .map((x) => x.trim())
      .filter(Boolean);
    state.career_objective = $("f-career-objective").value.trim();

    state.education = {
      ...(state.education || {}),
      degree: $("f-edu-degree").value.trim(),
      college: $("f-edu-college").value.trim(),
      academic_year: $("f-edu-year").value.trim(),
      status: $("f-edu-status").value.trim(),
      description: $("f-edu-desc").value.trim(),
      coursework: $("f-edu-coursework")
        .value.split(",")
        .map((x) => x.trim())
        .filter(Boolean),
      focus_areas: $("f-edu-focus")
        .value.split("\n")
        .map((x) => x.trim())
        .filter(Boolean),
    };

    state.resume = {
      heading: $("f-resume-heading").value.trim(),
      updated_label: $("f-resume-updated").value.trim(),
      summary: $("f-resume-summary").value.trim(),
    };

    state.contact = {
      availability_heading: $("f-avail-heading").value.trim(),
      availability_text: $("f-avail-text").value.trim(),
    };
  }

  /* Skills Repeater */
  function renderSkills() {
    const wrap = $("skills-editor-list");
    wrap.innerHTML = "";
    (state.skills || []).forEach((sk, idx) => {
      const card = document.createElement("div");
      card.className = "repeater-item";
      card.innerHTML = `
        <div class="repeater-head">
          <span class="repeater-title">${esc(sk.name || "New Skill")}</span>
          <button type="button" class="btn-danger-sm" data-del-skill="${idx}">Remove</button>
        </div>
        <div class="form-row">
          <div class="form-group">
            <label>Skill Name</label>
            <input type="text" class="form-control" data-sk="${idx}:name" value="${esc(sk.name)}">
          </div>
          <div class="form-group">
            <label>Proficiency (0–100%)</label>
            <input type="number" min="0" max="100" class="form-control" data-sk="${idx}:level" value="${esc(sk.level)}">
          </div>
        </div>
        <div class="form-row">
          <div class="form-group">
            <label>Category (frontend / backend / core)</label>
            <input type="text" class="form-control" data-sk="${idx}:category" value="${esc(sk.category)}">
          </div>
          <div class="form-group">
            <label>Badge Label</label>
            <input type="text" class="form-control" data-sk="${idx}:badge" value="${esc(sk.badge)}">
          </div>
        </div>
        <div class="form-group" style="margin-bottom:0;">
          <label>Description</label>
          <input type="text" class="form-control" data-sk="${idx}:description" value="${esc(sk.description)}">
        </div>
      `;
      wrap.appendChild(card);
    });

    wrap.querySelectorAll("[data-sk]").forEach((inp) => {
      inp.addEventListener("input", () => {
        const [i, k] = inp.getAttribute("data-sk").split(":");
        state.skills[Number(i)][k] = k === "level" ? Number(inp.value) : inp.value;
      });
    });
    wrap.querySelectorAll("[data-del-skill]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.skills.splice(Number(btn.getAttribute("data-del-skill")), 1);
        renderSkills();
      });
    });
  }

  $("add-skill-btn").addEventListener("click", () => {
    state.skills = state.skills || [];
    state.skills.push({
      name: "New Skill",
      category: "frontend",
      badge: "Skill",
      accent: "blue",
      color: "#38bdf8",
      level: 80,
      icon: "code",
      description: "Describe how you use this skill.",
    });
    renderSkills();
  });

  /* Projects Repeater */
  function renderProjects() {
    const wrap = $("projects-editor-list");
    wrap.innerHTML = "";
    (state.projects || []).forEach((pr, idx) => {
      const card = document.createElement("div");
      card.className = "repeater-item";
      card.innerHTML = `
        <div class="repeater-head">
          <span class="repeater-title">${esc(pr.title || "New Project")}</span>
          <button type="button" class="btn-danger-sm" data-del-proj="${idx}">Remove</button>
        </div>
        <div class="form-row">
          <div class="form-group">
            <label>Project Title</label>
            <input type="text" class="form-control" data-pr="${idx}:title" value="${esc(pr.title)}">
          </div>
          <div class="form-group">
            <label>Category</label>
            <input type="text" class="form-control" data-pr="${idx}:category" value="${esc(pr.category)}">
          </div>
        </div>
        <div class="form-row">
          <div class="form-group">
            <label>Year</label>
            <input type="text" class="form-control" data-pr="${idx}:year" value="${esc(pr.year)}">
          </div>
          <div class="form-group">
            <label>Tech Tags (comma-separated)</label>
            <input type="text" class="form-control" data-pr="${idx}:tech" value="${esc((pr.tech || []).join(", "))}">
          </div>
        </div>
        <div class="form-row">
          <div class="form-group">
            <label>GitHub URL</label>
            <input type="url" class="form-control" data-pr="${idx}:github_url" value="${esc(pr.github_url)}">
          </div>
          <div class="form-group">
            <label>Button Label</label>
            <input type="text" class="form-control" data-pr="${idx}:github_label" value="${esc(pr.github_label)}">
          </div>
        </div>
        <div class="form-group">
          <label>Description</label>
          <textarea class="form-control" rows="2" data-pr="${idx}:description">${esc(pr.description)}</textarea>
        </div>
        <div class="form-group">
          <label>Highlights (one per line)</label>
          <textarea class="form-control" rows="3" data-pr="${idx}:highlights">${esc((pr.highlights || []).join("\n"))}</textarea>
        </div>
        <div class="form-row">
          <div class="form-group" style="margin-bottom:0;">
            <label>Problem Statement (Case Study Modal)</label>
            <textarea class="form-control" rows="2" data-pr="${idx}:problem">${esc(pr.problem)}</textarea>
          </div>
          <div class="form-group" style="margin-bottom:0;">
            <label>Solution (Case Study Modal)</label>
            <textarea class="form-control" rows="2" data-pr="${idx}:solution">${esc(pr.solution)}</textarea>
          </div>
        </div>
      `;
      wrap.appendChild(card);
    });

    wrap.querySelectorAll("[data-pr]").forEach((inp) => {
      inp.addEventListener("input", () => {
        const [i, k] = inp.getAttribute("data-pr").split(":");
        const p = state.projects[Number(i)];
        if (k === "tech") {
          p.tech = inp.value.split(",").map((x) => x.trim()).filter(Boolean);
        } else if (k === "highlights") {
          p.highlights = inp.value.split("\n").map((x) => x.trim()).filter(Boolean);
        } else {
          p[k] = inp.value;
        }
      });
    });
    wrap.querySelectorAll("[data-del-proj]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.projects.splice(Number(btn.getAttribute("data-del-proj")), 1);
        renderProjects();
      });
    });
  }

  $("add-project-btn").addEventListener("click", () => {
    state.projects = state.projects || [];
    state.projects.push({
      id: `project-${Date.now()}`,
      title: "New Project",
      category: "Full Stack",
      filter_tags: "fullstack platform",
      accent: "blue",
      mockup: "generic",
      year: "2026–2027",
      url_label: "new-project.app",
      description: "Short overview of what this project accomplishes.",
      highlights: ["Key feature 1", "Key feature 2"],
      tech: ["Python", "HTML5", "CSS3", "JavaScript"],
      github_url: state.github_url || "",
      github_label: "View Source",
      problem: "",
      solution: "",
      modules: [],
    });
    renderProjects();
  });

  /* Save All */
  async function saveAll() {
    collectFields();
    const btn = $("save-all-btn");
    btn.disabled = true;
    try {
      const res = await fetch("/admin/api/portfolio", {
        method: "PUT",
        headers: apiHeaders(true),
        body: JSON.stringify(state),
      });
      const data = await res.json().catch(() => ({}));
      if (res.ok && data.ok) {
        state = data.data;
        showToast("Saved! Open View Site to see updates.");
      } else {
        showToast(data.error || "Failed to save changes.");
      }
    } catch {
      showToast("Network error while saving.");
    } finally {
      btn.disabled = false;
    }
  }
  $("save-all-btn").addEventListener("click", saveAll);

  /* Profile Photo Upload / Delete */
  const photoInput = $("photo-input");
  const photoDropzone = $("photo-dropzone");
  const photoLabel = $("photo-file-label");
  const previewBox = $("photo-preview-box");
  let selectedPhotoFile = null;

  function pickPhoto(file) {
    if (!file) return;
    selectedPhotoFile = file;
    photoLabel.textContent = `Selected: ${file.name} (${Math.round(file.size / 1024)} KB)`;
    const url = URL.createObjectURL(file);
    previewBox.innerHTML = `<img src="${url}" alt="Selected portrait preview">`;
  }

  photoInput.addEventListener("change", () => pickPhoto(photoInput.files[0]));
  ["dragover", "dragenter"].forEach((ev) => {
    photoDropzone.addEventListener(ev, (e) => {
      e.preventDefault();
      photoDropzone.classList.add("dragover");
    });
  });
  ["dragleave", "drop"].forEach((ev) => {
    photoDropzone.addEventListener(ev, (e) => {
      e.preventDefault();
      photoDropzone.classList.remove("dragover");
      if (ev === "drop" && e.dataTransfer?.files?.[0]) {
        pickPhoto(e.dataTransfer.files[0]);
      }
    });
  });

  $("upload-photo-btn").addEventListener("click", async () => {
    if (!selectedPhotoFile) {
      showToast("Choose an image first.");
      return;
    }
    const fd = new FormData();
    fd.append("photo", selectedPhotoFile);
    try {
      const res = await fetch("/admin/api/photo", {
        method: "POST",
        headers: apiHeaders(false),
        body: fd,
      });
      const data = await res.json().catch(() => ({}));
      if (res.ok && data.ok) {
        previewBox.innerHTML = `<img src="${data.photo_url}" alt="Profile photo">`;
        photoLabel.textContent = "Uploaded and active on your portfolio!";
        selectedPhotoFile = null;
        showToast("Profile photo uploaded!");
      } else {
        showToast(data.error || "Upload failed.");
      }
    } catch {
      showToast("Upload failed. Check file size (< 2 MB).");
    }
  });

  $("delete-photo-btn").addEventListener("click", async () => {
    try {
      const res = await fetch("/admin/api/photo", {
        method: "DELETE",
        headers: apiHeaders(false),
      });
      if (res.ok) {
        previewBox.innerHTML = `<div class="photo-empty"><span>${esc(state.brand_mark || "HC")}</span><small>No photo uploaded yet</small></div>`;
        photoLabel.textContent = "Photo removed.";
        showToast("Profile photo removed.");
      }
    } catch {
      showToast("Could not remove photo.");
    }
  });

  /* Messages */
  async function loadMessages() {
    const list = $("messages-list");
    list.innerHTML = `<p class="helper-text">Loading messages...</p>`;
    try {
      const res = await fetch("/admin/api/messages", { headers: apiHeaders(false) });
      const data = await res.json();
      const rows = data.messages || [];
      if (!rows.length) {
        list.innerHTML = `<p class="helper-text">No contact messages yet.</p>`;
        return;
      }
      list.innerHTML = "";
      rows.forEach((m) => {
        const el = document.createElement("div");
        el.className = "message-card";
        el.innerHTML = `
          <div class="message-head">
            <div>
              <strong>${esc(m.subject)}</strong>
              <div class="message-meta">${esc(m.name)} &lt;${esc(m.email)}&gt; · ${esc(m.created_at)}</div>
            </div>
            <button type="button" class="btn-danger-sm" data-del-msg="${m.id}">Delete</button>
          </div>
          <div class="message-body">${esc(m.message)}</div>
        `;
        list.appendChild(el);
      });
      list.querySelectorAll("[data-del-msg]").forEach((btn) => {
        btn.addEventListener("click", async () => {
          const id = btn.getAttribute("data-del-msg");
          await fetch(`/admin/api/messages/${id}`, {
            method: "DELETE",
            headers: apiHeaders(false),
          });
          showToast("Message deleted.");
          loadMessages();
        });
      });
    } catch {
      list.innerHTML = `<p class="helper-text">Could not load messages.</p>`;
    }
  }
  $("refresh-messages-btn").addEventListener("click", loadMessages);

  /* Backup Export / Import / Reset */
  $("export-json-btn").addEventListener("click", () => {
    collectFields();
    const blob = new Blob([JSON.stringify(state, null, 2)], {
      type: "application/json",
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "portfolio-backup.json";
    a.click();
    URL.revokeObjectURL(url);
    showToast("Exported portfolio-backup.json");
  });

  $("import-json-input").addEventListener("change", async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const text = await file.text();
      const parsed = JSON.parse(text);
      state = parsed;
      populateFields();
      await saveAll();
      showToast("Imported JSON backup!");
    } catch {
      showToast("Invalid JSON file.");
    }
  });

  $("reset-defaults-btn").addEventListener("click", async () => {
    if (!confirm("Reset all text fields back to default portfolio content?")) return;
    const res = await fetch("/admin/api/portfolio/reset", {
      method: "POST",
      headers: apiHeaders(false),
    });
    const data = await res.json();
    if (res.ok && data.ok) {
      state = data.data;
      populateFields();
      showToast("Reset to default content.");
    }
  });

  /* Logout */
  $("logout-btn").addEventListener("click", async () => {
    await fetch("/admin/logout", {
      method: "POST",
      headers: apiHeaders(true),
    });
    window.location.href = "/admin";
  });

  populateFields();
})();
