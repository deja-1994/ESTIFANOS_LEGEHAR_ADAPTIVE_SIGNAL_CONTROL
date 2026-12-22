from common import *
import tempfile
B='Stadium-Incoming'
def run(*args):
 subprocess.run(['netconvert','--no-turnarounds','--offset.disable-normalization',*args],check=True)
def islocal(x):
 return x.get('id','').startswith(':Legehar_') or x.get('id')=='Legehar' or x.get('from','').startswith(':Legehar_') or x.get('via','').startswith(':Legehar_')
def build(c):
 d=Path(c)
 shutil.copytree('outer',d)
 cut=2 if c=='left_only' else 3
 T='Mexico-Outgoing' if cut==2 else 'Cherkos-Outgoing'
 with tempfile.TemporaryDirectory(dir='.') as tmp:
  prefix=tmp+'/net.'
  run('-s','outer/Critical.net.xml','--plain-output-prefix',tmp+'/net','-o',tmp+'/ref.xml')
  for suf in ['con','tll']:
   f=prefix+suf+'.xml';tree=E.parse(f);root=tree.getroot()
   for x in root.findall('connection'):
    if x.get('from')==B and x.get('to')==T and x.get('fromLane')=='2':root.remove(x)
    elif x.get('tl')=='Legehar' and int(x.get('linkIndex'))>cut:
     x.set('linkIndex',str(int(x.get('linkIndex'))-1))
   if suf=='tll':
    for x in root.find("tlLogic[@id='Legehar']"):
     a=x.get('state');x.set('state',a[:cut]+a[cut+1:])
   tree.write(f)
  run('-n',prefix+'nod.xml','-e',prefix+'edg.xml','-x',prefix+'con.xml','-t',prefix+'typ.xml','-i',prefix+'tll.xml','-o',tmp+'/new.xml')
  new=E.parse(tmp+'/new.xml').getroot()
  original=E.parse('outer/Critical.net.xml');root=original.getroot()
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
   if x.get('lane')==B+'_2' and x.get('nextEdges')==T:det.remove(x)
  add.write(d/'Bole.add.xml')
if __name__=='__main__':
 for c in list(cases)[1:]:build(c)
 save('allocation','case index site approach movement observed scheduled',[[c,*list(x.values())[1:]] for c in cases for x in read('base')])
