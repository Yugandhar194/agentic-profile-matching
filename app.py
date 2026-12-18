import streamlit as st
from pathlib import Path
from pypdf import PdfReader
from matching_agent import run_agent
from src.resume_store import ResumeStore
from src.requirements import extract_requirements
from src.matching import score_candidates, compare_candidates, interview_questions, build_report

st.set_page_config(page_title="TalentMatch AI",page_icon="🧭",layout="wide")
st.title("🧭 TalentMatch AI — Agentic Profile Matching")
st.caption("LangGraph workflow • explainable ranking • iterative screening")
with st.sidebar:
    st.header("Resume workspace")
    uploaded=st.file_uploader("Upload resumes (PDF, DOCX, TXT)",accept_multiple_files=True,type=["pdf","docx","txt"])
    if uploaded:
        import pathlib
        d=pathlib.Path("data/resumes"); d.mkdir(parents=True,exist_ok=True)
        for f in uploaded: (d/f.name).write_bytes(f.getbuffer())
        st.success(f"Saved {len(uploaded)} resume(s).")
    st.info("Try the included sample resumes, or upload your own.")
    org=st.selectbox("Organization JD demo",["Custom","Apple","Microsoft","Google","Amazon","Uber"])
    experience_track=st.selectbox("Experience track",[2,3,4])
    if st.button("Load organization JD") and org!="Custom":
        jd_path=Path("docs/organization_jds") / f"{org}_Job_Description.pdf"
        if jd_path.exists():
            st.session_state.jd="\n".join(page.extract_text() or "" for page in PdfReader(str(jd_path)).pages)
            st.session_state.minimum_track=float(experience_track)
            st.success(f"Loaded {org} JD ({experience_track}+ years)")
        else:
            st.error("Organization JD PDFs have not been generated.")
    if st.button("Load sample resumes"):
        st.success("Sample resumes are included in data/resumes.")

if "history" not in st.session_state: st.session_state.history=[]
if "jd" not in st.session_state:
    st.session_state.jd="Full Stack Developer with 1.5+ years experience. Angular, ASP.NET Core, Spring Boot, REST APIs, SQL, PostgreSQL, Docker and Azure DevOps required; React, Next.js and Python are preferred."
jd=st.text_area("Job description / requirements",value=st.session_state.jd,height=130,placeholder="Example: Full Stack Developer with Angular, ASP.NET Core, Spring Boot and SQL experience.")
query=st.chat_input("Ask: Find React candidates with 3+ years, compare top 3, or refine requirements…")
if query:
    st.session_state.history.append({"role":"user","content":query})
    if any(x in query.lower() for x in ["find","search","candidate","compare","rank","react","python","java","years","requirement"]):
        st.session_state.jd=(jd+"\n"+query).strip()
        result=run_agent(query,jd=st.session_state.jd)
        st.session_state.last=result
        st.session_state.history.append({"role":"assistant","content":result["response"]})
    else:
        st.session_state.history.append({"role":"assistant","content":"Tell me a new criterion (for example, add AWS as preferred) or ask me to compare the top 3."})
for msg in st.session_state.history:
    with st.chat_message(msg["role"]): st.markdown(msg["content"])
if st.button("Run / Re-rank candidates",type="primary"):
    req=extract_requirements(jd)
    if "minimum_track" in st.session_state:
        req["min_years"]=st.session_state.minimum_track
    candidates=ResumeStore().load_all()
    ranked=score_candidates(candidates,req)
    st.session_state.last={"requirements":req,"shortlist":ranked,"response":build_report(ranked,req)}
    st.session_state.jd=jd
if "last" in st.session_state:
    res=st.session_state.last
    ranked=res.get("shortlist",[])
    if ranked:
        st.subheader("Ranked shortlist")
        st.dataframe([{"Rank":i+1,"Candidate":c["name"],"ATS Score":c["score"],"Experience":c["years_experience"],"Strengths":", ".join(c["strengths"]),"Red Flags or Blockers":", ".join(c["gaps"])} for i,c in enumerate(ranked)],use_container_width=True)
        a,b=st.columns(2)
        with a:
            if st.button("Compare top 3"): st.json(compare_candidates(ranked[:3]))
        with b:
            if st.button("Generate interview questions"):
                st.json({c["name"]:interview_questions(c) for c in ranked[:3]})
        st.download_button("Download match report",res.get("response",""),file_name="candidate_match_report.md")
    else: st.warning("No readable resumes found. Upload files or add sample resumes.")
