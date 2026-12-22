from audit import *
def check(write=False):
 rows=[];av=[];pairs=[];base={};ref=demand('right60')[0]
 for c in cases:
  D=demand(c)[0]
  assert all(D[k]==v for k,v in ref.items() if v[1][0]=='Bherawi-Incoming')
  for file in ['Critical.net.xml','Bole.add.xml','SJ8_Research.sumocfg']:
   assert (Path(c)/file).read_bytes()==(Path('right60')/file).read_bytes()
  sub=[]
  for s in seeds:
   dest=Path('evidence')/c/str(s)
   if write:
    with gzip.open(dest/'lane.csv.gz','wt',newline='') as f:
     w=csv.writer(f)
     for _,e in E.iterparse(Path('runs')/c/str(s)/'outputs/fcd.xml'):
      if e.tag!='timestep':continue
      t=int(float(e.get('time')))
      if 940<=t<4540:
       for v in e:
        if v.get('lane')=='Stadium-Outgoing_2':w.writerow([t,v.get('id'),v.get('pos'),v.get('speed')])
      e.clear()
   q=collections.defaultdict(list)
   with gzip.open(dest/'lane.csv.gz','rt') as f:
    for t,k,x,u in csv.reader(f):q[int(t)].append((float(x),k,float(u)))
   head=shared=green=direct=0;ids=set()
   for t,line in q.items():
    line.sort(reverse=True);x,k,u=line[0]
    if D[k][1][-1]!='E12' or x<85.47 or u>=.1:continue
    head+=1;found=False
    for j,(pos,key,speed) in enumerate(line[1:],1):
     if speed>=.1 or x-pos>12:break
     x=pos
     if D[key][1][0]=='Bherawi-Incoming':
      found=True;ids.add(key);direct+=j==1
    shared+=found;green+=134<=t%188<185
   left=total=pending=carry=late=turn=0;request=[];link=[]
   with gzip.open(dest/'trips.csv.gz','rt') as f:
    for a in csv.DictReader(f):
     k=a['id'];t,r=D[k];out=list(map(float,a['exits'].split()));enter=list(map(float,a['entries'].split()))
     if r[-2:]==['Stadium-Outgoing','E12']:turn+=940<=out[-2]<4540
     if r[0]!='Bherawi-Incoming':continue
     pending+=float(a['depart'])>=4540
     total+=940<=out[0]<4540
     if r[1]!='Stadium-Outgoing':continue
     left+=940<=out[0]<4540
     carry+=t<940<=out[0]<4540
     if t>=940:
      late+=out[0]>=4540
      request.append(out[0]-t);link.append(out[1]-enter[1])
   assert len(request)==620 and left==620+carry-late
   sub.append([turn,left,total,carry,late,pending,st.mean(request),st.mean(link),head,green,shared,direct,len(ids)])
   rows.append([c,s,*[round(x,4) for x in sub[-1]]])
  av.append([c,*[round(st.mean(x),3) for x in zip(*sub)]])
  print(av[-1])
  if c=='right60':base=sub
  else:
   for i,key in enumerate(keys.split()):
    v=[x[i]-y[i] for x,y in zip(sub,base)];m=st.mean(v);h=2.776445*st.stdev(v)/5**.5
    pairs.append([c,key,*[round(x,4) for x in [m,m-h,m+h,*v]]])
 for name,cols,data in [('bherawi','case '+keys,av),('per_seed','case seed '+keys,rows),('paired','case metric mean low95 high95 '+' '.join('s'+str(s) for s in seeds),pairs)]:
  if write:save(name,cols,data)
  else:
   with open(name+'.csv') as h:assert list(csv.reader(h))==[cols.split()]+[list(map(str,r)) for r in data]
keys='E12_left B_left B_total carry_left late_left pending_B request_to_cross_s link_s head_stop_s during_green_s shared_queue_s direct_follower_s B_ids_exposed'
if __name__=='__main__':check('--extract' in sys.argv)
