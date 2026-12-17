import re
KNOWN=['React','Python','Java','Spring Boot','Angular','Node.js','SQL','Docker','AWS','Kubernetes','TypeScript','JavaScript','LangChain','LangGraph','FastAPI','Django','PostgreSQL','MongoDB']
def extract_requirements(jd):
 low=(jd or '').lower(); found=[s for s in KNOWN if s.lower() in low]; must=[]; nice=[]
 for line in (jd or '').splitlines():
  dest=nice if any(x in line.lower() for x in ['nice to have','preferred','bonus','good to have']) else must
  dest.extend(s for s in found if s.lower() in line.lower() and s not in dest)
 if not must: must=found
 m=re.search(r'(\\d+(?:\\.\\d+)?)\\s*\\+?\\s*(?:years|yrs)',low)
 return {'must_have':must,'nice_to_have':nice,'min_years':float(m.group(1)) if m else 0.0,'keywords':found,'source_text':jd}
