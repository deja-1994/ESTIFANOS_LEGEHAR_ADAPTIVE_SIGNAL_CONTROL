from common import *
import numpy as np
from scipy.optimize import milp,LinearConstraint
root=E.parse('second/Silence5.rou.xml').getroot()
T=collections.defaultdict(list);pre=[]
for v in root:
 r=tuple(v.find('route').get('edges').split())
 if v.get('id').startswith('pre'):pre.append(v)
 else:T[r].append(v)
src=tuple('Mexico-Incoming Stadium-Outgoing 1176305611#0 -163598660#1'.split())
target=T.pop(src);assert len(target)==100
R=sorted(T);n=len(R)
A=np.array([[moves(r).count(i) for r in R] for i in range(48)])
base=np.array([len(T[r]) for r in R]);y=np.array(Y)
# Proportional destination allocation using Hamilton rounding
J=[i for i,r in enumerate(R) if r[:3]==src[:3]]
assert sum(base[J])==720
q=base[J]*100/720;take=q.astype(int);take[np.argsort(-(q-take))[:100-sum(take)]]+=1
pool=[i for i,k in zip(J,take) for j in range(k)]
random.Random(58).shuffle(pool)
for v,i in zip(target,pool):T[R[i]].append(v)
x0=np.array([len(T[r]) for r in R])
def fit(c):
 I=np.eye(2*n+49);X=I[:n];Eabs=I[n:n+48];z=I[n+48];d=I[n+49:];C=[]
 def add(a,l,h):C.append(LinearConstraint(a,l,h))
 add(A.sum(0)@X,16266,16266)
 for s in [-1,1]:
  add(s*A@X-Eabs,-np.inf,s*y);add(s*X-d,-np.inf,s*x0)
 add(Eabs-np.outer(y,z),-np.inf,0)
 for i,k in zip(J,take):add(X[i],k,np.inf)
 for i,r in enumerate(R):
  if r[0] in ['-E12','E5'] or r[-1] in ['E12','-163598660#1','E6']:add(X[i],base[i],base[i])
  if c=='joseph' and 'Stadium-Outgoing' in r:add(X[i],x0[i],x0[i])
 if c=='priority':
  add(A[39]@X,720,720);add(A[34]@X,820,953)
 def opt(cost):
  m=milp(cost,integrality=np.arange(len(I))<n,constraints=C,options={'mip_rel_gap':0})
  assert m.success,m.message
  return m
 L=Eabs.sum(0)
 for cost in [z,L]:
  a=opt(cost).fun;add(cost,0,a+1e-6)
 return np.rint(opt(d.sum(0)).x[:n]).astype(int)
rows=[];changes=[]
for c in cases:
 if c not in ('second','straight'):
  x=fit(c);out=E.Element('routes');vs=pre.copy()
  for i,(r,k) in enumerate(zip(R,x)):
   old=sorted(T[r],key=lambda v:float(v.get('depart')))
   keep=[v for v in old if v in target];other=[v for v in old if v not in target]
   m=k-len(keep);assert m>=0
   if m<len(other):other=[other[int((j+.5)*len(other)/m)] for j in range(m)]
   for j in range(k-len(old)):
    times=[float(v.get('depart')) for v in old]
    t=np.interp((j+.5)/(k-len(old)),[0,*((np.arange(len(old))+.5)/len(old)),1],[940,*times,4540])
    v=E.Element('vehicle',id=f'main58_{i}_{j}',depart='%.3f'%min(t,4539.999),departLane='best')
    E.SubElement(v,'route',edges=' '.join(r));other.append(v)
   for v in keep:v.find('route').set('edges',' '.join(r))
   vs.extend(keep+other)
   changes.append([c,base[i],len(keep),k,k-x0[i],' '.join(r)])
  out.extend(sorted(vs,key=lambda v:float(v.get('depart'))))
  shutil.copytree('second',c);E.indent(out);E.ElementTree(out).write(c+'/Silence5.rou.xml')
 cnt=collections.Counter()
 for v in E.parse(c+'/Silence5.rou.xml').findall('vehicle'):
  if v.get('id').startswith('main'):cnt.update(moves(v.find('route').get('edges').split()))
 assert sum(cnt.values())==16266
 print(c,sum(abs(cnt[i]-Y[i]) for i in range(48)),[cnt[i] for i in [34,39,40,45,17,18]])
 rows.extend([[c,i,m['site'],m['approach'],m['movement'],Y[i],cnt[i]] for i,m in enumerate(M)])
save('allocation','case index site approach movement observed scheduled',rows)
save('changes','case original continued final adjustment_after_extension route',changes)
save('cohort','id depart route',[[v.get('id'),v.get('depart'),v.find('route').get('edges')] for v in target])
