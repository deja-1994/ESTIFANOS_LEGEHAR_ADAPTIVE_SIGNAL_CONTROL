from audit import *
length={l.get('id'):float(l.get('length')) for l in N.findall('edge/lane')}
plan={t.get('id'):''.join([]) for t in N.findall('tlLogic')}
for t in N.findall('tlLogic'):plan[t.get('id')]=[p.get('state') for p in t for _ in range(int(p.get('duration')))]
links={}
for a in N.findall('connection'):
 u,v=a.get('from'),a.get('to')
 if u not in ['Bole-Incoming.57','Megenagna-Incoming','St.Stephen-incoming'] or not a.get('tl'):continue
 lane=u+'_'+a.get('fromLane');assert lane not in links
 links[lane]=(v+'_'+a.get('toLane'),v,plan[a.get('tl')],int(a.get('linkIndex')))
focus=sorted(links)+[e+'_'+str(i) for e in ('E1','678126832') for i in range(4)]
def compress(s,D):
 path=Path('runs/replace100')/str(s)/'outputs/fcd.xml'
 dest=Path('evidence/replace100')/str(s);dest.mkdir(parents=True,exist_ok=True)
 with gzip.open(dest/'samples.csv.gz','wt',newline='') as f:
  w=csv.writer(f);w.writerow('time lane count stopped tail lead_stop receiving_stop'.split())
  for _,step in E.iterparse(path):
   if step.tag!='timestep':continue
   t=int(float(step.get('time')))
   if t>=4540:break
   if t>=940:
    rows=collections.defaultdict(list)
    for a in step:
     rows[a.get('lane')].append((float(a.get('pos')),float(a.get('speed'))<.1,a.get('id')))
    for l in focus:
     q=rows[l];stops=sum(b for x,b,k in q);tail=any(x<=12 and b for x,b,k in q)
     hold=recv=False
     if l in links:
      other,v,_,_=links[l]
      recv=any(x<=12 and b for x,b,k in rows[other])
      if q:
       x,b,k=max(q);r=D[k][1];u=l.rsplit('_',1)[0]
       hold=b and x>=length[l]-10 and r[r.index(u)+1]==v
     w.writerow([t,l,len(q),stops,int(tail),int(hold),int(recv)])
   step.clear()
def lanes(write=False):
 D=demand('replace100')[0];allrows=[];mean=[];by=collections.defaultdict(list)
 for s in seeds:
  if write:compress(s,D)
  buf=collections.defaultdict(list)
  with gzip.open(Path('evidence/replace100')/str(s)/'samples.csv.gz','rt') as f:
   for a in csv.DictReader(f):
    t=int(a['time']);l=a['lane'];green=False
    if l in links:
     _,_,ph,i=links[l];green=ph[t%188][i]=='G'
    n,b,tail,h,recv=[int(a[k]) for k in ['count','stopped','tail','lead_stop','receiving_stop']]
    buf[l].append([n,b,tail,green,green and n>0,green and h,green and recv,green and h and recv])
  for l in focus:
   assert len(buf[l])==3600
   v=[sum(x)/(3600 if i<2 else 1) for i,x in enumerate(zip(*buf[l]))]
   by[l].append(v);allrows.append([s,l,*[round(b,4) for b in v]])
 for l in focus:mean.append([l,length[l],links[l][0] if l in links else '',*[round(st.mean(x),4) for x in zip(*by[l])]])
 keys='mean_vehicles mean_stopped stopped_near_entry_s green_s occupied_green_s stopped_head_green_s receiving_stop_green_s overlap_s'
 for name,cols,data in [('lanes','lane length_m receiving_lane '+keys,mean),('lane_seeds','seed lane '+keys,allrows)]:
  if write:save(name,cols,data)
  else:
   with open(name+'.csv') as f:assert list(csv.reader(f))==[cols.split()]+[list(map(str,r)) for r in data]
if __name__=='__main__':lanes('--extract' in sys.argv)
