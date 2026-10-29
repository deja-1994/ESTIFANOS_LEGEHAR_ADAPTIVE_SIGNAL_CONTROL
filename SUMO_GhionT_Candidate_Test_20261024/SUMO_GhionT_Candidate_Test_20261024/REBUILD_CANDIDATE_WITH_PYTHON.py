from pathlib import Path
import re, xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parent
source=ROOT/'A_ORIGINAL.rou.xml'; output=ROOT/'B_CANDIDATE_no_reverse_GhionT.rou.xml'
old='757843852 719482779 151483792#0 -160945735'
new='757843852 719482779 151483792#0'
s=source.read_text(encoding='utf-8')
pattern=r'<flow\s+[^>]*\bid="Ghion_T"[^>]*/>'
found=list(re.finditer(pattern,s))
assert len(found)==1, 'Unexpected Ghion_T count'
m=found[0];old_tag=m.group(0)
assert 'via="'+old+'"' in old_tag, 'Unexpected original route; aborting'
new_tag=old_tag.replace('via="'+old+'"','via="'+new+'"',1)
output.write_text(s[:m.start()]+new_tag+s[m.end():],encoding='utf-8')
a={x.get('id'):dict(x.attrib) for x in ET.parse(source).getroot().findall('flow')}
b={x.get('id'):dict(x.attrib) for x in ET.parse(output).getroot().findall('flow')}
assert len(a)==len(b)==42
for k in a:
    x=a[k].copy();y=b[k].copy()
    if k=='Ghion_T':
        assert x.pop('via')==old and y.pop('via')==new
    assert x==y, k
print('Saved candidate:',output,'\nVerified: only Ghion_T via changed; 42 flow definitions preserved.')
