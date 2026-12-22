from audit import *
def report(write=False):
 rows=[];av=[];obs=[];keep={r['id'] for r in read('cohort')};pairs=read('pairs')
 old={p['replaced'] for p in pairs};ref=demand('joseph')[0]
 assert len(keep)==len(old)==len(pairs)==100 and keep=={p['kept'] for p in pairs} and not old&keep
 edge='Legehar-Incoming'
 for p in pairs:
  for k in [p['replaced'],p['kept']]:
   r=ref[k][1];assert r[r.index(edge):]==p['shared_suffix'].split()
 for b in range(4):
  u=sum(W[4*i+b] for i in [34,39,40,45]);v=sum(W[4*i+b] for i in [17,18])
  obs.append([O[b]['interval'],u,v,u-v])
 for c in cases:
  D=demand(c)[0];temp=[]
  assert all(Path(c,f).read_bytes()==Path('joseph',f).read_bytes() for f in ['Critical.net.xml','SJ8_Research.sumocfg','Bole.add.xml'])
  assert {k:v for k,v in D.items() if k.startswith('pre')}=={k:v for k,v in ref.items() if k.startswith('pre')}
  if c!='second':
   assert all(D[k]==ref[k] for k in keep)
   assert all(('Stadium-Outgoing' in r)==(edge in r) for t,r in D.values())
  if c not in ['second','joseph']:
   assert old.isdisjoint(D)
   if c=='replace100':assert set(ref)-D.keys()==old
  a=[int(x['scheduled']) for x in read('allocation') if x['case']==c]
  west=a[17]+a[18];east=sum(a[i] for i in [34,39,40,45])
  assert west==dict(second=1414,joseph=1514,replace100=1414,target1242=1242,proportional=1242)[c]
  assert east-west==(100 if c=='second' else 0)
  for s in seeds:
   U=V=local=start=end=turn=cohort=total=B=Mx=carry=late=0
   with gzip.open(Path('evidence')/c/str(s)/'trips.csv.gz','rt') as h:
    for row in csv.DictReader(h):
     k=row['id'];t,r=D[k]
     if edge in r and 'Stadium-Outgoing' not in r:local+=1
     if 'Stadium-Outgoing' not in r:continue
     x=list(map(float,row['exits'].split()));j=r.index('Stadium-Outgoing')
     assert j>0
     u=x[j-1];hit=940<=u<4540;U+=hit
     B+=hit and r[j-1]=='Bherawi-Incoming';Mx+=hit and r[j-1]=='Mexico-Incoming'
     if edge in r:
      v=x[r.index(edge)];passed=940<=v<4540;V+=passed
      carry+=passed and t<940;late+=t>=940 and v>=4540
      if k in keep:cohort+=passed;total+=1
     else:
      assert c=='second' and k in keep
      v=x[-2];turn+=940<=v<4540
     start+=u<940<=v;end+=u<4540<=v
   assert local==0 and U+start==V+turn+end and V==west+carry-late
   assert total==(0 if c=='second' else 100)
   temp.append([U,V,V-1242,carry,late,turn,start,end,cohort,total,B,Mx])
   rows.append([c,s,*temp[-1]])
  av.append([c,east,west,a[17],a[18],a[39],a[34],*[round(st.mean(v),3) for v in zip(*temp)]])
 keys='Legehar_hour SJ_hour SJ_error carry late side_exit stock_start stock_end kept_hour kept_end B_left_hour Mexico_hour'
 for name,cols,data in [('balance','case Legehar_scheduled SJ_scheduled right through B_scheduled Mexico_scheduled '+keys,av),('by_seed','case seed '+keys,rows),('survey','interval Legehar_Feb05 SJ_Feb04 difference',obs)]:
  if write:save(name,cols,data)
  else:
   with open(name+'.csv') as h:assert list(csv.reader(h))==[cols.split()]+[list(map(str,r)) for r in data]
if __name__=='__main__':report('--extract' in sys.argv)
