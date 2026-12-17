# TalentMatch AI — Agentic Profile Matching

LangGraph-powered resume matching with a Streamlit chat UI, explainable scoring, requirement refinement, comparisons and interview prompts.

## Windows setup
```powershell
py -m venv .venv
.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```
CLI: `python cli.py` | Tests: `pytest -q`

## Is .env mandatory?
No. The deterministic local demo works without an API key. `.env.example` is a template for optional hosted LLM integration. Never commit secrets or real candidate personal data.

See `docs/` for the LangGraph diagram and demo script. Scores are academic heuristic indicators, not autonomous hiring decisions; human review is required.