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
 v=np.array(Y+[{'closed':0,'partial':200,'open':1e7}[case]]*2,dtype=float)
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
 z=solve('open' if case=='open_coupled' else case if case not in ['cold','coupled'] else 'partial')
 trips=make(z,case.endswith('coupled'));pre=[(t*warm/900,r) for t,r in trips if warm and t<900]
 print(case,len(trips),len(pre),z[48:],flush=True)
 d=Path(case);d.mkdir(exist_ok=True)
 tree=E.Element('routes')
 for j,(t,r) in enumerate(pre+[(t+warm,r) for t,r in trips]):
  v=E.SubElement(tree,'vehicle',id=('pre' if j<len(pre) else 'main')+str(j),depart=f'{t:.3f}',departLane='best')
  E.SubElement(v,'route',edges=' '.join(r))
 E.indent(tree);E.ElementTree(tree).write(d/'Silence5.rou.xml')
 for f in Path('model').glob('*.*'):shutil.copyfile(f,d/f.name)
 (d/'outputs').mkdir(exist_ok=True);(d/'outputs/README.txt').write_text('GUI outputs here')
 cfg=E.parse(d/'SJ8_Research.sumocfg');cfg.find('time/end').set('value',str(warm+7200));cfg.find('random_number/seed').set('value',str(seeds[0]));cfg.write(d/'SJ8_Research.sumocfg')
 for i,n in enumerate(z):out.append([case,i,*([M[i][k] for k in ['site','approach','movement']]+[Y[i]] if i<48 else ['side','-E12' if i==48 else 'E12','entry' if i==48 else 'exit','']),n])
save('allocation','case index site approach movement observed scheduled',out)
