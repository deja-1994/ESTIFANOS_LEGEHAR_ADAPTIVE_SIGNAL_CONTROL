from audit import *
from collections import Counter
out=[];links=[];rpt=[];flows=[]
for c in ['live/outer','live/right60','live/permissions']:
 n=E.parse(c+'/Critical.net.xml')
 via={x.get('via'):(x.get('from'),x.get('to')) for x in n.findall('connection') if x.get('via')}
 D={v.get('id'):(v.find('route').get('edges').split(),float(v.get('depart'))) for v in E.parse(c+'/Silence5.rou.xml').findall('vehicle')}
 for s in seeds:
  d=Path('evidence')/c/str(s)
  z=E.parse(d/'checkpoints.xml').getroot()
  for step in z:
   out.append([c,s,1+int(float(step.get('time'))),*[step.get(k) for k in ['loaded','inserted','running','waiting','arrived','collisions','teleports']]])
  C=Counter()
  for x in E.parse(d/'collisions.xml').findall('collision'):
   lane=x.get('lane');C[lane,x.get('type')]+=1
  for (l,t),v in C.items():links.append([c,s,l,t,*via.get(l,('','')),v])
  issued=Counter();entered=Counter();done=Counter();observed=Counter()
  for k,(r,t) in D.items():issued[r[0]]+=1
  with gzip.open(d/'events.csv.gz','rt') as h:
   for x in csv.DictReader(h):
    edge=D[x['id']][0][0]
    if float(x['depart'])>=0:entered[edge]+=1
    if float(x['arrival'])>=0:done[edge]+=1
    for event in x['passages'].split():
     i,t=event.split('@')
     if 940<=float(t)<4540:observed[int(i)]+=1
  assert sum(entered.values())==int(z[-1].get('inserted')) and sum(done.values())==int(z[-1].get('arrived'))
  for k,v in issued.items():rpt.append([c,s,k,v,entered[k],done[k],v-entered[k],entered[k]-done[k]])
  for j,m in enumerate(M):flows.append([c,s,j,m['site'],m['approach'],m['movement'],Y[j],observed[j],observed[j]-Y[j]])
save('checkpoints','case seed elapsed_s loaded inserted running waiting arrived collisions teleports',out)
save('collision_locations','case seed lane type from_edge to_edge events',links)
save('end_by_origin','case seed origin requested inserted arrived waiting_end running_end',rpt)
save('current_movements','case seed index site approach movement target simulated residual',flows)
