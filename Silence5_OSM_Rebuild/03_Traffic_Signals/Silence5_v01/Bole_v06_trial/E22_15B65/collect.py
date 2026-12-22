from origins import *
for c in ['freeE1','replace100','double']:
 D=demand(c)[0]
 for s in seeds:
  extract(c,s,D)
audit(False,True)
origins(True)
