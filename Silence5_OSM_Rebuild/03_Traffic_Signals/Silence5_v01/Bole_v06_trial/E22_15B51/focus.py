from audit import *
out=[];qrows=[];paired=[]
R={(x['case'],x['seed']):x for x in read('results')}
Odata=read('origins');I=read('intervals')
ref,_=demand('anchor')
for c in cases:
 D,_=demand(c)
 if c=='entry':assert D==ref
 assert all((Path(c)/f).read_bytes()==(Path('anchor')/f).read_bytes() for f in ['Bole.add.xml','Critical.net.xml','SJ8_Research.sumocfg'])
 cnt=collections.Counter()
 for k,(t,r) in D.items():
  assert {'E12','-E12','163598660#0','-163598660#1','51001223','-51001223'}.isdisjoint(r)
  if t>=940:
   for j in moves(r):cnt[j,int((t-940)//900)]+=1
 for j in range(36,40):
  for q in range(4):
   x=[v for v in I if v['case']==c][4*j+q]
   if c!='closed':assert cnt[j,q]==W[j*4+q]
   qrows.append([c,M[j]['movement'],x['interval'],x['observed'],cnt[j,q],x['mean'],x['residual']])
 def mean(k,key):return round(st.mean(float(x[key]) for x in Odata if x['case']==c and x['start_edge']==k),3)
 a=next(x for x in read('comparison') if x['case']==c)
 y=next(x for x in read('diagnosis') if x['case']==c and x['approach']==M[39]['approach'] and x['movement']=='Left')
 out.append([c,a['main'],sum(cnt.values()),y['scheduled'],y['mean_hour'],y['late_pending'],y['late_running'],mean('Bherawi-Incoming','pending_cut'),mean('E1','pending_cut'),mean('E1','mean_delay_s'),a['passages'],a['cell_MAE'],a['flagged_runs']])
for s in map(str,seeds):
 row=[s]
 for c in ['anchor','entry']:
  x=next(x for x in Odata if x['case']==c and x['start_edge']=='E1' and x['seed']==s)
  row.extend([x['pending_cut'],x['mean_delay_s'],R[c,s]['hour']])
 paired.append(row)
save('focus','case main scheduled_passages left_scheduled left_hour left_late_pending left_late_running Bherawi_pending E1_pending E1_delay_s passages cell_MAE flags',out)
save('quarters','case movement interval observed requested simulated residual',qrows)
save('E1','seed anchor_pending anchor_delay_s anchor_passages entry_pending entry_delay_s entry_passages',paired)
rows=[]
for c in cases:
 D,_=demand(c)
 for s in seeds:
  with gzip.open(Path('evidence')/c/str(s)/'trips.csv.gz','rt') as f:
   L=[]
   for x in csv.DictReader(f):
    t,r=D[x['id']]
    if r[:2]==['Bherawi-Incoming','Stadium-Outgoing']:
     L.append((t,float(x['depart']),float(x['exits'].split()[0]),x['lane']))
  for n,start in enumerate(range(940,4540,188),1):
   end=min(start+188,4540)
   openN=sum(t<start<=e for t,a,e,l in L)
   req=sum(start<=t<end for t,a,e,l in L)
   ins=sum(start<=a<end for t,a,e,l in L)
   cross=sum(start<=e<end for t,a,e,l in L)
   pending=sum(t<end<=a for t,a,e,l in L)
   running=sum(a<end<=e for t,a,e,l in L)
   assert openN+req-cross==pending+running
   rows.append([c,s,n,end-start,openN,req,ins,cross,pending,running])
save('bherawi_cycles','case seed cycle seconds opening_unserved requested inserted crossed pending_end running_to_line_end',rows)
