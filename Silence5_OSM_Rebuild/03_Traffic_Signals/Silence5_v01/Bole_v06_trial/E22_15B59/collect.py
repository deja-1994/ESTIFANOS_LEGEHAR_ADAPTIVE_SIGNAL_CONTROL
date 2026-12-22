from audit import *
if __name__=='__main__':
 for c in list(cases)[2:]:
  D=demand(c)[0]
  for s in seeds:extract(c,s,D)
 audit(False,True)
