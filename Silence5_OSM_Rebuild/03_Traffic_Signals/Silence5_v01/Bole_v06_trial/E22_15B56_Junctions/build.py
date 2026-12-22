from common import *
def path(v):return v.find('route').get('edges').split()
a=[];od=[];routes=[]
for c in allcases:
 if c not in ['outer','balanced'] and not c.startswith('cap'):
  shutil.copytree('cap100' if c.startswith('right') else 'balanced',c)
  tree=E.parse(c+'/Silence5.rou.xml');root=tree.getroot();new=[];idx=0
  k=30 if c=='right30' else 60
  options=[v for v in root if v.get('id').startswith('main') and (moves(path(v))==[10,26,42] if c.startswith('right') else '717920971#1' in path(v) and 'Stadium-Incoming' in path(v) and moves(path(v))[-1] in [42,43] and 26 in moves(path(v)))]
  selected={options[int((i+.5)*len(options)/k)] for i in range(k)}
  for v in list(root):
   if v.get('id').startswith('pre'):continue
   r=path(v);old=moves(r)
   if (c in ['no_left','neither'] and r[-1]=='E12') or (c in ['no_entry','neither'] and r[0]=='-E12'):
    root.remove(v);continue
   if r[0]=='-E12':
    idx+=1
    if c=='via_e5' or (c in ['split','exchange'] and idx%2==0):r=['E5','-E6','51001223','717920971#2','1176305612#2']+r[1:]
    if c=='via_mid':r=['163598660#0','1176305612#2']+r[1:]
   if (c=='exchange' or c.startswith('right')) and v in selected:
    j=r.index('717920971#1');i=len(new)
    prefix=['163598660#0','1176305612#2'] if c=='exchange' else (['E5','-E6','51001223','717920971#2','1176305612#2'] if i%2==0 else ['-E12'])
    b=prefix+r[r.index('1175387137#1'):]
    r=[r[:j+1]+['-51001223','E6'],r[:j+2]+['-163598660#1'],r[:j+3]+['E12']][i%(2 if c=='exchange' else 3)]
    assert moves(r)+moves(b)==old
    q=E.Element('vehicle',id='main_extra_'+str(i),depart=str(940+30+60*i if c=='exchange' else 940+(i+.5)*3600/k),departLane='best')
    E.SubElement(q,'route',edges=' '.join(b));new.append(q)
   else:assert moves(r)==old
   v.find('route').set('edges',' '.join(r))
  root.extend(new);root[:]=sorted(root,key=lambda v:float(v.get('depart')))
  E.indent(tree);tree.write(c+'/Silence5.rou.xml')
 cnt=collections.Counter();bins=collections.Counter();rs=collections.Counter()
 for v in E.parse(c+'/Silence5.rou.xml').findall('vehicle'):
  r=path(v);m=moves(r)
  if v.get('id').startswith('main'):
   cnt.update(m);bins[r[0],r[-1],int((float(v.get('depart'))-940)//900)]+=1;rs[' '.join(r)]+=1
 print(c,sum(cnt.values()),sum(rs.values()))
 for i,x in enumerate(M):a.append([c,i,x['site'],x['approach'],x['movement'],Y[i],cnt[i]])
 od.extend([c,*k,v] for k,v in sorted(bins.items()))
 routes.extend([c,k,v] for k,v in sorted(rs.items()))
save('allocation','case index site approach movement observed scheduled',a)
save('od_time','case origin destination quarter_zero_based main',od)
save('catalogue','case edges count',routes)
