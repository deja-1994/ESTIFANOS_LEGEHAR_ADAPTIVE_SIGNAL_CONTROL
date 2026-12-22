from audit import *
def report(write=False):
 ref,p0=demand('replace100');keep={x['id'] for x in read('cohort')}
 assert len(keep)==100
 rows=[];pairs=[];detail=[];by={}
 for c in cases:
  D,p=demand(c);batch=[]
  assert c=='joint' or p==p0
  if c=='metered':
   tally=lambda data: collections.Counter((r[0],int((t-940)//450)) for t,r in data.values() if t>=940)
   assert tally(D)==tally(ref)
  assert all(Path(c,f).read_bytes()==Path('replace100',f).read_bytes() for f in ['Critical.net.xml','SJ8_Research.sumocfg','Bole.add.xml'])
  assert all(D[k]==ref[k] for k in keep)
  assert {k:v for k,v in D.items() if k.startswith('pre')}=={k:v for k,v in ref.items() if k.startswith('pre')}
  assert all(('Stadium-Outgoing' in r)==('Legehar-Incoming' in r) for t,r in D.values())
  for s in seeds:
   U=V=start=end=cohort=total=B=Mx=0
   with gzip.open(Path('evidence')/c/str(s)/'trips.csv.gz','rt') as h:
    for row in csv.DictReader(h):
     k=row['id'];t,r=D[k]
     if 'Stadium-Outgoing' not in r:continue
     x=list(map(float,row['exits'].split()));j=r.index('Stadium-Outgoing')
     assert j>0
     u=x[j-1];v=x[r.index('Legehar-Incoming')]
     hit=940<=u<4540;U+=hit;V+=940<=v<4540
     B+=hit and r[j-1]=='Bherawi-Incoming';Mx+=hit and r[j-1]=='Mexico-Incoming'
     if k in keep:cohort+=940<=v<4540;total+=1
     start+=u<940<=v;end+=u<4540<=v
   assert total==100 and U+start==V+end
   run=next(a for a in read('results') if a['case']==c and int(a['seed'])==s)
   v=[U,V,start,end,cohort,total,B,Mx]+[float(run[k]) for k in 'hour cell_MAE movement_MAE pending_cut depart_delay_s travel_s waiting_s loss_s'.split()]
   batch.append(v)
  by[c]=batch
  rows.append([c,*[round(st.mean(v),4) for v in zip(*batch)]])
  for q in range(4):
   cells=[h for h in read('intervals') if h['case']==c][q::4]
   y=sum(int(h['observed']) for h in cells)
   a=sum(float(h['mean']) for h in cells)
   detail.append([c,cells[0]['interval'],y,round(a,2),round(a-y,2)])
  if c!='replace100':
   for j,key in enumerate(keys.split()):
    diff=[a[j]-b[j] for a,b in zip(batch,by['replace100'])]
    m=st.mean(diff);h=2.776445*st.stdev(diff)/5**.5
    pairs.append([c,key,*[round(x,4) for x in [m,m-h,m+h,*diff]]])
 for name,cols,data in [('balance','case '+keys,rows),('quarters','case interval observed mean residual',detail),('paired','case metric mean low95 high95 '+' '.join('s'+str(s) for s in seeds),pairs)]:
  if write:save(name,cols,data)
  else:
   with open(name+'.csv') as h:assert list(csv.reader(h))==[cols.split()]+[list(map(str,r)) for r in data]
keys='Legehar_east SJ_west stock_start stock_end kept_hour kept_end B_left Mexico_through hour cell_MAE movement_MAE pending_cut depart_delay_s travel_s waiting_s loss_s'
if __name__=='__main__':report('--extract' in sys.argv)
