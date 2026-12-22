import csv,os,statistics,xml.etree.ElementTree as E
from pathlib import Path
from collections import Counter
os.chdir(Path(__file__).resolve().parent)
if not __debug__:raise RuntimeError('Run without -O')
def data(name):
 with open(name+'.csv') as f:return list(csv.DictReader(f))
obs=data('observations')
assert len({(x['site'],x['cell']) for x in obs})==192 and sum(int(x['count']) for x in obs)==16266
print('Confirmed dates',sorted(set((r['site'],r['date']) for r in obs)))
runs=data('runs')
assert len(runs)==20 and len(data('intervals'))==960
for x in runs:
 assert x['arrived']=='8506' and all(int(x[k])==0 for k in 'running_end pending_end collisions teleports braking stops'.split())
for x in data('comparison'):
 c=x['case'];g=[r for r in runs if r['case']==c]
 assert len(g)==5 and {int(r['seed']) for r in g}=={23117,24121,25127,26141,27143}
 for k in 'passages movement_MAE bin_MAE'.split():assert abs(statistics.mean(float(r[k]) for r in g)-float(x[k]))<0.00011
 v=E.parse(c+'.rou.xml').findall('vehicle')
 assert len(v)==len({u.get('id') for u in v})==8506
 cnt=Counter()
 for u in v:
  e=u.find('route').get('edges').split();cnt.update(zip(e,e[1:]))
 rows=[r for r in data('schedule') if r['case']==c]
 assert len(rows)==48
 for m,r in zip(data('movements'),rows):assert cnt[m['incoming'],m['outgoing']]==int(r['scheduled'])
 a=[r for r in data('approaches') if r['case']==c]
 assert len(a)==12 and sum(int(r['under5']) for r in a)==int(x['under5'])
 print(c,'scheduled',sum(int(r['scheduled']) for r in rows),'absolute error',sum(abs(int(r['residual'])) for r in rows),'GEH below 5',x['under5'])
print('20 run records checked. No SUMO execution in this check.')
