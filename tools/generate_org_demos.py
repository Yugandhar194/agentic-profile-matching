"""Generate organization JDs and fictional resumes, then rank and compare candidates."""
from pathlib import Path

from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.matching import compare_candidates, score_candidates
from src.requirements import extract_requirements
from src.resume_store import ResumeStore


JD_DIR = ROOT / "docs" / "organization_jds"
FICTIONAL_RESUME_DIR = ROOT / "data" / "fictional_resumes"


JDS = {
    "Apple": {
        "role": "Software Engineer - Platform and Applications",
        "summary": "Build reliable, high-performance experiences across Apple ecosystem applications.",
        "base": "Swift, Objective-C, iOS, C++, REST APIs",
        "nice": "Python, Docker, GCP",
        "tracks": [
            ("2+ years", "Contribute to iOS features, application debugging and REST API integration."),
            ("3+ years", "Own iOS modules, performance profiling, code review and cross-team delivery."),
            ("4+ years", "Lead platform architecture, mentor engineers and drive Objective-C/Swift modernization."),
        ],
    },
    "Microsoft": {
        "role": "Cloud Application Engineer",
        "summary": "Create secure cloud applications and developer services for enterprise customers.",
        "base": "C#, .NET, Azure, SQL, REST APIs",
        "nice": "Docker, Kubernetes, Python",
        "tracks": [
            ("2+ years", "Implement Azure-backed services, APIs and SQL data workflows."),
            ("3+ years", "Own cloud components, observability, CI/CD and reliability reviews."),
            ("4+ years", "Architect distributed Azure solutions and lead secure cloud modernization."),
        ],
    },
    "Google": {
        "role": "Backend Infrastructure Engineer",
        "summary": "Develop scalable distributed systems and data infrastructure.",
        "base": "Go, Python, Java, GCP, Kubernetes",
        "nice": "Docker, SQL, TensorFlow",
        "tracks": [
            ("2+ years", "Build backend services, tests and GCP deployments."),
            ("3+ years", "Operate distributed services, improve latency and participate in incident reviews."),
            ("4+ years", "Lead system design, capacity planning and infrastructure architecture."),
        ],
    },
    "Amazon": {
        "role": "Full Stack Engineer - Commerce Services",
        "summary": "Deliver resilient customer-facing services and operational tooling at scale.",
        "base": "Java, React, AWS, SQL, REST APIs",
        "nice": "Python, Docker, Kubernetes",
        "tracks": [
            ("2+ years", "Implement React features, Java services and AWS deployments."),
            ("3+ years", "Own service components, production support and operational metrics."),
            ("4+ years", "Lead architecture, on-call standards and cross-service modernization."),
        ],
    },
    "Uber": {
        "role": "Marketplace Platform Engineer",
        "summary": "Build real-time marketplace systems for riders, drivers and operations.",
        "base": "Go, Java, React, SQL, Kubernetes",
        "nice": "Python, Docker, GCP",
        "tracks": [
            ("2+ years", "Develop marketplace APIs, React workflows and reliable data integrations."),
            ("3+ years", "Own real-time services, experimentation platforms and production incident response."),
            ("4+ years", "Lead marketplace architecture, technical strategy and engineering mentoring."),
        ],
    },
}


RESUMES = [
    ("Maya_IOS_Engineer", "Maya Chen", "2 years experience", "Swift, Objective-C, iOS, C++, REST APIs", "Built iOS features and REST API integrations."),
    ("Owen_Cloud_Engineer", "Owen Shah", "3 years experience", "C#, Azure, SQL, REST APIs, Docker", "Built enterprise Azure APIs and CI/CD workflows."),
    ("Priya_Backend_Engineer", "Priya Nair", "4 years experience", "Go, Python, Java, GCP, Kubernetes, Docker", "Operated distributed backend services and GCP infrastructure."),
    ("Liam_FullStack_Engineer", "Liam Garcia", "3 years experience", "Java, React, AWS, SQL, REST APIs, Docker", "Developed commerce services and React applications."),
    ("Noah_Marketplace_Engineer", "Noah Patel", "4 years experience", "Go, Java, React, SQL, Kubernetes, Python, Docker", "Led real-time marketplace APIs and Kubernetes deployments."),
]


def pdf(path: Path, title: str, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    document = SimpleDocTemplate(str(path), pagesize=letter, leftMargin=0.65 * inch, rightMargin=0.65 * inch, topMargin=0.55 * inch, bottomMargin=0.55 * inch, title=title)
    styles = getSampleStyleSheet()
    body = ParagraphStyle("Body", parent=styles["BodyText"], fontName="Helvetica", fontSize=9.5, leading=13)
    story = [Paragraph(title.replace("&", "&amp;"), styles["Heading1"]), Spacer(1, 0.12 * inch)]
    for index, line in enumerate(lines):
        if not line:
            story.append(Spacer(1, 0.08 * inch))
        elif line.isupper() or line.endswith(":"):
            story.append(Paragraph(line.replace("&", "&amp;"), styles["Heading2"]))
        else:
            story.append(Paragraph(line.replace("&", "&amp;"), body))
    document.build(story)


def generate_jds() -> None:
    JD_DIR.mkdir(parents=True, exist_ok=True)
    for org, jd in JDS.items():
        lines = [
            jd["summary"],
            "",
            f"{org} - {jd['role']}",
            "CORE REQUIREMENTS:",
            jd["base"],
            "PREFERRED:",
            jd["nice"],
        ]
        for track, description in jd["tracks"]:
            lines += ["", f"Experience track: {track}", description]
        pdf(JD_DIR / f"{org}_Job_Description.pdf", f"{org} - {jd['role']}", lines)


def generate_resumes() -> None:
    FICTIONAL_RESUME_DIR.mkdir(parents=True, exist_ok=True)
    for filename, name, experience, skills, summary in RESUMES:
        pdf(FICTIONAL_RESUME_DIR / f"{filename}.pdf", name, [
            name,
            "Software Engineer",
            "",
            "SUMMARY:",
            summary,
            "",
            "EXPERIENCE:",
            experience,
            "",
            "TECHNICAL SKILLS:",
            skills,
        ])


def read_pdf(path: Path) -> str:
    return "\n".join(page.extract_text() or "" for page in PdfReader(str(path)).pages)


def load_unique_candidates() -> list[dict]:
    candidates = ResumeStore(str(FICTIONAL_RESUME_DIR)).load_all()
    candidates += ResumeStore(str(ROOT / "data" / "resumes")).load_all()
    unique = {}
    for candidate in candidates:
        stem = Path(candidate["file"]).stem
        if stem not in unique:
            unique[stem] = candidate
    return list(unique.values())


def org_results() -> str:
    candidates = load_unique_candidates()
    lines = ["# Organization Job Description Rankings", "",
              "Rankings are deterministic heuristic results for demo purposes, not hiring decisions.", ""]
    for org in JDS:
        jd_path = JD_DIR / f"{org}_Job_Description.pdf"
        jd_text = read_pdf(jd_path)
        lines += [f"## {org}"]
        for threshold in (2, 3, 4):
            requirements = extract_requirements(jd_text)
            requirements["min_years"] = float(threshold)
            ranked = score_candidates(candidates, requirements)
            top3 = ranked[:3]
            lines += [f"### Minimum experience: {threshold}+ years",
                      "| Rank | Candidate | Score | Experience |",
                      "|---|---|---:|---:|"]
            for rank, candidate in enumerate(ranked[:10], 1):
                lines.append(f"| {rank} | {candidate['name']} | {candidate['score']} | {candidate['years_experience']} |")
            lines += ["", "Top-3 comparison:",
                      *[f"- {item['name']}: score {item['score']}, experience {item['years_experience']}, gaps: {', '.join(item['gaps']) or 'None'}" for item in compare_candidates(top3)]]
            top_names = ", ".join(candidate["name"] for candidate in top3)
            lines += ["", "Top 3 interview questions:",
                      f"1. Give a concrete example relevant to {JDS[org]['role']} and explain your individual contribution, trade-offs, and measurable result.",
                      f"2. Among {top_names}, which skills or project evidence should each candidate demonstrate through a live technical exercise, and why?",
                      f"3. How would you address the strongest role gap identified in your ranking (missing skills or experience below {threshold}+ years), and how would you validate improvement?"]
            lines.append("")
    return "\n".join(lines)


def main() -> None:
    generate_jds()
    generate_resumes()
    report = org_results()
    report_path = ROOT / "docs" / "ORGANIZATION_DEMO_RESULTS.md"
    report_path.write_text(report, encoding="utf-8")
    print(f"Generated JDs in {JD_DIR}")
    print(f"Generated resumes in {FICTIONAL_RESUME_DIR}")
    print(f"Wrote report to {report_path}")


if __name__ == "__main__":
    main()
