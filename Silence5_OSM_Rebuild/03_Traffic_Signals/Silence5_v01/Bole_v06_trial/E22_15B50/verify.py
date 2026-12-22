from audit import *
import hashlib
for row in read('manifest'):
 p=Path(row['path'])
 assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],p
audit(False)
print('Verified archived evidence. One flagged run is documented in README.txt.')
