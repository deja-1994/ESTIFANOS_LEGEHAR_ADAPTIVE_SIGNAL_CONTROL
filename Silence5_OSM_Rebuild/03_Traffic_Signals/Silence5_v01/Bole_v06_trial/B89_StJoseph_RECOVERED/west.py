from run import *
import pandas as pd
from collections import Counter
import time
R=Path(sys.argv[1])
O=R/'west';O.mkdir(exist_ok=True)
n=ET.parse(D/'model/Critical.net.xml')
v={x.get('id'):x.find('route').get('edges').split() for x in ET.parse(D/'model/Silence5.rou.xml').findall('vehicle')}
scheduled={x.get('id') for x in ET.parse(D/'model/Silence5.rou.xml').findall('vehicle') if 940<=float(x.get('depart'))<4540}
chain=['717920971#2','1176305612#2','1175387137#1','Stadium-Incoming']
ids={i for i in scheduled if any(v[i][k:k+4]==chain for k in range(len(v[i])))}
nodes=[n.find(f"edge[@id='{e}']").get('to') for e in chain[:-1]]
names=[chain[0],'A',chain[1],'B',chain[2],'C',chain[3]]
keys=dict(zip([':'+x for x in nodes],['A','B','C']))
flows=Counter((a,b) for p in v.values() for a,b in zip(p,p[1:]))
def movements(net):
 return {(x.get('from'),x.get('to')) for x in net.findall('connection') if not x.get('from').startswith(':')}
rows=[]
for node in nodes:
 for a,b in sorted(movements(n)):
  if n.find(f"edge[@id='{a}']").get('to')==node:rows.append(dict(node=node,incoming=a,outgoing=b,assigned=flows[a,b]))
pd.DataFrame(rows).to_csv(O/'assigned.csv',index=False)
for path in [D/'Classical.net.xml',D/'model/Critical.net.xml']:
 possible=movements(ET.parse(path))
 print(path.name,[(x,flows[x]) for x in flows.keys()-possible],flush=True)
def measure(d):
 plan,seed=d.name.split('_')
 while not (d/'outputs/b68stats.xml').exists() or '</statistics>' not in (d/'outputs/b68stats.xml').read_text():time.sleep(2)
 c=Counter();touch=set();dur=Counter();over=Counter();seen=set()
 with open(d/'tracks.xml') as f:
  for line in f:
   if '<timestep ' in line:
    t=float(line.split('"')[1]);blocked=set()
   elif '</timestep>' in line and 940<=t<4540:
    for k,l in enumerate(names[:-1]):
     if l in blocked:
      dur[l]+=.5;over[l]+=.5*(names[k+1] in blocked)
   elif '<vehicle ' in line:
    x=line.split('"');i=x[1]
    lane=x[7].rsplit('_',1)[0]
    e=keys.get(lane.rsplit('_',1)[0],lane) if lane.startswith(':') else lane
    if e not in names:continue
    if i in ids:seen.add((i,e))
    if float(x[3])<.1:
     blocked.add(e)
     if i in ids:c[e]+=.5;touch.add((i,e))
 return [dict(plan=plan,seed=seed,section=e,n=len(ids),seen=sum((i,e) in seen for i in ids),mean_stopped=c[e]/len(ids),fraction_stopped=sum((i,e) in touch for i in ids)/len(ids),halt_s=dur[e] if e!=names[-1] else None,also_next_s=over[e] if e!=names[-1] else None) for e in names]
with ThreadPoolExecutor(2) as pool:
 a=pd.DataFrame([x for group in pool.map(measure,[R/f'{p}_{s}' for s in seeds for p in plans]) for x in group])
a.to_csv(O/'by_seed.csv',index=False)
print(a.groupby(['plan','section']).mean(numeric_only=True).round(3).to_string())
