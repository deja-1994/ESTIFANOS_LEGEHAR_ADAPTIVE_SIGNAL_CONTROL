"""Synthetic unit/fixture checks only. Does not run SUMO or generate research data."""
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
import sys, unittest
from recount_b179 import bucket, metadata, recount, load

class BoundaryTests(unittest.TestCase):
    def test_limits(self):
        self.assertEqual([bucket(t) for t in (0,939.5,940,1839.5,1840,2740,3640,4539.5,4540,7199.5)],
                         [None,None,940,940,1840,2740,3640,3640,None,None])
    def test_source_horizon(self):
        with self.assertRaises(ValueError):
            metadata(b'<!-- <end value="8140"/> --><routes/>')
    def test_gap(self):
        with TemporaryDirectory() as td:
            p=Path(td)/'no_data.xml'
            p.write_bytes(b'<routes/>')
            with self.assertRaisesRegex(ValueError,'missing 11084'):
                recount(p,Path(td)/'results')
            self.assertFalse((Path(td)/'results').exists())
    def test_protect_existing_directory(self):
        with TemporaryDirectory() as td:
            with self.assertRaisesRegex(ValueError,'existing path protected'):
                recount(Path(td)/'absent.xml',Path(td))

def fixture(source):
    # Exercise the parser end to end with deliberately artificial timestamps.
    # Set all edge times to one timestamp per vehicle. Never retain these results.
    with TemporaryDirectory() as td:
        root=ET.parse(source)
        for veh in root.findall('vehicle'):
            p=veh.find('route')
            timestr='940' if float(veh.get('depart'))<940 else '4540'
            p.set('exitTimes',' '.join([timestr]*len(p.get('edges').split())))
            veh.set('arrival',timestr)
        dest=Path(td)/'synthetic.xml'
        root.write(dest,encoding='utf-8')
        out=Path(td)/'synthetic_recount'
        info=recount(dest,out)
        if info['window_passages']!=4062 or info['window_passages_pre_scheduled']!=4062:
            raise AssertionError('Wrong pre-scheduled or boundary counts')
        if not info['legacy_mismatches']:raise AssertionError('Legacy mismatch not detected')
        for name,n in [('events',20146),('comparison_168',168),('approaches_15min',48),
                       ('approaches_hourly',12),('sites_hourly',3),('sites_15min',12)]:
            rows=load(out,name)
            if len(rows)!=n: raise AssertionError(name)
            if name!='events' and (sum(int(r['observed']) for r in rows)!=16266 or
                                  sum(int(r['simulated']) for r in rows)!=4062):raise AssertionError(name)
        print('Synthetic full-size fixture passed. Temporary results discarded.')
if __name__=='__main__':
    if len(sys.argv)>1:fixture(Path(sys.argv.pop(1)))
    unittest.main()

