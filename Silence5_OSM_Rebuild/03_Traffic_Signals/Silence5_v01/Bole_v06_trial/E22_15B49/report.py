from audit import *
# A passage may be delayed before the vehicle reaches the measured edge.
# Classify position using the previous edge's exit, which includes the connector.
stage=[];pairs=[];summary=[];side=[];detail=[]
R={(r['case'],int(r['seed'])):r for r in read('results')}
D0,p0=demand('coupled')
for c in cases:
 D,p=demand(c)
 assert D.keys()==D0.keys()
 if c!='side':assert p==p0
 for f in ['Critical.net.xml','Bole.add.xml','SJ8_Research.sumocfg']:
  assert (Path(c)/f).read_bytes()==(Path('coupled')/f).read_bytes()
 for k,(t,r) in D.items():
  t0,r0=D0[k];assert t==t0
  if k.startswith('main'):
   assert moves(r)[0]==moves(r0)[0]
   if c!='side':assert r[0]==r0[0]
  elif c=='side':assert moves(r)==moves(r0)
  elif c!='warm':assert r==r0
 count=collections.Counter()
 for s in seeds:
  metrics=['hour','cell_MAE','movement_MAE','pending_cut','depart_delay_s','travel_s','waiting_s','loss_s']
  pairs.append([c,s,'fit' if s in seeds[:3] else 'check',*[round(float(R[c,s][m])-float(R['coupled',s][m]),4) for m in metrics]])
  roads=collections.Counter()
  with gzip.open(Path('evidence')/c/str(s)/'trips.csv.gz','rt') as f:
   for x in csv.DictReader(f):
    t,r=D[x['id']];a=float(x['depart']);ex=list(map(float,x['exits'].split()))
    for j,(u,v,e) in enumerate(zip(r,r[1:],ex)):
     if u in ('-E12','163598660#0') or v in ('E12','-163598660#1'):
      roads[u,v,'before' if e<940 else 'hour' if e<4540 else 'after']+=1
     if (u,v) not in P:continue
     m=P[u,v]
     if 940<=e<4540:
      count[m,'hour']+=1
      if t<940:count[m,'carry']+=1
     if t>=940:
      count[m,'scheduled']+=1
      if e>=4540:
       status='pending' if a>=4540 else 'upstream' if j and ex[j-1]>=4540 else 'approach_or_connector'
       count[m,status]+=1
       count[m,status,r[0]]+=1
  for u,v in sorted({(u,v) for u,v,_ in roads}):side.append([c,s,u,v,*[roads[u,v,z] for z in ['before','hour','after']]])
 for m in sorted(P.values()):
  cols='scheduled carry pending upstream approach_or_connector hour'.split()
  sch,car,pen,up,local,hour=[count[m,k]/len(seeds) for k in cols]
  assert abs(sch+car-pen-up-local-hour)<.001
  stage.append([c,m,M[m]['site'],M[m]['approach'],M[m]['movement'],Y[m],sch,car,pen,up,local,hour,round(hour-Y[m],2)])
  for stg in cols[2:5]:
   for start in sorted({r[0] for _,r in D.values()}):
    if count[m,stg,start]:detail.append([c,m,stg,start,count[m,stg,start]/len(seeds)])
 for group,subset in [('fit',seeds[:3]),('check',seeds[3:]),('all',seeds)]:
  summary.append([c,group,len(subset),*[round(st.mean(float(R[c,s][m]) for s in subset),4) for m in metrics]])
save('paired','case seed subset '+' '.join('delta_'+m for m in metrics),pairs)
save('subsets','case subset n '+' '.join(metrics),summary)
save('cutoff','case index site approach movement observed scheduled carry pending upstream approach_or_connector hour residual',stage)
save('late_origins','case index stage start_edge mean_passages',detail)
save('branches','case seed incoming outgoing before hour after',side)
