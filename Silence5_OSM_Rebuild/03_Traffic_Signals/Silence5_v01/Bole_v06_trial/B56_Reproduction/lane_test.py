from common import *
d=Path('live/permissions')
shutil.copytree('live/outer',d)
n=E.parse(d/'Critical.net.xml')
rows=[]
for l in N.findall('edge/lane'):
 if not l.get('changeRight'):continue
 h=n.find("edge/lane[@id='%s']"%l.get('id'))
 assert l.get('id').startswith(':') and all(h.get(k)==v for k,v in l.attrib.items() if not k.startswith('change'))
 for k in ('changeRight','changeLeft'):
  if l.get(k):
   assert h.get(k)==None
   h.set(k,l.get(k));rows.append([l.get('id'),k,l.get(k)])
assert len(rows)==35
save('permissions','internal_lane attribute allowed',rows)
n.write(d/'Critical.net.xml')
