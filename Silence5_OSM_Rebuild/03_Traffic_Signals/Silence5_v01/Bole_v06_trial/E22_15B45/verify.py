from pathlib import Path
from collections import Counter
import csv, xml.etree.ElementTree as ET, hashlib
root=Path(__file__).resolve().parent
def rows(name):
    with (root/name).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
for rec in rows('checksums.csv'):
    p=root/rec['file']
    if hashlib.sha256(p.read_bytes()).hexdigest()!=rec['sha256']:
        raise ValueError('Changed input '+str(p))
for case in ['B43','B44']:
    d=root/case
    edges={(x.get('from'),x.get('to')) for x in ET.parse(d/'Critical.net.xml').findall('connection')}
    routes={}
    for x in ET.parse(d/'Silence5.rou.xml').findall('vehicle'):
        r=tuple(x.find('route').get('edges').split())
        if not r or x.get('id') in routes or any(pair not in edges for pair in zip(r,r[1:])):
            raise ValueError(x.get('id'))
        routes[x.get('id')]=r
    focus={k for k,r in routes.items() if r[0]=='Mexico-Incoming' and r[-1]=='Gotera-Outgoing'}
    if len(routes)!=8506 or len(focus)!={'B43':147,'B44':94}[case] or focus!={x.get('id') for x in ET.parse(d/'Mexico_Gotera.rou.xml').findall('vehicle')}:
        raise ValueError(case)
    print(case,len(routes),'vehicles',len(set(routes.values())),'distinct paths',len(focus),'Mexico to Gotera')
print('Inputs and scheduled connections verified. No simulation performed by this script.')
