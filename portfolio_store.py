"""
Portfolio content storage layer for Hari Chakradhar Gollapalli.

- Stores editable portfolio content as JSON (data/portfolio.json locally/Render,
  /tmp/portfolio.json on Vercel read-only serverless environments).
- Stores uploaded profile photo securely with magic-byte validation.
- Provides safe defaults so the portfolio always renders even on a fresh deploy.
"""

from __future__ import annotations

import copy
import json
import os
import threading
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
_IS_VERCEL = bool(os.environ.get("VERCEL"))

PORTFOLIO_FILE = Path(
    os.environ.get(
        "PORTFOLIO_DATA_PATH",
        "/tmp/portfolio.json" if _IS_VERCEL else str(DATA_DIR / "portfolio.json"),
    )
)
SEED_PORTFOLIO_FILE = DATA_DIR / "portfolio.json"

UPLOAD_DIR = Path(
    os.environ.get(
        "PORTFOLIO_UPLOAD_DIR",
        "/tmp/uploads" if _IS_VERCEL else str(BASE_DIR / "static" / "assets" / "uploads"),
    )
)
PHOTO_META_FILE = UPLOAD_DIR / "photo_meta.json"
MAX_PHOTO_BYTES = 2 * 1024 * 1024  # 2 MB

_LOCK = threading.Lock()

DEFAULT_PORTFOLIO: dict[str, Any] = {
    "brand_mark": "HC",
    "brand_name": "Hari Chakradhar",
    "full_name": "Hari Chakradhar Gollapalli",
    "first_line_name": "Hari Chakradhar",
    "last_line_name": "Gollapalli",
    "greeting": "Hello, I\u2019m",
    "availability": "Open to Internships & Collaborations \u00b7 2026\u20132027",
    "roles": [
        "Full Stack Developer",
        "Frontend Developer",
        "CSE (AI) Diploma Scholar",
        "Python & Web Builder",
    ],
    "hero_summary": (
        "Full Stack & Frontend Developer pursuing a Diploma in CSE (Artificial Intelligence) "
        "at GIET Polytechnic College (2026\u20132027). I design responsive, high-craft web "
        "interfaces and engineer practical backend solutions with Python, PHP, Java, and SQL."
    ),
    "email": "harigollapalli729@gmail.com",
    "github_url": "https://github.com/harigollapalli729-dot",
    "github_handle": "harigollapalli729-dot",
    "linkedin_url": "",
    "location": "GIET Polytechnic College",
    "about_heading": "Developer Background",
    "about_paragraphs": [
        "I am Hari Chakradhar Gollapalli, a dedicated Full Stack and Frontend Developer currently pursuing my Diploma in Computer Science & Engineering (Artificial Intelligence) at GIET Polytechnic College for the academic year 2026\u20132027.",
        "My engineering journey blends strong fundamentals in semantic HTML5, CSS3, and modern JavaScript with reliable server-side and database development using Python, PHP, Java, and SQL. I enjoy designing structured interfaces, planning clean relational schemas, and thinking carefully about how users interact with every screen.",
        "Beyond code, I value clear communication, structured documentation, and collaborative problem-solving\u2014skills that help translate ideas into dependable products that work smoothly for end users.",
    ],
    "career_objective": (
        "To grow as a versatile Full Stack & Frontend Developer in a collaborative engineering "
        "team\u2014applying modern web technologies, AI foundations, and clean software architecture "
        "to ship reliable, user-centered applications."
    ),
    "metrics": [
        {"value": "2026\u201327", "label": "Academic Year", "detail": "Diploma CSE (AI) \u00b7 GIET"},
        {"value": "2", "label": "Featured Projects", "detail": "Full-stack practical systems"},
        {"value": "8", "label": "Core Competencies", "detail": "Web, Backend, Data & Soft Skills"},
        {"value": "100%", "label": "Responsive & Accessible", "detail": "Desktop, Tablet & Mobile"},
    ],
    "skills": [
        {
            "name": "HTML",
            "category": "frontend",
            "badge": "Frontend",
            "accent": "blue",
            "color": "#fb923c",
            "level": 92,
            "icon": "html",
            "description": "Semantic HTML5 architecture, accessible forms, SEO metadata, structured data, and clean document outlines.",
        },
        {
            "name": "CSS",
            "category": "frontend",
            "badge": "Frontend",
            "accent": "blue",
            "color": "#38bdf8",
            "level": 88,
            "icon": "css",
            "description": "Modern CSS3, Flexbox, Grid, responsive media queries, glassmorphism UI, custom properties, and smooth transitions.",
        },
        {
            "name": "JavaScript",
            "category": "frontend",
            "badge": "Frontend",
            "accent": "blue",
            "color": "#facc15",
            "level": 84,
            "icon": "js",
            "description": "Interactive ES6+ features, DOM manipulation, client-side validation, async Fetch API calls, and UI state management.",
        },
        {
            "name": "Python",
            "category": "backend",
            "badge": "Backend & AI",
            "accent": "purple",
            "color": "#60a5fa",
            "level": 86,
            "icon": "python",
            "description": "Flask web APIs, backend automation, clean scripting, data handling, and foundational AI coursework applications.",
        },
        {
            "name": "Java",
            "category": "backend core",
            "badge": "Core Lang",
            "accent": "purple",
            "color": "#f87171",
            "level": 80,
            "icon": "java",
            "description": "Object-Oriented Programming (OOP), classes, inheritance, exception handling, and structured problem solving.",
        },
        {
            "name": "SQL",
            "category": "backend",
            "badge": "Database",
            "accent": "purple",
            "color": "#a78bfa",
            "level": 85,
            "icon": "sql",
            "description": "Relational database design, normalization, complex queries, joins, indexing basics, and SQLite/MySQL integration.",
        },
        {
            "name": "PHP",
            "category": "backend",
            "badge": "Backend",
            "accent": "purple",
            "color": "#818cf8",
            "level": 78,
            "icon": "php",
            "description": "Server-side web workflows, session management, secure form processing, and MySQL-backed CRUD web portals.",
        },
        {
            "name": "Communication",
            "category": "core",
            "badge": "Soft Skill",
            "accent": "blue",
            "color": "#34d399",
            "level": 90,
            "icon": "comm",
            "description": "Clear technical documentation, active listening, structured presentations, and smooth collaboration across teams.",
        },
    ],
    "projects": [
        {
            "id": "agriculture",
            "title": "Smart Agriculture Management System",
            "category": "Full Stack \u00b7 Smart System",
            "filter_tags": "fullstack smart",
            "accent": "blue",
            "mockup": "agriculture",
            "year": "2026\u20132027",
            "url_label": "smart-agriculture.app / dashboard",
            "description": "A data-driven farming platform engineered to track crop health, monitor soil moisture and weather conditions, schedule irrigation cycles, and centralize seasonal field logs in one clean dashboard.",
            "highlights": [
                "Real-time moisture, temperature & humidity monitoring UI",
                "Weather-aware irrigation and fertilizer scheduling module",
                "Structured SQL database for crop history & yield tracking",
            ],
            "tech": ["Python", "HTML5", "CSS3", "JavaScript", "SQL"],
            "github_url": "https://github.com/harigollapalli729-dot/agrismart",
            "github_label": "View Source",
            "problem": "Small and mid-scale farmers often rely on manual guesswork for irrigation, soil monitoring, and seasonal crop planning, resulting in wasted water, delayed pest intervention, and inconsistent yields.",
            "solution": "Designed an intuitive, web-based management dashboard combining Python backend logic, relational SQL storage, and a clean responsive frontend to track crop status, monitor simulated soil/weather metrics, and deliver actionable irrigation and fertilizer recommendations.",
            "modules": [
                "Unified crop & plot monitoring dashboard with real-time status cards",
                "Soil moisture, humidity, and temperature tracking with threshold alerts",
                "Weather-aware irrigation planner and fertilizer schedule tracker",
                "Structured SQL database storing crop history, field logs, and seasonal insights",
                "Mobile-responsive interface crafted for quick checks in the field",
            ],
        },
        {
            "id": "hostel",
            "title": "Hostel Management Website",
            "category": "Full Stack \u00b7 Web Platform",
            "filter_tags": "fullstack platform",
            "accent": "purple",
            "mockup": "hostel",
            "year": "2026\u20132027",
            "url_label": "hostel-manager.app / admin-console",
            "description": "A centralized web application that simplifies day-to-day hostel operations\u2014replacing manual registers with digital room allocation, resident records, fee tracking, and maintenance request management.",
            "highlights": [
                "Student registration & live room/bed occupancy allocation",
                "Fee payment ledger & digital maintenance complaint tickets",
                "PHP + SQL backend workflows with responsive warden dashboard",
            ],
            "tech": ["HTML5", "CSS3", "JavaScript", "PHP", "SQL"],
            "github_url": "https://github.com/harigollapalli729-dot",
            "github_label": "GitHub Profile",
            "problem": "Managing student room allocations, fee tracking, attendance, and maintenance requests with paper registers or scattered spreadsheets causes errors, slow approvals, and poor visibility for both wardens and students.",
            "solution": "Built a full-stack hostel operations platform using PHP and SQL on the server side with a sleek HTML5/CSS3/JavaScript interface, streamlining room allocation, resident records, payment status tracking, and complaint resolution from one portal.",
            "modules": [
                "Student registration, profile management, and room/bed allocation board",
                "Occupancy analytics showing available beds across blocks and floors",
                "Fee payment status ledger with clear paid/pending indicators",
                "Digital complaint & maintenance ticket workflow for faster resolution",
                "Warden-friendly admin panel for daily attendance and mess coordination",
            ],
        },
    ],
    "education": {
        "degree": "Diploma in CSE (Artificial Intelligence)",
        "college": "GIET Polytechnic College",
        "academic_year": "2026\u20132027",
        "status": "Active Scholar",
        "description": (
            "Focused on full-stack web engineering, database management systems, object-oriented "
            "programming, Python scripting, and core Artificial Intelligence concepts\u2014translated "
            "into working academic and personal software projects."
        ),
        "coursework": [
            "Web Technologies (HTML, CSS, JS)",
            "Python & AI Foundations",
            "Database Management (SQL)",
            "Object-Oriented Java",
            "PHP Server Scripting",
            "Software Engineering",
            "Technical Communication",
        ],
        "focus_areas": [
            "Building full-stack web apps with responsive frontends and clean Python/PHP backends.",
            "Strengthening SQL schema design, query optimization, and REST API best practices.",
            "Applying foundational AI concepts to practical student and smart-system projects.",
            "Shipping clean code with Git, GitHub workflows, and cloud hosting on Vercel & Render.",
        ],
        "note": "Actively turning classroom concepts into deployable portfolio projects ready for real-world feedback and internships.",
    },
    "resume": {
        "heading": "Download My Resume PDF",
        "summary": (
            "Get a concise, ATS-friendly PDF overview of my education at GIET Polytechnic College, "
            "core technical skills, featured full-stack projects, and contact details\u2014formatted "
            "cleanly for recruiters and hiring teams."
        ),
        "updated_label": "2026\u20132027",
    },
    "contact": {
        "availability_heading": "Ready to Collaborate",
        "availability_text": (
            "Open to software development internships, frontend builds, academic collaborations, "
            "and entry-level full-stack opportunities. Messages sent via the form are validated "
            "and stored securely by the Python backend."
        ),
    },
    "has_photo": False,
    "photo_version": 0,
}


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged = copy.deepcopy(base)
    for key, val in override.items():
        if key not in merged:
            continue
        if isinstance(merged[key], dict) and isinstance(val, dict):
            merged[key] = _deep_merge(merged[key], val)
        else:
            merged[key] = val
    return merged


def detect_image_type(raw: bytes) -> tuple[str, str] | None:
    """Validate image magic bytes and return (ext, mimetype)."""
    if len(raw) < 12:
        return None
    if raw.startswith(b"\xff\xd8\xff"):
        return ("jpg", "image/jpeg")
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        return ("png", "image/png")
    if raw.startswith(b"GIF87a") or raw.startswith(b"GIF89a"):
        return ("gif", "image/gif")
    if raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
        return ("webp", "image/webp")
    return None


def get_photo_info() -> tuple[Path | None, str | None]:
    """Return (photo_path, mimetype) if an uploaded profile photo exists."""
    if not PHOTO_META_FILE.is_file():
        return (None, None)
    try:
        meta = json.loads(PHOTO_META_FILE.read_text(encoding="utf-8"))
        filename = str(meta.get("filename", ""))
        mimetype = str(meta.get("mimetype", ""))
        if not filename or "/" in filename or "\\" in filename or ".." in filename:
            return (None, None)
        path = UPLOAD_DIR / filename
        if path.is_file():
            return (path, mimetype or "image/jpeg")
    except Exception:
        return (None, None)
    return (None, None)


def save_photo(raw: bytes) -> dict[str, Any]:
    """Validate and persist a profile photo, returning updated metadata."""
    if len(raw) > MAX_PHOTO_BYTES:
        raise ValueError("Image must be 2 MB or smaller.")
    detected = detect_image_type(raw)
    if not detected:
        raise ValueError("Unsupported file type. Please upload a JPG, PNG, WebP, or GIF image.")
    ext, mimetype = detected

    with _LOCK:
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        # Clean previous profile photos
        for old in UPLOAD_DIR.glob("profile.*"):
            old.unlink(missing_ok=True)
        filename = f"profile.{ext}"
        target = UPLOAD_DIR / filename
        target.write_bytes(raw)
        PHOTO_META_FILE.write_text(
            json.dumps({"filename": filename, "mimetype": mimetype, "size": len(raw)}, indent=2),
            encoding="utf-8",
        )

    data = load_portfolio()
    data["has_photo"] = True
    data["photo_version"] = int(data.get("photo_version", 0)) + 1
    save_portfolio(data)
    return {"filename": filename, "mimetype": mimetype, "size": len(raw), "version": data["photo_version"]}


def delete_photo() -> None:
    """Remove any uploaded profile photo."""
    with _LOCK:
        if UPLOAD_DIR.is_dir():
            for old in UPLOAD_DIR.glob("profile.*"):
                old.unlink(missing_ok=True)
        PHOTO_META_FILE.unlink(missing_ok=True)

    data = load_portfolio()
    data["has_photo"] = False
    data["photo_version"] = int(data.get("photo_version", 0)) + 1
    save_portfolio(data)


def load_portfolio() -> dict[str, Any]:
    """Load portfolio content merged safely with defaults."""
    loaded: dict[str, Any] = {}
    with _LOCK:
        source: Path | None = None
        if PORTFOLIO_FILE.is_file():
            source = PORTFOLIO_FILE
        elif SEED_PORTFOLIO_FILE.is_file():
            source = SEED_PORTFOLIO_FILE
        if source is not None:
            try:
                raw = json.loads(source.read_text(encoding="utf-8"))
                if isinstance(raw, dict):
                    loaded = raw
            except Exception:
                loaded = {}

    merged = _deep_merge(DEFAULT_PORTFOLIO, loaded)
    photo_path, _ = get_photo_info()
    merged["has_photo"] = photo_path is not None
    return merged


def save_portfolio(data: dict[str, Any]) -> dict[str, Any]:
    """Persist validated portfolio JSON atomically."""
    merged = _deep_merge(DEFAULT_PORTFOLIO, data)
    photo_path, _ = get_photo_info()
    merged["has_photo"] = photo_path is not None

    with _LOCK:
        PORTFOLIO_FILE.parent.mkdir(parents=True, exist_ok=True)
        tmp = PORTFOLIO_FILE.with_suffix(".tmp")
        tmp.write_text(json.dumps(merged, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(PORTFOLIO_FILE)
    return merged


def reset_portfolio() -> dict[str, Any]:
    """Restore default portfolio text (keeps photo state accurate)."""
    photo_path, _ = get_photo_info()
    fresh = copy.deepcopy(DEFAULT_PORTFOLIO)
    fresh["has_photo"] = photo_path is not None
    return save_portfolio(fresh)
