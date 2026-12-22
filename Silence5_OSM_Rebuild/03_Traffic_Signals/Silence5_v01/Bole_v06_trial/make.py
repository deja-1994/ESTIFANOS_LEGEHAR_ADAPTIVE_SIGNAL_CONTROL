from pathlib import Path
import shutil,xml.etree.ElementTree as E
p=Path('Critical.net.xml')
for r in [0,1,2]:
 d=Path('Test'+str(r))
 d.mkdir()
 for f in ['Critical.sumocfg','Bole.add.xml','Silence5.rou.xml']:shutil.copy(f,d)
 n=E.parse(p)
 for t in n.findall('tlLogic'):
  if t.get('id')=='St.Joseph':continue
  for i in [9,6,3,0]:
   g,y,a=t[i:i+3]
   assert set(a.get('state'))=={'r'} and a.get('duration')=='3'
   g.set('duration',str(int(g.get('duration'))+3-r))
   if r:a.set('duration',str(r))
   else:t.remove(a)
 n.write(d/p,encoding='utf-8')
