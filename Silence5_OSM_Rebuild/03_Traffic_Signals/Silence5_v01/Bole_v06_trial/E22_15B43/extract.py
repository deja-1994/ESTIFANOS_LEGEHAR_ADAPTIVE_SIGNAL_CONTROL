"""Optional: python extract.py PATH_TO_B42 with completed raw runs."""
import sys
from pathlib import Path
base=Path(sys.argv[1]).resolve()
from audit import *
rows=[]
fork={'Joseph_E':'St.Stephen-Incoming','Legehar_E':'1175387137#1'}
role=defaultdict(list)
for l in read('links'):role[l['from_edge'],l['to_edge']].append((l['section'],l['role']))
for case in [r['case'] for r in read('comparison')]:
 for seed in (11173,12197,13217,14243,15263):
  d=base/'runs'/case/str(seed)
  assert (d/'Critical.net.xml').read_bytes()==Path('Critical.net.xml').read_bytes()
  D={v.get('id'):v.find('route').get('edges').split() for v in ET.parse(d/'Silence5.rou.xml').findall('vehicle')}
  seen=set();C=Counter()
  for v in ET.parse(d/'outputs/vehroute.xml').findall('vehicle'):
   r=v.find('route');es=r.get('edges').split();ts=list(map(float,r.get('exitTimes').split()))
   i=v.get('id');assert i not in seen and len(es)==len(ts)
   seen.add(i)
   edges=[(e,t) for e,t in zip(es,ts) if not e.startswith(':')]
   assert D[i]==[e for e,t in edges]
   for (a,t),(b,_) in zip(edges,edges[1:]):
    assert t>=0
    if t>=3600:continue
    for name,k in role[a,b]:C[name,k]+=1
    for name,f in fork.items():
     if a==f:C[name,'fork']+=1
   if ts[-1]<3600:
    for name,S in sections.items():
     if es[-1] in S:C[name,'ends']+=1
  assert seen==D.keys() and len(seen)==8506
  for name in sections:
   assert all(e[0] not in sections[name] for e in D.values())
   rows.append([case,seed,name,*[C[name,k] for k in ('feed','side_in','count','side_out','ends')],C[name,'fork'] if name in fork else ''])
save('trajectory_summary','case seed section feed side_in counted side_out ends fork',rows)
