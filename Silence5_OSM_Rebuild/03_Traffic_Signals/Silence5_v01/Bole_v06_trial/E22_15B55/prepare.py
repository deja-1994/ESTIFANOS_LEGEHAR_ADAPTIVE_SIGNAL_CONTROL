from common import *
import numpy as np
from scipy.optimize import LinearConstraint,milp
root=E.parse('outer/Silence5.rou.xml').getroot()
pre=[];times=collections.defaultdict(list)
for v in root:
 r=tuple(v.find('route').get('edges').split())
 if v.get('id').startswith('pre'):pre.append(v)
 else:times[r].append(float(v.get('depart')))
R=sorted(times);assert len(R)==61
extra=set()
for r in R:
 if 'Stadium-Outgoing' in r:
  p=r[:r.index('Stadium-Outgoing')+1]+('E12',)
  if len(moves(p))==1:extra.add(p)
 if '1175387137#1' in r:
  p=('-E12',)+r[r.index('1175387137#1'):]
  if len(moves(p))==1:extra.add(p)
R+=sorted(extra)
A=np.array([[moves(r).count(i) for r in R] for i in range(48)])
x0=np.array([len(times[r]) for r in R]);n=len(R)
print(n,extra,flush=True)
def opt(cap):
 # integer route counts, continuous absolute movement errors, maximum relative error, route deviations
 size=n+49+n
 C=[]
 def add(a,l,h):C.append(LinearConstraint(a,l,h))
 I=np.eye(size);X=I[:n];e=I[n:n+48];z=I[n+48];d=I[n+49:]
 add(A.sum(0)@X,16266,16266)
 add(X[61:].sum(0),0,cap)
 for s in [-1,1]:
  add(s*A@X-e,-np.inf,s*np.array(Y))
  add(s*X-d,-np.inf,s*x0)
 add(e-np.outer(Y,z),-np.inf,0)
 def solve(cost):
  m=milp(cost,integrality=np.arange(size)<n,constraints=C,options={'mip_rel_gap':0})
  assert m.success,m.message
  return m
 L=e.sum(0)
 if c=='balanced':
  add(z,0,solve(z).fun+1e-6)
 best=round(solve(L).fun);add(L,0,best)
 worst=solve(z).fun;add(z,0,worst+1e-6)
 if c=='balanced':
  F=X[61:].sum(0)
  add(F,0,round(solve(F).fun))
 x=np.rint(solve(d.sum(0)).x[:n]).astype(int)
 assert abs(A@x-Y).sum()==best and sum(A@x)==16266
 return x
alloc=[];report=[];routes=[]
for c,cap in zip(cases,[None,0,371,16266,16266]):
 x=x0 if c=='outer' else opt(cap)
 vals=A@x
 print(c,sum(x),abs(vals-Y).sum(),x[61:],flush=True)
 report.append([c,cap,sum(x),sum(vals),abs(vals-Y).sum(),sum(x[i] for i,r in enumerate(R) if r[0]=='-E12'),sum(x[i] for i,r in enumerate(R) if r[-1]=='E12'),max(abs(vals-Y)/np.maximum(1,Y))])
 for i,a in enumerate(M):alloc.append([c,i,a['site'],a['approach'],a['movement'],Y[i],vals[i]])
 rows=[]
 for i,(r,k) in enumerate(zip(R,x)):
  routes.append([c,i,int(i>=61),k,' '.join(r)])
  t=times[r]
  for j in range(k):
   # resample empirical time quantiles, interpolate using the hour boundaries
   if k==len(t):dep=t[j]
   elif t:dep=np.interp((j+.5)/k,[0]+[(a+.5)/len(t) for a in range(len(t))]+[1],[940]+t+[4540])
   else:dep=940+3600*(j+.5)/k
   rows.append((min(4539.999,round(dep,3)),r))
 if c!='outer':
  if Path(c).exists():
   assert collections.Counter(tuple(v.find('route').get('edges').split()) for v in E.parse(c+'/Silence5.rou.xml').findall('vehicle') if v.get('id').startswith('main'))==collections.Counter(dict(zip(R,x)))
   continue
  shutil.copytree('outer',c)
  new=E.Element('routes');new.extend(pre)
  for j,(t,r) in enumerate(sorted(rows)):
   v=E.SubElement(new,'vehicle',id='main'+str(len(pre)+j),depart=str(t),departLane='best')
   E.SubElement(v,'route',edges=' '.join(r))
  E.indent(new);E.ElementTree(new).write(c+'/Silence5.rou.xml')
save('allocation','case index site approach movement observed scheduled',alloc)
save('static','case cap main scheduled abs_error entry exit max_relative_error',report)
save('catalogue','case index added count edges',routes)
