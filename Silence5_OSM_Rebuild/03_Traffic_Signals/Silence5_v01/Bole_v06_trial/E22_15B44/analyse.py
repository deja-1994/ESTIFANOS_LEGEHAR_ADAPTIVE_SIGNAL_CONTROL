from run import root,seeds,cases,E
from collections import Counter
import csv,statistics as S,os
os.chdir(root)
def save(name,data):
 with open(name+'.csv','w',newline='') as f:
  w=csv.DictWriter(f,data[0]);w.writeheader();w.writerows(data)
def avg(xs):return round(S.mean(xs),4)
def routes(path):
 return {x.get('id'):(float(x.get('depart')),x.find('route').get('edges').split()) for x in E.parse(path/'Silence5.rou.xml').findall('vehicle')}
D=routes(root/'Research')
assert len(D)==8506
M=list(csv.DictReader(open('movements.csv')))
P={(r['incoming'],r['outgoing']):i for i,r in enumerate(M) if r['incoming']}
import math
net=E.parse(root/'Research/Critical.net.xml')
timing={}
for tls in net.findall('tlLogic'):
 start=0
 assert float(tls.get('offset'))==0
 for g,y in zip(tls.findall('phase')[::2],tls.findall('phase')[1::2]):
  span=int(g.get('duration'))+int(y.get('duration'))
  for x in net.findall('connection'):
   if x.get('tl')==tls.get('id') and g.get('state')[int(x.get('linkIndex'))]=='G':
    timing[x.get('from'),x.get('to')]=(start+span,span,tls.get('id'))
  start+=span
 assert start==188
obs=Counter();intervals=[];occ=[];jams=[]
for r in csv.DictReader(open('source_check.csv')):
 obs[r['site'],r['approach'],r['interval']]+=int(r['original'])
assert len(obs)==48 and sum(obs.values())==16266
bins=sorted(set(i for a,b,i in obs))
rows=[];quarters=[];moves=[];lanes=[]
for c in cases:
 for s in seeds:
  d=root/'runs'/c/str(s)
  assert (d/"Silence5.rou.xml").read_bytes()==(root/(c+".rou.xml")).read_bytes()
  D=routes(d)
  for f in ['Critical.net.xml','Bole.add.xml','SJ8_Research.sumocfg']:
   assert (d/f).read_bytes()==(root/'Research'/f).read_bytes()
  def read(n):return E.parse(d/'outputs'/(n+'.xml')).getroot()
  z=read('summary');tr=read('tripinfo').findall('tripinfo');safe=read('statistics').find('safety')
  assert len(z)==7200 and len(tr)==len({v.get('id') for v in tr})
  complete=z[-1].get('arrived')=='8506'
  if complete:assert {v.get('id') for v in tr}==set(D)
  tr=[v for v in tr if float(v.get('depart'))>=0]
  assert len(tr)==int(z[-1].get('inserted'))
  def metric(k):return avg(float(x.get(k)) for x in tr) if complete else None
  long=Counter()
  flow=Counter();seen=set()
  for v in read('vehroute').findall('vehicle'):
   k=v.get('id');r=v.find('route');es=r.get('edges').split();t=list(map(float,r.get('exitTimes').split()))
   ids=[i for i,e in enumerate(es) if not e.startswith(':')]
   assert [es[i] for i in ids]==D[k][1] and k not in seen
   if len(t)<len(es):t.extend([-1]*(len(es)-len(t)))
   seen.add(k)
   for i,j in zip(ids,ids[1:]):
    if (es[i],es[j]) in timing and 0<=t[i]<3600:
     end,span,site=timing[es[i],es[j]]
     rem=(end-t[i])%188
     lag=t[j-1]-t[i]-rem
     if rem<=span and lag>5:
      long[site]+=1
      occ.append(dict(case=c,seed=s,vehicle=k,site=site,incoming=es[i],outgoing=es[j],entered=t[i],lag_s=lag))
    if 0<=t[i]<3600 and (es[i],es[j]) in P:flow[P[es[i],es[j]],int(t[i]//900)]+=1
  assert {v.get('id') for v in tr}<=seen<=set(D)
  totals=[sum(flow[i,q] for q in range(4)) for i in range(len(M))]
  for i,r in enumerate(M):moves.append(dict(case=c,seed=s,site=r['site'],approach=r['approach'],movement=r['movement'],observed=r['observed'],hour=totals[i]))
  row=dict(case=c,seed=s,running_end=int(z[-1].get('running')),pending_end=int(z[-1].get('waiting')),arrived=int(z[-1].get('arrived')),collisions=int(z[-1].get('collisions')),teleports=int(z[-1].get('teleports')),braking=int(safe.get('emergencyBraking')),stops=int(safe.get('emergencyStops')),arrived_hour=int(z[3599].get('arrived')),waiting_insert=int(z[3599].get('waiting')),travel=metric('duration'),depart_delay=metric('departDelay'),waiting_s=metric('waitingTime'),loss=metric('timeLoss'),passages=sum(totals),movement_MAE=avg(abs(int(r['observed'])-totals[i]) for i,r in enumerate(M) if r['incoming']))
  row['scheduled_to_arrival']=round(row['travel']+row['depart_delay'],4) if complete else None
  for edge,a,inc in [('E1','Bole','Bole-Incoming.57'),('Bherawi-Incoming','Bherawi','Bherawi-Incoming')]:
   g=[v for v in tr if D[v.get('id')][1][0]==edge]
   dep=[float(v.get('depart')) for v in g];req=[D[v.get('id')][0] for v in g]
   missing=[D[k][0] for k in set(D)-{v.get('id') for v in g} if D[k][1][0]==edge]
   req.extend(missing);dep.extend([99999]*len(missing))
   assert len(req)==(1301 if edge=='E1' else 1299)
   for j in range(4):
    h=[v for v in g if v.get('departLane')==edge+'_'+str(j)]
    lanes.append(dict(case=c,seed=s,edge=edge,lane=j,vehicles=len(h),speed_mps=avg(float(v.get('departSpeed')) for v in h) if h else ''))
   for q in range(4):
    lo=q*900;hi=lo+900
    quarters.append(dict(case=c,seed=s,edge=edge,quarter=q+1,requested=sum(lo<=x<hi for x in req),inserted=sum(lo<=x<hi for x in dep),pending=sum(x<=hi-1 and y>=hi for x,y in zip(req,dep)),passed=sum(flow[i,q] for i,r in enumerate(M) if r['incoming']==inc)))
   row[a+'_pending']=quarters[-1]['pending'];row[a+'_hour']=sum(x['passed'] for x in quarters[-4:]);row[a+'_delay']=avg(float(v.get('departDelay')) for v in g) if complete else None
  for (site,app,b),target in obs.items():
   value=sum(flow[i,bins.index(b)] for i,r in enumerate(M) if (r['site'],r['approach'])==(site,app))
   intervals.append(dict(case=c,seed=s,site=site,approach=app,interval=b,observed=target,passed=value))
  row['bin_MAE']=avg(abs(x['passed']-x['observed']) for x in intervals[-48:])
  row['long_events']=sum(long.values())
  det=read('LANE')
  for lane in sorted(set(x.get('id') for x in det)):
   values=[float(x.get('meanMaxJamLengthInMeters')) for x in det if x.get('id')==lane and float(x.get('end'))<=3600]
   assert len(values)==4
   jams.append(dict(case=c,seed=s,lane=lane,mean_jam=avg(values)))
  for edge,name in [('Bole-Incoming.57','Bole'),('Bherawi-Incoming','Bherawi')]:
   row[name+'_jam']=avg(x['mean_jam'] for x in jams if x['case']==c and x['seed']==s and edge+'_' in x['lane'])
  rows.append(row)
save('runs',rows);save('quarters',quarters);save('lanes',lanes);save('hourly',moves)
summary=[];pairs=[]
for c in cases:
 g=[r for r in rows if r['case']==c]
 summary.append(dict(case=c,**{k:(sum(r[k] for r in g) if k in ['collisions','teleports','braking','stops'] else (avg(r[k] for r in g) if all(r[k]!=None for r in g) else None)) for k in g[0] if k not in ['case','seed']}))
 if c!='current':
  for k in ['travel','depart_delay','scheduled_to_arrival','waiting_insert','arrived_hour','passages','movement_MAE','Bole_hour','Bherawi_hour']:
   if any(v[k]==None for v in g):continue
   vals=[v[k]-b[k] for v,b in zip(g,rows[:5])]
   m=avg(vals);h=2.776445*S.stdev(vals)/5**0.5
   pairs.append(dict(case=c,metric=k,difference=m,low=round(m-h,3),high=round(m+h,3),positive=sum(x>0 for x in vals)))
save('comparison',summary);save('paired',pairs)
save('intervals',intervals);save('occupancy',occ);save('jams',jams)
apps=[]
for c in cases:
 for a,b in dict.fromkeys((i,j) for i,j,q in obs):
  o=sum(obs[a,b,q] for q in bins)
  v=sum(x['passed'] for x in intervals if (x['case'],x['site'],x['approach'])==(c,a,b))/len(seeds)
  score=math.sqrt(2*(v-o)**2/(v+o))
  apps.append(dict(case=c,site=a,approach=b,observed=o,simulated=v,GEH=round(score,3),under5=int(score<5)))
save('approaches',apps)
for r in summary:
 r['under5']=sum(x['under5'] for x in apps if x['case']==r['case'])
save('comparison',summary)
