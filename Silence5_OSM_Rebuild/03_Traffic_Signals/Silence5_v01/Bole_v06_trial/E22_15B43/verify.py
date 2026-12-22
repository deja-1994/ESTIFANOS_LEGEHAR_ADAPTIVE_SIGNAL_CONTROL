from audit import *
main()
data=read('trajectory_summary')
names=[r['case'] for r in read('comparison')]
assert len(data)==100 and {(r['case'],int(r['seed']),r['section']) for r in data}=={(c,s,a) for c in names for a in sections for s in [11173,12197,13217,14243,15263]}
lines=[];apps=read('b42_approaches')
for c in names:
 for a in sections:
  g=[r for r in data if r['case']==c and r['section']==a]
  def mean(k):return sum(int(r[k]) for r in g)/5
  z=[int(r['feed'])+int(r['side_in'])-int(r['counted'])-int(r['side_out'])-int(r['ends']) for r in g]
  assert min(z)>=0
  l=next(r for r in read('links') if r['section']==a and r['role']=='count')
  t=next(r for r in apps if (r['case'],r['site'],r['approach'])==(c,l['site'],l['approach']))
  assert mean('counted')==float(t['simulated'])
  f=mean('fork') if g[0]['fork'] else ''
  lines.append([c,a,t['observed'],mean('feed'),mean('side_in'),mean('counted'),mean('side_out'),mean('ends'),sum(z)/5,f,round(f-mean('counted'),2) if f!='' else ''])
save('locations','case section observed feed side_in counted side_out ends remaining fork difference',lines)
b=read('balance')
assert sum(int(r['residual']) for r in b)==314
print('Reproduced 20 internal approach means. Current case:')
for x in lines[:4]:print(*x)
