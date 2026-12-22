from common import *
import statistics as st,gzip,sys
def demand(c):
 vs=E.parse(c+'/Silence5.rou.xml').findall('vehicle')
 D={v.get('id'):(float(v.get('depart')),v.find('route').get('edges').split()) for v in vs}
 assert len(vs)==len(D)
 cnt=collections.Counter();paths=collections.Counter()
 for k,(t,r) in D.items():
  assert (0<=t<cases[c]+3600) and ((t<cases[c])==k.startswith('pre'))
  m=moves(r);assert m
  if k.startswith('main'):cnt.update(m);paths[' '.join(r)]+=1
 if c!='free':assert sum(cnt.values())==sum(W)
 assert [cnt[i] for i in range(48)]==[int(a['scheduled']) for a in read('allocation') if a['case']==c][:48]
 return D,paths
def extract(c,s,D):
 d=Path('runs')/c/str(s)/'outputs';dest=Path('evidence')/c/str(s);dest.mkdir(parents=True,exist_ok=True)
 for name in ['statistics.xml','collisions.xml','warnings.log']:shutil.copyfile(d/name,dest/name)
 z=E.parse(d/'summary.xml').getroot();w=cases[c]
 assert len(z)==w+7200
 root=E.Element('checkpoints');root.extend([z[j-1] for j in [w,w+900,w+1800,w+2700,w+3600,w+7200] if j]);E.ElementTree(root).write(dest/'checkpoints.xml')
 T={v.get('id'):v for v in E.parse(d/'tripinfo.xml').findall('tripinfo')}
 assert D.keys()==T.keys()
 with gzip.open(dest/'trips.csv.gz','wt',newline='') as h:
  writer=csv.writer(h);writer.writerow('id depart arrival delay waiting loss exits entries lane'.split())
  for v in E.parse(d/'vehroute.xml').findall('vehicle'):
   k=v.get('id');r=v.find('route');a=T[k]
   edges=r.get('edges').split();times=r.get('exitTimes').split();ix=[j for j,e in enumerate(edges) if not e.startswith(':')]
   assert len(edges)==len(times) and [edges[j] for j in ix]==D[k][1] and all(a.get(j)==v.get(j) for j in ['depart','arrival'])
   writer.writerow([k,*[a.get(j) for j in ['depart','arrival','departDelay','waitingTime','timeLoss']], ' '.join(times[j] for j in ix),' '.join(times[j-1] if j else a.get('depart') for j in ix),a.get('departLane')])
def analyse(c,s,D):
 d=Path('evidence')/c/str(s);w=cases[c];z=E.parse(d/'checkpoints.xml').getroot();end=z[-1];h=z[-2]
 safe=E.parse(d/'statistics.xml').find('safety')
 seen=set();B=[0]*192;before=carry=after=mainlate=unique=ins=arr=0;metrics=[]
 with gzip.open(d/'trips.csv.gz','rt') as f:
  for x in csv.DictReader(f):
   k=x['id'];assert k not in seen;seen.add(k)
   t,r=D[k];a,b,delay,waiting,loss=[float(x[j]) for j in ['depart','arrival','delay','waiting','loss']]
   assert abs(a-t-delay)<.011 and 0<=a<=b
   ins+=a<w+3600;arr+=b<w+3600
   if t>=w:metrics.append([b-a,delay,waiting,loss])
   exits=list(map(float,x['exits'].split()))
   assert len(exits)==len(r) and exits==sorted(exits) and exits[-1]==b and exits[0]>=a
   passed=False
   for u,v,e in zip(r,r[1:],exits):
    if (u,v) not in P:continue
    if e<w:before+=1
    elif e>=w+3600:
     after+=1;mainlate+=t>=w
    else:
     B[4*P[u,v]+int((e-w)//900)]+=1;carry+=t<w;passed=True
   unique+=passed
 assert seen==D.keys() and ins==int(h.get('inserted')) and arr==int(h.get('arrived'))
 assert sum(B)==sum(int(row['scheduled']) for row in read('allocation') if row['case']==c)-mainlate+carry
 assert all(int(end.get(j))==len(D) for j in ['loaded','inserted','arrived'])
 flags=[int(end.get(j)) for j in 'running waiting discarded collisions teleports'.split()]+[int(safe.get(j)) for j in ['emergencyBraking','emergencyStops']]
 ae=[abs(a-b) for a,b in zip(W,B)]
 mae=st.mean(abs(sum(B[i*4:i*4+4])-Y[i]) for i in P.values())
 return [c,s,len(metrics),len(D)-len(metrics),len(D),ins,arr,int(h.get('running')),int(h.get('waiting')),unique,before,carry,mainlate,sum(B),after,sum(B)-sum(W),round(mae,4),round(st.mean(ae),4),sum(ae),*[round(st.mean(a),3) for a in zip(*metrics)],int(end.get('inserted')),int(end.get('arrived')),*flags],B
def audit(extract_new,regenerate=False):
 runs=[];bins=[];comp=[];app=[];paths=[]
 for c in cases:
  D,p=demand(c);paths.extend([[c,n,r] for r,n in p.most_common()]);batch=[];counts=[]
  for s in seeds:
   if extract_new:extract(c,s,D)
   a,b=analyse(c,s,D);batch.append(a);counts.append(b)
  runs.extend(batch);means=list(map(st.mean,zip(*counts)));g=[]
  for j,o in enumerate(O):
   bins.append([c,*[o[k] for k in ['site','approach','movement','interval']],W[j],*[b[j] for b in counts],means[j],round(means[j]-W[j],2)])
  for i in range(12):
   j=i*16;y=sum(W[j:j+16]);x=sum(means[j:j+16]);geh=(2*(x-y)**2/(x+y))**.5;g.append(geh)
   app.append([c,M[4*i]['site'],M[4*i]['approach'],y,round(x,2),round(x-y,2),round(geh,3)])
  comp.append([c,*[round(st.mean(a[i] for a in batch),3) for i in [2,3,9,13,15,11,12,17,16,8]],sum(x<5 for x in g),sum(any(a[-7:]) for a in batch)])
  print(comp[-1],flush=True)
 for f,cols,data in [('results','case seed main pre loaded inserted_cut arrived_cut running_cut pending_cut unique_passing before carry main_late hour after bias movement_MAE cell_MAE abs_error travel_s depart_delay_s waiting_s loss_s inserted_end arrived_end running_end pending_end discarded collisions teleports braking emergency_stops',runs),('intervals','case site approach movement interval observed '+' '.join('s'+str(s) for s in seeds)+' mean residual',bins),('approaches','case site approach observed mean residual GEH',app),('comparison','case main pre unique_passing passages bias carry main_late cell_MAE movement_MAE pending_cut GEH_under5 flagged_runs',comp),('paths','case main_trips edges',paths)]:
  if extract_new or regenerate:save(f,cols,data)
  else:
   with open(f+'.csv') as h:assert list(csv.reader(h))==[cols.split()]+[list(map(str,r)) for r in data]
if __name__=='__main__':audit('--extract' in sys.argv)
