from pathlib import Path
import sys,shutil,subprocess,xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
D=Path(__file__).resolve().parent
plans={'Base':(False,0),'Extend':(False,0)}
seeds=[76001,76002,76003,76004,84001,84002,84003,84004]
def build(d,plan):
 shutil.copytree(D/'model',d)
 reorder,offset=plans[plan]
 f=d/'Critical.net.xml'
 net=ET.parse(f)
 for t in net.findall('tlLogic'):
  assert t.get('type')=='static' and t.get('offset')=='0' and len(t)==8 and sum(float(p.get('duration')) for p in t)==188
  for i in range(0,8,2):
   assert t[i+1].get('state')==t[i].get('state').replace('G','y') and float(t[i+1].get('duration'))==3
  if t.get('id')=='St.Stephen' and reorder:t[:]=[t[i] for i in [0,1,6,7,2,3,4,5]]
  if t.get('id')=='St.Joseph' and plan=='Extend':
   j=net.find("junction[@id='St.Joseph']")
   lanes=j.get('intLanes').split()
   req={int(x.get('index')):x.get('foes') for x in j.findall('request')}
   idx={int(c.get('linkIndex')):lanes.index(c.get('via')) for c in net.findall('connection') if c.get('tl')=='St.Joseph'}
   assert len(idx)==16 and [idx[i] for i in range(4)]==[0,1,2,3]
   for i in [1,2,3]:t[i].set('state',('GG' if i<3 else 'yy')+t[i].get('state')[2:])
   for i,name in enumerate(['EW through','Westbound through + opposing yellow','Westbound through + Gotera turn','Through and turn yellow']):t[i].set('name',name)
   for phase in t:
    active=[idx[i] for i,x in enumerate(phase.get('state')) if x in 'Gy']
    assert all(req[a][-1-b]=='0' for a in active for b in active if a!=b)
   assert [x.get('state') for x in t][:4]==['GGrrrrrrrGGGrrrr','GGrrrrrrryyyrrrr','GGGGrrrrrrrrrrrr','yyyyrrrrrrrrrrrr']
 if plan!='Base':net.write(f,encoding='UTF-8',xml_declaration=True)
def run(pair):
 plan,seed=pair
 d=R/f'{plan}_{seed}'
 build(d,plan)
 (d/'select.txt').write_text('edge:St.Stephen-incoming\nedge:Stephen-outgoing\nedge:St.Stephen-Incoming\nedge:717920971#2\nedge:1176305612#2\nedge:1175387137#1\nedge:Stadium-Incoming\nedge:Stadium-Outgoing\nedge:1176305611#0\nedge:-E12\nedge:163598660#0\nedge:Legehar-Outgoing\n')
 (d/'signals.add.xml').write_text('<additional>'+''.join(f'<timedEvent type="SaveTLSStates" source="{x}" dest="{x}.xml"/>' for x in ('St.Stephen','St.Joseph','Legehar'))+'</additional>')
 with open(d/'console.txt','w') as f:
  subprocess.run(['sumo','-c','fixed.sumocfg','-a','Bole.add.xml,entry.add.xml,signals.add.xml','--seed',str(seed),'--no-step-log','--fcd-output','tracks.xml','--fcd-output.filter-edges.input-file','select.txt','--fcd-output.attributes','id,lane,pos,speed','--precision','4'],cwd=d,stdout=f,stderr=subprocess.STDOUT,check=True)
 print(plan,seed,flush=True)
if __name__=='__main__':
 R=Path(sys.argv[1]).resolve()
 R.mkdir(parents=True)
 with ThreadPoolExecutor(int(sys.argv[2])) as pool:
  list(pool.map(run,[(p,s) for s in seeds for p in (sys.argv[3:] or list(plans)) if not (R/f'{p}_{s}').exists()]))
