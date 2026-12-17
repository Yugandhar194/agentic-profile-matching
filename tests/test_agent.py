from matching_agent import run_agent
def test_graph_returns_shortlist():
 r=run_agent('Find React candidates with 3+ years experience');assert r['shortlist'] and r['requirements']['min_years']>=3
def test_graph_compare_intent():
 r=run_agent('Compare the top 3 React candidates');assert r['messages'] and r['action']=='compare'
