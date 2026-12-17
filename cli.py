from matching_agent import run_agent
def main():
 print('TalentMatch AI — type exit to quit')
 while True:
  q=input('\nYou: ').strip()
  if q.lower() in {'exit','quit'}:break
  print('\nAgent:\n'+run_agent(q)['response'])
if __name__=='__main__':main()
