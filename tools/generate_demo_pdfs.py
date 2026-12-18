"""Generate PDF copies of the bundled TXT demo resumes."""
from pathlib import Path

from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RESUME_DIR = PROJECT_ROOT / "data" / "resumes"


def generate_pdf(txt_path: Path) -> Path:
    pdf_path = txt_path.with_suffix(".pdf")
    text = txt_path.read_text(encoding="utf-8")

    document = SimpleDocTemplate(
        str(pdf_path),
        pagesize=letter,
        rightMargin=0.75 * inch,
        leftMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
        title=txt_path.stem.replace("_", " ").title(),
    )
    styles = getSampleStyleSheet()
    body = ParagraphStyle(
        "DemoResumeBody",
        parent=styles["BodyText"],
        alignment=TA_LEFT,
        fontName="Helvetica",
        fontSize=10,
        leading=14,
        spaceAfter=6,
    )
    story = []
    for index, line in enumerate(text.splitlines()):
        if not line.strip():
            story.append(Spacer(1, 0.08 * inch))
            continue
        style = styles["Heading1"] if index == 0 else body
        story.append(Paragraph(line.replace("&", "&amp;"), style))

    document.build(story)
    return pdf_path


def main() -> None:
    RESUME_DIR.mkdir(parents=True, exist_ok=True)
    generated = [generate_pdf(path) for path in sorted(RESUME_DIR.glob("*.txt"))]
    print("Generated:")
    for path in generated:
        print(path)


if __name__ == "__main__":
    main()
