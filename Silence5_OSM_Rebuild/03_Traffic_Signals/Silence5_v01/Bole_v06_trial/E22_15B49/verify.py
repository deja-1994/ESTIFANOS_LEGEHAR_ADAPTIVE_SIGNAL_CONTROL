from audit import *
import hashlib
for rec in read('manifest'):
 p=Path(rec['path'])
 assert hashlib.sha256(p.read_bytes()).hexdigest()==rec['sha256'],p
audit(False)
print('Verified saved evidence. No simulation was launched.')
