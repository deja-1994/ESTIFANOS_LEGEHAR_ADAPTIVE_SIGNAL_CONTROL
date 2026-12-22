from audit import *
import hashlib
for row in read('manifest'):
 p=Path(row['path'])
 assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],p
audit(False)
print('B52 saved evidence verified.')
assert read('results')==read('reference_results')
assert read('intervals')==read('reference_intervals')
print('All five result rows and 192 survey cells match B51 Anchor.')
