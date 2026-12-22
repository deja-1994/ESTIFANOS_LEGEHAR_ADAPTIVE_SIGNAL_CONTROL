from run import cases,root,seeds
import os,csv,math,statistics as S
os.chdir(root)
def read(p):return list(csv.DictReader(open(p+'.csv')))
m=read('hourly');a=read('approaches');links=read('movements');events=read('occupancy')
with open('diagnostics.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['case','approach_GEH_lt5','approach_flow_band','movement_GEH_lt5','movement_flow_band','Estifanos_long','Joseph_long','Legehar_long'])
 for c in cases:
  def check(x,y):
   return (int(math.sqrt(2*(x-y)**2/(x+y))<5),int(abs(y-x)<(100 if x<700 else 0.15*x if x<=2700 else 400)))
  ap=[check(float(t['observed']),float(t['simulated'])) for t in a if t['case']==c]
  mv=[]
  for r in links:
   if r['incoming']:
    g=[float(t['hour']) for t in m if t['case']==c and all(r[k]==t[k] for k in ['site','approach','movement'])]
    assert len(g)==5
    mv.append(check(float(r['observed']),S.mean(g)))
  assert len(mv)==42
  w.writerow([c,*map(sum,zip(*ap)),*map(sum,zip(*mv)),*[sum(x['case']==c and x['site']==s for x in events) for s in ['St.Stephen','St.Joseph','Legehar']]])
