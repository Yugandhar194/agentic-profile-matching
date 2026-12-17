def score_candidates(candidates,req):
 must=[x.lower() for x in req.get('must_have',[])]; nice=[x.lower() for x in req.get('nice_to_have',[])]; minimum=float(req.get('min_years',0)); out=[]
 for c in candidates:
  skills=[x.lower() for x in c.get('skills',[])]; text=c.get('text','').lower(); hit=[x for x in must if x in skills or x in text]; missing=[x for x in must if x not in hit]; nh=[x for x in nice if x in skills or x in text]; exp=float(c.get('years_experience',0))
  score=round(min(100,(len(hit)/len(must)*65 if must else 65)+(20 if minimum<=0 else min(20,20*exp/minimum))+(10*len(nh)/len(nice) if nice else 10)+(5 if text else 0)),1)
  out.append({**c,'score':score,'matched_skills':hit,'missing_skills':missing,'strengths':hit+nh,'gaps':missing+([f'Experience below {minimum:g} years'] if exp<minimum else []),'recommendation':'Strong match' if score>=80 and not missing else 'Consider' if score>=60 else 'Low match'})
 return sorted(out,key=lambda x:(x['score'],x['years_experience']),reverse=True)
def compare_candidates(cs): return [{'id':c['id'],'name':c['name'],'score':c['score'],'years_experience':c['years_experience'],'matched_skills':c['matched_skills'],'gaps':c['gaps']} for c in cs]
def interview_questions(c): return [f'Describe a project using {s}.' for s in c.get('matched_skills',[])[:3]]+[f'How would you address {g}?' for g in c.get('missing_skills',[])[:2]]
def build_report(cs,r):
 lines=['# Candidate Match Report',f'Evaluated: {len(cs)}',f"Must-have: {', '.join(r.get('must_have',[]))}",f"Minimum experience: {r.get('min_years',0)} years",'Scores are heuristic indicators, not hiring decisions.']
 for i,c in enumerate(cs,1): lines += [f"## {i}. {c['name']} — {c['score']}/100",f"- Recommendation: {c['recommendation']}",f"- Strengths: {', '.join(c['strengths'])}",f"- Gaps: {', '.join(c['gaps'])}"]
 return '\n'.join(lines)
