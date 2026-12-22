from pathlib import Path
import csv,os,xml.etree.ElementTree as E,collections,random,shutil,subprocess,concurrent.futures
os.chdir(Path(__file__).resolve().parent)
if not __debug__:raise RuntimeError('Enable assertions')
def read(f):
 with open(f+'.csv') as h:return list(csv.DictReader(h))
def save(f,keys,data):
 with open(f+'.csv','w',newline='') as h:
  w=csv.writer(h);w.writerow(keys.split());w.writerows(data)
M=read('mapping');O=read('observations')
P={(x['incoming'],x['outgoing']):i for i,x in enumerate(M) if x['incoming']}
N=E.parse('model/Critical.net.xml')
G=collections.defaultdict(set)
for c in N.findall('connection'):G[c.get('from')].add(c.get('to'))
assert len(P)==42 and all(b in G[a] for a,b in P)
for tl in N.findall('tlLogic'):
 ix={int(x.get('linkIndex')) for x in N.findall('connection') if x.get('tl')==tl.get('id')}
 assert tl.get('offset')=='0' and sum(int(p.get('duration')) for p in tl)==188 and all(ix==set(range(len(p.get('state')))) for p in tl)
Y=[int(x['observed']) for x in M]
W=[int(x['count']) for x in O]
assert len(W)==192 and sum(W)==16266 and Y==[sum(W[i:i+4]) for i in range(0,192,4)]
for j,r in enumerate(O):
 assert all(r[k]==M[j//4][k] for k in ['site','approach','movement']) and int(r['interval'][3:5])==15*(j%4)
seeds=[23117,24121,25127,26141,27143]
cases=dict.fromkeys(['outer','balanced','no_left','no_entry','neither','split','cap0','cap100','cap200','right30','right60'],940)
def moves(r):
 assert len(set(r))==len(r) and all(b in G[a] for a,b in zip(r,r[1:]))
 return [P[e] for e in zip(r,r[1:]) if e in P]
bad=['via_e5','via_mid','exchange']
allcases=list(cases)+bad
