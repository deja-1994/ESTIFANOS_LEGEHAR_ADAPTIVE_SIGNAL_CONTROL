"""Read a SUMO vehroute output and compute B180.4 counts. No SUMO invocation.
Python 3.10+ standard library. Refuses to overwrite or impute incomplete data.
"""
from pathlib import Path, PureWindowsPath
from xml.etree import ElementTree as ET
from collections import Counter, defaultdict
from hashlib import sha256
import argparse, csv, json, math, re, sys

HERE = Path(__file__).resolve().parent
START, END, STEP = 940, 4540, 900
def bucket(s):
    return START + int((s-START)//STEP)*STEP if START<=s<END else None
def check(ok,why):
    if not ok: raise ValueError(why)
def load(folder,name):
    with (folder/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def save(folder,name,rows):
    with (folder/(name+'.csv')).open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
def number(v):
    t=float(v)
    check(math.isfinite(t) and t>=0,'Invalid or unfinished timestamp: '+v)
    return t
def metadata(raw):
    """Only inspect the file's own leading SUMO comment. No remote resources."""
    header=raw[:40000].decode('utf-8-sig',errors='replace').split('<routes',1)[0]
    found={}
    for name, expected in [('net-file','Critical_B179_InternalLaneChangeRestricted.net.xml'),
                       ('route-files','Silence5.rou.xml'),('begin','0'),('end','7200'),
                       ('step-length','0.5'),('seed','76002')]:
        match=re.search(r'<'+re.escape(name)+r'\s+value="([^"]+)"',header)
        if not match:continue
        val=match[1]
        if name in ('net-file','route-files'):
            val=PureWindowsPath(val).name
            check(val==expected,'Conflicting run header: '+name+' = '+val)
        else:check(float(val)==float(expected),'Conflicting run header: '+name+' = '+val)
        found[name]=val
    return found
def summarize(detail,fields):
    tab=defaultdict(Counter)
    for r in detail:
        group=tuple(r[k] for k in fields)
        for k in ('observed','simulated','sim_minus_obs','pre_scheduled_passages'):
            tab[group][k]+=int(r[k])
        typ='branch' if r['method']=='branch proxy' else 'direct'
        for k in ('observed','simulated'):tab[group][k+'_'+typ]+=int(r[k])
    return [{**dict(zip(fields,group)),**{k:v[k] for k in ('observed','simulated','sim_minus_obs',
             'observed_direct','simulated_direct','observed_branch','simulated_branch','pre_scheduled_passages')}}
             for group,v in sorted(tab.items())]

def recount(path,out,base=HERE/'audit'):
    check(not out.exists(),'Choose a new output directory, existing path protected.')
    targets=load(base,'targets_168')
    ids=load(base,'route_index')
    ref={r['vehicle_id']:r for r in ids}
    check(len(ref)==len(ids)==11084,'Wrong route index')
    keys={(r['incoming'],r['outgoing'],int(r['start_s'])) for r in targets}
    pairmap={(r['incoming'],r['outgoing']):r for r in targets}
    check(len(keys)==len(targets)==168 and len(pairmap)==42 and
          sum(int(r['observed']) for r in targets)==16266 and
          all((x,y,z) in keys for x,y in pairmap for z in range(START,END,STEP)),'Target verification failed')
    raw=path.read_bytes()
    header=metadata(raw)
    root=ET.fromstring(raw)
    check(root.tag=='routes','Expected a SUMO routes XML document')
    seen=set();hits=Counter();pre=Counter();legacy=Counter();n_all=Counter();n_early=Counter()
    arrivals=[];departures=[];events=[]
    for v in root.findall('vehicle'):
        ident=v.get('id')
        check(ident in ref and ident not in seen,'Unknown or duplicate vehicle '+str(ident))
        seen.add(ident)
        check(len(v.findall('route'))==1 and v.find('routeDistribution') is None,
              'Expected a single explicit output route for '+ident)
        tr=v.find('route')
        p=tr.get('edges','').split()
        check(sha256(' '.join(p).encode()).hexdigest()==ref[ident]['route_sha256'],'Route version conflict '+ident)
        check('arrival' in v.attrib and 'depart' in v.attrib and 'exitTimes' in tr.attrib,
              'Missing depart, arrival or exitTimes. Audit incomplete trips separately: '+ident)
        ts=[number(s) for s in tr.get('exitTimes').split()]
        dep=number(v.get('depart'));arr=number(v.get('arrival'))
        check(len(ts)==len(p) and dep<=ts[0] and ts==sorted(ts) and abs(ts[-1]-arr)<0.011
              and arr<=7200,'Inconsistent timestamps or wrong run horizon: '+ident)
        sched=float(ref[ident]['scheduled_s'])
        check(dep+0.26>=sched,'Output predates the assigned departure beyond rounding tolerance: '+ident)
        departures.append(dep);arrivals.append(arr)
        counts=Counter()
        for i,(a,b) in enumerate(zip(p,p[1:])):
            m=pairmap.get((a,b))
            if m is None:continue
            time=ts[i]  # upstream edge exit, including exit at the branch split for a proxy
            kind='branch' if m['method']=='branch proxy' else 'direct'
            counts[kind]+=1; n_all[kind]+=1
            if kind=='direct':
                legacy[m['tls_id'],int(time//900)*900]+=1
                if time<3600:n_early[m['main_edge']]+=1
            q=bucket(time)
            if q is not None:
                hits[a,b,q]+=1
                if sched<START:pre[a,b,q]+=1
            events.append(dict(vehicle_id=ident,route_edge_index=i,site=m['site'],approach=m['approach'],
                      movement=m['movement'],method=m['method'],incoming=a,outgoing=b,
                      scheduled_s=sched,depart_s=dep,passage_s=time,arrival_s=arr,
                      start_s=q if q is not None else '',included=int(q is not None)))
        for k in ('direct','branch'):
            check(counts[k]==int(ref[ident][k+'_occurrences']),'Route pair mismatch for '+ident)
    check(set(ref)==seen,'Output incomplete: missing '+str(len(set(ref)-seen))+' vehicle IDs')
    check(n_all==Counter(direct=17637,branch=2509),'Full run movement totals inconsistent')
    details=[]
    for row in targets:
        k=(row['incoming'],row['outgoing'],int(row['start_s']))
        details.append({**row,'simulated':hits[k],'sim_minus_obs':hits[k]-int(row['observed']),
                        'pre_scheduled_passages':pre[k]})
    check(sum(r['simulated'] for r in details)==sum(e['included'] for e in events),'Event rollup mismatch')
    old=[]
    for r in load(base,'legacy_bins'):
        actual=legacy[r['tls_id'],int(r['start_s'])]
        old.append(dict(scope='site 900 s',key=r['tls_id'],start_s=r['start_s'],end_s=r['end_s'],
                 handoff=int(r['handoff_direct_passages']),file_count=actual))
    for r in load(base,'approaches_hourly'):
        old.append(dict(scope='approach',key=r['main_edge'],start_s=0,end_s=3600,
                  handoff=int(r['handoff_sim_direct_0_3600']),file_count=n_early[r['main_edge']]))
    for q,h in enumerate([417,490,512,459]):
        old.append(dict(scope='west approach',key='St.Joseph-Incoming',start_s=q*900,end_s=(q+1)*900,handoff=h,
                   file_count=sum(e['incoming']=='St.Joseph-Incoming' and q*900<=e['passage_s']<(q+1)*900 for e in events)))
    mismatch=sum(r['file_count']!=r['handoff'] for r in old)
    info=dict(source_name=path.name,source_sha256=sha256(raw).hexdigest(),header=header,
              legacy_checks=len(old),legacy_mismatches=mismatch,
              review='HOLD - historical counts disagree' if mismatch else
                ('Header incomplete - check provenance' if len(header)!=6 else 'Header and historical counts agree'),
              note='For audit only. Confirm run provenance and B180.5 before interpreting any differences.',
              distinct_vehicle_ids=len(seen),depart_records=len(departures),arrival_records=len(arrivals),
              last_depart_s=max(departures),last_arrival_s=max(arrivals),
              departed_in_window=sum(START<=d<END for d in departures),arrived_in_window=sum(START<=a<END for a in arrivals),
              scheduled_before_window_with_passage_in_window=len({e['vehicle_id'] for e in events if e['included'] and e['scheduled_s']<START}),
              full_route_occurrences=dict(n_all),window_passages=sum(hits.values()),
              window_passages_pre_scheduled=sum(pre.values()),field_target_sum=16266,
              b180_5='Still requires same-run statistics, final state, warnings and initialization assessment.')
    out.mkdir(parents=True,exist_ok=False)
    save(out,'events',events);save(out,'comparison_168',details);save(out,'legacy_check',old)
    for tag,extra in [('sites_hourly',[]),('sites_15min',['field_start','start_s','end_s']),
               ('approaches_hourly',['approach','main_edge']),
               ('approaches_15min',['approach','main_edge','field_start','start_s','end_s'])]:
        save(out,tag,summarize(details,['site','tls_id','survey_date']+extra))
    (out/'status.json').write_text(json.dumps(info,indent=2),encoding='utf-8')
    return info
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('output_xml',type=Path,help='Existing B179 clean-run b68routes.xml')
    ap.add_argument('--out',type=Path,default=HERE/'recount_v01')
    args=ap.parse_args()
    try:
        result=recount(args.output_xml,args.out)
        print(json.dumps(result,indent=2))
        if result['legacy_mismatches']:sys.exit(2)
    except (OSError,ET.ParseError,ValueError,KeyError,IndexError) as fail:
        sys.exit('Stopped. '+str(fail))

