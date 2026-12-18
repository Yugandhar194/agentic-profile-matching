"""Resume ingestion for TXT, PDF and DOCX files."""
from pathlib import Path
import re
def _read(path: Path) -> str:
    if path.suffix.lower()==".txt": return path.read_text(encoding="utf-8",errors="ignore")
    if path.suffix.lower()==".pdf":
        try:
            from pypdf import PdfReader
            return "\n".join(p.extract_text() or "" for p in PdfReader(str(path)).pages)
        except Exception: return ""
    if path.suffix.lower()==".docx":
        try:
            from docx import Document
            return "\n".join(p.text for p in Document(str(path)).paragraphs)
        except Exception: return ""
    return ""
def _candidate(path,text):
    skills=["React","Python","Java","Spring Boot","Angular","ASP.NET Core","Next.js","Node.js","SQL","Docker","AWS","GCP","Azure","Azure DevOps","Kubernetes","C#","C++","Go","Kotlin","Swift","Objective-C","iOS","Android","Scala","TensorFlow","PyTorch","TypeScript","JavaScript","LangChain","FastAPI","Django","PostgreSQL","MongoDB","MySQL","REST APIs"]
    years=re.findall(r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years|yrs)",text.lower())
    return {"id":path.stem,"name":path.stem.replace("_"," ").title(),"file":str(path),
            "text":text,"skills":[s for s in skills if s.lower() in text.lower()],
            "years_experience":max([float(x) for x in years],default=0.0)}
class ResumeStore:
    def __init__(self, directory="data/resumes"): self.directory=Path(directory)
    def load_all(self):
        self.directory.mkdir(parents=True,exist_ok=True)
        return [_candidate(p,_read(p)) for p in sorted(self.directory.iterdir()) if p.suffix.lower() in {".txt",".pdf",".docx"} and _read(p).strip()]
