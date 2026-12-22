from measure import *
import hashlib
for row in read('manifest'):
 assert hashlib.sha256(Path(row['path']).read_bytes()).hexdigest()==row['sha256'],row
assert Path('model/Critical.net.xml').read_bytes()==Path('second/Critical.net.xml').read_bytes()
audit(False)
measure()
print('Verified 25 saved simulations. No new SUMO run launched.')
