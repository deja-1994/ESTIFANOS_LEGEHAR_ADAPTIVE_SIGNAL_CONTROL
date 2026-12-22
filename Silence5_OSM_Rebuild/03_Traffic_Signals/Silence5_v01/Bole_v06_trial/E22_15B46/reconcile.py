from run import root,E
from collections import Counter
import csv,os,numpy as np
os.chdir(root)
M=list(csv.DictReader(open('movements.csv')))
P={(m['incoming'],m['outgoing']):i for i,m in enumerate(M) if m['incoming']}
obs=np.array([int(m['observed']) for m in M])
net=E.parse('Research/Critical.net.xml')
links={(x.get('from'),x.get('to')) for x in net.findall('connection')}
def read(case):
 return E.parse(case+'.rou.xml')
def path(v):return tuple(v.find('route').get('edges').split())
def mapped(p):
 assert all(e in links for e in zip(p,p[1:]))
 return [P[e] for e in zip(p,p[1:]) if e in P]
routes=sorted({path(v) for c in ['current','balanced','priority','proportional'] for v in read(c).findall('vehicle')})
a=np.array([np.bincount(mapped(r),minlength=48) for r in routes])
def group(r):return r[0],mapped(r)[0],tuple(i for i in mapped(r) if M[i]['movement']=='U-turn')
pairs=[(i,j) for i,r in enumerate(routes) for j,s in enumerate(routes) if i!=j and group(r)==group(s)]
ii,jj=np.array(pairs).T
delta=a[jj]-a[ii]
base=read('current').findall('vehicle')
start=np.bincount([routes.index(path(v)) for v in base],minlength=len(routes))
with open('schedule.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('case site approach movement observed scheduled residual'.split())
 for case,exponent in [('current',0),('proportional',0),('reconciled',1),('sensitivity',0)]:
  tree=read(case if case in ['current','proportional'] else 'current')
  vs=tree.findall('vehicle')
  buckets=[[v for v in vs if path(v)==r] for r in routes]
  n=np.array(list(map(len,buckets)))
  y=n@a
  if case in ('reconciled','sensitivity'):
   weights=1/np.maximum(obs,1)**exponent
   for step in range(8506):
    cost=((delta**2+2*delta*(y-obs))*weights).sum(1)
    cost[(n[ii]==0)|((y+delta < (obs>0)).any(1))]=np.inf
    k=cost.argmin()
    if cost[k]>=-1e-9:break
    i,j=pairs[k];n[i]-=1;n[j]+=1;y+=delta[k]
   import random
   rng=random.Random(46)
   for g in sorted(set(map(group,routes))):
    extra=[];need=[]
    for i,r in enumerate(routes):
     if group(r)!=g:continue
     rng.shuffle(buckets[i])
     extra.extend(buckets[i][n[i]:]);need.extend([r]*max(0,n[i]-start[i]))
    assert len(extra)==len(need)
    rng.shuffle(need)
    for v,r in zip(extra,need):v.find('route').set('edges',' '.join(r))
   tree.write(case+'.rou.xml',encoding='utf-8',xml_declaration=True)
   assert all(group(path(v))==group(path(b)) and v.attrib==b.attrib for v,b in zip(vs,base))
   assert np.array_equal(y,sum(a[routes.index(path(v))] for v in vs))
  print(case,y.sum(),abs(y-obs).sum(),sum(path(v)!=path(b) for v,b in zip(vs,base)))
  for m,o,t in zip(M,obs,y):w.writerow([case,m['site'],m['approach'],m['movement'],o,t,t-o])
