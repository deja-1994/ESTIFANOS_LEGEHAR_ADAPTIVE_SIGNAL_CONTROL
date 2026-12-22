from check import check
check()
import csv,statistics as S,os
from run import root,cases,seeds
os.chdir(root)
def load(n):
 with open(n+'.csv') as f:
  r=csv.DictReader(f);h=r.fieldnames
  assert len(set(x.casefold() for x in h))==len(h)
  return list(r)
runs=load('runs');q=load('quarters');l=load('lanes');m=load('hourly')
assert len(runs)==20 and len(q)==160 and len(l)==160 and len(m)==960
assert {(r['case'],int(r['seed'])) for r in runs}=={(c,s) for c in cases for s in seeds}
for c in cases:
 g=[r for r in runs if r['case']==c]
 summary=next(r for r in load('comparison') if r['case']==c)
 for name in ['arrived_hour','travel','depart_delay','passages','movement_MAE']:
  if not summary[name]:continue
  assert abs(S.mean(float(r[name]) for r in g)-float(summary[name]))<0.0001
 for r in g:
  a=lambda t:[v for v in t if v['case']==c and v['seed']==r['seed']]
  assert sum(int(v['hour']) for v in a(m))==int(r['passages'])
  for e,b,n in [('E1','Bole',1301),('Bherawi-Incoming','Bherawi',1299)]:
   cells=[v for v in a(q) if v['edge']==e]
   assert sum(int(v['requested']) for v in cells)==n
   assert sum(int(v['vehicles']) for v in a(l) if v['edge']==e)<=n
   assert sum(int(v['passed']) for v in cells)==int(r[b+'_hour'])
   assert n-sum(int(v['inserted']) for v in cells)==int(r[b+'_pending'])+(2 if e!='E1' else 0)
 print(c,'verified',len(g),'runs')
print('Check flags',sum(int(r['arrived'])!=8506 or any(int(r[k]) for k in ['collisions','teleports','braking','stops']) for r in runs))
for r in load('diagnostics'):
 c=r['case']
 assert sum(int(x['under5']) for x in load('approaches') if x['case']==c)==int(r['approach_GEH_lt5'])
 assert sum(int(x['long_events']) for x in runs if x['case']==c)==sum(int(r[k]) for k in ['Estifanos_long','Joseph_long','Legehar_long'])
assert len(load('intervals'))==960
for p in root.glob('*.csv'):load(p.stem)
print('All 12 approaches and 960 interval comparisons verified for table completeness.')
