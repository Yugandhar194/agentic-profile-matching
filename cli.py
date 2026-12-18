from matching_agent import run_agent
def main():
    print("TalentMatch AI — type 'exit' to quit.")
    jd=""
    while True:
        q=input("\nYou: ").strip()
        if q.lower() in {"exit","quit"}: break
        result=run_agent(q,jd=jd)
        jd=result.get("jd",jd)
        print("\nAgent:\n"+result.get("response","No response"))
if __name__=="__main__": main()
