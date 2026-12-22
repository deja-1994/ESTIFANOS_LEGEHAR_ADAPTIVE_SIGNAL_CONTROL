import sys
from common import *
def sim(job):
 c,s=job
 d=Path('runs')/c/str(s)
 shutil.copytree(c,d,ignore=shutil.ignore_patterns('outputs'))
 (d/'outputs').mkdir()
 with open(d/'log.txt','w') as h:
  subprocess.run(['sumo','-c','SJ8_Research.sumocfg','--seed',str(s),'--no-step-log','--vehroute-output.internal']+(['--fcd-output','outputs/fcd.xml','--fcd-output.filter-edges.input-file','monitor.txt','--fcd-output.attributes','id,lane,pos,speed'] if c=='replace100' else []),cwd=d,stdout=h,stderr=subprocess.STDOUT,check=True)
 print(c,s,flush=True)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(5) as pool:list(pool.map(sim,[(c,s) for s in seeds for c in (sys.argv[1:] or list(cases))]))
