"""
Portfolio Web Application Backend for Hari Chakradhar Gollapalli.

Features:
- Serves the responsive HTML5/CSS3/JS portfolio site
- Provides a real Resume PDF download endpoint (/api/resume)
- Handles contact form submissions with validation & SQLite persistence (/api/contact)
- Supports optional SMTP email notifications via environment variables
- Exposes SEO endpoints (/robots.txt, /sitemap.xml) and Render health check (/api/health)
- Adds hardened HTTP security headers to every response
"""

from __future__ import annotations

import logging
import os
import re
import smtplib
import sqlite3
import time
from datetime import datetime, timezone
from email.message import EmailMessage
from pathlib import Path

from flask import Flask, Response, jsonify, render_template, request, send_from_directory

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
# On Vercel serverless functions the project directory is read-only; use /tmp for ephemeral SQLite
_DEFAULT_DB = (
    "/tmp/messages.db" if os.environ.get("VERCEL") else str(DATA_DIR / "messages.db")
)
DB_PATH = Path(os.environ.get("CONTACT_DB_PATH", _DEFAULT_DB))
ASSETS_DIR = BASE_DIR / "static" / "assets"
RESUME_FILENAME = "Hari_Chakradhar_Gollapalli_Resume.pdf"

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
RATE_LIMIT_WINDOW_SECONDS = 60
RATE_LIMIT_MAX_REQUESTS = 5
_submission_timestamps: dict[str, list[float]] = {}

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
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024  # 64 KB max request body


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


def is_rate_limited(client_ip: str) -> bool:
    """Simple in-memory sliding-window rate limiter per client IP."""
    now = time.monotonic()
    recent = [
        ts
        for ts in _submission_timestamps.get(client_ip, [])
        if now - ts < RATE_LIMIT_WINDOW_SECONDS
    ]
    if len(recent) >= RATE_LIMIT_MAX_REQUESTS:
        _submission_timestamps[client_ip] = recent
        return True
    recent.append(now)
    _submission_timestamps[client_ip] = recent
    return False


def send_optional_smtp_notification(
    name: str, sender_email: str, subject: str, message: str
) -> bool:
    """
    Send an email notification if SMTP environment variables are configured.
    Silently returns False when unconfigured so local/demo deployments still succeed.
    """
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
    """Attach standard security and privacy headers to all HTTP responses."""
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault(
        "Permissions-Policy", "geolocation=(), microphone=(), camera=()"
    )
    return response


@app.route("/", methods=["GET"])
def index() -> str:
    """Render the main developer portfolio page."""
    return render_template("index.html")


@app.route("/favicon.ico", methods=["GET"])
def favicon():
    """Serve the SVG favicon for legacy /favicon.ico requests."""
    return send_from_directory(
        directory=str(ASSETS_DIR),
        path="favicon.svg",
        mimetype="image/svg+xml",
    )


@app.route("/api/health", methods=["GET"])
def health_check():
    """Health check endpoint used by Render and uptime monitors."""
    return jsonify(
        {
            "status": "ok",
            "service": "hari-chakradhar-portfolio",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    )


@app.route("/api/resume", methods=["GET"])
def download_resume():
    """Serve Hari Chakradhar Gollapalli's resume PDF as a download or inline preview."""
    resume_path = ASSETS_DIR / RESUME_FILENAME
    if not resume_path.is_file():
        logger.warning("Resume PDF not found at %s", resume_path)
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
    """Validate, rate-limit, persist, and optionally email contact form submissions."""
    client_ip = (
        request.headers.get("X-Forwarded-For", "").split(",")[0].strip()
        or request.remote_addr
        or "unknown"
    )
    if is_rate_limited(client_ip):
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
        return (
            jsonify({"ok": False, "error": "Invalid request payload. Expected JSON."}),
            400,
        )

    name = str(payload.get("name", "")).strip()
    email = str(payload.get("email", "")).strip()
    subject = str(payload.get("subject", "")).strip() or "Portfolio Inquiry"
    message = str(payload.get("message", "")).strip()
    honeypot = str(payload.get("website", "")).strip()

    # Silent success for bot honeypot triggers
    if honeypot:
        return jsonify({"ok": True, "message": "Thank you for reaching out!"})

    errors: dict[str, str] = {}
    if len(name) < 2 or len(name) > 100:
        errors["name"] = "Please enter your name (2–100 characters)."
    if not EMAIL_PATTERN.match(email) or len(email) > 150:
        errors["email"] = "Please provide a valid email address."
    if len(subject) > 150:
        errors["subject"] = "Subject must be 150 characters or fewer."
    if len(message) < 10 or len(message) > 3000:
        errors["message"] = "Please enter a message between 10 and 3000 characters."

    if errors:
        return jsonify({"ok": False, "errors": errors, "error": "Please review the highlighted fields."}), 400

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
                    "error": "Could not save your message right now. Please email harigollapalli729@gmail.com directly.",
                }
            ),
            500,
        )

    emailed = False
    try:
        emailed = send_optional_smtp_notification(name, email, subject, message)
    except Exception:
        logger.exception("Optional SMTP notification failed; message remains stored in SQLite.")

    logger.info("Contact message saved from %s <%s> (emailed=%s)", name, email, emailed)
    return (
        jsonify(
            {
                "ok": True,
                "message": "Thanks for your message, "
                + name.split()[0]
                + "! It has been received and Hari will get back to you soon.",
                "emailed": emailed,
            }
        ),
        201,
    )


@app.route("/robots.txt", methods=["GET"])
def robots_txt() -> Response:
    """Serve robots.txt for search engine indexing."""
    host_url = request.url_root.rstrip("/")
    content = f"User-agent: *\nAllow: /\nSitemap: {host_url}/sitemap.xml\n"
    return Response(content, mimetype="text/plain")


@app.route("/sitemap.xml", methods=["GET"])
def sitemap_xml() -> Response:
    """Serve a minimal XML sitemap."""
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


# Ensure SQLite schema exists on startup (tolerates read-only serverless cold starts)
try:
    init_db()
except OSError:
    logger.warning("Could not initialize SQLite DB at %s during import.", DB_PATH)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)
