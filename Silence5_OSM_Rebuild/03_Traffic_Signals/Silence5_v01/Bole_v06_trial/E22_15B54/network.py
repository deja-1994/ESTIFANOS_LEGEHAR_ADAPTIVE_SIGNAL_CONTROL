from build import *
from audit import demand
def external(net):
 return {x.get('id'):[l.attrib for l in x.findall('lane')] for x in net.findall('edge') if not x.get('id').startswith(':')}
def table(net):
 phases={t.get('id'):list(t) for t in net.findall('tlLogic')}
 result={}
 for x in net.findall('connection'):
  if x.get('from').startswith(':'):continue
  k=tuple(x.get(a) for a in ['from','fromLane','to','toLane'])
  tl=x.get('tl','');ix=x.get('linkIndex','')
  result[k]=(tl,ix,''.join(p.get('state')[int(ix)] for p in phases[tl]) if tl else 'uncontrolled')
 return result
ref=table(N);D,_=demand('outer');changes=[];report=[]
for case in cases:
 n=E.parse(case+'/Critical.net.xml');m=table(n)
 assert external(n)==external(N) and demand(case)[0]==D
 assert {(k[0],k[2]) for k in m}=={(k[0],k[2]) for k in ref}
 assert all((v[0],v[2])==(ref[k][0],ref[k][2]) for k,v in m.items())
 assert set(ref)-set(m)==({(B,'2','Mexico-Outgoing','2')} if case=='left_only' else {(B,'2','Cherkos-Outgoing','1')} if case=='through_only' else set())
 for t in n.findall('tlLogic'):
  t0=N.find("tlLogic[@id='%s']"%t.get('id'))
  assert t.attrib==t0.attrib and [p.get('duration') for p in t]==[p.get('duration') for p in t0]
  assert {int(x[1]) for x in m.values() if x[0]==t.get('id')}==set(range(len(t[0].get('state'))))
 for k,v in m.items():
  if k[0] in Path('outer/edges.txt').read_text().split():
   assert any((k[0],k[2],v[2])==(u[0],u[2],w[2]) for u,w in ref.items())
   changes.append([case,*k,*v])
 junction=n.find("junction[@id='Legehar']")
 lanes=junction.get('intLanes').split()
 ix={}
 for x in n.findall('connection'):
  if x.get('tl')!='Legehar':continue
  via=x.get('via')
  while via not in lanes:
   edge,i=via.rsplit('_',1)
   q,=[a for a in n.findall('connection') if a.get('from')==edge and a.get('fromLane')==i and a.get('to')==x.get('to')]
   via=q.get('via')
  ix[int(x.get('linkIndex'))]=lanes.index(via)
 foes=[x.get('foes')[::-1] for x in junction.findall('request')]
 conflicts=[]
 for j,p in enumerate(n.find("tlLogic[@id='Legehar']")):
  green=[ix[i] for i,x in enumerate(p.get('state')) if x=='G']
  conflicts.extend((j,a,b) for a in green for b in green if b>a and foes[a][b]=='1')
 print(case,conflicts)
 report.append([case,len(lanes),len(ix),len(conflicts),sum(1 for x in n.findall('junction') if x.get('id').startswith(':Legehar_'))])
save('connections','case incoming in_lane outgoing out_lane tls index phases',changes)
save('network','case internal_lanes tls_links simultaneous_G_foes internal_nodes',report)
