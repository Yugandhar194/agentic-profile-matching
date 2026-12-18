"""Requirement extraction with a deterministic fallback; no API key required."""
import re
KNOWN=["React","Python","Java","Spring Boot","Angular","ASP.NET Core","Next.js","Node.js","SQL","Docker","AWS","GCP","Azure","Azure DevOps","Kubernetes","C#","C++","Go","Kotlin","Swift","Objective-C","iOS","Android","Scala","TensorFlow","PyTorch","TypeScript","JavaScript","LangChain","LangGraph","FastAPI","Django","PostgreSQL","MongoDB","MySQL","REST APIs"]
def extract_requirements(jd: str) -> dict:
    text=jd or ""
    low=text.lower()
    found=[s for s in KNOWN if s.lower() in low]
    must=[]; nice=[]
    for line in text.splitlines():
        l=line.lower()
        target=nice if any(k in l for k in ["nice to have","preferred","bonus","good to have"]) else must
        target.extend(s for s in found if s.lower() in l and s not in target)
    if not must: must=found
    years=re.search(r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years|yrs)",low)
    return {"must_have":must,"nice_to_have":nice,"min_years":float(years.group(1)) if years else 0.0,
            "education":[], "keywords":list(dict.fromkeys(found)), "source_text":text}
