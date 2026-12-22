from effect import *
import hashlib
for row in read('manifest'):
 assert hashlib.sha256(Path(row['path']).read_bytes()).hexdigest()==row['sha256'],row
assert Path('model/Critical.net.xml').read_bytes()==Path('right60/Critical.net.xml').read_bytes()
audit(False)
check()
print('Verified 25 archived runs and lane observations. No new simulation launched.')
