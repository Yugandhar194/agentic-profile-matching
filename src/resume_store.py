from pathlib import Path
import re
def read_file(p):
 if p.suffix=='.txt': return p.read_text(encoding='utf-8',errors='ignore')
 if p.suffix=='.pdf':
  from pypdf import PdfReader
  return '\n'.join(x.extract_text() or '' for x in PdfReader(str(p)).pages)
 if p.suffix=='.docx':
  from docx import Document
  return '\n'.join(x.text for x in Document(str(p)).paragraphs)
 return ''
class ResumeStore:
 def __init__(self,directory='data/resumes'): self.directory=Path(directory)
 def load_all(self):
  self.directory.mkdir(parents=True,exist_ok=True); out=[]; skills=['React','Python','Java','Spring Boot','Angular','Node.js','SQL','Docker','AWS','Kubernetes','TypeScript','JavaScript','FastAPI','Django','PostgreSQL','MongoDB']
  for p in sorted(self.directory.iterdir()):
   if p.suffix.lower() not in {'.txt','.pdf','.docx'}: continue
   try: t=read_file(p)
   except Exception: continue
   if not t.strip(): continue
   y=re.findall(r'(\\d+(?:\\.\\d+)?)\\s*\\+?\\s*(?:years|yrs)',t.lower())
   out.append({'id':p.stem,'name':p.stem.replace('_',' ').title(),'file':str(p),'text':t,'skills':[s for s in skills if s.lower() in t.lower()],'years_experience':max(map(float,y),default=0.0)})
  return out
