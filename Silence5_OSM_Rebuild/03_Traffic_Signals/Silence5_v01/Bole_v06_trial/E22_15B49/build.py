from common import *
def build(case):
 d=Path(case)
 if d.exists():raise FileExistsError(d)
 shutil.copytree('coupled',d,ignore=shutil.ignore_patterns('outputs'))
 (d/'outputs').mkdir();(d/'outputs/README.txt').write_text('GUI output directory')
 tree=E.parse('coupled/Silence5.rou.xml');vehicles=tree.findall('vehicle')
 if case=='warm':
  # Entire hour systematically sampled in order, then randomized over warm-up slots.
  main=[v for v in vehicles if v.get('id').startswith('main')]
  pre=[v for v in vehicles if v.get('id').startswith('pre')]
  sample=[main[int((i+.5)*len(main)/len(pre))].find('route').get('edges') for i in range(len(pre))]
  random.Random(4901).shuffle(sample)
  for v,r in zip(pre,sample):v.find('route').set('edges',r)
 if case in ['timed','joint']:
  from timing import adjust
  adjust(vehicles)
 n=0
 for v in vehicles:
  route=v.find('route');r=route.get('edges').split();old=moves(r)
  if case=='side':
   if r[0]=='-E12':r[:1]=['163598660#0','1176305612#2']
   if r[-1]=='E12':r[-1:]=['1176305611#0','-163598660#1']
   route.set('edges',' '.join(r))
  if case in ['lanes','joint'] and r[0]=='Bherawi-Incoming':
   lane={36:3,37:0,38:1,39:2+n%2}[old[0]]
   if old[0]==39:n+=1
   assert any(x.get('from')==r[0] and x.get('to')==r[1] and int(x.get('fromLane'))==lane for x in N.findall('connection'))
   v.set('departLane',str(lane))
  assert moves(r)==old
 tree.write(d/'Silence5.rou.xml')
if __name__=='__main__':
 import sys
 for case in sys.argv[1:] or list(cases)[1:]:build(case)
 save('allocation','case index site approach movement observed scheduled',[[c,*list(x.values())[1:3],({'-E12':'163598660#0','E12':'-163598660#1'}.get(x['approach'],x['approach']) if c=='side' else x['approach']),x['movement'],x['observed'],x['scheduled']] for c in cases for x in read('source')])
