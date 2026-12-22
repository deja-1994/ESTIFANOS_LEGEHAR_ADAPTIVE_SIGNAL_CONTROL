from report import *
import hashlib
for row in read('manifest'):
 assert hashlib.sha256(Path(row['path']).read_bytes()).hexdigest()==row['sha256'],row
assert Path('model/Critical.net.xml').read_bytes()==Path('replace100/Critical.net.xml').read_bytes()
audit(False)
report()
from origins import origins
origins()
print('Verified 20 archived B60 runs and hourly flow balances. No new simulation launched.')
