from common import *
for c in ['freeE1','double']:
 shutil.copytree('replace100',c)
 p=Path(c)/'Silence5.rou.xml';z=E.parse(p)
 if c=='double':
  import copy
  pre=[]
  for v in z.getroot():
   if v.get('id').startswith('pre'):
    a=copy.deepcopy(v);a.set('id','preA'+v.get('id'));pre.append(a)
   v.set('depart','%.3f'%(940+float(v.get('depart'))))
  z.getroot()[:]=pre+list(z.getroot())
  s=Path(c)/'SJ8_Research.sumocfg';s.write_text(s.read_text().replace('8140','9080'))
 else:
  for v in z.getroot():
   if v.find('route').get('edges').split()[0]=='E1' and v.get('id').startswith('main'):v.set('departLane','free')
 z.write(p)
save('allocation','case index site approach movement observed scheduled',[[c,*list(a.values())[1:]] for c in cases for a in read('source') if a['case']==('timing' if c=='timing' else 'replace100')])
