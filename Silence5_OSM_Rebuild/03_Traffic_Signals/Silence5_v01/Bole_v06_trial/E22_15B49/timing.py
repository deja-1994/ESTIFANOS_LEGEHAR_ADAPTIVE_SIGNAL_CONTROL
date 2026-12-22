from common import *
import gzip,statistics
def adjust(vehicles):
 rng=random.Random(4902)
 routes={v.get('id'):v.find('route').get('edges') for v in vehicles}
 seq={r:moves(r.split()) for r in set(routes.values())}
 groups=collections.defaultdict(list)
 for k,r in routes.items():
  if k.startswith('main'):groups[r.split()[0],seq[r][0]].append(k)
 first=collections.defaultdict(list);delays=collections.defaultdict(list);fixed=[0]*192
 for s in seeds[:3]:
  with gzip.open(Path('evidence/coupled')/str(s)/'trips.csv.gz','rt') as f:
   for x in csv.DictReader(f):
    k=x['id'];r=routes[k];e=r.split()
    times=[t for a,b,t in zip(e,e[1:],map(float,x['exits'].split())) if (a,b) in P]
    if k.startswith('main'):
     first[k].append(times[0])
     for j,t in enumerate(times):delays[r,j].append(t-times[0])
    else:
     for m,t in zip(seq[r],times):
      if 940<=t<4540:fixed[4*m+int((t-940)//900)]+=1/3
 lag={key:statistics.median(values) for key,values in delays.items()}
 # Approximate propagation for each slot. Actual simulation decides the fit.
 def cells(k,r):
  return [4*m+int((t-940)//900) for a in first[k] for j,m in enumerate(seq[r]) if 940<=(t:=a+lag[r,j])<4540]
 error=[round(3*(a-b)) for a,b in zip(fixed,W)]
 for k in first:
  for j in cells(k,routes[k]):error[j]+=1
 changes=0
 for group in groups.values():
  if len({routes[k] for k in group})<2:continue
  for _ in range(10*len(group)):
   a,b=rng.sample(group,2);u,v=routes[a],routes[b]
   if u==v:continue
   delta=collections.Counter(cells(a,v)+cells(b,u));delta.subtract(cells(a,u)+cells(b,v))
   if sum(abs(error[j]+d)-abs(error[j]) for j,d in delta.items())<0:
    for j,d in delta.items():error[j]+=d
    routes[a],routes[b]=v,u;changes+=1
 print('Accepted slot swaps',changes)
 for v in vehicles:v.find('route').set('edges',routes[v.get('id')])
