from pathlib import Path
from collections import Counter,defaultdict
from itertools import accumulate
import csv,os,xml.etree.ElementTree as ET,math
if not __debug__:raise SystemExit('Enable assertions')
os.chdir(Path(__file__).resolve().parent)
def read(n):
 with open(n+'.csv',encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def save(n,h,rows):
 with open(n+'.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(h.split());w.writerows(rows)
def key(r):return r['site'],r['approach'],r['movement']
sections={
 'Joseph_E':'Stephen-outgoing 4kilo-R St.Stephen-Incoming St.Stephen-incoming',
 'Estifanos_W':'St.Joseph-Outgoing Gotera-R St.Joseph-Incoming',
 'Legehar_E':'Legehar-Outgoing Ghion-R 717920971#1 717920971#2 1176305612#2 1175387137#1 Stadium-Incoming',
 'Joseph_W':'Stadium-Outgoing 1176305611#0 Legehar-Incoming'}
sections={k:set(v.split()) for k,v in sections.items()}
net=ET.parse('Critical.net.xml')
links=defaultdict(list)
for x in net.findall('connection'):links[x.get('from'),x.get('to')].append(x)
P={p for p in links if not p[0].startswith(':')}
M={(r['incoming'],r['outgoing']):key(r) for r in read('movements') if r['incoming']}
assert len(M)==42 and M.keys()<=P
def cuts(S):
 return {p for p in P if p[1] in S and p[0] not in S},{p for p in P if p[0] in S and p[1] not in S}
def main():
 obs=read('observations')
 Q=sorted({r['interval'] for r in obs})
 W={(key(r),r['interval']):int(r['count']) for r in obs}
 assert len(W)==192 and sum(W.values())==16266 and W=={(key(r),r['interval']):int(r['original']) for r in read('source_check')}
 routes={};scheduled=Counter();starts=Counter();ends=Counter();first=Counter()
 for v in ET.parse('Silence5.rou.xml').findall('vehicle'):
  es=v.find('route').get('edges').split();pp=list(zip(es,es[1:]))
  assert v.get('id') not in routes and set(pp)<=P
  routes[v.get('id')]=es;scheduled.update(pp);starts[es[0]]+=1;ends[es[-1]]+=1
  first[next(M[p] for p in pp if p in M),Q[int(float(v.get('depart'))//900)]]+=1
 assert len(routes)==8506 and sum(scheduled[p] for p in M)==15658
 external={k[:2] for k,q in first}
 assert len(external)==8 and all(first[k,q]==n for (k,q),n in W.items() if k[:2] in external)
 balances=[];quarter=[];connections=[];storage=[];schedule=[]
 lengths={l.get('id'):float(l.get('length')) for l in net.findall('edge/lane')}
 for name,S in sections.items():
  A,B=cuts(S);F=A&M.keys();T=B&M.keys()
  assert len({M[p][:2] for p in T})==1
  def count(ps,q):return sum(W[M[p],q] for p in ps)
  def total(ps):return sum(count(ps,q) for q in Q)
  for role,ps in [('feed',F),('count',T),('side_in',A-F),('side_out',B-T)]:
   for p in sorted(ps):
    connections.append([name,role,*p,*(M.get(p,('','',''))),total({p}) if p in M else '',scheduled[p]])
  ds=[count(T,q)-count(F,q) for q in Q]
  cum=list(accumulate(ds));initial=max([0]+cum)
  for q,d,h in zip(Q,ds,cum):
   quarter.append([name,q,count(F,q),count(T,q),d,h,initial-h])
  balances.append([name,total(F),total(T),sum(ds),len(A-F),len(B-T),initial,initial-cum[-1]])
  sf,sa,st,sx=[sum(scheduled[p] for p in ps) for ps in [F,A-F,T,B-T]]
  ss=sum(starts[e] for e in S);se=sum(ends[e] for e in S)
  assert sf+sa+ss==st+sx+se
  schedule.append([name,sf,sa,ss,st,sx,se,sum(ds)+sx+se-sa-ss])
  # Include connector lanes after a feeder line and within the section.
  lanes={l.get('id') for e in net.findall('edge') if e.get('id') in S for l in e.findall('lane')}
  for p in links:
   if p[1] in S:
    lanes.update(x.get('via') for x in links[p] if x.get('via'))
  L=sum(lengths[l] for l in sorted(lanes))
  for space in [5,6,7.5]:
   cap=sum(math.ceil(lengths[l]/space) for l in lanes)
   storage.append([name,space,round(L,2),len(lanes),cap,initial,max(0,initial-cap),max(0,initial-cum[-1]-cap)])
 save('balance','section feeder observed residual side_in_links side_out_links min_opening_no_exchange closing_at_minimum',balances)
 save('quarters','section interval feeder observed residual cumulative stock_no_exchange',quarter)
 save('links','section role from_edge to_edge site approach movement field scheduled',connections)
 save('route_balance','section feed side_in starts counted side_out ends residual_if_other_flows_retained',schedule)
 save('storage','section spacing_m lane_metres lanes illustrative_slots min_opening opening_shortfall closing_shortfall',storage)
 for row in balances:print(*row)
 print('All 128 external assignments verified. All 4 route balances close.')
if __name__=='__main__':main()
