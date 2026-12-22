from audit import *
import hashlib
for row in read('manifest'):
 p=Path(row['path'])
 assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],p
audit(False)
for r in read('check_seeds'):
 c=r['case'];s=int(r['seed'])
 a,b=analyse(c,s,demand(c)[0])
 assert a[13]==int(r['passages']) and sum(b[156:160])==int(r['left']) and a[-7:]==[int(r[k]) for k in 'running pending_end discarded collisions teleports braking emergency_stops'.split()]
print('Verified 25 main and 6 additional saved runs. No simulation launched.')
