from common import *
import gzip,numpy as np
from scipy.optimize import milp,LinearConstraint,Bounds
from scipy.sparse import csr_matrix
root=E.parse('replace100/Silence5.rou.xml').getroot()
ids={x['id'] for x in read('cohort')}
D={};fixed=[];groups=collections.defaultdict(list)
for v in root:
 k=v.get('id');t=float(v.get('depart'));r=tuple(v.find('route').get('edges').split());D[k]=r
 if t<940 or k in ids or r[0] in ['E5','-E12'] or r[-1] in ['E12','-163598660#1','E6']:fixed.append(v)
 else:groups[r,int((t-940)//450)].append(v)
keys=sorted(groups);n=len(keys);idx={v.get('id'):j for j,g in enumerate(keys) for v in groups[g]}
base=np.array([len(groups[g]) for g in keys]);mult=np.array([len(moves(r)) for r,b in keys])
H=np.zeros((192,n+1))
for s in [23117,24121,25127,26141,27143]:
 with gzip.open(f'training/{s}/trips.csv.gz','rt') as f:
  seen=set()
  for a in csv.DictReader(f):
   k=a['id'];seen.add(k);r=D[k]
   for u,v,t in zip(r,r[1:],map(float,a['exits'].split())):
    if (u,v) in P and 940<=t<4540:H[4*P[u,v]+int((t-940)//900),idx.get(k,n)]+=0.2
  assert seen==D.keys()
A=H[:,:n]/base;goal=np.array(W)-H[:,n]
B=A.reshape(48,4,n).sum(1);b=goal.reshape(48,4).sum(1)
C=B.reshape(12,4,n).sum(1);d=b.reshape(12,4).sum(1)
paths=sorted(set(r for r,q in keys));R=np.array([[int(r==p) for r,q in keys] for p in paths])
def fit(c):
 F=np.vstack([A,B,C,A.sum(0),np.eye(n)]);y=np.r_[goal,b,d,goal.sum(),base]
 costs=np.r_[np.ones(192),np.ones(48),np.ones(12)*.5,1,np.full(n,.2)]
 cost=np.r_[np.zeros(n),costs];m=len(y);constraints=[]
 for s in [-1,1]:constraints.append(LinearConstraint(csr_matrix(np.c_[s*F,-np.eye(m)]),-np.inf,s*y))
 def add(a,l,h):constraints.append(LinearConstraint(csr_matrix(np.c_[a,np.zeros((len(a),m))]),l,h))
 add(mult[None,:],mult@base,mult@base)
 tol=.15 if c=='joint' else 0
 if c=='metered':
  origins=sorted({(r[0],q) for r,q in keys})
  G=np.array([[int((r[0],q)==o) for r,q in keys] for o in origins])
  add(G,G@base,G@base)
 add(R,(1-tol)*(R@base)-1e-6,(1+tol)*(R@base)+1e-6)
 bounds=Bounds(np.r_[base*.65-1e-6,np.zeros(m)],np.r_[base*1.35+1e-6,np.full(m,np.inf)])
 res=milp(cost,integrality=np.arange(len(cost))<n,bounds=bounds,constraints=constraints,options={'time_limit':12,'mip_rel_gap':.005})
 print(c,res.message,res.mip_gap,flush=True)
 x=np.rint(res.x[:n]).astype(int);assert mult@x==mult@base
 assert np.all(abs(R@(x-base))<=tol*(R@base)+1e-5)
 return x
rows=[];change=[[x[k] for k in ['case','bin450','before','after','route']] for x in read('changes') if Path(x['case']).exists()] if Path('changes.csv').exists() else []
for c in cases:
 if c!='replace100' and not Path(c).exists():
  x=fit(c);vs=fixed.copy()
  for j,(r,q) in enumerate(keys):
   k=x[j];old=groups[r,q];lo=940+450*q
   change.append([c,q,len(old),k,' '.join(r)])
   if k==len(old):vs.extend(old);continue
   for h in range(k):
    t=np.interp((h+.5)/k,[0,*((np.arange(len(old))+.5)/len(old)),1],[lo,*[float(v.get('depart')) for v in old],lo+450])
    v=E.Element('vehicle',id=f'main60_{j}_{h}',depart='%.3f'%min(t,lo+449.999),departLane='best')
    E.SubElement(v,'route',edges=' '.join(r));vs.append(v)
  z=E.Element('routes');z.extend(sorted(vs,key=lambda v:float(v.get('depart'))))
  shutil.copytree('replace100',c);E.indent(z);E.ElementTree(z).write(c+'/Silence5.rou.xml')
 cnt=collections.Counter()
 for v in E.parse(c+'/Silence5.rou.xml').findall('vehicle'):
  if v.get('id').startswith('main'):cnt.update(moves(v.find('route').get('edges').split()))
 assert sum(cnt.values())==16266
 rows.extend([[c,i,m['site'],m['approach'],m['movement'],Y[i],cnt[i]] for i,m in enumerate(M)])
 save('allocation','case index site approach movement observed scheduled',rows)
save('changes','case bin450 before after route',change)
