from matching_agent import run_agent

def test_graph_returns_ranked_candidates():
    result=run_agent("Find React candidates with 3+ years experience")
    assert result["shortlist"]
    assert result["requirements"]["min_years"]>=3

def test_graph_tracks_conversation_and_report():
    result=run_agent("Compare the top 3 React candidates")
    assert result["messages"]
    assert "Candidate Match Report" in result["report"] or result["action"]=="compare"
