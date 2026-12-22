from run import *
R=Path(sys.argv[1]).resolve()
O=R/'events';O.mkdir(exist_ok=True)
for d in sorted(R.glob('*_*')):
 o=d/'outputs'
 warnings=(o/'b68warnings.log').read_text()
 if not warnings:continue
 root=ET.Element('evidence',run=d.name)
 ET.SubElement(root,'warnings').text=warnings
 for c in ET.parse(o/'b68coll.xml').findall('collision'):
  root.append(c)
  ids=[c.get('collider'),c.get('victim')]
  t=float(c.get('time'))
  for v in ET.parse(o/'b68routes.xml').findall('vehicle'):
   if v.get('id') in ids:root.append(v)
  for v in ET.parse(o/'changes.xml').findall('change'):
   if v.get('id') in ids and abs(float(v.get('time'))-t)<=60:root.append(v)
  for x in ET.parse(d/'St.Stephen.xml').findall('tlsState'):
   if t-60<=float(x.get('time'))<=t:root.append(x)
 ET.indent(root)
 ET.ElementTree(root).write(O/(d.name+'.xml'),encoding='UTF-8',xml_declaration=True)
