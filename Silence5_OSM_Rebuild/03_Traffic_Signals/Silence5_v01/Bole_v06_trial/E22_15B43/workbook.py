"""Optional original workbook check with xlrd 2.0.1."""
import sys,hashlib,xlrd
from pathlib import Path
file=Path(sys.argv[1]).resolve()
from audit import read,save,key
book=xlrd.open_workbook(str(file))
ref={(r['site'],r['cell']):r for r in read('source_check')}
rows=[]
for s in book.sheets():
 site=s.name.strip()
 date=xlrd.xldate_as_datetime(s.cell_value(1,3),book.datemode).date()
 for j in range(1,17):
  approach=' '.join(s.cell_value(8,1+4*((j-1)//4)).split())
  move=s.cell_value(9,j).replace('Thru','Through')
  for i in range(10,14):
   cell=xlrd.cellname(i,j)
   v=s.cell_value(i,j);r=ref[site,cell]
   assert abs(s.cell_value(i,0)*1440-(480+15*(i-10)))<1e-6
   assert key(r)==(site,approach,move) and v==int(r['original'])
   assert r['interval'].startswith('08:%02d'%((i-10)*15))
   rows.append([site,approach,move,date,r['interval'],cell,int(v)])
  assert s.cell_value(14,j)==sum(s.cell_value(i,j) for i in range(10,14))
assert len(rows)==len(ref)==192
save('observations','site approach movement date interval cell count',rows)
Path('workbook.sha256').write_text(hashlib.sha256(file.read_bytes()).hexdigest()+'  '+file.name+'\n')
print('Verified 192 cells and 48 movement totals',sum(r[-1] for r in rows))
