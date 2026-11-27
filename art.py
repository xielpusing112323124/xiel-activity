import argparse
import datetime as dt
import os
import subprocess
from pathlib import Path

LETTERS = [
 ['10001','10001','01010','00100','01010','10001','10001'],
 ['11111','00100','00100','00100','00100','00100','11111'],
 ['11111','10000','10000','11110','10000','10000','11111'],
 ['10000','10000','10000','10000','10000','10000','11111'],
]
def git(*args, env=None):
    return subprocess.check_output(['git', *args], env=env, text=True).strip()

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--apply', action='store_true', help='Create local commits')
    p.add_argument('--bright', type=int, default=12)
    p.add_argument('--background', type=int, default=1)
    a=p.parse_args()
    if not 0 <= a.background <= a.bright <= 30: p.error('Require 0 <= background <= bright <= 30')
    today=dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).date()
    sunday=today-dt.timedelta(days=(today.weekday()+1)%7)
    start=sunday-dt.timedelta(weeks=51)
    plan=[]
    for c in range(52):
        for r in range(7):
            day=start+dt.timedelta(days=c*7+r)
            if day>today: continue
            pos=c-9
            lit=0<=pos<36 and pos%9<5 and LETTERS[pos//9][r][pos%9]=='1'
            plan.append((day,a.bright if lit else a.background))
    print(f'{start} to {today}: {sum(n for _,n in plan)} synthetic commits planned')
    if not a.apply: return
    if git('status','--porcelain'): raise SystemExit('Commit or stash existing changes first.')
    if Path('art-generated.txt').exists(): raise SystemExit('Art already generated in this repository.')
    for day,n in plan:
        for i in range(n):
            stamp=f'{day}T12:{i:02d}:00+07:00'
            env={**os.environ,'GIT_AUTHOR_DATE':stamp,'GIT_COMMITTER_DATE':stamp}
            git('commit','--allow-empty','-m',f'Synthetic XIEL art: {day} #{i+1}',env=env)
    Path('art-generated.txt').write_text(f'Generated {today}; synthetic contribution art.\n')
    git('add','art-generated.txt')
    git('commit','-m','Record synthetic art generation')
    print('Done locally. Review git log before pushing.')
if __name__=='__main__': main()
