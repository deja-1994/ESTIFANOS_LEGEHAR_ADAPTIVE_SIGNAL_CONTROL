from run import *
import pandas as pd
import numpy as np
from collections import defaultdict
R=Path(sys.argv[1]).resolve()
O=R/'data'
T=R/'tables';T.mkdir(exist_ok=True)
def read(kind):return pd.concat([pd.read_csv(f) for f in sorted(O.glob('*_'+kind+'.csv'))],ignore_index=True)
a=read('run')
assert len(a)==16 and not a.duplicated(['seed','plan']).any()
a.to_csv(T/'replications.csv',index=False)
a.groupby('plan').mean(numeric_only=True).drop(columns='seed').to_csv(T/'means.csv')
ref=pd.read_csv(D/'runs.csv').set_index('seed')
base=a[a.plan=='Base'].set_index('seed').sort_index()
for field in ['passages','duration','waitingTime']:
 assert np.allclose(ref.sort_index()[field],base[field])
g=read('groups')
g.to_csv(T/'movement_runs.csv',index=False)
counts=read('counts')
assert len(counts)==2688
counts=counts.rename(columns={'simulated':'B86','b88':'simulated'}).drop(columns=['error','group'])
counts['difference']=counts.simulated-counts.observed
counts.to_csv(T/'intervals.csv',index=False)
h=counts.groupby(['plan','seed','site','incoming','outgoing'])[['observed','simulated']].sum().reset_index()
h['GEH']=(2*(h.simulated-h.observed)**2/(h.simulated+h.observed)).pow(.5)
h.to_csv(T/'hourly.csv',index=False)
def compare(a,cols,label):
 rows=[]
 for key,b in a.groupby(cols):
  v=b.pivot(index='seed',columns='plan',values=label)
  assert v.shape==(8,2) and v.notna().all().all()
  for p in plans:
   if p=='Base':continue
   x=v[p]-v.Base
   half=2.364624251*x.std(ddof=1)/np.sqrt(8)
   rows.append(dict(zip(cols,key if isinstance(key,tuple) else [key]),plan=p,baseline=v.Base.mean(),trial=v[p].mean(),difference=x.mean(),pct=100*x.mean()/v.Base.mean() if v.Base.mean() else None,lower=x.mean()-half,upper=x.mean()+half,lower_seeds=(x<0).sum(),first4=x.iloc[:4].mean(),last4=x.iloc[4:].mean()))
 return pd.DataFrame(rows)
compare(a.melt(['plan','seed'],var_name='metric'),['metric'],'value').to_csv(T/'paired.csv',index=False)
compare(g,['movement','n'],'scheduled_to_arrival').to_csv(T/'movement_deltas.csv',index=False)
# Matched full trips and hourly-release sensitivity
out=[];fixed=[]
for p in plans:
 for seed in seeds:
  d=R/f'{p}_{seed}'
  u=pd.read_csv(O/(d.name+'_trips.csv'))
  tr={v.get('id'):v.attrib for v in ET.parse(d/'outputs/b68trip.xml').findall('tripinfo')}
  for cohort in ('hour','main'):
   for key,b in u[u[cohort]].groupby('group'):
    if cohort=='main':fixed.extend((p,seed,i,key) for i in b.vehicle)
    y=np.array([float(tr[i]['duration'])+float(tr[i]['departDelay']) for i in b.vehicle])
    before=np.array([float(tr[i]['depart']) for i in b.vehicle])
    after=np.array([float(tr[i]['arrival']) for i in b.vehicle])
    insertion=np.array([float(tr[i]['departDelay']) for i in b.vehicle])
    pre=b.release.to_numpy()-before
    post=after-b.end.to_numpy()
    assert np.allclose(insertion+pre+b.segment.to_numpy()+post,y)
    out.append(dict(insertion_s=insertion.mean(),before_release_s=pre.mean(),after_crossing_s=post.mean(),plan=p,seed=seed,cohort=cohort,route=key,n=len(b),mean_final_s=b.final.mean(),p95_final_s=b.final.quantile(.95),fraction_stopped=(b.final>0).mean(),mean_corridor_s=b.corridor.mean(),mean_segment_s=b.segment.mean(),whole_trip_including_insertion_s=y.mean()))
z=pd.DataFrame(fixed,columns=['plan','seed','vehicle','route'])
assert (z.groupby(['vehicle','route']).size()==16).all()
m=pd.DataFrame(out)
m.to_csv(T/'route_runs.csv',index=False)
m.groupby(['cohort','route','plan']).mean(numeric_only=True).drop(columns='seed').to_csv(T/'route_means.csv')
compare(m[m.cohort=='main'],['route'],'whole_trip_including_insertion_s').to_csv(T/'route_deltas.csv',index=False)
print('Done',len(a),'replications')
