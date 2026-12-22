from common import *
B='Bherawi-Incoming';S='Stadium-Outgoing'
swaps=[];alloc=[]
for c in cases:
 tree=E.parse('warm/Silence5.rou.xml')
 V={x.get('id'):x for x in tree.findall('vehicle')}
 def r(k):return V[k].find('route').get('edges').split()
 def t(k):return float(V[k].get('depart'))
 def q(k):return -1 if t(k)<940 else int((t(k)-940)//900)
 before=collections.Counter((q(k),j) for k in V for j in moves(r(k)))
 if c!='warm':
  target=c=='all_bherawi_e12'
  donors=[k for k in V if r(k)[-2:]==[S,'E12'] and (r(k)[0]==B)!=target]
  for k in donors:
   a=r(k);i=a.index(S)
   candidates=[h for h in V if q(h)==q(k) and r(h)[:2]==[B if target else 'Mexico-Incoming',S] and r(h)[2]=='1176305611#0']
   for h in sorted(candidates,key=lambda h:abs(t(h)-t(k))):
    b=r(h);u=a[:i+1]+b[2:];v=b[:2]+['E12']
    if len(set(u))==len(u) and all(y in G[x] for x,y in zip(u,u[1:])):break
   else:raise ValueError(k)
   for id_,old,new in [(k,a,u),(h,b,v)]:
    assert moves(old)[0]==moves(new)[0]
    swaps.append([c,id_,q(id_),t(id_),' '.join(old),' '.join(new)])
    V[id_].find('route').set('edges',' '.join(new))
  assert before==collections.Counter((q(k),j) for k in V for j in moves(r(k)))
  shutil.copytree('warm',c)
  tree.write(c+'/Silence5.rou.xml')
 for i,m in enumerate(M):
  alloc.append([c,i,m['site'],m['approach'],m['movement'],Y[i],sum(before[j,i] for j in range(4))])
 print(c,collections.Counter((q(k)<0,r(k)[0]) for k in V if r(k)[-1]=='E12'))
save('allocation','case index site approach movement observed scheduled',alloc)
save('changes','case id quarter requested old new',swaps)
