from common import *
import tempfile
B='Bherawi-Incoming';T='Cherkos-Outgoing';L='Stadium-Outgoing'
def run(*args):
 subprocess.run(['netconvert','--no-turnarounds','--offset.disable-normalization',*args],check=True)
def islocal(x):
 return x.get('id','').startswith(':Legehar_') or x.get('id')=='Legehar' or x.get('from','').startswith(':Legehar_') or x.get('via','').startswith(':Legehar_')
def build(c):
 d=Path(c)
 shutil.copytree('anchor',d)
 if c=='start':
  tree=E.parse(d/'Silence5.rou.xml')
  for v in tree.findall('vehicle'):
   if v.find('route').get('edges').split()[:2]==[B,T]:v.set('departLane','1')
  tree.write(d/'Silence5.rou.xml');return
 with tempfile.TemporaryDirectory(dir='.') as tmp:
  prefix=tmp+'/net.'
  run('-s','anchor/Critical.net.xml','--plain-output-prefix',tmp+'/net','-o',tmp+'/ref.xml')
  for suf in ['con','tll']:
   f=prefix+suf+'.xml';tree=E.parse(f);root=tree.getroot()
   for x in root.findall('connection'):
    if x.get('from')==B and x.get('to')==T:
     if c=='dedicated':
      if x.get('fromLane')=='2':root.remove(x)
     elif c=='outer':x.set('fromLane',str(int(x.get('fromLane'))-1))
    elif c=='dedicated' and x.get('from')==B and x.get('to')==L and suf=='tll':
     x.set('linkIndex',str(int(x.get('linkIndex'))-1))
   if c=='dedicated' and suf=='tll':
    for x in root.find("tlLogic[@id='Legehar']"):
     a=x.get('state');assert a[12]==a[13];x.set('state',a[:13]+a[14:])
   tree.write(f)
  run('-n',prefix+'nod.xml','-e',prefix+'edg.xml','-x',prefix+'con.xml','-t',prefix+'typ.xml','-i',prefix+'tll.xml','-o',tmp+'/new.xml')
  new=E.parse(tmp+'/new.xml').getroot()
  original=E.parse('anchor/Critical.net.xml');root=original.getroot()
  for tag in ['edge','junction','tlLogic','connection']:
   old=[x for x in root.findall(tag) if islocal(x)]
   incoming=[x for x in new.findall(tag) if islocal(x)]
   assert old and incoming
   idx=list(root).index(old[0])
   for x in old:root.remove(x)
   for x in reversed(incoming):root.insert(idx,x)
  E.indent(root);original.write(d/'Critical.net.xml')
  add=E.parse(d/'Bole.add.xml');det=add.getroot()
  for x in list(det):
   if c!='rebuilt' and x.get('lane')==B+'_2' and x.get('nextEdges')==T:det.remove(x)
  add.write(d/'Bole.add.xml')
if __name__=='__main__':
 for c in list(cases)[1:]:build(c)
 save('allocation','case index site approach movement observed scheduled',[[c,*list(x.values())[1:]] for c in cases for x in read('base')])
