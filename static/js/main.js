/* ==========================================================================
   Hari Chakradhar Gollapalli — Portfolio Interactions & Animations
   Clean vanilla ES6+ · Accessible · Performance-first
   ========================================================================== */

(() => {
  "use strict";

  const prefersReducedMotion = window.matchMedia(
    "(prefers-reduced-motion: reduce)"
  ).matches;

  const GITHUB_URL = "https://github.com/harigollapalli729-dot";
  const CONTACT_EMAIL = "harigollapalli729@gmail.com";

  /* ------------------------------------------------------------------------
     Project Case Study Data (for interactive modal)
     ------------------------------------------------------------------------ */
  const PROJECT_DETAILS = {
    agriculture: {
      title: "Smart Agriculture Management System",
      category: "Full Stack · Smart Systems",
      year: "2026–2027",
      problem:
        "Small and mid-scale farmers often rely on manual guesswork for irrigation, soil monitoring, and seasonal crop planning, resulting in wasted water, delayed pest intervention, and inconsistent yields.",
      solution:
        "Designed an intuitive, web-based management dashboard combining Python backend logic, relational SQL storage, and a clean responsive frontend to track crop status, monitor simulated soil/weather metrics, and deliver actionable irrigation and fertilizer recommendations.",
      modules: [
        "Unified crop & plot monitoring dashboard with real-time status cards",
        "Soil moisture, humidity, and temperature tracking with threshold alerts",
        "Weather-aware irrigation planner and fertilizer schedule tracker",
        "Structured SQL database storing crop history, field logs, and seasonal insights",
        "Mobile-responsive interface crafted for quick checks in the field",
      ],
      stack: ["Python", "HTML5", "CSS3", "JavaScript", "SQL"],
      githubLabel: "View Source on GitHub",
      githubUrl: "https://github.com/harigollapalli729-dot/agrismart",
    },
    hostel: {
      title: "Hostel Management Website",
      category: "Full Stack · Web Platform",
      year: "2026–2027",
      problem:
        "Managing student room allocations, fee tracking, attendance, and maintenance requests with paper registers or scattered spreadsheets causes errors, slow approvals, and poor visibility for both wardens and students.",
      solution:
        "Built a full-stack hostel operations platform using PHP and SQL on the server side with a sleek HTML5/CSS3/JavaScript interface, streamlining room allocation, resident records, payment status tracking, and complaint resolution from one portal.",
      modules: [
        "Student registration, profile management, and room/bed allocation board",
        "Occupancy analytics showing available beds across blocks and floors",
        "Fee payment status ledger with clear paid/pending indicators",
        "Digital complaint & maintenance ticket workflow for faster resolution",
        "Warden-friendly admin panel for daily attendance and mess coordination",
      ],
      stack: ["HTML5", "CSS3", "JavaScript", "PHP", "SQL"],
      githubLabel: "Explore GitHub Profile",
      githubUrl: GITHUB_URL,
    },
  };

  /* ------------------------------------------------------------------------
     Toast Notification Helper
     ------------------------------------------------------------------------ */
  const toastEl = document.getElementById("toast");
  const toastText = document.getElementById("toast-text");
  let toastTimer = null;

  function showToast(message) {
    if (!toastEl || !toastText) return;
    toastText.textContent = message;
    toastEl.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      toastEl.classList.remove("show");
    }, 3400);
  }

  /* ------------------------------------------------------------------------
     Header Scroll State & Reading Progress Bar
     ------------------------------------------------------------------------ */
  const header = document.getElementById("site-header");
  const progressBar = document.getElementById("scroll-progress");

  function updateScrollUI() {
    const scrollTop = window.scrollY;
    const docHeight =
      document.documentElement.scrollHeight - window.innerHeight;

    if (header) {
      header.classList.toggle("scrolled", scrollTop > 24);
    }
    if (progressBar && docHeight > 0) {
      const pct = Math.min(100, Math.max(0, (scrollTop / docHeight) * 100));
      progressBar.style.width = `${pct.toFixed(2)}%`;
    }
  }

  window.addEventListener("scroll", updateScrollUI, { passive: true });
  updateScrollUI();

  /* ------------------------------------------------------------------------
     Mobile Navigation Drawer
     ------------------------------------------------------------------------ */
  const navToggle = document.getElementById("nav-toggle");
  const mobileNav = document.getElementById("mobile-nav");
  const mobileLinks = document.querySelectorAll(".mobile-nav-link");

  function setMenuOpen(isOpen) {
    if (!navToggle || !mobileNav) return;
    navToggle.setAttribute("aria-expanded", String(isOpen));
    mobileNav.classList.toggle("open", isOpen);
    mobileNav.setAttribute("aria-hidden", String(!isOpen));
    document.body.classList.toggle("menu-open", isOpen);
  }

  if (navToggle) {
    navToggle.addEventListener("click", () => {
      const expanded = navToggle.getAttribute("aria-expanded") === "true";
      setMenuOpen(!expanded);
    });
  }

  mobileLinks.forEach((link) => {
    link.addEventListener("click", () => setMenuOpen(false));
  });

  /* ------------------------------------------------------------------------
     Active Navigation Link Spy
     ------------------------------------------------------------------------ */
  const sections = document.querySelectorAll("main section[id]");
  const navLinks = document.querySelectorAll(".nav-link, .mobile-nav-link");

  if ("IntersectionObserver" in window && sections.length > 0) {
    const spyObserver = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          const id = entry.target.id;
          navLinks.forEach((link) => {
            const href = link.getAttribute("href");
            link.classList.toggle("active", href === `#${id}`);
          });
        });
      },
      { rootMargin: "-38% 0px -52% 0px", threshold: 0 }
    );
    sections.forEach((section) => spyObserver.observe(section));
  }

  /* ------------------------------------------------------------------------
     Hero Role Typewriter Animation
     ------------------------------------------------------------------------ */
  const roleTarget = document.getElementById("typed-role");
  const roles = [
    "Full Stack Developer",
    "Frontend Developer",
    "CSE (AI) Diploma Scholar",
    "Python & Web Builder",
  ];

  if (roleTarget) {
    if (prefersReducedMotion) {
      roleTarget.textContent = roles[0];
    } else {
      let roleIdx = 0;
      let charIdx = roles[0].length;
      let deleting = true;

      function tickTypewriter() {
        const current = roles[roleIdx];
        if (!deleting) {
          charIdx += 1;
          roleTarget.textContent = current.slice(0, charIdx);
          if (charIdx === current.length) {
            deleting = true;
            setTimeout(tickTypewriter, 2000);
            return;
          }
          setTimeout(tickTypewriter, 62);
        } else {
          charIdx -= 1;
          roleTarget.textContent = current.slice(0, charIdx);
          if (charIdx === 0) {
            deleting = false;
            roleIdx = (roleIdx + 1) % roles.length;
            setTimeout(tickTypewriter, 320);
            return;
          }
          setTimeout(tickTypewriter, 34);
        }
      }

      setTimeout(tickTypewriter, 2200);
    }
  }

  /* ------------------------------------------------------------------------
     Glass Card Mouse Spotlight & Subtle Terminal Tilt
     ------------------------------------------------------------------------ */
  const spotlightCards = document.querySelectorAll(".glass-card");
  if (!prefersReducedMotion && window.matchMedia("(pointer: fine)").matches) {
    spotlightCards.forEach((card) => {
      card.addEventListener("mousemove", (event) => {
        const rect = card.getBoundingClientRect();
        const x = event.clientX - rect.left;
        const y = event.clientY - rect.top;
        card.style.setProperty("--mouse-x", `${x}px`);
        card.style.setProperty("--mouse-y", `${y}px`);
      });
    });

    const terminalCard = document.getElementById("terminal-card");
    if (terminalCard) {
      terminalCard.addEventListener("mousemove", (event) => {
        const rect = terminalCard.getBoundingClientRect();
        const px = (event.clientX - rect.left) / rect.width - 0.5;
        const py = (event.clientY - rect.top) / rect.height - 0.5;
        terminalCard.style.transform = `rotateY(${(px * 7).toFixed(2)}deg) rotateX(${(-py * 7).toFixed(2)}deg)`;
      });
      terminalCard.addEventListener("mouseleave", () => {
        terminalCard.style.transform = "rotateY(0deg) rotateX(0deg)";
      });
    }
  }

  /* ------------------------------------------------------------------------
     Subtle Ambient Particle Network Canvas
     ------------------------------------------------------------------------ */
  const canvas = document.getElementById("particles-canvas");
  if (canvas && !prefersReducedMotion) {
    const ctx = canvas.getContext("2d");
    let width = 0;
    let height = 0;
    let animationId = null;
    const particles = [];

    function resizeCanvas() {
      width = canvas.width = window.innerWidth;
      height = canvas.height = window.innerHeight;
      const targetCount = Math.min(46, Math.max(18, Math.floor(width / 36)));
      particles.length = 0;
      for (let i = 0; i < targetCount; i += 1) {
        particles.push({
          x: Math.random() * width,
          y: Math.random() * height,
          vx: (Math.random() - 0.5) * 0.28,
          vy: (Math.random() - 0.5) * 0.28,
          r: Math.random() * 1.6 + 0.6,
          hue: i % 3 === 0 ? "168, 85, 247" : "56, 189, 248",
        });
      }
    }

    function drawParticles() {
      ctx.clearRect(0, 0, width, height);

      for (let i = 0; i < particles.length; i += 1) {
        const p = particles[i];
        p.x += p.vx;
        p.y += p.vy;

        if (p.x < -10) p.x = width + 10;
        if (p.x > width + 10) p.x = -10;
        if (p.y < -10) p.y = height + 10;
        if (p.y > height + 10) p.y = -10;

        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(${p.hue}, 0.48)`;
        ctx.fill();

        for (let j = i + 1; j < particles.length; j += 1) {
          const q = particles[j];
          const dx = p.x - q.x;
          const dy = p.y - q.y;
          const dist = Math.hypot(dx, dy);
          if (dist < 130) {
            ctx.beginPath();
            ctx.moveTo(p.x, p.y);
            ctx.lineTo(q.x, q.y);
            ctx.strokeStyle = `rgba(99, 102, 241, ${(1 - dist / 130) * 0.14})`;
            ctx.lineWidth = 0.8;
            ctx.stroke();
          }
        }
      }

      animationId = window.requestAnimationFrame(drawParticles);
    }

    resizeCanvas();
    drawParticles();

    let resizeTimer;
    window.addEventListener("resize", () => {
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(resizeCanvas, 180);
    });

    document.addEventListener("visibilitychange", () => {
      if (document.hidden && animationId) {
        window.cancelAnimationFrame(animationId);
        animationId = null;
      } else if (!document.hidden && !animationId) {
        drawParticles();
      }
    });
  }

  /* ------------------------------------------------------------------------
     Scroll Reveal & Skill Meter Animations
     ------------------------------------------------------------------------ */
  const revealEls = document.querySelectorAll(".reveal");
  const meterFills = document.querySelectorAll(".meter-fill");

  if ("IntersectionObserver" in window && !prefersReducedMotion) {
    const revealObserver = new IntersectionObserver(
      (entries, observer) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          entry.target.classList.add("in-view");
          observer.unobserve(entry.target);
        });
      },
      { threshold: 0.12 }
    );
    revealEls.forEach((el) => revealObserver.observe(el));

    const meterObserver = new IntersectionObserver(
      (entries, observer) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          const fill = entry.target;
          const target = fill.getAttribute("data-level") || "0";
          fill.style.width = `${target}%`;
          observer.unobserve(fill);
        });
      },
      { threshold: 0.35 }
    );
    meterFills.forEach((fill) => meterObserver.observe(fill));
  } else {
    revealEls.forEach((el) => el.classList.add("in-view"));
    meterFills.forEach((fill) => {
      fill.style.width = `${fill.getAttribute("data-level") || "0"}%`;
    });
  }

  /* ------------------------------------------------------------------------
     Skills Category Filter
     ------------------------------------------------------------------------ */
  const skillTabs = document.querySelectorAll("[data-skill-filter]");
  const skillCards = document.querySelectorAll("[data-skill-category]");

  skillTabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      const filter = tab.getAttribute("data-skill-filter");
      skillTabs.forEach((btn) => {
        const active = btn === tab;
        btn.classList.toggle("active", active);
        btn.setAttribute("aria-selected", String(active));
      });
      skillCards.forEach((card) => {
        const cats = (card.getAttribute("data-skill-category") || "").split(" ");
        const show = filter === "all" || cats.includes(filter);
        card.classList.toggle("is-hidden", !show);
        if (show) {
          card.classList.add("in-view");
          const meter = card.querySelector(".meter-fill");
          if (meter) {
            meter.style.width = `${meter.getAttribute("data-level") || "0"}%`;
          }
        }
      });
    });
  });

  /* ------------------------------------------------------------------------
     Projects Filter
     ------------------------------------------------------------------------ */
  const projectTabs = document.querySelectorAll("[data-project-filter]");
  const projectCards = document.querySelectorAll("[data-project-category]");

  projectTabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      const filter = tab.getAttribute("data-project-filter");
      projectTabs.forEach((btn) => {
        const active = btn === tab;
        btn.classList.toggle("active", active);
        btn.setAttribute("aria-selected", String(active));
      });
      projectCards.forEach((card) => {
        const cats = (card.getAttribute("data-project-category") || "").split(
          " "
        );
        const show = filter === "all" || cats.includes(filter);
        card.classList.toggle("is-hidden", !show);
        if (show) card.classList.add("in-view");
      });
    });
  });

  /* ------------------------------------------------------------------------
     Project Case Study Modal
     ------------------------------------------------------------------------ */
  const modalBackdrop = document.getElementById("project-modal");
  const modalCloseBtn = document.getElementById("modal-close");
  const modalCategory = document.getElementById("modal-category");
  const modalTitle = document.getElementById("modal-title");
  const modalProblem = document.getElementById("modal-problem");
  const modalSolution = document.getElementById("modal-solution");
  const modalModules = document.getElementById("modal-modules");
  const modalStack = document.getElementById("modal-stack");
  const modalGithub = document.getElementById("modal-github");
  let lastFocusedEl = null;

  function openProjectModal(projectKey) {
    const data = PROJECT_DETAILS[projectKey];
    if (!data || !modalBackdrop) return;

    lastFocusedEl = document.activeElement;
    modalCategory.textContent = `${data.category} · ${data.year}`;
    modalTitle.textContent = data.title;
    modalProblem.textContent = data.problem;
    modalSolution.textContent = data.solution;

    modalModules.innerHTML = "";
    data.modules.forEach((item) => {
      const li = document.createElement("li");
      li.textContent = item;
      modalModules.appendChild(li);
    });

    modalStack.innerHTML = "";
    data.stack.forEach((tech) => {
      const span = document.createElement("span");
      span.className = "tech-tag";
      span.textContent = tech;
      modalStack.appendChild(span);
    });

    modalGithub.href = data.githubUrl;
    const modalGithubText = modalGithub.querySelector("svg")?.nextSibling;
    if (modalGithubText) {
      modalGithubText.textContent = ` ${data.githubLabel}`;
    }
    modalBackdrop.classList.add("open");
    modalBackdrop.setAttribute("aria-hidden", "false");
    document.body.classList.add("modal-open");
    modalCloseBtn.focus();
  }

  function closeProjectModal() {
    if (!modalBackdrop) return;
    modalBackdrop.classList.remove("open");
    modalBackdrop.setAttribute("aria-hidden", "true");
    document.body.classList.remove("modal-open");
    if (lastFocusedEl && typeof lastFocusedEl.focus === "function") {
      lastFocusedEl.focus();
    }
  }

  document.querySelectorAll("[data-open-project]").forEach((btn) => {
    btn.addEventListener("click", () => {
      openProjectModal(btn.getAttribute("data-open-project"));
    });
  });

  if (modalCloseBtn) {
    modalCloseBtn.addEventListener("click", closeProjectModal);
  }

  if (modalBackdrop) {
    modalBackdrop.addEventListener("click", (event) => {
      if (event.target === modalBackdrop) closeProjectModal();
    });
  }

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
      if (modalBackdrop && modalBackdrop.classList.contains("open")) {
        closeProjectModal();
      } else if (mobileNav && mobileNav.classList.contains("open")) {
        setMenuOpen(false);
      }
    }
  });

  /* ------------------------------------------------------------------------
     Copy Email & LinkedIn Placeholder Actions
     ------------------------------------------------------------------------ */
  const copyEmailBtn = document.getElementById("copy-email-btn");
  if (copyEmailBtn) {
    copyEmailBtn.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(CONTACT_EMAIL);
        showToast("Email address copied to clipboard!");
      } catch {
        showToast(`Email: ${CONTACT_EMAIL}`);
      }
    });
  }

  document.querySelectorAll("[data-linkedin-placeholder]").forEach((btn) => {
    btn.addEventListener("click", (event) => {
      event.preventDefault();
      showToast(
        "LinkedIn profile link will be added soon. Feel free to reach out via Email or GitHub!"
      );
    });
  });

  /* ------------------------------------------------------------------------
     Contact Form Validation & Python Backend Submission
     ------------------------------------------------------------------------ */
  const contactForm = document.getElementById("contact-form");
  const formStatus = document.getElementById("form-status");
  const submitBtn = document.getElementById("contact-submit-btn");

  function setFieldError(name, message) {
    const input = contactForm?.querySelector(`[name="${name}"]`);
    const errEl = contactForm?.querySelector(`[data-error-for="${name}"]`);
    if (input) input.classList.toggle("invalid", Boolean(message));
    if (errEl) errEl.textContent = message || "";
  }

  function clearFormErrors() {
    ["name", "email", "subject", "message"].forEach((name) =>
      setFieldError(name, "")
    );
  }

  function showFormStatus(type, message) {
    if (!formStatus) return;
    formStatus.className = `form-status show ${type}`;
    formStatus.textContent = message;
  }

  if (contactForm) {
    contactForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      clearFormErrors();
      if (formStatus) formStatus.className = "form-status";

      const formData = new FormData(contactForm);
      const payload = {
        name: String(formData.get("name") || "").trim(),
        email: String(formData.get("email") || "").trim(),
        subject: String(formData.get("subject") || "").trim(),
        message: String(formData.get("message") || "").trim(),
        website: String(formData.get("website") || "").trim(),
      };

      let hasError = false;
      if (payload.name.length < 2) {
        setFieldError("name", "Please enter your name (at least 2 characters).");
        hasError = true;
      }
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(payload.email)) {
        setFieldError("email", "Please enter a valid email address.");
        hasError = true;
      }
      if (payload.subject.length > 150) {
        setFieldError("subject", "Subject must be 150 characters or fewer.");
        hasError = true;
      }
      if (payload.message.length < 10) {
        setFieldError(
          "message",
          "Please write a brief message (at least 10 characters)."
        );
        hasError = true;
      }

      if (hasError) {
        showFormStatus("error", "Please fix the highlighted fields above.");
        return;
      }

      submitBtn.classList.add("loading");
      submitBtn.disabled = true;

      try {
        const response = await fetch("/api/contact", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const data = await response.json().catch(() => ({}));

        if (response.ok && data.ok) {
          contactForm.reset();
          showFormStatus(
            "success",
            data.message ||
              "Message sent successfully! Hari will reply soon."
          );
          showToast("Message delivered successfully!");
        } else {
          if (data.errors && typeof data.errors === "object") {
            Object.entries(data.errors).forEach(([field, msg]) => {
              setFieldError(field, String(msg));
            });
          }
          showFormStatus(
            "error",
            data.error ||
              "Something went wrong. Please email harigollapalli729@gmail.com directly."
          );
        }
      } catch {
        showFormStatus(
          "error",
          `Could not reach the backend server. You can email directly at ${CONTACT_EMAIL}.`
        );
      } finally {
        submitBtn.classList.remove("loading");
        submitBtn.disabled = false;
      }
    });

    ["name", "email", "subject", "message"].forEach((field) => {
      const input = contactForm.querySelector(`[name="${field}"]`);
      if (input) {
        input.addEventListener("input", () => setFieldError(field, ""));
      }
    });
  }

  /* ------------------------------------------------------------------------
     Resume Download Toast Feedback
     ------------------------------------------------------------------------ */
  document.querySelectorAll("[data-resume-download]").forEach((link) => {
    link.addEventListener("click", () => {
      showToast("Downloading Hari's Resume PDF...");
    });
  });

  /* ------------------------------------------------------------------------
     Back to Top Smooth Action
     ------------------------------------------------------------------------ */
  const backToTopBtn = document.getElementById("back-to-top");
  if (backToTopBtn) {
    backToTopBtn.addEventListener("click", () => {
      window.scrollTo({ top: 0, behavior: prefersReducedMotion ? "auto" : "smooth" });
    });
  }
})();
