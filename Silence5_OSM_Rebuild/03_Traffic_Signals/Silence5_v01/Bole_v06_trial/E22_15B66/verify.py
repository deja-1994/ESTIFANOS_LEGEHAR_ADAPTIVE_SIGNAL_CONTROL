from lanes import *
from stages import stages
from origins import origins
import hashlib
for row in read('manifest'):
 assert hashlib.sha256(Path(row['path']).read_bytes()).hexdigest()==row['sha256'],row
audit(False)
origins()
stages()
lanes()
print('Verified 15 new and 5 inherited simulations, passage balances and reference lane summaries. No new run launched.')
