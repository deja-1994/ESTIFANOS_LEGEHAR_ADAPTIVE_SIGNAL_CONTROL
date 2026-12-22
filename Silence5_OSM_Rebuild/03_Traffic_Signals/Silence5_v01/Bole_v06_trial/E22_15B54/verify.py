from audit import *
import hashlib
for row in read('manifest'):
 p=Path(row['path'])
 assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],p
audit(False)
for key in ['minimum_trips','maximum_trips']:
 x=collections.Counter()
 for row in read('witnesses'):
  n=int(row[key]);assert n>=0
  for j in moves(row['edges'].split()):x[j]+=n
 assert sum(x.values())==16266 and sum(abs(x[i]-Y[i]) for i in range(48))==1156
 assert sum(int(row[key]) for row in read('witnesses'))==int(next(r['main_trips'] for r in read('bounds') if r['schedule']==key))
print('B54 verified. 15 archived simulations and two static allocation examples. No SUMO run launched.')
