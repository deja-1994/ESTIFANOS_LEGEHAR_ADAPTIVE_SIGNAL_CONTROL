from audit import *
keys='SJ_cohort_hour SJ_cohort_end B_left B_total B_link2_s B_both_s SJ_west_hour turn_head_s shared_stop_s exposed_B'
def measure(write=False):
 ids={r['id']:(float(r['depart']),r['route'].split()) for r in read('cohort')}
 assert len(ids)==100
 batch={};rows=[];means=[];paired=[];flows=[]
 ref=demand('second')[0]
 for c in cases:
  D=demand(c)[0]
  assert {k:v for k,v in D.items() if k.startswith('pre')}=={k:v for k,v in ref.items() if k.startswith('pre')}
  assert all(Path(c,f).read_bytes()==Path('second',f).read_bytes() for f in ['Critical.net.xml','SJ8_Research.sumocfg','Bole.add.xml'])
  assert all(ref[k][0]==v[0] and ref[k][1][-1]=='-163598660#1' and D[k][0]==v[0] for k,v in ids.items())
  if c not in ('second','straight'):
   assert all(D[k]==v and v[1][3]=='Legehar-Incoming' for k,v in ids.items())
   assert not any('Stadium-Outgoing' in r and ('E12' in r or '-163598660#1' in r) for t,r in D.values())
  a=[int(r['scheduled']) for r in read('allocation') if r['case']==c]
  east=sum(a[i] for i in [34,39,40,45]);west=a[17]+a[18]
  assert east-west==(100 if c in ['second','straight'] else 0)
  flows.append([c,sum(a),len(D)-2115,a[34],a[39],east,west,west-1242,sum(abs(i-j) for i,j in zip(a,Y))])
  batch[c]=[]
  for s in seeds:
   p=Path('evidence')/c/str(s)
   if write:
    with gzip.open(p/'lane.csv.gz','wt',newline='') as h:
     w=csv.writer(h)
     for _,e in E.iterparse(Path('runs')/c/str(s)/'outputs/fcd.xml'):
      if e.tag!='timestep':continue
      t=int(float(e.get('time')))
      if 940<=t<4540:
       for v in e:
        if v.get('lane')=='1176305611#0_2':w.writerow([t,v.get('id'),v.get('pos'),v.get('speed')])
      e.clear()
   q=collections.defaultdict(list)
   with gzip.open(p/'lane.csv.gz','rt') as h:
    for t,k,x,u in csv.reader(h):q[int(t)].append((float(x),k,float(u)))
   assert q
   head=shared=0;exposed=set()
   for line in q.values():
    line.sort(reverse=True);x,k,u=line[0]
    if k not in ids or c!='second' or x<74.89 or u>=.1:continue
    head+=1;found=False
    for pos,key,speed in line[1:]:
     if speed>=.1 or x-pos>12:break
     x=pos
     if D[key][1][0]=='Bherawi-Incoming':found=True;exposed.add(key)
    shared+=found
   total=left=sj=hit=end=0;link=[];both=[]
   with gzip.open(p/'trips.csv.gz','rt') as h:
    for row in csv.DictReader(h):
     k=row['id'];t,r=D[k];out=list(map(float,row['exits'].split()))
     if 'Legehar-Incoming' in r:
      j=r.index('Legehar-Incoming');passed=940<=out[j]<4540
      sj+=passed
      if k in ids:hit+=passed;end+=1
     if r[0]=='Bherawi-Incoming':
      total+=940<=out[0]<4540
      if r[1]=='Stadium-Outgoing':
       left+=940<=out[0]<4540
       if t>=940:
        en=list(map(float,row['entries'].split()))
        link.append(out[2]-en[2]);both.append(en[3]-en[1])
   assert end==(0 if c in ['second','straight'] else 100)
   v=[hit,end,left,total,st.mean(link),st.mean(both),sj,head,shared,len(exposed)]
   batch[c].append(v);rows.append([c,s,*[round(k,4) for k in v]])
  means.append([c,*[round(st.mean(v),3) for v in zip(*batch[c])]])
  print(means[-1])
  if c!='second':
   for i,key in enumerate(keys.split()):
    dif=[a[i]-b[i] for a,b in zip(batch[c],batch['second'])]
    m=st.mean(dif);w=2.776445*st.stdev(dif)/5**.5
    paired.append([c,key,*[round(k,4) for k in [m,m-w,m+w,*dif]]])
 for name,cols,data in [('schedule','case passages trips Mexico_through B_left Legehar_east SJ_west SJ_west_gap absolute_movement_error',flows),('junction','case '+keys,means),('seeds','case seed '+keys,rows),('paired','case metric mean low95 high95 '+' '.join('s'+str(s) for s in seeds),paired)]:
  if write:save(name,cols,data)
  else:
   with open(name+'.csv') as h:assert list(csv.reader(h))==[cols.split()]+[list(map(str,r)) for r in data]
if __name__=='__main__':measure('--extract' in sys.argv)
