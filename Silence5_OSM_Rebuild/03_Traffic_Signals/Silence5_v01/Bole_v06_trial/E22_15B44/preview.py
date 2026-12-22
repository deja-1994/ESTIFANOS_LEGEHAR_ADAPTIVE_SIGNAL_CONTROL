from run import *
from datetime import datetime
if __name__=='__main__':
 c=sys.argv[1] if len(sys.argv)>1 else 'proportional'
 if c not in cases:sys.exit('Choose '+str(cases))
 seed=int(sys.argv[2]) if len(sys.argv)>2 else seeds[0]
 d=root/'preview'/datetime.now().strftime('%Y%m%d_%H%M%S_%f')
 shutil.copytree(root/'Research',d)
 (d/'outputs').mkdir(exist_ok=True)
 shutil.copyfile(root/(c+'.rou.xml'),d/'Silence5.rou.xml')
 print(d,flush=True)
 subprocess.run(['sumo-gui','-c','SJ8_Research.sumocfg','--seed',str(seed)],cwd=d,check=True)
