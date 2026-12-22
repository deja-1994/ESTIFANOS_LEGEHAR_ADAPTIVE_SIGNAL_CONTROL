from run import *
import re, pandas as pd, numpy as np
from collections import Counter
if not __debug__: raise RuntimeError('Assertions required')
R=Path(sys.argv[1]).resolve()
O=R/'data';O.mkdir(exist_ok=True)
ref=pd.read_csv(D/'B87.csv')
counts=pd.read_csv(D/'intervals.csv')
paths={v.get('id'):(float(v.get('depart')),v.find('route').get('edges').split()) for v in ET.parse(D/'model/Silence5.rou.xml').findall('vehicle')}
main={i for i,(t,p) in paths.items() if 940<=t<4540}
assert len(paths)==11084 and len(main)==8969
A,B,C='Stephen-outgoing','St.Stephen-Incoming','St.Stephen-incoming'
def analyse(d):
 plan,seed=d.name.split('_');seed=int(seed)
 o=d/'outputs'
 for name in ['Silence5.rou.xml','Bole.add.xml','entry.add.xml','fixed.sumocfg']:
  assert (d/name).read_bytes()==(D/'model'/name).read_bytes()
 net=ET.parse(d/'Critical.net.xml')
 for tls in net.findall('tlLogic'):
  name=tls.get('id')
  states=[p.get('state') for p in tls for _ in range(2*int(p.get('duration')))]
  logs=ET.parse(d/(name+'.xml')).findall('tlsState')
  assert len(logs)==16280 and all(float(x.get('time'))==k/2 and x.get('programID')=='0' and x.get('state')==states[(k-2*int(tls.get('offset')))%376] for k,x in enumerate(logs))
 stats=ET.parse(o/'b68stats.xml')
 assert float(stats.find('performance').get('end'))==8140
 assert int(stats.find('vehicles').get('inserted'))==11084 and stats.find('vehicles').get('running')==stats.find('vehicles').get('waiting')=='0'
 q=dict(plan=plan,seed=seed,arrivals=11084,teleports=int(stats.find('teleports').get('total')),collisions=int(stats.find('safety').get('collisions')),warning_lines=len((o/'b68warnings.log').read_text().splitlines()))
 trips={v.get('id'):v.attrib for v in ET.parse(o/'b68trip.xml').findall('tripinfo')}
 assert trips.keys()==paths.keys()
 seen=set();hits=Counter();patterns={}; groups={}; screen=counts[counts.seed==seed].copy()
 sites={(r.incoming,r.outgoing):r.site for r in screen.itertuples()}
 for v in ET.parse(o/'b68routes.xml').findall('vehicle'):
  i=v.get('id');r=v.find('route');p=r.get('edges').split();ts=list(map(float,r.get('exitTimes').split()))
  assert i not in seen and paths[i][1]==p and len(ts)==len(p) and ts==sorted(ts) and float(trips[i]['arrival'])==ts[-1] and paths[i][0]-.001<=float(trips[i]['depart'])<=ts[0]
  seen.add(i)
  if i in main:groups.setdefault('all',[]).append(i)
  for k,(a,b,t) in enumerate(zip(p,p[1:],ts)):
   if 940<=t<4540:hits[a,b,940+900*int((t-940)//900)]+=1
   if i in main and (a,b) in sites:groups.setdefault(a+' > '+b,[]).append(i)
   if a in ('Bole-Incoming.57','Megenagna-Incoming') and p[k+1:k+4]==[A,B,C] and (i in main or 940<=t<4540):
    assert i not in patterns
    patterns[i]=dict(vehicle=i,group=a[0]+p[k+4][0],release=t,end=ts[k+3],segment=ts[k+3]-t,main=i in main,hour=940<=t<4540,final=0.,corridor=0.)
 assert seen==paths.keys()
 screen['b88']=[hits[x.incoming,x.outgoing,x.start_s] for x in screen.itertuples()]
 if plan=='Base':assert (screen.simulated==screen.b88).all()
 q['passages']=screen.b88.sum()
 for site,g in screen.groupby('site'):q[site]=g.b88.sum()
 h=screen.groupby(['incoming','outgoing'])[['observed','b88']].sum()
 geh=(2*(h.observed-h.b88)**2/(h.observed+h.b88)).pow(.5)
 q['GEH_under5']=int((geh<5).sum())
 screen.to_csv(O/(d.name+'_counts.csv'),index=False)
 data=[]
 for key,ids in groups.items():
  vals={k:np.mean([float(trips[i][k]) for i in ids]) for k in ['duration','departDelay','waitingTime','timeLoss']}
  vals['scheduled_to_arrival']=vals['duration']+vals['departDelay']
  if key=='all':q.update(vals)
  data.append(dict(plan=plan,seed=seed,movement=key,n=len(ids),**vals))
 pd.DataFrame(data).to_csv(O/(d.name+'_groups.csv'),index=False)
 up=three=0
 with open(d/'tracks.xml') as f:
  for line in f:
   if '<timestep ' in line:
    t=float(line.split('"')[1]);near=mid=last=False
   elif '</timestep>' in line and 940<=t<4540:
    up+=.5*near;three+=.5*(near and mid and last)
   elif '<vehicle ' in line and t>=940:
    x=line.split('"')
    if float(x[3])>=.1:continue
    e=x[7].rsplit('_',1)[0]
    if e==A and float(x[5])<=12:near=True
    if e==B:mid=True
    if e==C:last=True
    z=patterns.get(x[1])
    if z and z['release']<=t<z['end'] and (e in (A,B,C) or e.startswith((':5170734159_',':5663044120_'))):
     z['corridor']+=.5
     if e==C:z['final']+=.5
 q.update(upstream=up,simultaneous=three)
 a=pd.DataFrame(patterns.values())
 if plan=='Base':
  u=a[a.hour].set_index('vehicle').sort_index()
  v=ref[ref.seed==seed].set_index('vehicle').sort_index()
  assert u.index.equals(v.index) and (u.final==v.final_s).all() and (u.corridor==v.total_stop_s).all()
 for group,g in a[a.main].groupby('group'):
  for field in ['final','corridor','segment']:q[group+'_'+field]=g[field].mean()
  q[group+'_n']=len(g)
  q[group+'_stop_fraction']=(g.final>0).mean()
 a.to_csv(O/(d.name+'_trips.csv'),index=False)
 pd.DataFrame([q]).to_csv(O/(d.name+'_run.csv'),index=False)
 print(d.name,round(q['BG_final'],1),round(q['scheduled_to_arrival'],1),q['collisions'],flush=True)
if __name__=='__main__':
 import time
 for seed in seeds:
  for plan in plans:
   d=R/f'{plan}_{seed}'
   if (O/(d.name+'_run.csv')).exists():continue
   while not (d/'outputs/b68stats.xml').exists() or '</statistics>' not in (d/'outputs/b68stats.xml').read_text():time.sleep(3)
   analyse(d)
