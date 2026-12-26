"""Rebuild the B180.4 v04 movement reconciliation and independent balance checks.
Read-only inputs, Python 3.10+ standard library. Does not launch SUMO.
"""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree as ET
import argparse, json, math
from recount_b179 import load, save, recount, check

HOME = Path(__file__).resolve().parent
X = 'Critical_B179_InternalLaneChangeRestricted.net.xml'
R = 'Silence5.rou.xml'
V = 'outputs_B179_CLEAN_RUN/b68routes.xml'
T = 'B179_CLEAN_RUN.sumocfg'
A, B = 940, 4540
EDGES = [0,940,1840,2740,3640,4540,7200]

def metrics(rows,label):
    errors=[int(r['simulated'])-int(r['observed']) for r in rows]
    n=len(errors)
    return dict(unit=label,n=n,observed=sum(int(r['observed']) for r in rows),
        simulated=sum(int(r['simulated']) for r in rows),net_difference=sum(errors),
        sum_abs_difference=sum(map(abs,errors)),mae=round(sum(map(abs,errors))/n,6),
        rmse=round(math.sqrt(sum(d*d for d in errors)/n),6))

def run(folder, out):
    audit=HOME/'audit'
    manifest=json.loads((HOME/'B179'/'sources.json').read_text(encoding='utf-8'))
    for rel in [T,X,R,V]:
        check(sha256((folder/rel).read_bytes()).hexdigest() in
              {manifest[rel]['source_sha256'],manifest[rel]['shared_sha256']},
              'Unrecognised input bytes for '+rel)
    cfg=ET.parse(folder/T)
    for k,expected in [('input/net-file',X),('input/route-files',R),('time/end','7200'),
                       ('random_number/seed','76002'),('time/step-length','0.5')]:
        check(cfg.find(k).get('value')==expected,'Different B179 configuration: '+k)
    net=ET.parse(folder/X)
    conns=defaultdict(list)
    for node in net.findall('connection'):
        conns[node.get('from'),node.get('to')].append(node)
    mapped=load(audit,'targets_168')
    for row in mapped:
        pair=row['incoming'],row['outgoing']
        check(pair in conns,'Missing B179 pair')
        if row['method']=='controlled':
            check(all(c.get('tl')==row['tls_id'] for c in conns[pair]),'Different TLS')
        if row['method']=='branch proxy':
            check((pair[0],row['main_edge']) in conns,'Unmatched upstream split')
    basis={r['vehicle_id']:r for r in load(audit,'route_index')}
    actual={}
    for v in ET.parse(folder/R).findall('vehicle'):
        vid=v.get('id')
        check(vid in basis and vid not in actual,'Unrecognised or duplicate ID')
        path=v.find('route').get('edges').split()
        check(sha256(' '.join(path).encode()).hexdigest()==basis[vid]['route_sha256'] and
              float(v.get('depart'))==float(basis[vid]['scheduled_s']),'Changed demand '+vid)
        actual[vid]=[float(v.get('depart')),path[0]]
    check(set(basis)==set(actual),'Missing demand IDs')
    status=recount(folder/V,out,audit)
    check(status['legacy_mismatches']==0 and len(status['header'])==6,'Historical comparison failed')
    events=load(out,'events')
    # Build a second count in integer half-second ticks and compare every row.
    counts=Counter()
    pairs={(r['incoming'],r['outgoing']) for r in mapped}
    pos=set()
    for v in ET.parse(folder/V).findall('vehicle'):
        ident=v.get('id'); dep=float(v.get('depart')); arr=float(v.get('arrival'))
        actual[ident].extend([dep,arr])
        p=v.find('route'); path=p.get('edges').split()
        for i,tm in enumerate(p.get('exitTimes').split()[:-1]):
            t=float(tm)
            check(t*2==int(2*t),'Unexpected time resolution')
            if (path[i],path[i+1]) not in pairs:continue
            pos.add((ident,i,t))
            if 1880<=int(2*t)<9080:
                counts[path[i],path[i+1],940+900*((int(2*t)-1880)//1800)]+=1
    check(len(pos)==len(events) and pos=={(r['vehicle_id'],int(r['route_edge_index']),float(r['passage_s'])) for r in events},
          'Event ledger mismatch')
    check(all(len(a)==4 and a[2]<=a[3] for a in actual.values()),'Incomplete vehicle records')
    d=load(out,'comparison_168')
    check(all(counts[r['incoming'],r['outgoing'],int(r['start_s'])]==int(r['simulated']) for r in d),'Count mismatch')
    grouped=defaultdict(list)
    per_pair=defaultdict(list)
    bysite=defaultdict(list)
    for x in events:
        k=x['site'],x['approach']
        hits=float(x['scheduled_s']),float(x['passage_s']),float(x['depart_s'])
        per_pair[x['incoming'],x['outgoing']].append(hits)
        grouped[k].append(hits); bysite[x['site']].append(hits)
    def decomposition(file,by_approach,quarter,pair=False):
        data=[]
        for row in load(out,file):
            g=grouped[row['site'],row['approach']] if by_approach else bysite[row['site']]
            if pair:g=per_pair[row['incoming'],row['outgoing']]
            a,b=(int(row['start_s']),int(row['end_s'])) if quarter else (A,B)
            # Cohorts refer to SCHEDULED departure. Repeated visits keep their route positions.
            assigned=sum(a<=s<b for s,t,_ in g)
            incoming=sum(s<a and a<=t<b for s,t,_ in g)
            outgoing=sum(a<=s<b and t>=b for s,t,_ in g)
            actual_pairs=sum(a<=dep<b for s,t,dep in g)
            actual_in=sum(dep<a and a<=t<b for s,t,dep in g)
            actual_out=sum(a<=dep<b and t>=b for s,t,dep in g)
            check(all(not(t<a<=s or t<b<=s) for s,t,_ in g),'A route crossed before its scheduled cohort')
            obs=int(row['observed']); sim=int(row['simulated'])
            check(assigned+incoming-outgoing==sim,'Scope mismatch')
            check(actual_pairs+actual_in-actual_out==sim,'Actual departure mismatch')
            data.append({**row,'scheduled_pair_occurrences':assigned,'carried_in':incoming,'carried_out':outgoing,
                         'timing_net':incoming-outgoing,'assigned_minus_observed':assigned-obs,
                         'pct_difference':round((sim-obs)*100/obs,3) if obs else '',
                         'actual_departure_pair_occurrences':actual_pairs,'earlier_departures_counted':actual_in,
                         'current_departures_exiting_later':actual_out})
        save(out,'balance_'+file,data)
    for group in ['sites','approaches']:
        for interval in ['hourly','15min']:
            decomposition(group+'_'+interval,group=='approaches',interval=='15min')
    agg=defaultdict(Counter)
    for r in d:
        key=tuple(r[k] for k in ['site','survey_date','approach','movement','method','incoming','outgoing'])
        agg[key].update({col:int(r[col]) for col in ('observed','simulated','sim_minus_obs')})
    hourly=[{**dict(zip(['site','survey_date','approach','movement','method','incoming','outgoing'],k)),**v}
            for k,v in agg.items()]
    check(len(hourly)==42,'Expected 42 movement pairs')
    save(out,'movements_hourly',hourly)
    decomposition('movements_hourly',False,False,True)
    decomposition('comparison_168',False,True,True)
    measures=[metrics(d,'movement_15min'),metrics(hourly,'movement_hourly')]
    for name in ['approaches_15min','approaches_hourly','sites_15min','sites_hourly']:
        measures.append(metrics(load(out,name),name))
    save(out,'error_summary',measures)
    flows=[]
    for a,b in list(zip(EDGES,EDGES[1:]))+[(A,B),(0,7200)]:
        vals=list(actual.values())
        departures=sum(a<=dep<b for s,origin,dep,arr in vals)
        arrivals=sum(a<=arr<b for s,origin,dep,arr in vals)
        scheduled=sum(a<=s<b for s,origin,dep,arr in vals)
        opening=sum(dep<a<=arr for s,origin,dep,arr in vals)
        closing=sum(dep<b<=arr for s,origin,dep,arr in vals)
        late=sum(s<b<=dep for s,origin,dep,arr in vals)
        check(opening+departures-arrivals==closing,'Vehicle conservation failed')
        subset=[v for v in events if a<=float(v['passage_s'])<b]
        branch=sum(v['method']=='branch proxy' for v in subset)
        flows.append(dict(start_s=a,end_s=b,scheduled=scheduled,departed=departures,arrived=arrivals,
              open_trips_start=opening,open_trips_end=closing,scheduled_before_end_departing_at_or_after_end=late,
              direct=len(subset)-branch,branch=branch,passages=len(subset),distinct_passing_ids=len({v['vehicle_id'] for v in subset})))
    save(out,'vehicle_balance',flows)
    late=[dict(id=vid,first_edge=z[1],scheduled_s=z[0],depart_s=z[2],arrival_s=z[3],
               raw_difference_s=round(z[2]-z[0],3)) for vid,z in actual.items() if z[0]<B<=z[2]]
    if late:save(out,'late_departures',late)
    status.update(window_distinct_passing_ids=flows[-2]['distinct_passing_ids'],
                  latest_passage_s_of_pre_scheduled=max(float(x['passage_s']) for x in events
                                                        if float(x['scheduled_s'])<A),
                  last_exit_at_mapped_pair_s=max(t for v,i,t in pos),horizon_s=7200,
                  counted_boundary_1840=sum(t==1840 for v,i,t in pos),
                  excluded_at_4540=sum(t==4540 for v,i,t in pos),
                  evaluated_rows=len(d),second_count_mismatches=0)
    (out/'verified_run.json').write_text(json.dumps(status,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(status,indent=2))

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--b179',type=Path,default=HOME/'B179')
    ap.add_argument('--out',type=Path,default=HOME/'recheck')
    opt=ap.parse_args()
    run(opt.b179,opt.out)

