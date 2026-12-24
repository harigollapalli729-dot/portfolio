"""
Pure-Python PDF generator for Hari Chakradhar Gollapalli's Resume.

Produces a crisp, ATS-friendly, single-page A4 vector PDF with:
- Real selectable text (Helvetica & Helvetica-Bold standard PDF Type1 fonts)
- Dark-navy header banner with electric-blue & purple accent rules
- Clickable mailto: and GitHub URL annotations
- Zero third-party dependencies so it runs anywhere Python 3 is installed.

Run:
    python scripts/generate_resume.py
"""

from __future__ import annotations

from pathlib import Path

OUT_PATH = (
    Path(__file__).resolve().parent.parent
    / "static"
    / "assets"
    / "Hari_Chakradhar_Gollapalli_Resume.pdf"
)

# A4 dimensions in PDF points (72 pt/in)
PAGE_W = 595.28
PAGE_H = 841.89


def pdf_escape(text: str) -> str:
    """Escape characters special to PDF literal strings (WinAnsi safe ASCII)."""
    safe = (
        text.replace("\u2013", "-")
        .replace("\u2014", "-")
        .replace("\u2022", "*")
        .replace("\u2019", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
    )
    return safe.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


class PDFBuilder:
    def __init__(self) -> None:
        self.commands: list[str] = []
        self.annots: list[dict[str, object]] = []

    def rect(self, x: float, y: float, w: float, h: float, rgb: tuple[float, float, float]) -> None:
        r, g, b = rgb
        self.commands.append(f"{r:.3f} {g:.3f} {b:.3f} rg {x:.2f} {y:.2f} {w:.2f} {h:.2f} re f")

    def line(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        rgb: tuple[float, float, float],
        width: float = 1.0,
    ) -> None:
        r, g, b = rgb
        self.commands.append(
            f"{r:.3f} {g:.3f} {b:.3f} RG {width:.2f} w {x1:.2f} {y1:.2f} m {x2:.2f} {y2:.2f} l S"
        )

    def rounded_badge(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        fill_rgb: tuple[float, float, float],
        border_rgb: tuple[float, float, float],
    ) -> None:
        self.rect(x, y, w, h, fill_rgb)
        r, g, b = border_rgb
        self.commands.append(
            f"{r:.3f} {g:.3f} {b:.3f} RG 0.60 w {x:.2f} {y:.2f} {w:.2f} {h:.2f} re S"
        )

    def text(
        self,
        x: float,
        y: float,
        content: str,
        size: float = 10,
        bold: bool = False,
        rgb: tuple[float, float, float] = (0.09, 0.13, 0.21),
    ) -> None:
        font = "/F2" if bold else "/F1"
        r, g, b = rgb
        esc = pdf_escape(content)
        self.commands.append(
            f"BT {font} {size:.2f} Tf {r:.3f} {g:.3f} {b:.3f} rg 1 0 0 1 {x:.2f} {y:.2f} Tm ({esc}) Tj ET"
        )

    def link(self, x1: float, y1: float, x2: float, y2: float, uri: str) -> None:
        self.annots.append({"rect": (x1, y1, x2, y2), "uri": uri})

    def wrap_text(self, content: str, max_chars: int) -> list[str]:
        words = content.split()
        lines: list[str] = []
        current = ""
        for word in words:
            candidate = f"{current} {word}".strip()
            if len(candidate) <= max_chars:
                current = candidate
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines

    def section_heading(self, x: float, y: float, title: str, right_x: float) -> float:
        self.text(x, y, title.upper(), size=10.5, bold=True, rgb=(0.24, 0.30, 0.78))
        self.line(x, y - 5, right_x, y - 5, rgb=(0.22, 0.74, 0.97), width=1.2)
        return y - 22

    def build_pdf_bytes(self) -> bytes:
        stream_data = "\n".join(self.commands).encode("latin-1", errors="replace")

        objects: list[bytes] = []

        # 1: Catalog
        objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
        # 2: Pages
        objects.append(b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>")

        # Annot object numbers start at 7
        annot_refs = [f"{7 + idx} 0 R" for idx in range(len(self.annots))]
        annots_entry = f"/Annots [{' '.join(annot_refs)}]" if annot_refs else ""

        # 3: Page
        page_dict = (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {PAGE_W:.2f} {PAGE_H:.2f}] "
            f"/Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> "
            f"/Contents 6 0 R {annots_entry} >>"
        )
        objects.append(page_dict.encode("ascii"))

        # 4: Helvetica
        objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
        # 5: Helvetica-Bold
        objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")

        # 6: Content stream
        content_obj = (
            f"<< /Length {len(stream_data)} >>\nstream\n".encode("ascii")
            + stream_data
            + b"\nendstream"
        )
        objects.append(content_obj)

        # 7+: Link annotations
        for annot in self.annots:
            x1, y1, x2, y2 = annot["rect"]  # type: ignore[misc]
            uri = str(annot["uri"])
            annot_obj = (
                f"<< /Type /Annot /Subtype /Link /Rect [{x1:.2f} {y1:.2f} {x2:.2f} {y2:.2f}] "
                f"/Border [0 0 0] /A << /Type /Action /S /URI /URI ({pdf_escape(uri)}) >> >>"
            )
            objects.append(annot_obj.encode("ascii"))

        # Assemble PDF with xref table
        out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offsets: list[int] = [0]
        for idx, obj in enumerate(objects, start=1):
            offsets.append(len(out))
            out.extend(f"{idx} 0 obj\n".encode("ascii"))
            out.extend(obj)
            out.extend(b"\nendobj\n")

        xref_pos = len(out)
        out.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
        out.extend(b"0000000000 65535 f \n")
        for off in offsets[1:]:
            out.extend(f"{off:010d} 00000 n \n".encode("ascii"))

        trailer = (
            f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref_pos}\n%%EOF\n"
        )
        out.extend(trailer.encode("ascii"))
        return bytes(out)


def generate_resume() -> Path:
    pdf = PDFBuilder()

    navy = (0.03, 0.06, 0.16)
    electric_blue = (0.22, 0.74, 0.97)
    purple = (0.55, 0.36, 0.96)
    slate = (0.19, 0.25, 0.34)
    muted = (0.37, 0.43, 0.52)
    dark = (0.06, 0.09, 0.16)
    white = (0.98, 0.99, 1.0)
    sky_light = (0.65, 0.87, 0.99)

    margin_x = 46
    right_x = PAGE_W - margin_x

    # Header banner
    banner_h = 112
    pdf.rect(0, PAGE_H - banner_h, PAGE_W, banner_h, navy)
    # Gradient-inspired dual accent strip along banner bottom
    pdf.rect(0, PAGE_H - banner_h - 3.5, PAGE_W * 0.58, 3.5, electric_blue)
    pdf.rect(PAGE_W * 0.58, PAGE_H - banner_h - 3.5, PAGE_W * 0.42, 3.5, purple)

    # Header Identity
    pdf.text(margin_x, PAGE_H - 42, "HARI CHAKRADHAR GOLLAPALLI", size=21, bold=True, rgb=white)
    pdf.text(
        margin_x,
        PAGE_H - 61,
        "Full Stack Developer  |  Frontend Developer  |  Diploma in CSE (AI)",
        size=10.8,
        bold=False,
        rgb=sky_light,
    )

    # Header Contact Links
    contact_y = PAGE_H - 83
    email_text = "harigollapalli729@gmail.com"
    gh_text = "github.com/harigollapalli729-dot"
    pdf.text(margin_x, contact_y, f"Email: {email_text}", size=8.8, rgb=(0.86, 0.91, 0.97))
    pdf.link(margin_x + 26, contact_y - 3, margin_x + 170, contact_y + 10, f"mailto:{email_text}")

    pdf.text(margin_x + 186, contact_y, "|", size=8.8, rgb=(0.45, 0.53, 0.66))
    pdf.text(margin_x + 198, contact_y, f"GitHub: {gh_text}", size=8.8, rgb=(0.86, 0.91, 0.97))
    pdf.link(
        margin_x + 230,
        contact_y - 3,
        margin_x + 382,
        contact_y + 10,
        "https://github.com/harigollapalli729-dot",
    )

    pdf.text(
        margin_x,
        contact_y - 15,
        "College: GIET Polytechnic College  |  Academic Year: 2026-2027  |  LinkedIn: Available on update",
        size=8.2,
        rgb=(0.68, 0.75, 0.85),
    )

    y = PAGE_H - banner_h - 28

    # Career Objective
    y = pdf.section_heading(margin_x, y, "Career Objective", right_x)
    objective = (
        "Motivated Full Stack and Frontend Developer pursuing a Diploma in Computer Science & "
        "Engineering (Artificial Intelligence) at GIET Polytechnic College (2026-2027). Skilled in "
        "building responsive web interfaces and structured backend applications with HTML5, CSS3, "
        "JavaScript, Python, PHP, Java, and SQL. Seeking an internship or entry-level engineering "
        "role to contribute clean code, solve practical problems, and grow in a collaborative team."
    )
    for ln in pdf.wrap_text(objective, 102):
        pdf.text(margin_x, y, ln, size=9.2, rgb=slate)
        y -= 12.8
    y -= 10

    # Education
    y = pdf.section_heading(margin_x, y, "Education", right_x)
    pdf.text(
        margin_x,
        y,
        "Diploma in Computer Science & Engineering (Artificial Intelligence)",
        size=10.4,
        bold=True,
        rgb=dark,
    )
    pdf.text(right_x - 62, y, "2026 - 2027", size=9.4, bold=True, rgb=(0.14, 0.45, 0.76))
    y -= 13.5
    pdf.text(margin_x, y, "GIET Polytechnic College", size=9.4, bold=False, rgb=muted)
    y -= 13.5
    edu_note = (
        "Relevant Coursework: Web Technologies (HTML5, CSS3, JavaScript), Python Programming & AI "
        "Foundations, Database Management Systems (SQL), Object-Oriented Programming in Java, "
        "PHP Server-Side Scripting, Software Engineering, and Technical Communication."
    )
    for ln in pdf.wrap_text(edu_note, 104):
        pdf.text(margin_x, y, ln, size=8.9, rgb=slate)
        y -= 12.2
    y -= 11

    # Technical & Soft Skills
    y = pdf.section_heading(margin_x, y, "Skills & Core Competencies", right_x)
    skill_groups = [
        ("Frontend:", "HTML5, CSS3, Responsive Web Design, Glassmorphism UI, JavaScript (ES6+)"),
        ("Backend:", "Python (Flask), PHP, Java (OOP), REST APIs, Form Validation"),
        ("Databases:", "SQL, Relational Schema Design, SQLite, MySQL Fundamentals"),
        ("Tools & Platforms:", "Git, GitHub, Render Cloud Deployment, VS Code, SEO & Accessibility"),
        ("Soft Skills:", "Communication, Technical Documentation, Teamwork, Problem Solving"),
    ]
    for label, values in skill_groups:
        pdf.text(margin_x, y, label, size=9.1, bold=True, rgb=dark)
        pdf.text(margin_x + 92, y, values, size=9.1, rgb=slate)
        y -= 13.5

    y -= 7

    # Skill Pills Strip
    pill_items = ["HTML5", "CSS3", "JavaScript", "Python", "Java", "SQL", "PHP", "Communication"]
    px = margin_x
    for item in pill_items:
        pw = len(item) * 5.2 + 14
        pdf.rounded_badge(px, y - 4, pw, 15, fill_rgb=(0.91, 0.96, 1.0), border_rgb=(0.45, 0.77, 0.96))
        pdf.text(px + 7, y + 0.5, item, size=7.8, bold=True, rgb=(0.06, 0.34, 0.56))
        px += pw + 5
    y -= 24

    # Featured Projects
    y = pdf.section_heading(margin_x, y, "Featured Projects", right_x)

    projects = [
        (
            "Smart Agriculture Management System",
            "Python  |  HTML5  |  CSS3  |  JavaScript  |  SQL",
            [
                "Designed a web-based farming dashboard to monitor crop health, soil moisture, temperature, and humidity.",
                "Built weather-aware irrigation and fertilizer scheduling guidance to improve water efficiency.",
                "Structured a relational SQL database to log plot activity, crop status, and seasonal field insights.",
            ],
        ),
        (
            "Hostel Management Website",
            "HTML5  |  CSS3  |  JavaScript  |  PHP  |  SQL",
            [
                "Engineered a full-stack web platform replacing manual registers with digital room and bed allocation.",
                "Implemented student records, fee payment status tracking, occupancy overviews, and maintenance tickets.",
                "Developed responsive admin dashboards with validated PHP server processing and SQL storage.",
            ],
        ),
        (
            "Personal Developer Portfolio Website",
            "HTML5  |  CSS3  |  JavaScript  |  Python (Flask)  |  SQLite  |  Render",
            [
                "Built a responsive dark-theme glassmorphic portfolio with smooth animations, SEO metadata, and case studies.",
                "Added a Flask backend for validated contact submissions with SQLite persistence and PDF resume delivery.",
            ],
        ),
    ]

    for title, stack, bullets in projects:
        pdf.text(margin_x, y, title, size=10.2, bold=True, rgb=dark)
        y -= 12.5
        pdf.text(margin_x, y, f"Technologies: {stack}", size=8.4, bold=True, rgb=(0.30, 0.25, 0.78))
        y -= 12.8
        for bullet in bullets:
            wrapped = pdf.wrap_text(bullet, 102)
            for idx, ln in enumerate(wrapped):
                prefix = "- " if idx == 0 else "  "
                pdf.text(margin_x + 4, y, prefix + ln, size=8.9, rgb=slate)
                y -= 11.8
        y -= 8

    # Strengths & Highlights
    y -= 2
    y = pdf.section_heading(margin_x, y, "Key Strengths & Interests", right_x)
    strengths = [
        "Full Stack Web Development: End-to-end UI design, backend logic, and database integration.",
        "Clean & Accessible Design: Mobile-first responsive layouts, semantic HTML, and fast load times.",
        "Continuous Learning: Exploring Artificial Intelligence concepts and modern cloud deployment workflows.",
        "Effective Communication: Clear presentation of ideas, documentation, and peer collaboration.",
    ]
    for item in strengths:
        pdf.text(margin_x + 4, y, f"- {item}", size=8.9, rgb=slate)
        y -= 12.4

    # Footer
    pdf.line(margin_x, 48, right_x, 48, rgb=(0.82, 0.86, 0.92), width=0.8)
    pdf.text(
        margin_x,
        34,
        "Hari Chakradhar Gollapalli  |  GIET Polytechnic College  |  Diploma in CSE (AI) (2026-2027)",
        size=8.2,
        rgb=muted,
    )
    pdf.text(right_x - 46, 34, "Page 1 of 1", size=8.2, rgb=muted)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_bytes(pdf.build_pdf_bytes())
    return OUT_PATH


if __name__ == "__main__":
    path = generate_resume()
    print(f"Generated resume PDF: {path} ({path.stat().st_size} bytes)")
