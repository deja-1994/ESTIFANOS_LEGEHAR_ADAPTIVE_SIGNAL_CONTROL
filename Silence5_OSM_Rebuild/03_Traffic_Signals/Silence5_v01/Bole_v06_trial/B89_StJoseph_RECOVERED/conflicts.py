from run import *
from itertools import combinations
import csv
D=Path(__file__).resolve().parent
net=ET.parse(D/'model/Critical.net.xml')
j=net.find("junction[@id='St.Joseph']")
lanes=j.get('intLanes').split()
req={int(x.get('index')):x.get('foes') for x in j.findall('request')}
entries={}
for x in net.findall('connection'):
 if x.get('from').startswith(':') or not x.get('via','').startswith(':St.Joseph_'):continue
 lane=x.get('via')
 while lane not in lanes:
  edge,k=lane.rsplit('_',1)
  lane=next(z.get('via') for z in net.findall('connection') if z.get('from')==edge and z.get('fromLane')==k and z.get('to')==x.get('to'))
 entries[lanes.index(lane)]=x
assert len(entries)==len(req)==19
with open(D/'pairs.csv','w',newline='') as f:
 w=csv.writer(f)
 w.writerow(['request1','request2','link1','link2','from1','to1','from2','to2','foes'])
 for a,b in combinations(sorted(entries),2):
  x,y=entries[a],entries[b]
  flag=req[a][-1-b]=='1' or req[b][-1-a]=='1'
  w.writerow([a,b,x.get('linkIndex'),y.get('linkIndex'),x.get('from'),x.get('to'),y.get('from'),y.get('to'),int(flag)])
  if flag and a<4:print(a,b,x.get('linkIndex'),y.get('linkIndex'))
