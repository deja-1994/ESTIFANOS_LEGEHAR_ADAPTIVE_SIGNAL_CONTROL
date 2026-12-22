from common import *
rows=[]
for c in cases:
 if c!='right60':shutil.copytree('right60',c)
 p=Path(c)/'Silence5.rou.xml'
 z=E.parse(p);n=0;cnt=collections.Counter()
 for v in z.findall('vehicle'):
  a=v.find('route');r=a.get('edges').split()
  if r[0]=='-E12' and c=='no_entry':z.getroot().remove(v);continue
  if r==['Mexico-Incoming','Stadium-Outgoing','E12']:
   n+=1
   if c=='second' or (c=='half' and n%2):r[-1:]=['1176305611#0','-163598660#1']
   if c=='straight':r[-1]='1176305611#0'
   a.set('edges',' '.join(r))
  if v.get('id').startswith('main'):cnt.update(moves(r))
 assert n==100
 if c!='right60':z.write(p)
 rows.extend([[c,i,m['site'],m['approach'],m['movement'],Y[i],cnt[i]] for i,m in enumerate(M)])
save('allocation','case index site approach movement observed scheduled',rows)
