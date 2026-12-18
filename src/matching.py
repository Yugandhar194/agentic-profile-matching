"""Transparent weighted candidate scoring and screening utilities."""
def score_candidates(candidates, requirements):
    must=[x.lower() for x in requirements.get("must_have",[])]
    nice=[x.lower() for x in requirements.get("nice_to_have",[])]
    min_years=float(requirements.get("min_years",0))
    ranked=[]
    for c in candidates:
        skills=[x.lower() for x in c.get("skills",[])]
        text=c.get("text","").lower()
        hit=[s for s in must if s in skills or s in text]
        missing=[s for s in must if s not in hit]
        nice_hit=[s for s in nice if s in skills or s in text]
        skill_score=(len(hit)/len(must)*65 if must else 65)
        exp=float(c.get("years_experience",0))
        exp_score=20 if min_years<=0 else min(20,20*exp/min_years)
        nice_score=10*len(nice_hit)/len(nice) if nice else 10
        evidence_score=5 if text.strip() else 0
        score=round(min(100,skill_score+exp_score+nice_score+evidence_score),1)
        ranked.append({**c,"score":score,"matched_skills":hit,"missing_skills":missing,
                       "nice_to_have_matches":nice_hit,"strengths":hit+nice_hit,
                       "gaps":missing+([f"Experience below {min_years:g} years"] if exp<min_years else []),
                       "recommendation":"Strong match" if score>=80 and not missing else "Consider" if score>=60 else "Low match"})
    return sorted(ranked,key=lambda x:(x["score"],x["years_experience"]),reverse=True)
def compare_candidates(candidates):
    return [{"id":c["id"],"name":c["name"],"score":c["score"],"years_experience":c["years_experience"],
             "matched_skills":c["matched_skills"],"gaps":c["gaps"]} for c in candidates]
def interview_questions(candidate):
    return [f"Describe a project where you used {s} and explain your contribution." for s in candidate.get("matched_skills",[])[:3]] + [
        f"How would you address the gap in {g}?" for g in candidate.get("missing_skills",[])[:2]]
def build_report(ranked, requirements):
    lines=["# Candidate Match Report","",f"**Candidates evaluated:** {len(ranked)}",
           f"**Must-have skills:** {', '.join(requirements.get('must_have',[])) or 'Not specified'}",
           f"**Minimum experience:** {requirements.get('min_years',0):g} years","",
           "Scores are transparent heuristic indicators, not hiring decisions."]
    for i,c in enumerate(ranked,1):
        lines += [f"## {i}. {c['name']} — {c['score']}/100",f"- Recommendation: {c['recommendation']}",
                  f"- Experience: {c['years_experience']} years",
                  f"- Strengths: {', '.join(c['strengths']) or 'No matching evidence found'}",
                  f"- Gaps: {', '.join(c['gaps']) or 'No explicit gaps'}",
                  f"- Improvement: Build demonstrable project evidence for {', '.join(c['missing_skills'])}." if c['missing_skills'] else "- Improvement: Validate depth through a structured interview."]
    return "\n".join(lines)
