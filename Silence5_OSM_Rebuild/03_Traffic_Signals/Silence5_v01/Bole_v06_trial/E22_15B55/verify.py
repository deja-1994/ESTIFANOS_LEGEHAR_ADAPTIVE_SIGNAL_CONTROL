from audit import *
import hashlib
for row in read('manifest'):
 p=Path(row['path'])
 assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],p
audit(False)
ref=demand('outer')[0]
for c in cases:
 D,_=demand(c)
 for f in ['Critical.net.xml','SJ8_Research.sumocfg','Bole.add.xml']:
  assert (Path(c)/f).read_bytes()==(Path('outer')/f).read_bytes()
 assert {k:v for k,v in D.items() if v[0]<940}=={k:v for k,v in ref.items() if v[0]<940}
 n=collections.Counter(' '.join(r) for t,r in D.values() if t>=940)
 assert n==collections.Counter({x['edges']:int(x['count']) for x in read('catalogue') if x['case']==c and int(x['count'])})
 a=next(x for x in read('static') if x['case']==c)
 err=sum(abs(int(x['scheduled'])-int(x['observed'])) for x in read('allocation') if x['case']==c)
 assert int(a['main'])==sum(n.values()) and int(a['abs_error'])==err
 assert int(a['entry'])==sum(v for r,v in n.items() if r.startswith('-E12 '))
 assert int(a['exit'])==sum(v for r,v in n.items() if r.endswith(' E12'))
print('B55 saved evidence verified. No simulation launched.')
