from audit import *
import time
jobs=[(c,s) for c in allcases+['live/outer','live/right60','live/permissions'] for s in seeds if c not in ('outer','balanced') or '--all' in sys.argv]
ds={c:demand(c)[0] for c in cases}
while jobs:
 for c,s in jobs[:]:
  u=Path('runs')/c/str(s)/'outputs'
  if not ((u/'summary.xml').exists() and '</summary>' in (u/'summary.xml').read_text()[-80:] and (u/'statistics.xml').exists() and '</statistics>' in (u/'statistics.xml').read_text() and (u/'vehroute.xml').exists() and '</routes>' in (u/'vehroute.xml').read_text()[-100:]):continue
  if c in cases:extract(c,s,ds[c])
  else:
   d=Path('evidence')/c/str(s);d.mkdir(exist_ok=True,parents=True)
   for f in ['statistics.xml','warnings.log','collisions.xml']:shutil.copyfile(u/f,d/f)
   z=E.parse(u/'summary.xml').getroot();assert len(z)==8140
   root=E.Element('checkpoints');root.extend([z[j-1] for j in [940,1840,2740,3640,4540,8140]])
   E.ElementTree(root).write(d/'checkpoints.xml')
   if c.startswith('live'):
    with gzip.open(d/'events.csv.gz','wt',newline='') as h:
     w=csv.writer(h);w.writerow(['id','depart','arrival','passages'])
     D={v.get('id'):v.find('route').get('edges').split() for v in E.parse(c+'/Silence5.rou.xml').findall('vehicle')}
     for v in E.parse(u/'vehroute.xml').findall('vehicle'):
      r=v.find('route');edges=r.get('edges').split();times=r.get('exitTimes').split()
      ix=[j for j,e in enumerate(edges) if not e.startswith(':')]
      a=[edges[j] for j in ix];assert a==D.pop(v.get('id'))
      w.writerow([v.get('id'),v.get('depart'),v.get('arrival','-1'),' '.join(str(P[p])+'@'+times[ix[j]] for j,p in enumerate(zip(a,a[1:])) if p in P and ix[j]<len(times) and float(times[ix[j]])>=0)])
  jobs.remove((c,s));print(len(jobs),c,s,flush=True)
 time.sleep(.5)
