from audit import *
out=[];orig=[];distribution=[]
for c,w in cases.items():
 D,paths=demand(c);cnt=collections.Counter();g=collections.Counter()
 for k,(t,r) in D.items():
  if t>=w:
   m=moves(r);g[len(m)]+=1
   for j in m:cnt[j,'schedule']+=1
 for n,v in sorted(g.items()):distribution.append([c,n,v,v*n])
 for s in seeds:
  with gzip.open(Path('evidence')/c/str(s)/'trips.csv.gz','rt') as f:
   starts=collections.defaultdict(list)
   for x in csv.DictReader(f):
    t,r=D[x['id']];a=float(x['depart'])
    if t>=w:starts[r[0]].append([a>=w+3600,float(x['delay'])])
    for u,v,e in zip(r,r[1:],map(float,x['exits'].split())):
     if (u,v) not in P:continue
     j=P[u,v]
     if w<=e<w+3600 and t<w:cnt[j,'carry']+=1
     if e>=w+3600 and t>=w:cnt[j,'pending' if a>=w+3600 else 'running']+=1
  for k,L in sorted(starts.items()):orig.append([c,s,k,len(L),sum(x[0] for x in L),round(st.mean(x[1] for x in L),2)])
 for j,m in enumerate(M):
  a=cnt[j,'schedule'];b,d,e=[cnt[j,k]/len(seeds) for k in ['carry','pending','running']]
  y=round(a+b-d-e,2)
  out.append([c,m['site'],m['approach'],m['movement'],Y[j],a,a-Y[j],b,d,e,y,round(y-Y[j],2)])
save('diagnosis','case site approach movement observed scheduled allocation_gap carry late_pending late_running mean_hour residual',out)
save('origins','case seed start_edge main pending_cut mean_delay_s',orig)
save('multiplicity','case passages_per_trip main_trips scheduled_passages',distribution)
