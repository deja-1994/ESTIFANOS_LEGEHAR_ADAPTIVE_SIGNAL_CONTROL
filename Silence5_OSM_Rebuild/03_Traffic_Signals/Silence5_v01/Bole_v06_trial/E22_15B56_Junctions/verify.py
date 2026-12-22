from common import *
import hashlib
for row in read('manifest'):
 p=Path(row['path'])
 assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],p
ops=read('operations')
assert len(ops)==85
for c in allcases+['live/outer','live/right60','live/permissions']:
 net=E.parse(c+'/Critical.net.xml');g={(x.get('from'),x.get('to')) for x in net.findall('connection')}
 assert set(P)<=g
 for tl in net.findall('tlLogic'):
  ix={int(x.get('linkIndex')) for x in net.findall('connection') if x.get('tl')==tl.get('id')}
  assert tl.get('offset')=='0' and all(ix==set(range(len(p.get('state')))) for p in tl)
  assert sum(int(p.get('duration')) for p in tl)==(90 if c.startswith('live/') and tl.get('id')=='St.Stephen' else 188)
 cnt=collections.Counter();od=collections.Counter();seen=set()
 for x in E.parse(c+'/Silence5.rou.xml').findall('vehicle'):
  k=x.get('id');assert k not in seen;seen.add(k)
  r=x.find('route').get('edges').split()
  assert all(p in g for p in zip(r,r[1:]))
  if k.startswith('main'):
   cnt.update(P[p] for p in zip(r,r[1:]) if p in P)
   od[r[0],r[-1],int((float(x.get('depart'))-940)//900)]+=1
 parent=c.split('/')[-1] if c!='live/permissions' else 'outer'
 assert [cnt[i] for i in range(48)]==[int(x['scheduled']) for x in read('allocation') if x['case']==parent]
 assert od=={(x['origin'],x['destination'],int(x['quarter_zero_based'])):int(x['main']) for x in read('od_time') if x['case']==parent}
 for s in seeds:
  row,=[x for x in ops if x['case']==c and int(x['seed'])==s]
  assert len(seen)==int(row['requested'])
  if Path('evidence').is_dir():
   end=E.parse(Path('evidence')/c/str(s)/'checkpoints.xml').getroot()[-1]
   for k,j in zip(['arrived_end','running_end','pending_end','collisions','teleports'],['arrived','running','waiting','collisions','teleports']):
    assert int(row[k])==int(end.get(j))
if Path('evidence').is_dir():
 from audit import audit
 audit(False)
 print('Archived trip audit passed.')
else:print('Compact edition. Input and table checks only.')
print('Verified 17 scenarios and 85 result rows including',sum(int(x['flagged']) for x in ops),'flagged runs. No simulation launched.')
