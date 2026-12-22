from audit import *
from collections import Counter,defaultdict
B='Bherawi-Incoming';S='Stadium-Outgoing'
rows=[];lane_rows=[];pairs=[];means=[]
for c in cases:
 D,_=demand(c)
 net=E.parse(c+'/Critical.net.xml')
 plan=net.find("tlLogic[@id='Legehar']")
 sig={int(x.get('fromLane')):int(x.get('linkIndex')) for x in net.findall('connection') if x.get('from')==B and x.get('to')==S}
 states={i:''.join(p.get('state')[idx]*int(p.get('duration')) for p in plan) for i,idx in sig.items()}
 assert states[2]==states[3] and states[2].count('G')==51
 turn={k:P[r[0],r[1]] for k,(t,r) in D.items() if r[0]==B}
 for s in seeds:
  dest=Path('evidence')/c/str(s)
  cross=defaultdict(list);pending=Counter();tot=Counter();lanes=Counter();insert=Counter()
  with gzip.open(dest/'trips.csv.gz','rt') as f:
   for row in csv.DictReader(f):
    k=row['id']
    if k not in turn:continue
    a=float(row['depart']);e=float(row['exits'].split()[0]);m=turn[k]
    if D[k][0]>=940 and a>=4540:pending[m]+=1
    if 940<=a<4540:insert[int(row['lane'][-1]),m]+=1
    if 940<=e<4540:cross[int(e)].append(k);tot[m]+=1
  if '--extract' in sys.argv:
   raw=Path('runs')/c/str(s)/'outputs/fcd.xml'
   with gzip.open(dest/'heads.csv.gz','wt',newline='') as f:
    w=csv.writer(f);w.writerow(['step','lane','head','pos','speed','left_present','discharged'])
    for _,el in E.iterparse(raw):
     if el.tag!='timestep':continue
     t=int(float(el.get('time')))+1
     if 940<=t<4540:
      A=defaultdict(list);pos={}
      for x in el:
       edge,idx=x.get('lane').rsplit('_',1)
       if edge!=B:continue
       k=x.get('id');i=int(idx);pos[k]=i;A[i].append((float(x.get('pos')),float(x.get('speed')),k))
      for i in range(4):
       a=A[i];p,v,h=max(a) if a else (0,0,'')
       w.writerow([t,i,h,p,v,sum(turn[k]==39 for _,_,k in a),' '.join(k for k in cross[t] if pos[k]==i)])
     el.clear()
  stopped=0;mix=0;actual=Counter()
  with gzip.open(dest/'heads.csv.gz','rt') as f:
   for x in csv.DictReader(f):
    i=int(x['lane']);t=int(x['step']);h=x['head']
    for k in x['discharged'].split():
     lanes[i,turn[k]]+=1;actual[t,k]+=1
     if turn[k]==39:assert states[i][t%188]!='r'
    if i==2 and states[i][t%188]=='G' and turn.get(h)==38 and int(x['left_present']):
     mix+=1;stopped+=float(x['pos'])>=81.5 and float(x['speed'])<0.1
  assert actual==Counter((t,k) for t in cross for k in cross[t])
  for i in range(4):
   for j in range(36,40):lane_rows.append([c,s,i,M[j]['movement'],insert[i,j],lanes[i,j]])
  R=next(x for x in read('results') if x['case']==c and int(x['seed'])==s)
  vals=[float(R[k]) for k in 'hour cell_MAE movement_MAE pending_cut depart_delay_s travel_s waiting_s loss_s collisions teleports'.split()]
  rows.append([c,s,*[tot[j] for j in range(36,40)],sum(tot.values()),sum(abs(tot[j]-Y[j]) for j in range(36,40)),pending[39],sum(pending.values()),lanes[2,39],lanes[3,39],mix,stopped,*vals])
 print(c,flush=True)
cols='uturn right through left approach sum_abs_error pending_left pending_B left_lane2 left_lane3 mixed_s stopped_s passages cell_MAE movement_MAE pending_all depart_delay travel waiting loss collisions teleports'
for c in cases:
 subset=[r for r in rows if r[0]==c]
 means.append([c,*[round(st.mean(v),3) for v in list(zip(*subset))[2:]]])
 if c=='anchor':continue
 ref='anchor' if c in ['start','rebuilt'] else 'rebuilt'
 for r in subset:
  base=next(x for x in rows if x[:2]==[ref,r[1]])
  pairs.append([c,ref,r[1],*[round(a-b,4) for a,b in zip(r[2:],base[2:])]])
save('performance','case '+cols,means)
save('individual','case seed '+cols,rows)
save('paired','case reference seed '+' '.join('delta_'+x for x in cols.split()),pairs)
save('lanes','case seed lane movement inserted crossed',lane_rows)
