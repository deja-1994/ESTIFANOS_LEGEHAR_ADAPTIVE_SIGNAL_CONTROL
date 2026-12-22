from audit import *
data={(x['case'],int(x['seed'])):x for x in read('results')}
out=[]
for c in ['right30','right60']:
 for k in ['hour','movement_MAE','cell_MAE','pending_cut','depart_delay_s','travel_s']:
  diff=[float(data[c,s][k])-float(data['cap100',s][k]) for s in seeds]
  avg=st.mean(diff);half=2.776445105*st.stdev(diff)/len(seeds)**.5
  out.append([c,k,*[round(t,4) for t in diff+[avg,avg-half,avg+half]]])
save('incremental','case metric '+' '.join('s'+str(s) for s in seeds)+' mean low95 high95',out)
