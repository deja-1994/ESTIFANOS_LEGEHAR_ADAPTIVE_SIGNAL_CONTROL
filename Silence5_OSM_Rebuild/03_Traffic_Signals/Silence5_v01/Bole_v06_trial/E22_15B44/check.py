from rebuild import *
import math,json
def check():
 reference={v.get('id'):v.find('route').get('edges') for v in V}
 original=set(reference.values())
 allpaths={};summary=[];turns=[];aps=[]
 for c in cases:
  items=E.parse(c+'.rou.xml').findall('vehicle')
  assert len(items)==len(D)==8506 and {v.get('id') for v in items}==D.keys()
  hits=Counter();first=Counter();paths=Counter();changes=dest=0
  for v in items:
   vid=v.get('id');text=v.find('route').get('edges');es=text.split()
   assert D[vid]==(v.get('depart'),es[0])
   q=int(float(v.get('depart'))//900)
   assert all(b in G[a] for a,b in zip(es,es[1:]))
   assert len(set(es))==len(es)
   seq=[P[p] for p in zip(es,es[1:]) if p in P]
   first[q,seq[0]]+=1
   hits.update(seq);paths[text]+=1
   changes+=text!=reference[vid];dest+=es[-1]!=reference[vid].split()[-1]
  assert all(first[q,i]==n for (q,i),n in W.items() if key(R[i])[:2] in orig)
  errors=[];possible=0
  for i,r in enumerate(R):
   n=int(r['observed']);a=hits[i]
   assert (n==0)==(a==0)
   if r['movement']=='U-turn':assert n==a
   errors.append(abs(n-a));turns.append([c,*key(r),n,a,n-a])
  for j in range(0,48,4):
   n=sum(int(r['observed']) for r in R[j:j+4]);a=sum(hits[i] for i in range(j,j+4))
   best=math.sqrt(2*(min(a,n)-n)**2/(min(a,n)+n));possible+=best<5
   aps.append([c,*key(R[j])[:2],n,a,n-a,round(best,4)])
  summary.append([c,len(items),len(paths),len(set(paths)-original),changes,dest,sum(hits.values()),16266-sum(hits.values()),sum(errors),possible])
  allpaths[c]=paths.most_common()
  print(*summary[-1])
 save('allocation','case vehicles routes new_paths changed_ID_paths changed_ID_destinations scheduled gap abs_turn_error ceiling',summary)
 save('turns','case site approach movement observed scheduled gap',turns)
 save('structural','case site approach observed scheduled gap min_GEH',aps)
 save('paths','case vehicles edges',[[c,n,p] for c in cases for p,n in allpaths[c]])
 return allpaths
if __name__=='__main__':check()
