from pathlib import Path
import shutil,subprocess,xml.etree.ElementTree as E,concurrent.futures,sys
root=Path(__file__).resolve().parent
seeds=[23117,24121,25127,26141,27143]
cases=['current','proportional','reconciled','sensitivity']
def run(job):
 case,s=job
 d=root/'runs'/case/str(s)
 shutil.copytree(root/'Research',d)
 (d/'outputs').mkdir(exist_ok=True)
 p=d/'Silence5.rou.xml'
 shutil.copyfile(root/(case+'.rou.xml'),p)
 with open(d/'console.log','w') as log:
  subprocess.run(['sumo','-c','SJ8_Research.sumocfg','--seed',str(s),'--vehroute-output.internal','--no-step-log'],cwd=d,stdout=log,stderr=subprocess.STDOUT,check=True)
 print(job,flush=True)
if __name__=='__main__':
 if (root/'runs').exists():sys.exit('Fresh extraction required.')
 with concurrent.futures.ThreadPoolExecutor(7) as ex:
  list(ex.map(run,[(c,s) for c in cases for s in seeds]))
