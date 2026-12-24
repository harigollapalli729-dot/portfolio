"""
Portfolio Web Application Backend for Hari Chakradhar Gollapalli.

Features:
- Serves the responsive dark/light HTML5/CSS3/JS portfolio site rendered from JSON store
- Secure password-protected /admin dashboard to edit all portfolio details & upload photo
- Real Resume PDF download endpoint (/api/resume)
- Contact form API with validation, rate limiting, honeypot & SQLite persistence (/api/contact)
- Optional SMTP email alerts via environment variables
- SEO endpoints (/robots.txt, /sitemap.xml) & Render/Vercel health check (/api/health)
"""

from __future__ import annotations

import hmac
import logging
import os
import re
import secrets
import smtplib
import sqlite3
import time
from datetime import datetime, timezone
from email.message import EmailMessage
from functools import wraps
from pathlib import Path
from typing import Any

from flask import (
    Flask,
    Response,
    jsonify,
    redirect,
    render_template,
    request,
    send_file,
    send_from_directory,
    session,
    url_for,
)

from portfolio_store import (
    MAX_PHOTO_BYTES,
    delete_photo,
    get_photo_info,
    load_portfolio,
    reset_portfolio,
    save_photo,
    save_portfolio,
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
_IS_VERCEL = bool(os.environ.get("VERCEL"))
_DEFAULT_DB = "/tmp/messages.db" if _IS_VERCEL else str(DATA_DIR / "messages.db")
DB_PATH = Path(os.environ.get("CONTACT_DB_PATH", _DEFAULT_DB))
ASSETS_DIR = BASE_DIR / "static" / "assets"
RESUME_FILENAME = "Hari_Chakradhar_Gollapalli_Resume.pdf"

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
RATE_LIMIT_WINDOW_SECONDS = 60
RATE_LIMIT_MAX_REQUESTS = 5
LOGIN_MAX_ATTEMPTS = 6
LOGIN_WINDOW_SECONDS = 300
_submission_timestamps: dict[str, list[float]] = {}
_login_attempts: dict[str, list[float]] = {}

logging.basicConfig(
    level=os.environ.get("LOG_LEVEL", "INFO"),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("portfolio")

app = Flask(
    __name__,
    template_folder="templates",
    static_folder="static",
    static_url_path="/static",
)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config["MAX_CONTENT_LENGTH"] = 4 * 1024 * 1024  # 4 MB for photo uploads
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
if _IS_VERCEL or os.environ.get("SESSION_COOKIE_SECURE", "").lower() == "true":
    app.config["SESSION_COOKIE_SECURE"] = True


def _get_client_ip() -> str:
    return (
        request.headers.get("X-Forwarded-For", "").split(",")[0].strip()
        or request.remote_addr
        or "unknown"
    )


def _get_admin_password() -> str:
    return os.environ.get("ADMIN_PASSWORD", "")


def _is_authenticated() -> bool:
    return bool(session.get("admin_authenticated") is True)


def _get_csrf_token() -> str:
    token = session.get("csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["csrf_token"] = token
    return token


def _verify_csrf() -> bool:
    sent = request.headers.get("X-CSRF-Token") or request.form.get("csrf_token", "")
    expected = session.get("csrf_token", "")
    return bool(sent and expected and hmac.compare_digest(sent, expected))


def require_admin_api(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not _is_authenticated():
            return jsonify({"ok": False, "error": "Unauthorized. Please log in."}), 401
        if request.method in {"POST", "PUT", "PATCH", "DELETE"} and not _verify_csrf():
            return jsonify({"ok": False, "error": "Invalid CSRF token. Reload and try again."}), 403
        return fn(*args, **kwargs)

    return wrapper


def init_db() -> None:
    """Initialize SQLite storage for contact form submissions."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS contact_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                subject TEXT NOT NULL,
                message TEXT NOT NULL,
                client_ip TEXT,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def is_rate_limited(
    store: dict[str, list[float]], key: str, max_hits: int, window_sec: int
) -> bool:
    now = time.monotonic()
    recent = [ts for ts in store.get(key, []) if now - ts < window_sec]
    if len(recent) >= max_hits:
        store[key] = recent
        return True
    recent.append(now)
    store[key] = recent
    return False


def _sanitize_url(value: Any, allow_empty: bool = True) -> str:
    raw = str(value or "").strip()
    if not raw:
        return "" if allow_empty else "#"
    if raw.startswith(("https://", "http://", "mailto:", "/")):
        return raw
    return f"https://{raw}"


def _clean_text_list(value: Any, max_items: int = 30, max_len: int = 300) -> list[str]:
    if not isinstance(value, list):
        return []
    out: list[str] = []
    for item in value:
        text = str(item or "").strip()
        if text:
            out.append(text[:max_len])
        if len(out) >= max_items:
            break
    return out


def _sanitize_portfolio_payload(raw: dict[str, Any]) -> dict[str, Any]:
    """Validate and normalize admin-edited portfolio JSON."""
    current = load_portfolio()

    def s(key: str, max_len: int = 500, default: str | None = None) -> str:
        fallback = current.get(key, "") if default is None else default
        return str(raw.get(key, fallback) or "").strip()[:max_len]

    clean: dict[str, Any] = {
        "brand_mark": s("brand_mark", 6) or "HC",
        "brand_name": s("brand_name", 60) or "Hari Chakradhar",
        "full_name": s("full_name", 100) or "Hari Chakradhar Gollapalli",
        "first_line_name": s("first_line_name", 60),
        "last_line_name": s("last_line_name", 60),
        "greeting": s("greeting", 40) or "Hello, I\u2019m",
        "availability": s("availability", 120),
        "roles": _clean_text_list(raw.get("roles", current.get("roles", [])), 10, 60)
        or ["Full Stack Developer"],
        "hero_summary": s("hero_summary", 800),
        "email": s("email", 150) or current["email"],
        "github_url": _sanitize_url(raw.get("github_url", current["github_url"])),
        "github_handle": s("github_handle", 80),
        "linkedin_url": _sanitize_url(raw.get("linkedin_url", current.get("linkedin_url", ""))),
        "location": s("location", 120),
        "about_heading": s("about_heading", 80) or "Developer Background",
        "about_paragraphs": _clean_text_list(
            raw.get("about_paragraphs", current.get("about_paragraphs", [])), 8, 1200
        ),
        "career_objective": s("career_objective", 800),
        "photo_version": current.get("photo_version", 0),
        "has_photo": current.get("has_photo", False),
    }

    # Metrics
    raw_metrics = raw.get("metrics")
    if isinstance(raw_metrics, list):
        metrics = []
        for m in raw_metrics[:6]:
            if not isinstance(m, dict):
                continue
            val = str(m.get("value", "")).strip()[:24]
            lbl = str(m.get("label", "")).strip()[:60]
            det = str(m.get("detail", "")).strip()[:80]
            if val or lbl:
                metrics.append({"value": val, "label": lbl, "detail": det})
        clean["metrics"] = metrics

    # Skills
    raw_skills = raw.get("skills")
    if isinstance(raw_skills, list):
        valid_icons = {"html", "css", "js", "python", "java", "sql", "php", "comm", "code"}
        skills = []
        for sk in raw_skills[:24]:
            if not isinstance(sk, dict):
                continue
            name = str(sk.get("name", "")).strip()[:40]
            if not name:
                continue
            try:
                level = max(0, min(100, int(sk.get("level", 80))))
            except (TypeError, ValueError):
                level = 80
            icon = str(sk.get("icon", "code")).strip().lower()
            if icon not in valid_icons:
                icon = "code"
            accent = "purple" if str(sk.get("accent", "blue")).lower() == "purple" else "blue"
            color = str(sk.get("color", "#38bdf8")).strip()
            if not re.match(r"^#[0-9a-fA-F]{3,6}$", color):
                color = "#38bdf8"
            category = str(sk.get("category", "frontend")).strip()[:40] or "frontend"
            skills.append(
                {
                    "name": name,
                    "category": category,
                    "badge": str(sk.get("badge", "Skill")).strip()[:24] or "Skill",
                    "accent": accent,
                    "color": color,
                    "level": level,
                    "icon": icon,
                    "description": str(sk.get("description", "")).strip()[:320],
                }
            )
        clean["skills"] = skills

    # Projects
    raw_projects = raw.get("projects")
    if isinstance(raw_projects, list):
        projects = []
        for idx, pr in enumerate(raw_projects[:16]):
            if not isinstance(pr, dict):
                continue
            title = str(pr.get("title", "")).strip()[:100]
            if not title:
                continue
            pid = re.sub(r"[^a-z0-9_-]", "", str(pr.get("id", f"project-{idx+1}")).lower())[:40]
            if not pid:
                pid = f"project-{idx+1}"
            accent = "purple" if str(pr.get("accent", "blue")).lower() == "purple" else "blue"
            mockup = str(pr.get("mockup", "generic")).lower()
            if mockup not in {"agriculture", "hostel", "generic"}:
                mockup = "generic"
            projects.append(
                {
                    "id": pid,
                    "title": title,
                    "category": str(pr.get("category", "Full Stack")).strip()[:50] or "Full Stack",
                    "filter_tags": str(pr.get("filter_tags", "fullstack")).strip()[:60] or "fullstack",
                    "accent": accent,
                    "mockup": mockup,
                    "year": str(pr.get("year", "2026\u20132027")).strip()[:24],
                    "url_label": str(pr.get("url_label", f"{pid}.app")).strip()[:80],
                    "description": str(pr.get("description", "")).strip()[:600],
                    "highlights": _clean_text_list(pr.get("highlights", []), 8, 220),
                    "tech": _clean_text_list(pr.get("tech", []), 12, 32),
                    "github_url": _sanitize_url(pr.get("github_url", current["github_url"])),
                    "github_label": str(pr.get("github_label", "View Source")).strip()[:30]
                    or "View Source",
                    "problem": str(pr.get("problem", "")).strip()[:900],
                    "solution": str(pr.get("solution", "")).strip()[:900],
                    "modules": _clean_text_list(pr.get("modules", []), 10, 260),
                }
            )
        clean["projects"] = projects

    # Education
    raw_edu = raw.get("education")
    if isinstance(raw_edu, dict):
        cur_edu = current.get("education", {})
        clean["education"] = {
            "degree": str(raw_edu.get("degree", cur_edu.get("degree", ""))).strip()[:140],
            "college": str(raw_edu.get("college", cur_edu.get("college", ""))).strip()[:140],
            "academic_year": str(
                raw_edu.get("academic_year", cur_edu.get("academic_year", ""))
            ).strip()[:40],
            "status": str(raw_edu.get("status", cur_edu.get("status", ""))).strip()[:40],
            "description": str(
                raw_edu.get("description", cur_edu.get("description", ""))
            ).strip()[:700],
            "coursework": _clean_text_list(
                raw_edu.get("coursework", cur_edu.get("coursework", [])), 18, 60
            ),
            "focus_areas": _clean_text_list(
                raw_edu.get("focus_areas", cur_edu.get("focus_areas", [])), 10, 260
            ),
            "note": str(raw_edu.get("note", cur_edu.get("note", ""))).strip()[:400],
        }

    # Resume
    raw_res = raw.get("resume")
    if isinstance(raw_res, dict):
        cur_res = current.get("resume", {})
        clean["resume"] = {
            "heading": str(raw_res.get("heading", cur_res.get("heading", ""))).strip()[:100],
            "summary": str(raw_res.get("summary", cur_res.get("summary", ""))).strip()[:600],
            "updated_label": str(
                raw_res.get("updated_label", cur_res.get("updated_label", ""))
            ).strip()[:40],
        }

    # Contact
    raw_con = raw.get("contact")
    if isinstance(raw_con, dict):
        cur_con = current.get("contact", {})
        clean["contact"] = {
            "availability_heading": str(
                raw_con.get("availability_heading", cur_con.get("availability_heading", ""))
            ).strip()[:80],
            "availability_text": str(
                raw_con.get("availability_text", cur_con.get("availability_text", ""))
            ).strip()[:500],
        }

    return clean


def send_optional_smtp_notification(
    name: str, sender_email: str, subject: str, message: str
) -> bool:
    smtp_host = os.environ.get("SMTP_HOST")
    smtp_port = int(os.environ.get("SMTP_PORT", "587"))
    smtp_user = os.environ.get("SMTP_USER")
    smtp_password = os.environ.get("SMTP_PASSWORD")
    notify_to = os.environ.get("CONTACT_NOTIFY_EMAIL", "harigollapalli729@gmail.com")

    if not all([smtp_host, smtp_user, smtp_password]):
        return False

    email_msg = EmailMessage()
    email_msg["Subject"] = f"[Portfolio Contact] {subject}"
    email_msg["From"] = smtp_user
    email_msg["To"] = notify_to
    email_msg["Reply-To"] = sender_email
    email_msg.set_content(
        f"New message received via your portfolio website:\n\n"
        f"Name: {name}\n"
        f"Email: {sender_email}\n"
        f"Subject: {subject}\n\n"
        f"Message:\n{message}\n"
    )

    with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as server:
        server.starttls()
        server.login(smtp_user, smtp_password)
        server.send_message(email_msg)
    return True


@app.after_request
def add_security_headers(response: Response) -> Response:
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault(
        "Permissions-Policy", "geolocation=(), microphone=(), camera=()"
    )
    return response


# ---------------------------------------------------------------------------
# Public Portfolio Routes
# ---------------------------------------------------------------------------
@app.route("/", methods=["GET"])
def index() -> str:
    profile = load_portfolio()
    return render_template("index.html", profile=profile)


@app.route("/favicon.ico", methods=["GET"])
def favicon():
    return send_from_directory(
        directory=str(ASSETS_DIR),
        path="favicon.svg",
        mimetype="image/svg+xml",
    )


@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify(
        {
            "status": "ok",
            "service": "hari-chakradhar-portfolio",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    )


@app.route("/api/photo", methods=["GET"])
def serve_photo():
    """Serve the uploaded profile photo (if any)."""
    photo_path, mimetype = get_photo_info()
    if photo_path is None:
        return jsonify({"error": "No profile photo uploaded."}), 404
    resp = send_file(photo_path, mimetype=mimetype)
    resp.headers["Cache-Control"] = "public, max-age=300"
    return resp


@app.route("/api/portfolio", methods=["GET"])
def get_public_portfolio():
    """Read-only public JSON snapshot of portfolio content."""
    return jsonify(load_portfolio())


@app.route("/api/resume", methods=["GET"])
def download_resume():
    resume_path = ASSETS_DIR / RESUME_FILENAME
    if not resume_path.is_file():
        return jsonify({"error": "Resume file is currently unavailable."}), 404

    inline = request.args.get("preview") == "1"
    return send_from_directory(
        directory=str(ASSETS_DIR),
        path=RESUME_FILENAME,
        mimetype="application/pdf",
        as_attachment=not inline,
        download_name=RESUME_FILENAME,
    )


@app.route("/api/contact", methods=["POST"])
def submit_contact():
    client_ip = _get_client_ip()
    if is_rate_limited(
        _submission_timestamps, client_ip, RATE_LIMIT_MAX_REQUESTS, RATE_LIMIT_WINDOW_SECONDS
    ):
        return (
            jsonify(
                {
                    "ok": False,
                    "error": "Too many messages sent recently. Please wait a minute and try again.",
                }
            ),
            429,
        )

    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"ok": False, "error": "Invalid request payload. Expected JSON."}), 400

    name = str(payload.get("name", "")).strip()
    email = str(payload.get("email", "")).strip()
    subject = str(payload.get("subject", "")).strip() or "Portfolio Inquiry"
    message = str(payload.get("message", "")).strip()
    honeypot = str(payload.get("website", "")).strip()

    if honeypot:
        return jsonify({"ok": True, "message": "Thank you for reaching out!"})

    errors: dict[str, str] = {}
    if len(name) < 2 or len(name) > 100:
        errors["name"] = "Please enter your name (2\u2013100 characters)."
    if not EMAIL_PATTERN.match(email) or len(email) > 150:
        errors["email"] = "Please provide a valid email address."
    if len(subject) > 150:
        errors["subject"] = "Subject must be 150 characters or fewer."
    if len(message) < 10 or len(message) > 3000:
        errors["message"] = "Please enter a message between 10 and 3000 characters."

    if errors:
        return (
            jsonify(
                {"ok": False, "errors": errors, "error": "Please review the highlighted fields."}
            ),
            400,
        )

    created_at = datetime.now(timezone.utc).isoformat()
    try:
        init_db()
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute(
                """
                INSERT INTO contact_messages (name, email, subject, message, client_ip, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (name, email, subject, message, client_ip, created_at),
            )
            conn.commit()
    except sqlite3.Error:
        logger.exception("Failed to save contact submission to SQLite")
        return (
            jsonify(
                {
                    "ok": False,
                    "error": "Could not save your message right now. Please email directly.",
                }
            ),
            500,
        )

    emailed = False
    try:
        emailed = send_optional_smtp_notification(name, email, subject, message)
    except Exception:
        logger.exception("Optional SMTP notification failed; message remains stored in SQLite.")

    return (
        jsonify(
            {
                "ok": True,
                "message": (
                    f"Thanks for your message, {name.split()[0]}! "
                    "It has been received and Hari will get back to you soon."
                ),
                "emailed": emailed,
            }
        ),
        201,
    )


@app.route("/robots.txt", methods=["GET"])
def robots_txt() -> Response:
    host_url = request.url_root.rstrip("/")
    content = f"User-agent: *\nAllow: /\nDisallow: /admin\nSitemap: {host_url}/sitemap.xml\n"
    return Response(content, mimetype="text/plain")


@app.route("/sitemap.xml", methods=["GET"])
def sitemap_xml() -> Response:
    host_url = request.url_root.rstrip("/")
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>{host_url}/</loc>
    <lastmod>{today}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>1.0</priority>
  </url>
</urlset>
"""
    return Response(xml, mimetype="application/xml")


# ---------------------------------------------------------------------------
# Admin Panel Routes (/admin)
# ---------------------------------------------------------------------------
@app.route("/admin", methods=["GET"])
@app.route("/admin/", methods=["GET"])
def admin_panel():
    configured = bool(_get_admin_password())
    return render_template(
        "admin.html",
        authenticated=_is_authenticated(),
        password_configured=configured,
        csrf_token=_get_csrf_token(),
        is_vercel=_IS_VERCEL,
        profile=load_portfolio() if _is_authenticated() else None,
        max_photo_mb=MAX_PHOTO_BYTES // (1024 * 1024),
    )


@app.route("/admin/login", methods=["POST"])
def admin_login():
    configured_pw = _get_admin_password()
    if not configured_pw:
        return (
            jsonify(
                {
                    "ok": False,
                    "error": "ADMIN_PASSWORD is not configured on the server yet.",
                }
            ),
            503,
        )

    client_ip = _get_client_ip()
    if is_rate_limited(_login_attempts, client_ip, LOGIN_MAX_ATTEMPTS, LOGIN_WINDOW_SECONDS):
        return (
            jsonify(
                {
                    "ok": False,
                    "error": "Too many failed login attempts. Please wait 5 minutes.",
                }
            ),
            429,
        )

    payload = request.get_json(silent=True) or {}
    candidate = str(payload.get("password", ""))
    if not hmac.compare_digest(candidate, configured_pw):
        return jsonify({"ok": False, "error": "Incorrect admin password."}), 401

    session.clear()
    session["admin_authenticated"] = True
    session["csrf_token"] = secrets.token_urlsafe(32)
    return jsonify({"ok": True, "csrf_token": session["csrf_token"]})


@app.route("/admin/logout", methods=["POST"])
def admin_logout():
    session.clear()
    if request.is_json:
        return jsonify({"ok": True})
    return redirect(url_for("admin_panel"))


@app.route("/admin/api/portfolio", methods=["GET"])
@require_admin_api
def admin_get_portfolio():
    return jsonify({"ok": True, "data": load_portfolio()})


@app.route("/admin/api/portfolio", methods=["PUT", "POST"])
@require_admin_api
def admin_save_portfolio():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"ok": False, "error": "Expected a JSON object."}), 400

    cleaned = _sanitize_portfolio_payload(payload)
    try:
        saved = save_portfolio(cleaned)
    except OSError:
        logger.exception("Failed saving portfolio data")
        return jsonify({"ok": False, "error": "Could not write portfolio data."}), 500

    return jsonify(
        {
            "ok": True,
            "message": "Portfolio updated successfully! Refresh your live site to see changes.",
            "data": saved,
        }
    )


@app.route("/admin/api/portfolio/reset", methods=["POST"])
@require_admin_api
def admin_reset_portfolio():
    saved = reset_portfolio()
    return jsonify({"ok": True, "message": "Portfolio reset to default content.", "data": saved})


@app.route("/admin/api/photo", methods=["POST"])
@require_admin_api
def admin_upload_photo():
    if "photo" not in request.files:
        return jsonify({"ok": False, "error": "No image file provided."}), 400
    file_obj = request.files["photo"]
    if not file_obj or not file_obj.filename:
        return jsonify({"ok": False, "error": "Please select an image file."}), 400

    raw = file_obj.read(MAX_PHOTO_BYTES + 1)
    try:
        meta = save_photo(raw)
    except ValueError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400
    except OSError:
        logger.exception("Failed saving uploaded photo")
        return jsonify({"ok": False, "error": "Could not store image on server."}), 500

    return jsonify(
        {
            "ok": True,
            "message": "Profile photo uploaded successfully!",
            "photo_url": f"/api/photo?v={meta['version']}",
            "meta": meta,
        }
    )


@app.route("/admin/api/photo", methods=["DELETE"])
@require_admin_api
def admin_delete_photo():
    delete_photo()
    return jsonify({"ok": True, "message": "Profile photo removed."})


@app.route("/admin/api/messages", methods=["GET"])
@require_admin_api
def admin_list_messages():
    rows: list[dict[str, Any]] = []
    try:
        init_db()
        with sqlite3.connect(DB_PATH) as conn:
            conn.row_factory = sqlite3.Row
            cur = conn.execute(
                "SELECT id, name, email, subject, message, created_at "
                "FROM contact_messages ORDER BY id DESC LIMIT 100"
            )
            rows = [dict(r) for r in cur.fetchall()]
    except sqlite3.Error:
        logger.exception("Could not fetch contact messages")
    return jsonify({"ok": True, "messages": rows})


@app.route("/admin/api/messages/<int:msg_id>", methods=["DELETE"])
@require_admin_api
def admin_delete_message(msg_id: int):
    try:
        init_db()
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute("DELETE FROM contact_messages WHERE id = ?", (msg_id,))
            conn.commit()
    except sqlite3.Error:
        logger.exception("Could not delete message %s", msg_id)
        return jsonify({"ok": False, "error": "Failed to delete message."}), 500
    return jsonify({"ok": True, "message": "Message deleted."})


# Initialize SQLite schema on startup (tolerates read-only serverless cold starts)
try:
    init_db()
except OSError:
    logger.warning("Could not initialize SQLite DB at %s during import.", DB_PATH)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)
