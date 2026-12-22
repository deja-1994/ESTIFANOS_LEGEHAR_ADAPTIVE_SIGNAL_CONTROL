from audit import *
def stages(write=False):
 ref=demand('replace100')[0];rows=[];pairs=[];stats={}
 for c,w in cases.items():
  D=demand(c)[0]
  assert Path(c,'Critical.net.xml').read_bytes()==Path('model/Critical.net.xml').read_bytes()
  if c!='timing':
   assert {k:(round(t-w,3),r) for k,(t,r) in D.items() if t>=w}=={k:(round(t-940,3),r) for k,(t,r) in ref.items() if t>=940}
  g=collections.defaultdict(list);batch=[]
  for s in seeds:
   with gzip.open(Path('evidence')/c/str(s)/'trips.csv.gz','rt') as h:
    for a in csv.DictReader(h):
     k=a['id'];t,r=D[k]
     if t<w or r[0] not in ['E1','678126832']:continue
     depart=float(a['depart']);prev=depart
     for u,v,x in zip(r,r[1:],map(float,a['exits'].split())):
      if (u,v) not in P:continue
      j=P[u,v];g[r[0],M[j]['site'],M[j]['approach'],M[j]['movement']].append([x-prev,x>=w+3600,depart>=w+3600]);prev=x
   a=next(a for a in read('results') if a['case']==c and int(a['seed'])==s)
   batch.append([float(a[k]) for k in keys.split()])
  stats[c]=batch
  if c!='replace100':
   for i,key in enumerate(keys.split()):
    diff=[v[i]-b[i] for v,b in zip(batch,stats['replace100'])]
    m=st.mean(diff);h=2.776445*st.stdev(diff)/5**.5
    pairs.append([c,key,*[round(x,3) for x in [m,m-h,m+h,*diff]]])
  for k,v in sorted(g.items()):
   elapsed,late,pending=zip(*v)
   rows.append([c,*k,len(v)/5,round(st.mean(elapsed),2),sum(late)/5,sum(pending)/5,(sum(late)-sum(pending))/5])
 for name,cols,data in [('stages','case origin site approach movement scheduled elapsed_s late pending inserted_late',rows),('paired','case metric mean low95 high95 '+' '.join('s'+str(s) for s in seeds),pairs)]:
  if write:save(name,cols,data)
  else:
   with open(name+'.csv') as h:assert list(csv.reader(h))==[cols.split()]+[list(map(str,r)) for r in data]
keys='hour carry main_late pending_cut cell_MAE movement_MAE depart_delay_s travel_s waiting_s loss_s'
if __name__=='__main__':stages('--extract' in sys.argv)
