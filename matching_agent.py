from typing import TypedDict, Annotated
from operator import add
import re, json
from langgraph.graph import StateGraph, START, END
from src.resume_store import ResumeStore
from src.matching import score_candidates, compare_candidates, interview_questions, build_report
from src.requirements import extract_requirements
class AgentState(TypedDict,total=False):
 messages:Annotated[list[dict],add]; user_query:str; jd:str; requirements:dict; candidates:list[dict]; shortlist:list[dict]; ranking_history:list[dict]; report:str; feedback:str; action:str; response:str; round:int; store_path:str
def parse_jd(s):
 q=s.get('user_query','');return {'jd':s.get('jd') or q,'action':'compare' if 'compare' in q.lower() else 'questions' if 'question' in q.lower() or 'interview' in q.lower() else 'search','messages':[{'role':'user','content':q}]}
def extract_node(s):
 r=extract_requirements(s.get('jd',''));q=s.get('user_query','').lower();skills=list(r.get('must_have',[]))
 for x in ['react','python','java','spring boot','angular','node.js','sql','docker','aws','kubernetes']:
  if x in q and x not in [v.lower() for v in skills]:skills.append(x)
 m=re.search(r'(\\d+(?:\\.\\d+)?)\\s*\\+?\\s*years?',q)
 if m:r['min_years']=max(float(r.get('min_years',0)),float(m.group(1)))
 if skills:r['must_have']=skills
 return {'requirements':r}
def search_node(s):return {'candidates':ResumeStore(s.get('store_path','data/resumes')).load_all()}
def rank_node(s):
 cs=score_candidates(s.get('candidates',[]),s.get('requirements',{}));h=s.get('ranking_history',[])+[{'round':s.get('round',1),'ranking':[{'id':c['id'],'score':c['score']} for c in cs]}];return {'shortlist':cs[:10],'ranking_history':h}
def report_node(s):
 cs=s.get('shortlist',[]);a=s.get('action');r=json.dumps(compare_candidates(cs[:3]),indent=2) if a=='compare' else json.dumps(interview_questions(cs[0]) if cs else [],indent=2) if a=='questions' else build_report(cs,s.get('requirements',{}));return {'report':r,'response':r}
def human_feedback(s):
 f=s.get('feedback','');return {'user_query':f,'jd':(s.get('jd','')+'\nAdditional criteria: '+f).strip(),'round':s.get('round',1)+1} if f else {}
def build_agent(checkpointer=None):
 g=StateGraph(AgentState)
 for n,f in [('parse_jd',parse_jd),('extract_requirements',extract_node),('search_resumes',search_node),('rank_candidates',rank_node),('generate_report',report_node),('human_feedback',human_feedback)]:g.add_node(n,f)
 g.add_edge(START,'parse_jd');g.add_edge('parse_jd','extract_requirements');g.add_edge('extract_requirements','search_resumes');g.add_edge('search_resumes','rank_candidates');g.add_edge('rank_candidates','generate_report');g.add_edge('generate_report','human_feedback');g.add_edge('human_feedback',END);return g.compile(checkpointer=checkpointer)
def run_agent(query,jd='',store_path='data/resumes',history=None):return build_agent().invoke({'user_query':query,'jd':jd,'store_path':store_path,'messages':history or [],'round':1})
