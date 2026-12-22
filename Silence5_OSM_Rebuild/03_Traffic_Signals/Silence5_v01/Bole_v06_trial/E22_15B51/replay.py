from common import *
import sys
if os.getenv('SUMO_HOME'):sys.path.append(str(Path(os.environ['SUMO_HOME'])/'tools'))
import traci
d=Path('incident');os.chdir(d)
Path('outputs').mkdir(exist_ok=True)
traci.start(['sumo','-c','SJ8_Research.sumocfg','--seed','25127','--no-step-log','--vehroute-output.internal','--end','1800'])
try:
 traci.simulationStep(1786)
 rows=[]
 for _ in range(7):
  traci.simulationStep()
  for k in ['main2801','main3575']:
   a=traci.vehicle
   rows.append([traci.simulation.getTime()-1,k,a.getLaneID(k),round(a.getLanePosition(k),4),round(a.getSpeed(k),4),a.getLength(k),a.getMinGap(k),traci.trafficlight.getRedYellowGreenState('St.Stephen')[14],traci.simulation.getCollidingVehiclesNumber()])
finally:
 traci.close()
save('states','step id lane position_m speed_m_s length_m minGap_m signal14 collision_vehicles',rows)
