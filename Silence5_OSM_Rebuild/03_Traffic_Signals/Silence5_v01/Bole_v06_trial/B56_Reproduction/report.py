from audit import *
from collections import Counter,defaultdict
rows=[];ops=[];coll=[];effects=[];details={};summary=[];live=[];times=[]
base=demand('balanced')[0];shared={k:v for k,v in base.items() if v[0]>=940 and v[1][0]!='-E12' and v[1][-1]!='E12'}
groups=['balanced','no_left','no_entry','neither']
for c in allcases+['live/outer','live/right60','live/permissions']:
 D={v.get('id'):(float(v.get('depart')),v.find('route').get('edges').split()) for v in E.parse(c+'/Silence5.rou.xml').findall('vehicle')}
 if c in groups:assert all(D[k]==v for k,v in shared.items())
 for s in seeds:
  d=Path('evidence')/c/str(s)
  checks=E.parse(d/'checkpoints.xml').getroot();end=checks[-1]
  safe=E.parse(d/'statistics.xml').find('safety')
  a=[int(end.get(k)) for k in 'loaded inserted arrived running waiting discarded collisions teleports'.split()]+[int(safe.get(k)) for k in ['emergencyBraking','emergencyStops']]
  flag=int(any(a[3:]) or a[2]!=len(D))
  ops.append([c,s,len(D),*a,flag])
  for x in E.parse(d/'collisions.xml').findall('collision'):
   coll.append([c,s,x.get('time'),x.get('lane'),*[v for k in ('collider','victim') for v in [x.get(k),' '.join(D[x.get(k)][1])]]])
  if c.startswith('live'):
   n=Counter();seen=set();passing=set()
   with gzip.open(d/'events.csv.gz','rt') as f:
    for x in csv.DictReader(f):
     assert x['id'] in D and x['id'] not in seen
     seen.add(x['id'])
     for token in x['passages'].split():
      j,t=token.split('@')
      if 940<=float(t)<4540:n[int(j)]+=1;passing.add(x['id'])
   live.append([c,s,len(seen),len(passing),sum(n.values()),round(st.mean(abs(n[j]-Y[j]) for j in P.values()),3),checks[-2].get('waiting'),flag])
   continue
  if c in bad:continue
  z=defaultdict(list);cnt=Counter()
  with gzip.open(d/'trips.csv.gz','rt') as f:
   for x in csv.DictReader(f):
    k=x['id'];t,r=D[k]
    if t<940:continue
    a=float(x['depart']);b=float(x['arrival']);e=list(map(float,x['exits'].split()));en=list(map(float,x['entries'].split()))
    if c in groups and k in shared:
     z['common_delay'].append(a-t);z['common_total'].append(b-t)
     cnt['common_pending']+=a>=4540
     cnt['common_hour']+=sum((u,v) in P and 940<=q<4540 for u,v,q in zip(r,r[1:],e))
    cnt[r[0]]+=a>=4540
    if 'Stadium-Outgoing' in r:
     j=r.index('Stadium-Outgoing')
     if r[j+1]=='E12':
      cnt['left']+=1;cnt['left_hour']+=e[j]<4540
     else:z['east'].append(en[j+1]-en[j])
    if 'Legehar-Outgoing' in r and '1175387137#1' in r:
     z['west'].append(en[r.index('1175387137#1')]-en[r.index('Legehar-Outgoing')])
    if r[0]=='-E12':cnt['in']+=1;cnt['in_hour']+=e[0]<4540
    if any(y in r for y in ['-51001223','-163598660#1']) or ('1176305612#2' in r and r[-1]=='E12'):
     cnt['exit_hour']+=e[next(i for i,y in enumerate(r) if y in ['-51001223','-163598660#1','E12'])-1]<4540
  def mean(j):return st.mean(z[j])
  vals=[cnt[j] for j in ['left','left_hour','in','in_hour','exit_hour','-E12','E5','163598660#0','E1','1231041677','Bherawi-Incoming']]+[mean('east'),mean('west')]
  rows.append([c,s,*vals])
  if c in groups:
   assert len(z['common_delay'])==len(shared)
   details[c,s]=[cnt['common_hour'],cnt['common_pending'],mean('common_delay'),mean('common_total'),mean('east'),mean('west')]
 if c in cases:summary.append([c,*[round(st.mean(v),3) for v in zip(*(a[2:] for a in rows if a[0]==c))]])
keys='left_requested left_crossed entry_requested entry_crossed extra_right_crossed waiting_E12 waiting_E5 waiting_mid waiting_E1 waiting_Gotera waiting_Bherawi east_s west_s'
save('junctions','case '+keys,summary);save('junction_runs','case seed '+keys,rows)
save('operations','case seed requested loaded inserted arrived_end running_end pending_end discarded collisions teleports braking emergency_stops flagged',ops)
save('current_network','case seed route_records passing passages movement_MAE waiting_cut flagged',live)
save('collisions','case seed time lane collider route1 victim route2',coll)
metrics='common_passages common_pending departure_delay_s request_to_arrival_s east_s west_s'
save('common_trips','case seed trips '+metrics,[[c,s,len(shared),*v] for (c,s),v in details.items()])
for title,on,off in [('left_with_entry','balanced','no_left'),('left_without_entry','no_entry','neither'),('entry_with_left','balanced','no_entry'),('entry_without_left','no_left','neither')]:
 for i,m in enumerate(metrics.split()):
  v=[details[on,s][i]-details[off,s][i] for s in seeds]
  mu=st.mean(v);h=2.776445*st.stdev(v)/len(v)**.5
  effects.append([title,m,*[round(t,3) for t in [*v,mu,mu-h,mu+h]]])
save('effects','addition metric '+' '.join('s'+str(s) for s in seeds)+' mean low95 high95',effects)
