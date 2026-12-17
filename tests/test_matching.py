from src.requirements import extract_requirements
from src.matching import score_candidates,compare_candidates,interview_questions
def sample():return [{'id':'a','name':'Alex','skills':['React','SQL'],'years_experience':4,'text':'React SQL'},{'id':'b','name':'Jamie','skills':['React','Python'],'years_experience':2,'text':'React Python'},{'id':'c','name':'Sam','skills':['Java'],'years_experience':5,'text':'Java'}]
def test_extract():
 r=extract_requirements('React developer with 3+ years; AWS nice to have');assert 'React' in r['must_have'] and r['min_years']==3
def test_rank():assert score_candidates(sample(),{'must_have':['React'],'min_years':3})[0]['id']=='a'
def test_compare():assert len(compare_candidates(score_candidates(sample(),{'must_have':['React']})[:2]))==2
def test_gaps():
 c=next(x for x in score_candidates(sample(),{'must_have':['React','AWS']}) if x['id']=='c');assert 'react' in c['missing_skills'] and 'aws' in c['missing_skills']
def test_questions():assert interview_questions(score_candidates(sample(),{'must_have':['React','AWS']})[0])
