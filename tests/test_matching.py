from src.requirements import extract_requirements
from src.matching import score_candidates, compare_candidates, interview_questions

def candidates():
    return [
        {"id":"a","name":"Alex","skills":["React","JavaScript","SQL"],"years_experience":4,"text":"React JavaScript SQL"},
        {"id":"b","name":"Jamie","skills":["React","Python"],"years_experience":2,"text":"React Python"},
        {"id":"c","name":"Sam","skills":["Java","Spring Boot","SQL"],"years_experience":5,"text":"Java Spring Boot SQL"},
    ]

def test_extracts_skills_and_years():
    r=extract_requirements("React developer with 3+ years. AWS nice to have.")
    assert "React" in r["must_have"] and r["min_years"]==3

def test_ranking_prioritizes_relevant_experience():
    ranked=score_candidates(candidates(),{"must_have":["React"],"min_years":3})
    assert ranked[0]["id"]=="a"

def test_compare_top_candidates():
    ranked=score_candidates(candidates(),{"must_have":["React"]})
    assert len(compare_candidates(ranked[:2]))==2

def test_missing_skill_is_explained():
    ranked=score_candidates(candidates(),{"must_have":["React","AWS"]})
    sam=next(x for x in ranked if x["id"]=="c")
    assert "react" in sam["missing_skills"] and "aws" in sam["missing_skills"]

def test_interview_questions_generated():
    c=score_candidates(candidates(),{"must_have":["React","AWS"]})[0]
    assert interview_questions(c)
