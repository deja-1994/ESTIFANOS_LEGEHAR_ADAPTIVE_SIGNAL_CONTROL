from audit import *
from collections import defaultdict,Counter
from concurrent.futures import ProcessPoolExecutor
def inspect(job):
 c,s=job
 D,_=demand(c)
 net=E.parse(c+'/Critical.net.xml')
 edge='Stadium-Incoming'
 length=float(net.find("edge[@id='Stadium-Incoming']/lane[@index='2']").get('length'))
 plan=net.find("tlLogic[@id='Legehar']")
 sig={P[edge,x.get('to')]:''.join(p.get('state')[int(x.get('linkIndex'))]*int(p.get('duration')) for p in plan) for x in net.findall('connection') if x.get('from')==edge and x.get('tl')}
 turns={k:P[edge,r[r.index(edge)+1]] for k,(t,r) in D.items() if edge in r}
 d=Path('evidence')/c/str(s);d.mkdir(parents=True,exist_ok=True)
 with gzip.open(d/'lane2.csv.gz','wt',newline='') as f:
  w=csv.writer(f);w.writerow('step head speed distance through_behind left_behind through_signal left_signal'.split())
  for _,el in E.iterparse(Path('runs')/c/str(s)/'outputs/fcd.xml'):
   if el.tag!='timestep':continue
   t=int(float(el.get('time')))+1
   if t>=4540:break
   if t>=940:
    a=sorted((float(x.get('pos')),float(x.get('speed')),x.get('id')) for x in el if x.get('lane')==edge+'_2')
    p,v,k=a.pop() if a else (0,0,'')
    count=Counter(turns[h] for _,_,h in a)
    w.writerow([t,k,v,round(length-p,2),count[42],count[43],sig[42][t%188],sig[43][t%188]])
   el.clear()
if __name__=='__main__' and '--extract' in sys.argv:
 with ProcessPoolExecutor(4) as pool:list(pool.map(inspect,[(c,s) for c in cases for s in seeds]))
