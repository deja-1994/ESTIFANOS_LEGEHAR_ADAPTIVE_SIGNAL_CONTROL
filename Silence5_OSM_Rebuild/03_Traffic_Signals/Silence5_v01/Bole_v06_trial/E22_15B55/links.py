from audit import *
links=[('SJ_from_Estifanos',[0,5,10,15],24),('Estifanos_from_Stadium',[18,23,24,29],0),('Legehar_from_Stadium',[21,26,31],40),('SJ_from_Stadium',[34,39,40,45],16)]
def diff(y,a,b):
 return sum(y[i] for i in a),sum(y[b:b+4])
pairs=[];ins=[]
for i,(name,a,b) in enumerate(links):
 for x in read('catalogue'):
  r=x['edges'].split();m=moves(r)
  l,h=diff([m.count(j) for j in range(48)],a,b)
  assert h-l==int(i==2 and r[0]=='-E12')-int(i==3 and r[-1]=='E12')
 for c in ['survey']+list(cases):
  y=Y if c=='survey' else [int(x['scheduled']) for x in read('allocation') if x['case']==c]
  l,h=diff(y,a,b)
  pairs.append([name,c,' '.join(map(str,a)),b,l,h,h-l])
for c in cases:
 rows=[x for x in read('origins') if x['case']==c]
 for k in sorted(set(x['start_edge'] for x in rows)):
  a=[x for x in rows if x['start_edge']==k];assert len(a)==len(seeds)
  ins.append([c,k,a[0]['main'],st.mean(int(x['pending_cut']) for x in a),round(st.mean(float(x['mean_delay_s']) for x in a),2)])
save('links','link case feeder_indices first_receiver_index feeders receiving receiving_minus_feeders',pairs)
save('insertion','case origin requested pending_main mean_departure_delay_s',ins)
