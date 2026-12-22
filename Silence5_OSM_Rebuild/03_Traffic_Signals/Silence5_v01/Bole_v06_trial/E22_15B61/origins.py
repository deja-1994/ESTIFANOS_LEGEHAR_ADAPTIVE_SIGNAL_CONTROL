from audit import *
def origins(write=False):
 rows=[]
 for c in cases:
  D=demand(c)[0];groups=collections.defaultdict(list)
  for s in seeds:
   with gzip.open(Path('evidence')/c/str(s)/'trips.csv.gz','rt') as h:
    for row in csv.DictReader(h):
     t,r=D[row['id']]
     if t<cases[c]:continue
     dep=float(row['depart'])
     late=sum(float(e)>=(cases[c]+3600) and (u,v) in P for u,v,e in zip(r,r[1:],row['exits'].split()))
     groups[r[0]].append((dep>=(cases[c]+3600),float(row['delay']),late if dep>=(cases[c]+3600) else 0,late if dep<(cases[c]+3600) else 0))
  for o,v in groups.items():
   pend,delay,pending_events,travel_events=zip(*v)
   rows.append([c,o,len(v)//5,sum(pend)/5,round(st.mean(delay),2),sum(pending_events)/5,sum(travel_events)/5])
  assert sum(x[-2]+x[-1] for x in rows if x[0]==c).__round__(1)==float(next(r['main_late'] for r in read('comparison') if r['case']==c))
 rows.sort(key=lambda x:(x[0],-x[3],x[1]))
 keys='case origin requests pending_main mean_depart_delay_s late_pending_passages late_inserted_passages'
 if write:save('origins',keys,rows)
 else:
  with open('origins.csv') as h:assert list(csv.reader(h))==[keys.split()]+[list(map(str,r)) for r in rows]
if __name__=='__main__':origins('--extract' in sys.argv)
