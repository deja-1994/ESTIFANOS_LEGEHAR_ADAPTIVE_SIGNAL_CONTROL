from common import *
import numpy as np
from scipy.optimize import milp, LinearConstraint
routes=[x for x in read('paths') if x['case']=='outer']
A=np.array([[moves(x['edges'].split()).count(j) for x in routes] for j in range(48)])
x0=np.array([int(x['main_trips']) for x in routes])
assert np.array_equal(A@x0,[int(a['scheduled']) for a in read('base')])
n=len(routes)
row=np.r_[A.sum(axis=0),np.zeros(48)]
C=[LinearConstraint(row,sum(Y),sum(Y))]
for sign in [-1,1]:
 C.append(LinearConstraint(np.c_[sign*A,-np.eye(48)],-np.inf,sign*np.array(Y)))
def solve(obj):
 res=milp(obj,integrality=np.ones(n+48),constraints=C,options={'mip_rel_gap':0})
 assert res.success
 x=np.rint(res.x[:n]).astype(int)
 assert sum(A@x)==sum(Y) and min(x)>=0
 return x,int(abs(A@x-Y).sum())
L=np.r_[np.zeros(n),np.ones(48)]
_,v=solve(L)
C.append(LinearConstraint(L,0,v))
rows=[['outer',sum(x0),abs(A@x0-Y).sum()]]
out=[list(x.values())[1:] for x in routes]
for name,sign in [('minimum_trips',1),('maximum_trips',-1)]:
 x,e=solve(sign*(1-L));assert e==v
 rows.append([name,sum(x),e])
 for r,count in zip(out,x):r.append(count)
print(rows)
save('bounds','schedule main_trips absolute_movement_error',rows)
save('witnesses','outer edges minimum_trips maximum_trips',out)
