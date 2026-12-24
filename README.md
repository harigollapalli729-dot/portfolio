# Hari Chakradhar Gollapalli — Developer Portfolio

A modern, responsive, dark-theme personal developer portfolio built with **HTML5, CSS3, JavaScript, and Python (Flask)** — crafted for **Hari Chakradhar Gollapalli** (Diploma in CSE (AI), **GIET Polytechnic College**, Academic Year **2026–2027**).

## ✨ Highlights

- **Premium Dark Glassmorphic Design** — Obsidian & deep navy background with electric blue and purple accents, ambient aurora glow, subtle particle network, and cursor-tracking card spotlights.
- **Interactive UI & Smooth Animations** — Animated hero role typewriter, Python IDE profile terminal, category filters for Skills and Projects, scroll-reveal choreography, and interactive project case-study modal.
- **Fully Responsive & Accessible** — Built for desktop, tablet, and mobile with semantic HTML5, skip-link, keyboard Escape support, focus rings, ARIA labels, and `prefers-reduced-motion` support.
- **Python Flask Backend** — Serves the site cleanly, handles validated contact form submissions (`POST /api/contact`) with rate limiting, honeypot spam protection, SQLite storage, and optional SMTP email notifications.
- **Real Downloadable Resume PDF** — Includes a crisp, ATS-friendly vector PDF resume generated via pure Python (`scripts/generate_resume.py`) and served at `/api/resume` (download) and `/api/resume?preview=1` (inline preview).
- **SEO & Deployment Ready** — Open Graph tags, JSON-LD `Person` structured data, `/robots.txt`, `/sitemap.xml`, `/api/health`, `render.yaml`, `Procfile`, and `requirements.txt`.

## 📁 Folder Structure

```text
hari-portfolio/
├── app.py                                      # Flask backend & API endpoints
├── requirements.txt                            # Python dependencies (Flask, Gunicorn)
├── render.yaml                                 # Render Blueprint configuration
├── Procfile                                    # Gunicorn web process definition
├── .env.example                                # Optional environment variables template
├── .gitignore                                  # Git ignore rules
├── README.md                                   # Documentation & deployment guide
├── scripts/
│   └── generate_resume.py                      # Pure-Python generator for Resume PDF
├── data/
│   └── .gitkeep                                # SQLite database created here at runtime
├── templates/
│   └── index.html                              # Semantic HTML5 portfolio page
└── static/
    ├── css/
    │   └── styles.css                          # Design system & responsive styles
    ├── js/
    │   └── main.js                             # Animations, filters, modal & contact form
    └── assets/
        ├── favicon.svg                         # Custom SVG favicon
        └── Hari_Chakradhar_Gollapalli_Resume.pdf
```

## 🚀 Run Locally

### 1. Clone the repository
```bash
git clone https://github.com/harigollapalli729-dot/<your-repo-name>.git
cd <your-repo-name>
```

### 2. Create a virtual environment & install dependencies
```bash
python -m venv .venv
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. (Optional) Regenerate the Resume PDF
Edit details inside `scripts/generate_resume.py` and run:
```bash
python scripts/generate_resume.py
```

### 4. Start the server
```bash
python app.py
```
Open **http://localhost:5000** in your browser.

### Optional SMTP Email Alerts for Contact Form
Copy `.env.example` to `.env` (or configure environment variables in Render) with `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, and `CONTACT_NOTIFY_EMAIL` to receive an email notification whenever a visitor submits the contact form. Without SMTP configured, submissions are still safely persisted in SQLite (`data/messages.db`).

## ☁️ Deploy on Render

This repository includes a ready-to-use `render.yaml` Blueprint and `Procfile`.

1. Push this project to a GitHub repository under `https://github.com/harigollapalli729-dot`.
2. Log in to [Render](https://render.com) and click **New → Blueprint** (or **New → Web Service**).
3. Connect your GitHub repository.
4. Render automatically reads `render.yaml` and configures:
   - **Runtime:** Python 3.12
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 60`
   - **Health Check Path:** `/api/health`
5. Click **Apply / Create Web Service** — your portfolio will be live in ~1–2 minutes!

## 📬 Contact

- **Name:** Hari Chakradhar Gollapalli
- **Email:** [harigollapalli729@gmail.com](mailto:harigollapalli729@gmail.com)
- **GitHub:** [github.com/harigollapalli729-dot](https://github.com/harigollapalli729-dot)
- **Education:** Diploma in CSE (AI), GIET Polytechnic College (2026–2027)
