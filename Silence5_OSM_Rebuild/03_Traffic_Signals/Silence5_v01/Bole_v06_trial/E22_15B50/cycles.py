from audit import *
B='Bherawi-Incoming';S='Stadium-Outgoing'
labels={15:'Bole_left',10:'Megenagna_through',26:'Joseph_east_through',42:'Legehar_east_through',39:'Bherawi_left',50:'Bherawi_second_left'}
cycles=[];trace=[];paired=[];lanes=[];links=[];summary=[]
ref,_=demand('warm')
def schedule(D):
 return collections.Counter((int((t-940)//900),j) for t,r in D.values() for j in moves(r))
R={(x['case'],int(x['seed'])):x for x in read('results')}
for c in cases:
 D,_=demand(c)
 for f in ['Critical.net.xml','Bole.add.xml','SJ8_Research.sumocfg']:
  assert (Path(c)/f).read_bytes()==(Path('warm')/f).read_bytes()
 assert D.keys()==ref.keys() and schedule(D)==schedule(ref)
 for k,(t,r) in D.items():
  t0,r0=ref[k];assert t==t0 and r[0]==r0[0] and moves(r)[0]==moves(r0)[0]
 assert sum(r[-1]=='E12' and t>=940 for t,r in D.values())==34
 for seed in seeds:
  events=collections.defaultdict(list);pairs=collections.defaultdict(list);bylane=collections.defaultdict(list)
  with gzip.open(Path('evidence')/c/str(seed)/'trips.csv.gz','rt') as f:
   for x in csv.DictReader(f):
    k=x['id'];t,r=D[k];a=float(x['depart'])
    en=list(map(float,x['entries'].split()));ex=list(map(float,x['exits'].split()))
    assert len(en)==len(ex)==len(r) and en[0]==a and all(u<=v for u,v in zip(en,ex)) and all(u<=v for u,v in zip(ex,en[1:]))
    if t>=940 and r[0] in ['E1','678126832',B]:bylane[x['lane']].append(float(x['delay']))
    times={}
    for i,e in enumerate(zip(r,r[1:])):
     j=P.get(e)
     if e==(S,'E12') and r[0]==B:j=50
     if j in labels:
      events[j].append((en[i],ex[i]));times[j]=(en[i],ex[i])
    for u,v in [(15,26),(10,26),(26,42),(39,50)]:
     if u in times and v in times:
      left=times[u][1];enter,leave=times[v]
      assert left<=enter<=leave
      pairs[u,v].append((left,enter,leave))
    if 39 in times:
     trace.append([c,seed,k,t,a,x['lane'],times[39][1],r[2],ex[1],int(940<=times[39][1]<4540),int(50 in times and 940<=ex[1]<4540)])
  for lane,L in sorted(bylane.items()):
   lanes.append([c,seed,lane,len(L),round(st.mean(L),2),sorted(L)[(95*len(L)-1)//100]])
  for j,label in labels.items():
   L=events[j]
   for n,lo in enumerate(range(940,4540,188),1):
    hi=min(lo+188,4540)
    opening=sum(a<lo<=b for a,b in L);closing=sum(a<hi<=b for a,b in L)
    arrivals=sum(lo<=a<hi for a,b in L);releases=sum(lo<=b<hi for a,b in L)
    assert opening+arrivals-releases==closing
    cycles.append([c,seed,n,lo,hi,hi-lo,label,opening,arrivals,releases,closing])
  for u,v in [(15,26),(10,26),(26,42),(39,50)]:
   L=pairs[u,v]
   for n,lo in enumerate(range(940,4540,188),1):
    hi=min(lo+188,4540);A=[(a,b,d) for a,b,d in L if lo<=a<hi]
    links.append([c,seed,n,hi-lo,labels[u],labels[v],len(A),sum(lo<=b<hi for a,b,d in L),sum(lo<=d<hi for a,b,d in L),sum(b<hi for a,b,d in A),round(st.mean(b-a for a,b,d in A),2) if A else ''])
  q=[x for x in trace if x[0]==c and x[1]==seed]
  assert sum(x[3]>=940 for x in q)==604
  rr=R[c,seed];refrow=R['warm',seed]
  paired.append([c,seed,sum(x[3]>=940 and x[7]=='E12' for x in q),sum(x[9] for x in q),sum(x[10] for x in q),*[float(rr[j]) for j in ['hour','cell_MAE','pending_cut']],*[round(float(rr[j])-float(refrow[j]),4) for j in ['hour','cell_MAE','pending_cut']]])
 summary.append([c,*[round(st.mean(row[j] for row in paired if row[0]==c),4) for j in range(2,11)]])
cols='bherawi_to_E12_scheduled bherawi_left_hour second_left_hour passages cell_MAE pending_at_cut delta_passages delta_cell_MAE delta_pending'
save('turns','case seed id requested inserted lane Legehar_exit next_edge Stadium_exit first_in_hour second_in_hour',trace)
save('test','case '+cols,summary)
save('paired','case seed '+cols,paired)
save('cycles','case seed cycle start end seconds movement opening entered discharged closing',cycles)
save('links','case seed cycle seconds upstream downstream released entered_downstream exited_downstream same_cycle_entry mean_transfer_s',links)
save('lanes','case seed departure_lane main_inserted mean_insertion_delay_s p95_s',lanes)
