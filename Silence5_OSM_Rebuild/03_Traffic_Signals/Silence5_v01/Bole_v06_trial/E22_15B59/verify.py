from balance import *
import hashlib
for row in read('manifest'):
 assert hashlib.sha256(Path(row['path']).read_bytes()).hexdigest()==row['sha256'],row
assert Path('model/Critical.net.xml').read_bytes()==Path('second/Critical.net.xml').read_bytes()
audit(False)
report()
print('Verified 15 new and 10 inherited simulations, 100 replacements and passage balances. No SUMO run launched.')
