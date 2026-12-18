# TalentMatch AI — Agentic Profile Matching

A LangGraph-based resume matching assistant with a Streamlit chat interface, explainable ranking, requirement refinement, candidate comparison and interview question generation.

## Features
- LangGraph workflow: Parse JD → Extract requirements → Search resumes → Rank → Report → Human feedback.
- Must-have / nice-to-have skill extraction and minimum experience parsing.
- Resume ingestion: TXT, PDF and DOCX.
- Top-10 shortlist, head-to-head comparison, strengths/gaps and interview prompts.
- CLI and Streamlit interfaces.
- Five-plus automated test cases.
- Runs locally without an API key; optional `.env` template included.

## Quick start (Windows PowerShell)
```powershell
cd agentic-profile-matching
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```
If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and activate again.

## CLI
```powershell
python cli.py
```

## Tests
```powershell
pytest -q
```

## Resume data
Sample TXT and generated PDF resumes are in `data/resumes/`. The project also includes `Yugandhar_Deshmukh_Resume.pdf` from the supplied personal resume. Upload PDF, DOCX or TXT files from the Streamlit sidebar.

To regenerate the bundled demo PDFs:
```powershell
python tools/generate_demo_pdfs.py
```

To generate Apple, Microsoft, Google, Amazon, and Uber job-description PDFs, fictional PDF resumes, and reranking/comparison/interview results:
```powershell
python tools/generate_org_demos.py
```

The organization demo creates `docs/organization_jds/` and `docs/ORGANIZATION_DEMO_RESULTS.md`. Each JD includes 2+, 3+, and 4+ experience tracks.

A public repository contains personal and candidate data. Remove or replace resumes and other identifying information before publishing when the repository should not expose that data.

## Environment file — optional
Copy `.env.example` to `.env` only if you later enable a hosted LLM provider. The current baseline uses deterministic local extraction and ranking and does not read API keys. Never commit `.env`; it is ignored by Git.

## Assignment mapping
- **Part A:** `matching_agent.py`, `src/requirements.py`, `src/resume_store.py`, `src/matching.py`.
- **Part B:** `app.py` and `cli.py`; new criteria can be submitted and rankings recalculated.
- **Part C:** shortlist of up to 10, detailed report, comparison, interview questions, test coverage and demo script.

## Screening rounds
1. **Initial:** rank all readable resumes and expose the top 10.
2. **Second:** inspect evidence, missing skills and experience for the shortlist.
3. **Final:** use the report and interview questions to support a human hire/no-hire decision. The baseline deliberately does not make a consequential employment decision automatically.

## Limitations
The current scorer is a deterministic, explainable heuristic. It is suitable for an academic demonstration, not validated hiring use. It does not infer protected traits and should not be used to make employment decisions without meaningful human review and validation. Resume parsing quality depends on text extraction.

## Architecture
See [`docs/STATE_MACHINE.md`](docs/STATE_MACHINE.md).

## Demo
See [`docs/DEMO_SCRIPT.md`](docs/DEMO_SCRIPT.md).
