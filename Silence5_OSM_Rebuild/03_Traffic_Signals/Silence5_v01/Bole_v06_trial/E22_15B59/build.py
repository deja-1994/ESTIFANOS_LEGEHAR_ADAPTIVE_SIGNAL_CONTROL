from common import *
from scipy.optimize import milp,LinearConstraint,linear_sum_assignment
import numpy as np
ids={r['id'] for r in read('cohort')}
vs=E.parse('joseph/Silence5.rou.xml').findall('vehicle')
D={v.get('id'):(float(v.get('depart')),tuple(v.find('route').get('edges').split())) for v in vs}
edge='Legehar-Incoming'
def suffix(k):
 r=D[k][1];return r[r.index(edge):]
old=[k for k,(t,r) in D.items() if t>=940 and edge in r and k not in ids]
assert len(old)==1414 and len(ids)==100
pairs=[];drop=set()
for end in sorted(set(map(suffix,ids))):
 new=sorted(k for k in ids if suffix(k)==end)
 group=collections.defaultdict(list)
 for k in old:
  if suffix(k)==end:group[D[k][1]].append(k)
 R=sorted(group);w=np.array([len(group[r]) for r in R]);q=len(new)*w/sum(w)
 n=q.astype(int);n[np.argsort(-(q-n))[:len(new)-sum(n)]]+=1
 pool=[k for r in R for k in group[r]]
 # Select nearest requested times subject to proportional quotas by full path
 cost=np.array([[abs(D[k][0]-D[j][0]) for j in pool] for k in new])
 dummy=[]
 for r,a in zip(R,n):dummy.extend([[0 if D[j][1]==r else 1e7 for j in pool]]*(len(group[r])-a))
 _,idx=linear_sum_assignment(np.vstack([cost,dummy]))
 for k,i in zip(new,idx):
  j=pool[i];drop.add(j);pairs.append([k,j,D[k][0],D[j][0],' '.join(D[j][1]),' '.join(end)])
assert len(drop)==100
save('pairs','kept replaced kept_depart replaced_depart old_route shared_suffix',pairs)
T=collections.defaultdict(list)
for k,(t,r) in D.items():
 if t>=940 and k not in drop:T[r].append(k)
R=sorted(T);n=len(R);x0=np.array([len(T[r]) for r in R])
A=np.array([[moves(r).count(i) for r in R] for i in range(48)])
y=np.array(Y)
def fit(c):
 I=np.eye(2*n+49);X=I[:n];e=I[n:n+48];z=I[n+48];d=I[n+49:];C=[]
 def add(a,l,h):C.append(LinearConstraint(a,l,h))
 add(A.sum(0)@X,16266,16266)
 for s in [-1,1]:
  add(s*A@X-e,-np.inf,s*y);add(s*X-d,-np.inf,s*x0)
 add(e-np.outer(y,z),-np.inf,0)
 for i,r in enumerate(R):
  if edge in r:add(X[i],x0[i] if c=='replace100' else len(ids.intersection(T[r])),x0[i])
  elif r[0] in ['-E12','E5'] or r[-1] in ['E12','-163598660#1','E6']:add(X[i],x0[i],x0[i])
  else:add(X[i],x0[i],np.inf)
 if c in ['target1242','proportional']:
  for j in [17,18]:add(A[j]@X,Y[j],Y[j])
 def opt(cost):
  m=milp(cost,integrality=np.arange(len(I))<n,constraints=C,options={'mip_rel_gap':0})
  assert m.success,m.message
  return m
 for cost in ([z,e.sum(0)] if c=='proportional' else [e.sum(0),z]):add(cost,0,opt(cost).fun+1e-6)
 return np.rint(opt(d.sum(0)).x[:n]).astype(int)
rows=[];changes=[]
for c in cases:
 if c in ['replace100','target1242','proportional']:
  x=fit(c);out=E.Element('routes');new=[v for v in vs if v.get('id').startswith('pre')]
  obj={v.get('id'):v for v in vs}
  for i,(r,k) in enumerate(zip(R,x)):
   a=T[r];keep=[j for j in a if j in ids];rest=[j for j in a if j not in ids];m=k-len(keep)
   new.extend(obj[j] for j in keep)
   new.extend(obj[rest[int((j+.5)*len(rest)/min(m,len(rest)))]] for j in range(min(m,len(rest))))
   for j in range(k-len(a)):
    times=[D[h][0] for h in a]
    t=np.interp((j+.5)/(k-len(a)),[0,*((np.arange(len(a))+.5)/len(a)),1],[940,*times,4540])
    v=E.Element('vehicle',id=f'main59_{i}_{j}',depart='%.3f'%min(t,4539.999),departLane='best')
    E.SubElement(v,'route',edges=' '.join(r));new.append(v)
   changes.append([c,len(a),k,k-len(a),' '.join(r)])
  out.extend(sorted(new,key=lambda v:float(v.get('depart'))))
  if not Path(c).exists():shutil.copytree('joseph',c)
  E.indent(out);E.ElementTree(out).write(c+'/Silence5.rou.xml')
 cnt=collections.Counter()
 for v in E.parse(c+'/Silence5.rou.xml').findall('vehicle'):
  if v.get('id').startswith('main'):cnt.update(moves(v.find('route').get('edges').split()))
 assert sum(cnt.values())==16266
 print(c,[cnt[i] for i in [17,18,34,39,40,45]],flush=True)
 rows.extend([[c,i,m['site'],m['approach'],m['movement'],Y[i],cnt[i]] for i,m in enumerate(M)])
save('allocation','case index site approach movement observed scheduled',rows)
save('adjustments','case after_replacement final change route',changes)
