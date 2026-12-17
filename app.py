import streamlit as st
from matching_agent import run_agent
from src.resume_store import ResumeStore
from src.requirements import extract_requirements
from src.matching import score_candidates,compare_candidates,interview_questions,build_report
st.set_page_config(page_title='TalentMatch AI',page_icon='🧭',layout='wide');st.title('🧭 TalentMatch AI — Agentic Profile Matching');st.caption('LangGraph • explainable ranking • iterative screening')
with st.sidebar:
 st.header('Resume workspace');uploads=st.file_uploader('Upload PDF, DOCX or TXT',type=['pdf','docx','txt'],accept_multiple_files=True)
 if uploads:
  from pathlib import Path
  d=Path('data/resumes');d.mkdir(parents=True,exist_ok=True)
  for f in uploads:(d/f.name).write_bytes(f.getbuffer())
  st.success(f'Saved {len(uploads)} resume(s)')
jd=st.text_area('Job description / criteria',height=130)
if 'history' not in st.session_state:st.session_state.history=[]
q=st.chat_input('Find React candidates with 3+ years, compare top 3, or refine criteria…')
if q:
 st.session_state.history.append({'role':'user','content':q});res=run_agent(q,jd=(jd+'\n'+q).strip());st.session_state.last=res;st.session_state.history.append({'role':'assistant','content':res['response']})
for m in st.session_state.history:
 with st.chat_message(m['role']):st.markdown(m['content'])
if st.button('Run / re-rank candidates',type='primary'):
 req=extract_requirements(jd);cs=score_candidates(ResumeStore().load_all(),req);st.session_state.last={'requirements':req,'shortlist':cs,'response':build_report(cs,req)}
if 'last' in st.session_state:
 r=st.session_state.last;cs=r.get('shortlist',[])
 if cs:
  st.subheader('Ranked shortlist');st.dataframe([{'Rank':i+1,'Candidate':c['name'],'Score':c['score'],'Experience':c['years_experience'],'Strengths':', '.join(c['strengths']),'Gaps':', '.join(c['gaps'])} for i,c in enumerate(cs)],use_container_width=True)
  a,b=st.columns(2)
  if a.button('Compare top 3'):st.json(compare_candidates(cs[:3]))
  if b.button('Interview questions'):st.json({c['name']:interview_questions(c) for c in cs[:3]})
  st.download_button('Download report',r.get('response',''),file_name='candidate_match_report.md')
 else:st.warning('No readable resumes. Upload files or add sample resumes.')
