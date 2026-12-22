from common import *
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint
# Weighted projection, followed by constrained rounding
def solve(case):
 A=np.zeros((5,50))
 for j,(f,g) in enumerate([([0,5,10,15],[24,25,26,27]),([18,23,24,29],[0,1,2,3]),([21,26,31,48],[40,41,42,43]),([34,39,45,40],[17,18,49])]):
  A[j,f]=1;A[j,g]=-1
 A[4,:48]=1
 y=np.array(Y+[0,0]);b=np.array([0,0,0,0,sum(Y)])
 v=np.array(Y+[0,0],dtype=float)
 if case!='closed':v[36:40]=0
 if case=='free':A=A[:4];b=b[:4]
 v[[0,24,40]]=0
 x=y+v*(A.T@np.linalg.solve((A*v)@A.T,b-A@y))
 assert min(x)>-1e-6
 l=np.floor(x+1e-7);u=np.ceil(x-1e-7)
 res=milp((2*(l-y)+1)/np.maximum(v,1),integrality=1,bounds=Bounds(l,u),constraints=LinearConstraint(A,b,b))
 assert res.success
 z=np.rint(res.x).astype(int)
 assert np.all(A@z==b)
 return z.tolist()
def split(n,w):
 s=sum(w)
 if not n:return [0]*len(w)
 a=[n*i//s for i in w]
 for i in sorted(range(len(w)),key=lambda j:-(n*w[j]%s))[:n-sum(a)]:a[i]+=1
 return a
def make(z,coupled):
 rng=random.Random(4801);pool=collections.defaultdict(list);routes=[];times=[]
 def extend(v,b):
  r=routes[v];Q=collections.deque([[r[-1]]])
  while Q:
   p=Q.popleft()
   if p[-1]==b:r.extend(p[1:]);return
   for a in sorted(G[p[-1]]):
    if a not in r+p and (p[-1],a) not in P:Q.append(p+[a])
  raise ValueError((r,b))
 def add(v,i):
  a,b=M[i]['incoming'],M[i]['outgoing'];extend(v,a);routes[v].append(b);pool[i].append(v)
 for g,start in [(1,'151430192#0'),(2,'678126832'),(3,'E1'),(5,'E0'),(7,'1231041677'),(8,'Mexico-Incoming'),(9,'Bherawi-Incoming'),(11,'Cherkos-Incoming'),(12,'-E12')]:
  for i in (range(g*4,g*4+4) if g!=12 else [48]):
   w=W[4*i:4*i+4] if i<48 else [sum(W[160+q:176:4]) for q in range(4)]
   for q,n in enumerate(split(z[i],w)):
    for j in range(n):
     v=len(routes);routes.append([start]);times.append(900*(q+(j+rng.random())/n))
     if i==48:pool[48].append(v)
     else:add(v,i)
 def take(i,j):
  rng.shuffle(pool[i]);assert len(pool[i])>=z[j]
  for v in pool[i][:z[j]]:add(v,j)
  del pool[i][:z[j]]
 take(29,0);take(5,24);take(21,40)
 def allocate(indices,dest):
  ids=[v for i in indices for v in pool[i]]
  rng.shuffle(ids)
  if coupled and dest==[25,26,27]:
   ids.sort(key=lambda v: 0 if routes[v][-1]=='4kilo-R' else (2 if routes[v][0]=='E1' else 1))
  assert len(ids)==sum(z[i] for i in dest)
  for i in dest:
   for v in ids[:z[i]]:
    if i==49:extend(v,'E12')
    else:add(v,i)
   del ids[:z[i]]
 allocate([34,39,45,40],[49,17,18])
 allocate([18,23,24,29],[1,2,3])
 allocate([0,5,10,15],[25,26,27])
 allocate([21,26,31,48],[41,42,43])
 for i,end in [(3,'221437408'),(9,'221437408'),(20,'E3'),(25,'E3'),(35,'E11'),(36,'E11'),(41,'E11'),(46,'E11'),(14,'224859359#1')]:
  for v in pool[i]:extend(v,end)
 cnt=collections.Counter(i for r in routes for i in moves(r))
 assert [cnt[i] for i in range(48)]==z[:48]
 return sorted(zip(times,routes))
out=[]
for case,warm in cases.items():
 z=solve(case);trips=make(z,True)
 assert z[48:]==[0,0]
 n=2115
 sample=[trips[int((i+.5)*len(trips)/n)][1] for i in range(n)]
 random.Random(4901).shuffle(sample)
 pre=[(warm*(i+.5)/n,r) for i,r in enumerate(sample)]
 print(case,len(trips),sum(z),z[36:40],z[13:16],flush=True)
 d=Path(case);d.mkdir()
 tree=E.Element('routes');num=collections.Counter()
 for j,(t,r) in enumerate(pre+[(t+warm,r) for t,r in trips]):
  assert not set(r).intersection(['E12','-E12','163598660#0','-163598660#1','51001223','-51001223'])
  lane='best'
  if case=='entry' and r[0]=='E1':
   m=moves(r)[0];choices={13:[0],14:[0,1],15:[2,3]}[m]
   lane=str(choices[num[m]%len(choices)]);num[m]+=1
   assert any(c.get('from')==r[0] and c.get('fromLane')==lane and c.get('to')==r[1] and
    any(a.get('from')==r[1] and a.get('fromLane')==c.get('toLane') and a.get('to')==r[2] for a in N.findall('connection')) for c in N.findall('connection'))
  v=E.SubElement(tree,'vehicle',id=('pre' if j<n else 'main')+str(j),depart=f'{t:.3f}',departLane=lane)
  E.SubElement(v,'route',edges=' '.join(r))
 E.indent(tree);E.ElementTree(tree).write(d/'Silence5.rou.xml')
 for f in Path('model').glob('*.*'):shutil.copyfile(f,d/f.name)
 (d/'outputs').mkdir();(d/'outputs/README.txt').write_text('GUI output directory')
 cfg=E.parse(d/'SJ8_Research.sumocfg');cfg.find('time/end').set('value',str(warm+7200));cfg.find('random_number/seed').set('value',str(seeds[0]));cfg.write(d/'SJ8_Research.sumocfg')
 for i,n in enumerate(z[:48]):out.append([case,i,M[i]['site'],M[i]['approach'],M[i]['movement'],Y[i],n])
save('allocation','case index site approach movement observed scheduled',out)
