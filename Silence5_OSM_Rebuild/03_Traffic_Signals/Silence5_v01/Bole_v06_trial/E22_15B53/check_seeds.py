from run import *
import audit
from audit import demand,analyse,extract
extra=[53003,53017,53047]
jobs=[(c,s) for s in extra for c in ('rebuilt','outer')]
if '--run' in sys.argv:
 with concurrent.futures.ThreadPoolExecutor(5) as pool:list(pool.map(sim,jobs))
output=[]
for c,s in jobs:
 D,_=demand(c)
 if '--run' in sys.argv:extract(c,s,D)
 r,b=analyse(c,s,D)
 output.append([c,s,*[sum(b[j*4:j*4+4]) for j in range(36,40)],sum(b[144:160]),r[13],r[17],r[16],r[8],r[24],*r[-7:]])
save('check_seeds','case seed uturn right through left approach passages cell_MAE movement_MAE pending arrived running pending_end discarded collisions teleports braking emergency_stops',output)
