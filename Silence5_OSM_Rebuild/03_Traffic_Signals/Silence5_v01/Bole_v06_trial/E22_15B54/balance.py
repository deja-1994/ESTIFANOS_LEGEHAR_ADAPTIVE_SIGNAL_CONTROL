from audit import *
out=[];summary=[];pairs=[];byseed={}
for c,w in cases.items():
 D,_=demand(c);cut=w+3600
 turns={k:P['Stadium-Incoming',r[r.index('Stadium-Incoming')+1]] for k,(t,r) in D.items() if 'Stadium-Incoming' in r}
 sums=collections.Counter()
 for s in seeds:
  d=Path('evidence')/c/str(s)
  cnt=collections.Counter()
  with gzip.open(d/'trips.csv.gz','rt') as f:
   for x in csv.DictReader(f):
    t,r=D[x['id']];a=float(x['depart'])
    for u,v,b,e in zip(r,r[1:],map(float,x['entries'].split()),map(float,x['exits'].split())):
     if (u,v) not in P:continue
     assert a<=b<=e
     j=P[u,v];i=j//4
     if w<=e<cut:cnt[i,'hour']+=1;cnt[j,'movement']+=1
     if t<w:
      if w<=e<cut:cnt[i,'carry']+=1
     else:
      cnt[i,'schedule']+=1
      if e>=cut:cnt[i,'pending' if a>=cut else 'upstream' if b>=cut else 'on_edge']+=1
  sums.update(cnt)
  stop=collections.Counter()
  with gzip.open(d/'lane2.csv.gz','rt') as f:
   for n,x in enumerate(csv.DictReader(f),w):
    assert int(x['step'])==n
    if not x['head'] or float(x['speed'])>=.1 or float(x['distance'])>10:continue
    h=turns[x['head']]
    for j,g,r in [(42,'through','left'),(43,'left','through')]:
     if h==85-j and int(x[g+'_behind']) and x[g+'_signal']=='G' and x[r+'_signal']=='r':stop[g]+=1
   assert n==cut-1
  row=next(x for x in read('results') if x['case']==c and int(x['seed'])==s)
  vals=[cnt[42,'movement'],cnt[43,'movement'],cnt[10,'hour'],stop['through'],stop['left'],*[float(row[k]) for k in ['hour','pending_cut','cell_MAE','movement_MAE','depart_delay_s','travel_s','waiting_s','loss_s']]]
  byseed[c,s]=vals;out.append([c,s,*vals])
 for i in range(12):
  a=M[4*i];y=sum(Y[4*i:4*i+4]);z,b,p,u,l,h=[sums[i,k]/len(seeds) for k in ['schedule','carry','pending','upstream','on_edge','hour']]
  assert abs(z+b-p-u-l-h)<1e-6
  summary.append([c,a['site'],a['approach'],y,z,z-y,b,p,u,l,round(h-z,1),h,round(h-y,1)])
keys='through left stadium_E through_exposure_s left_exposure_s hour pending_cut cell_MAE movement_MAE depart_delay_s travel_s waiting_s loss_s'
save('individual','case seed '+keys,out)
save('balance','case site approach observed scheduled allocation_gap carry late_pending late_upstream late_on_edge net_timing mean_hour residual',summary)
means=[]
for c in cases:
 means.append([c,*[round(st.mean(a),4) for a in zip(*(byseed[c,s] for s in seeds))]])
 if c=='outer':continue
 for j,key in enumerate(keys.split()):
  delta=[byseed[c,s][j]-byseed['outer',s][j] for s in seeds]
  avg=st.mean(delta);half=2.776445105*st.stdev(delta)/len(seeds)**.5
  pairs.append([c,key,*[round(v,5) for v in [*delta,avg,avg-half,avg+half]]])
save('performance','case '+keys,means)
save('paired','case metric '+' '.join('s'+str(s) for s in seeds)+' mean low95 high95',pairs)
