from run import *
from collections import Counter,defaultdict,deque
import csv,random,os
os.chdir(root)
def read(f):
 with open(f+'.csv',newline='') as h:return list(csv.DictReader(h))
def save(f,head,rows):
 with open(f+'.csv','w',newline='') as h:
  w=csv.writer(h);w.writerow(head.split());w.writerows(rows)
def key(r):return r['site'],r['approach'],r['movement']
net=E.parse('Research/Critical.net.xml')
G=defaultdict(set)
for x in net.findall('connection'):
 if not x.get('from').startswith(':'):G[x.get('from')].add(x.get('to'))
R=read('movements')
pairs=[(r['incoming'],r['outgoing']) for r in R]
P={p:i for i,p in enumerate(pairs) if p[0]}
assert len(P)==42 and all(b in G[a] for a,b in P)
orig={(r['site'],r['approach']):r['model_origin'] for r in read('origins') if r['model_origin']}
O=read('observations');Q=sorted({r['interval'] for r in O})
idx={key(r):i for i,r in enumerate(R)}
W=Counter({(Q.index(r['interval']),idx[key(r)]):int(r['count']) for r in O})
assert len(W)==192 and sum(W.values())==16266
V=E.parse('Research/Silence5.rou.xml').findall('vehicle')
D={v.get('id'):(v.get('depart'),v.find('route').get('edges').split()[0]) for v in V}
assert len(V)==len(D)==8506
def split(n,weights):
 s=sum(weights)
 a=[n*w//s for w in weights]
 for j in sorted(range(len(weights)),key=lambda j:-(n*weights[j]%s))[:n-sum(a)]:a[j]+=1
 return a
def solve(case):
 rng=random.Random(4401)
 routes={v:[o] for v,(t,o) in D.items()}
 def extend(v,end):
  path=routes[v];queue=deque([[path[-1]]])
  while queue:
   part=queue.popleft()
   if part[-1]==end:path.extend(part[1:]);return
   for y in sorted(G[part[-1]]):
    if y not in path+part and (part[-1],y) not in P:queue.append(part+[y])
  raise ValueError((v,path,end))
 for q in range(4):
  pool=defaultdict(list)
  def assign(ids,i):
   a,b=pairs[i]
   for v in ids:
    extend(v,a);routes[v].append(b);pool[i].append(v)
  def distribute(ids,indices,counts):
   assert sum(counts)==len(ids) and min(counts)>=0
   rng.shuffle(ids)
   for i,n in zip(indices,counts):
    if n:assign(ids[:n],i)
    del ids[:n]
  def group(*indices):return [v for i in indices for v in pool[i]]
  for a,o in orig.items():
   ix=[i for i,r in enumerate(R) if key(r)[:2]==a]
   distribute([v for v,(t,start) in D.items() if start==o and int(float(t)//900)==q],ix,[W[q,i] for i in ix])
  def reserve(i,j):
   rng.shuffle(pool[i]);n=W[q,j];assert n<=len(pool[i])
   assign(pool[i][:n],j);del pool[i][:n]
  reserve(29,0);reserve(5,24)
  def exits(ids,n):
   rng.shuffle(ids)
   for j,v in enumerate(ids[:n]):extend(v,'E12' if j%2 else '-163598660#1')
   del ids[:n]
  west=group(34,39,45)
  if case!='proportional':
   excess=len(west)-W[q,17]-W[q,18]
   exits(west,excess if case=='balanced' else max(0,excess-[34,34,34,35][q]))
  nright=W[q,17] if case=='priority' else split(len(west),[W[q,17],W[q,18]])[0]
  distribute(west,[17,18],[nright,len(west)-nright])
  east=group(18,23,24,29)
  distribute(east,[1,2,3],split(len(east),[W[q,j] for j in [1,2,3]]))
  joseph=group(0,5,10,15)
  counts=split(len(joseph),[W[q,j] for j in [25,26,27]])
  if case=='priority':
   through=W[q,26]
   right,left=split(len(joseph)-through,[W[q,25],W[q,27]])
   counts=[right,through,left]
  distribute(joseph,[25,26,27],counts)
  leg=group(21,26,31)
  if case=='proportional':exits(leg,[113,112,113,112][q])
  distribute(leg,[40,41,42,43],[W[q,40]]+split(len(leg)-W[q,40],[W[q,j] for j in [41,42,43]]))
  for j,end in [(3,'221437408'),(9,'221437408'),(20,'E3'),(25,'E3'),(35,'E11'),(36,'E11'),(41,'E11'),(46,'E11')]:
   for v in pool[j]:extend(v,end)
  for v in pool[14]:extend(v,'224859359#1')
 tree=E.Element('routes')
 for v,(t,o) in D.items():
  path=routes[v];assert len(path)==len(set(path)),path
  E.SubElement(E.SubElement(tree,'vehicle',id=v,depart=t),'route',edges=' '.join(path))
 E.indent(tree);E.ElementTree(tree).write(case+'.rou.xml',encoding='utf-8',xml_declaration=True)
if __name__=='__main__':
 shutil.copyfile('Research/Silence5.rou.xml','current.rou.xml')
 for case in cases[1:]:solve(case)
