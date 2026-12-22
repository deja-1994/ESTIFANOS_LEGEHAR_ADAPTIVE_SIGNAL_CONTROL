from audit import *
from collections import Counter
od=Counter()
for r in read('od_time'):od[r['case'],r['origin'],r['destination']]+=int(r['main'])
save('od','case origin destination main',[[*k,v] for k,v in sorted(od.items())])
data=[];signals=[];diff=[]
for label,f in [('B55','outer/Critical.net.xml'),('current','live/authoritative.net.xml'),('permissions','live/permissions/Critical.net.xml')]:
 n=E.parse(f)
 for tl in n.findall('tlLogic'):
  for i,p in enumerate(tl):
   signals.append([label,tl.get('id'),tl.get('offset'),sum(int(q.get('duration')) for q in tl),i,p.get('duration'),p.get('state')])
 for x in n.findall('connection'):
  if x.get('from').startswith(':'):continue
  data.append([label,*[x.get(k,'') for k in ['from','fromLane','to','toLane','dir','state','tl','linkIndex','via']]])
save('signals','network tls offset cycle phase_zero_based seconds state',signals)
save('connections','network incoming from_lane outgoing to_lane direction state tls index via',data)
ops=read('operations');live=read('current_network');ref=read('comparison')
for c in allcases+['live/outer','live/right60','live/permissions']:
 o=[x for x in ops if x['case']==c]
 assert len(o)==5
 z=next((x for x in ref if x['case']==c),{})
 kind='diagnostic' if c in ['no_left','no_entry','neither'] else 'screened_out' if c in bad else 'network_test' if c.startswith('live/') else 'full'
 k=c.split('/')[-1] if c!='live/permissions' else 'outer'
 v=[x for x in live if x['case']==c]
 a=[z.get(j,'') for j in ['passages','movement_MAE','pending_cut']] if not v else [round(st.mean(float(x[j]) for x in v),3) for j in ['passages','movement_MAE','waiting_cut']]
 diff.append([c,kind,int(o[0]['requested'])-2115,sum(int(x['scheduled']) for x in read('allocation') if x['case']==k),*a,sum(int(x['flagged']) for x in o),sum(int(x['collisions']) for x in o),sum(int(x['requested'])!=int(x['arrived_end']) for x in o)])
save('overview','case purpose main scheduled hour movement_MAE pending flagged collision_events incomplete_runs',diff)
for r in diff:print(*r)
for c in ['live/outer','live/right60','live/permissions']:
 print(c,Counter(x['lane'] for x in read('collisions') if x['case']==c).most_common(6))
