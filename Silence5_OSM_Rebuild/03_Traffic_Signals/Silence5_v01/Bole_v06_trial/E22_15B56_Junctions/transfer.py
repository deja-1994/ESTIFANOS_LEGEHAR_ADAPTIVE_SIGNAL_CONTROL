from common import *
n=E.parse('live/authoritative.net.xml')
g={(x.get('from'),x.get('to')) for x in n.findall('connection')}
assert set(P)<=g
for c in ['outer','right60']:
 d=Path('live')/c
 shutil.copytree(c,d)
 shutil.copyfile('live/authoritative.net.xml',d/'Critical.net.xml')
 for name in ['SJ8_Research.sumocfg','Inspect.netecfg']:
  t=E.parse(d/name);i=t.find('input');i.remove(i.find('additional-files'));t.write(d/name)
 (d/'Bole.add.xml').unlink()
 t=E.parse(d/'Silence5.rou.xml')
 for v in t.findall('vehicle'):
  r=v.find('route');a=r.get('edges').split()
  b=[a[0],'Bole-Incoming',*a[1:]] if a[0]=='E1' else a
  assert all(p in g for p in zip(b,b[1:])) and moves(a)==[P[p] for p in zip(b,b[1:]) if p in P]
  r.set('edges',' '.join(b))
 t.write(d/'Silence5.rou.xml')
