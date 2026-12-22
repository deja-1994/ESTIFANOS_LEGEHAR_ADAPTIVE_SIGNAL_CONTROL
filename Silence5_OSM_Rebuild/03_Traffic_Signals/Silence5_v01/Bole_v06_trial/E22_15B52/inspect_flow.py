from audit import *
from bisect import bisect_left
from collections import Counter,defaultdict
D,paths=demand('anchor')
B='Bherawi-Incoming'; S='Stadium-Outgoing'
signal=N.find("tlLogic[@id='Legehar']")
states=''.join(p.get('state')[14]*int(p.get('duration')) for p in signal)
assert all(p.get('state')[14]==p.get('state')[15] for p in signal)
assert len(states)==188 and states.count('G')==51
assert all(r[0]==B for t,r in D.values() if B in r)
turn={k:P[r[0],r[1]] for k,(t,r) in D.items() if r[0]==B}
req=sorted(D[k][0] for k in turn if turn[k]==39)
allsteps=[];lanes=[];account=[];flows=[];counts=Counter()
for t,r in D.values():
 if t>=940:counts.update(moves(r))
for i,m in enumerate(M):flows.append([m['site'],m['approach'],m['movement'],Y[i],counts[i],counts[i]-Y[i]])
save('schedule','site approach movement recorded planned difference',flows)
for s in seeds:
 dest=Path('evidence/anchor')/str(s)
 cross=defaultdict(list);depart=[];tot=Counter();ids=set();mainids=set();ins=Counter()
 with gzip.open(dest/'trips.csv.gz','rt') as f:
  for row in csv.DictReader(f):
   k=row['id'];t,r=D[k];a=float(row['depart']);times=list(map(float,row['exits'].split()))
   if k in turn:
    if turn[k]==39:depart.append(a)
    if 940<=a<4540:ins[int(row['lane'][-1]),turn[k]]+=1
    if 940<=times[0]<4540:cross[int(times[0])].append(k)
   for u,v,e in zip(r,r[1:],times):
    if (u,v) not in P:continue
    if t>=940:
     tot['main']+=1
     if e>=4540:tot['pending' if a>=4540 else 'running']+=1
     else:tot['intime']+=1;mainids.add(k)
    elif 940<=e<4540:tot['carry']+=1
    if 940<=e<4540:ids.add(k)
 assert tot['main']==tot['pending']+tot['running']+tot['intime']==16266
 account.append([s,len(D),len(ids),len(mainids),len(ids-mainids),tot['main'],tot['intime'],tot['pending'],tot['running'],tot['carry'],tot['intime']+tot['carry']])
 depart.sort();L=Counter();H=Counter()
 raw=Path('runs/anchor')/str(s)/'outputs/fcd.xml'
 if '--extract' in sys.argv:
  with gzip.open(dest/'positions.csv.gz','wt',newline='') as f:
   w=csv.writer(f);w.writerow(['step','id','lane','pos','speed'])
   for _,el in E.iterparse(raw):
    if el.tag!='timestep':continue
    t=int(float(el.get('time')))
    if 939<=t<4539:
     for x in el:w.writerow([t,*[x.get(key) for key in ['id','lane','pos','speed']]])
    el.clear()
 data=defaultdict(list)
 with gzip.open(dest/'positions.csv.gz','rt') as f:
  for row in csv.DictReader(f):data[int(row['step'])].append(row)
 for t in range(940,4540):
  A=defaultdict(list);down=defaultdict(list);pos={}
  for x in data[t-1]:
   k=x['id'];edge,idx=x['lane'].rsplit('_',1);idx=int(idx)
   z=(float(x['pos']),float(x['speed']),k)
   if edge==B:A[idx].append(z);pos[k]=idx
   elif edge==S:down[idx].append(z)
  discharge=Counter()
  for k in cross[t]:
   i=pos[k];L[i,turn[k]]+=1
   if turn[k]==39:
    assert i in [2,3];discharge[i]+=1;H[i,states[t%188]]+=1
  pending=bisect_left(req,t)-bisect_left(depart,t)
  for i in (2,3):
   a=sorted(A[i],reverse=True);d=down[i-1]
   left=sum(turn[k]==39 for _,_,k in a)
   first=turn[a[0][2]] if a else -1
   allsteps.append([s,t,(t-940)//188+1,states[t%188],i,pending,len(a),left,sum(v<.1 for p,v,k in a),first,int(first not in [-1,39] and left>0),int(any(p<=12 and v<.1 for p,v,k in a)),int(any(p<=12 and v<.1 for p,v,k in d)),discharge[i],int(bool(a) and a[0][0]>=81.5 and a[0][1]<.1 and first==38 and left>0)])
 for i in range(4):
  for j in range(36,40):lanes.append([s,i,M[j]['movement'],ins[i,j],L[i,j],*[H[i,k] if j==39 else '' for k in 'Gyr']])
 print(s,tot,H)
save('account','seed total_ids hour_ids main_hour_ids warm_hour_ids main_scheduled main_in_hour late_pending late_running carry total_in_hour',account)
save('lanes','seed lane movement inserted crossed left_green left_yellow left_red',lanes)
save('steps','seed step cycle signal lane pending_left vehicles left stopped first_index mixed_head stopped_near_start stopped_downstream_start left_crossings stopped_through_front_10m',allsteps)
summary=[]
for i in [2,3]:
 g=[a for a in allsteps if a[4]==i and a[3]=='G']
 assert len(g)==969*5
 summary.append([i,len(g)/5,*[sum(int(test(a)) for a in g)/5 for test in (lambda a:a[13],lambda a:a[13]==0,lambda a:a[7]==0,lambda a:a[7]==0 and a[5]>0,lambda a:a[10],lambda a:a[11],lambda a:a[12],lambda a:a[13]==0 and a[10] and a[7]>0,lambda a:a[13]==0 and a[7]>0 and a[12],lambda a:a[14],lambda a:a[14] and a[5]>0)]])
save('green','lane green_s crosses zero_cross_s no_left_s no_left_pending_s mixed_s stopped_at_start_s downstream_s mixed_zero_s downstream_left_zero_s through_stopped_10m_s through_stopped_pending_s',summary)
