"""Consolidate the B75 fixed-time candidate from B77 without running SUMO."""
from pathlib import Path
from datetime import datetime
import hashlib,json,zipfile,xml.etree.ElementTree as ET,shutil,sys
MODEL=Path("Silence5_OSM_Rebuild/03_Traffic_Signals/Silence5_v01/Bole_v06_trial")
SOURCE="E22_15B77/v2_261221_004429_933721"
FILES=['Critical.net.xml','Silence5.rou.xml','Bole.add.xml','entry.add.xml','SJ8_Research.sumocfg']
SEEDS=[76001,76002,76003,76004]
EXPECTED={'76001': '0f69489179b958f7e2c7e596827acb8d7a949afe50dd5eec2189f928e245e166', '76002': '4fe21d79b61b897d9a9e005eebd76490c9460a33dbdb24abb374a5c7dbcc80e7', '76003': '66f22c63cf6d2dcc70623cf7e4ba8354512f1d0488936b6a8060ccf748547934', '76004': '8d8ec99e566629006f42871f11f8188438807c008761da0ad5b9b794bf0a8187'}
STATES={'Legehar': ['GGGrrrrrrGGrrrrr', 'yyyrrrrrryyrrrrr', 'rrrGGrrrrrrGrrrr', 'rrryyrrrrrryrrrr', 'rrrrrGGGrrrrGGrr', 'rrrrryyyrrrryyrr', 'rrrrrrrrGrrrrrGG', 'rrrrrrrryrrrrryy'], 'St.Joseph': ['GGrrrrrrrGGGrrrr', 'yyrrrrrrryyyrrrr', 'rrGGrrrrrrrrrrrr', 'rryyrrrrrrrrrrrr', 'rrrrGGGGGrrrrrrr', 'rrrryyyyyrrrrrrr', 'rrrrrrrrrrrrGGGG', 'rrrrrrrrrrrryyyy'], 'St.Stephen': ['GGGrrrrrrGGrrrr', 'yyyrrrrrryyrrrr', 'rrrGrrrrrrrGrrr', 'rrryrrrrrrryrrr', 'rrrrGGrrrrrrGGr', 'rrrryyrrrrrryyr', 'rrrrrrGGGrrrrrG', 'rrrrrryyyrrrrry']}
N=10806
def require(test,msg):
    if not test:raise ValueError(msg)
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def config(data,seed):
    text=data.decode('utf-8-sig')
    start=text.index('<sumoConfiguration')
    cfg=ET.fromstring(text[start:text.index('</sumoConfiguration>')+len('</sumoConfiguration>')])
    for name,val in [('input/net-file',FILES[0]),('input/route-files',FILES[1]),('input/additional-files',','.join(FILES[2:4])),('random_number/seed',str(seed)),('processing/collision.check-junctions','true'),('processing/collision.action','warn')]:
        require(cfg.find(name).get('value')==val,name)
    for k,v in [('begin',0),('end',8140),('step-length',0.5)]:
        require(float(cfg.find('time/'+k).get('value'))==v,k)
    cfg.tag='configuration'
    return cfg
def audit(d,seed):
    out=d/'outputs'
    stats=out/'b68stats.xml'
    require(sha(stats)==EXPECTED[str(seed)],'Statistics differ from reviewed run '+str(seed))
    cfg=config(stats.read_bytes(),seed)
    net=ET.parse(d/FILES[0])
    for name,seq in [('St.Stephen',[66,28,42,40]),('St.Joseph',[84,24,28,40]),('Legehar',[66,32,27,51])]:
        tls=net.findall(f"tlLogic[@id='{name}']")
        require(len(tls)==1 and tls[0].get('type')=='static' and float(tls[0].get('offset'))==0,name)
        phases=tls[0].findall('phase')
        require([float(x.get('duration')) for x in phases]==[i for g in seq for i in (g,3)],name+' durations')
        require([x.get('state') for x in phases]==STATES[name],name+' states')
    connections={(x.get('from'),x.get('to')) for x in net.findall('connection')}
    vehicles=ET.parse(d/FILES[1]).findall('vehicle')
    paths={x.get('id'):x.find('route').get('edges').split() for x in vehicles}
    require(len(paths)==len(vehicles)==N,'Demand or duplicate IDs')
    require(all(pair in connections for path in paths.values() for pair in zip(path,path[1:])),'Unconnected path')
    times={x.get('id'):float(x.get('depart')) for x in vehicles}
    done={}
    for _,x in ET.iterparse(out/'b68trip.xml'):
        if x.tag!='tripinfo':continue
        i=x.get('id')
        dep,arr,delay,duration=[float(x.get(k)) for k in ('depart','arrival','departDelay','duration')]
        require(i in times and i not in done and 0<=dep<=arr<=8140 and abs(dep-times[i]-delay)<.03 and abs(arr-dep-duration)<.03,'Trip '+i)
        done[i]=(dep,arr)
        x.clear()
    require(done.keys()==paths.keys(),'Missing trip records')
    seen=set()
    for _,x in ET.iterparse(out/'b68routes.xml'):
        if x.tag!='vehicle':continue
        i=x.get('id')
        route=x.find('route')
        require(i in paths and i not in seen and route.get('edges').split()==paths[i],'Route '+i)
        exits=list(map(float,route.get('exitTimes').split()))
        require(len(exits)==len(paths[i]) and exits==sorted(exits) and done[i][0]<=exits[0] and abs(done[i][1]-exits[-1])<.03,'Passage '+i)
        seen.add(i)
        x.clear()
    require(seen==paths.keys(),'Missing route records')
    return cfg
def main():
    root=Path.cwd()/MODEL
    source=root/SOURCE
    checks={};configs={}
    for seed in SEEDS:
        d=source/f'step05_{seed}'
        print('Verifying',d,flush=True)
        digests={f:sha(d/f) for f in FILES}
        require(not checks or digests==checks,'Different inputs across seeds')
        checks=digests
        configs[seed]=audit(d,seed)
    base=root/'E22_15B79'/datetime.now().strftime('%y%m%d_%H%M%S_%f')
    base.mkdir(parents=True)
    for f in FILES:shutil.copyfile(source/f'step05_{SEEDS[0]}'/f,base/f)
    for seed,cfg in configs.items():
        folder=base/f'run_{seed}'
        (folder/'outputs').mkdir(parents=True)
        for f in FILES[:4]:shutil.copyfile(base/f,folder/f)
        ET.ElementTree(cfg).write(folder/'fixed.sumocfg',encoding='UTF-8',xml_declaration=True)
    (base/'README.txt').write_text('Provisional fixed-time simulation reference. No field validation claim. B75 demand, 0.5 s step. Use run_SEED/fixed.sumocfg for replay. Each seed has isolated outputs. Root SJ8_Research.sumocfg is provenance only. Copy a run directory before replaying to preserve existing outputs. Warm-up [0,940), count window [940,4540), end 8140. Seed 76004 has a recorded warm-up collision.',encoding='utf8')
    shutil.copyfile(__file__,base/'B79.py')
    manifest=dict(status='Provisional',source=SOURCE,seeds=SEEDS,verified_vehicles_per_seed=N,stats_hashes=EXPECTED,files={x.relative_to(base).as_posix():sha(x) for x in base.rglob('*') if x.is_file()})
    (base/'manifest.json').write_text(json.dumps(manifest,indent=2))
    archive=base/'B79_review.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for f in ['manifest.json','README.txt',*FILES,*[f'run_{s}/fixed.sumocfg' for s in SEEDS]]:z.write(base/f,f)
    print('Reference folder',base)
    print('Review archive',archive)
if __name__=='__main__':
    try:main()
    except Exception as exc:sys.exit('B79 stopped. '+str(exc))
