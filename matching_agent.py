"""LangGraph-powered candidate matching workflow."""
from __future__ import annotations
from typing import TypedDict, Annotated, Any
from operator import add
from pathlib import Path
import json, re
from langgraph.graph import StateGraph, START, END
from src.resume_store import ResumeStore
from src.matching import score_candidates, compare_candidates, interview_questions, build_report
from src.requirements import extract_requirements

class AgentState(TypedDict, total=False):
    messages: Annotated[list[dict], add]
    user_query: str
    jd: str
    requirements: dict
    candidates: list[dict]
    shortlist: list[dict]
    ranking_history: list[dict]
    report: str
    feedback: str
    action: str
    response: str
    round: int
    store_path: str

def parse_jd(state: AgentState):
    q = state.get("user_query", "")
    jd = state.get("jd") or q
    return {"jd": jd, "action": _intent(q), "messages": [{"role":"user","content":q}]}

def extract_node(state: AgentState):
    req = extract_requirements(state.get("jd",""))
    # Conversational refinements are merged into the active requirement set.
    q = state.get("user_query","").lower()
    skills = list(req.get("must_have", []))
    for skill in ["react","python","java","spring boot","angular","node.js","sql","docker","aws","kubernetes"]:
        if skill in q and skill not in [s.lower() for s in skills]:
            skills.append(skill)
    years = re.search(r"(\d+(?:\.\d+)?)\s*\+?\s*years?", q)
    if years: req["min_years"] = max(float(req.get("min_years",0)), float(years.group(1)))
    if skills: req["must_have"] = skills
    return {"requirements": req}

def search_node(state: AgentState):
    store = ResumeStore(state.get("store_path","data/resumes"))
    return {"candidates": store.load_all()}

def rank_node(state: AgentState):
    ranked = score_candidates(state.get("candidates",[]), state.get("requirements",{}))
    history = state.get("ranking_history", [])
    history = history + [{"round":state.get("round",1),"ranking":[{"id":x["id"],"score":x["score"]} for x in ranked]}]
    return {"shortlist":ranked[:10], "ranking_history":history}

def report_node(state: AgentState):
    action = state.get("action","search")
    shortlist = state.get("shortlist",[])
    if action == "compare":
        report = json.dumps(compare_candidates(shortlist[:3]), indent=2)
    elif action == "questions":
        report = json.dumps(interview_questions(shortlist[0]) if shortlist else [], indent=2)
    else:
        report = build_report(shortlist, state.get("requirements",{}))
    return {"report":report, "response":report}

def human_feedback(state: AgentState):
    # Human-in-the-loop checkpoint: user can submit new criteria in the next turn.
    feedback = state.get("feedback","")
    if feedback:
        return {"user_query":feedback, "jd":(state.get("jd","") + "\nAdditional criteria: " + feedback).strip(), "round":state.get("round",1)+1}
    return {}

def _intent(q):
    q=q.lower()
    if "compare" in q: return "compare"
    if "interview" in q or "questions" in q: return "questions"
    return "search"

def build_agent(checkpointer=None):
    graph=StateGraph(AgentState)
    graph.add_node("parse_jd",parse_jd)
    graph.add_node("extract_requirements",extract_node)
    graph.add_node("search_resumes",search_node)
    graph.add_node("rank_candidates",rank_node)
    graph.add_node("generate_report",report_node)
    graph.add_node("human_feedback",human_feedback)
    graph.add_edge(START,"parse_jd")
    graph.add_edge("parse_jd","extract_requirements")
    graph.add_edge("extract_requirements","search_resumes")
    graph.add_edge("search_resumes","rank_candidates")
    graph.add_edge("rank_candidates","generate_report")
    graph.add_edge("generate_report","human_feedback")
    graph.add_edge("human_feedback",END)
    return graph.compile(checkpointer=checkpointer)

def run_agent(query: str, *, jd: str="", store_path="data/resumes", history=None):
    app=build_agent()
    result=app.invoke({"user_query":query,"jd":jd,"store_path":store_path,"messages":history or [],"round":1})
    return result

if __name__ == "__main__":
    print(run_agent("Find React developers with 3+ years experience")["response"])
