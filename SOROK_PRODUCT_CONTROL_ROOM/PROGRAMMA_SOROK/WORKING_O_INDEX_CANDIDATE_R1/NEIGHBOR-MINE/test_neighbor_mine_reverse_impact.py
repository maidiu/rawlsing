"""Discriminating controls for the native read-only reverse-impact extension."""
import unittest,sqlite3,json,hashlib,subprocess,sys,os
from pathlib import Path
from neighbor_mine_org import Graph,DDL
from neighbor_mine_reverse_impact import constructional_reverse_impact
from neighbor_mine import conn,sha

class ReverseImpactTests(unittest.TestCase):
    def test_exact_paths_and_holds(self):
        c=sqlite3.connect(':memory:');c.execute('PRAGMA foreign_keys=ON');c.executescript(DDL);g=Graph();r=[{'cut':'fixture'}]
        src='ACTUAL:fixture.py::work';other='ACTUAL:other.py::work';stale='ACTUAL:old.py::work';a='ACTUAL-REL:R87:fixture';b='ACTUAL-REL:R87:unrelated';x='CORRESPONDENCE:R87:fixture';y='TRANSFORMATION:R87:fixture';z='TRANSFORMATION:R87:unrelated';j='REL:R87:shared'
        for i in (src,other,stale):g.add(i,'actual_function',{},'fixture',r)
        g.add(a,'relation',{},'fixture',r,'actual_causal_relation',[(src,'reader',True),(stale,'old_reader',True)])
        g.add(b,'relation',{},'fixture',r,'actual_causal_relation',[(other,'reader',True)])
        g.add(stale,'actual_function',{'changed':True},'fixture',r)
        g.add(x,'comparison',{},'fixture',r,'required_actual_correspondence',[(a,'actual_relation_witness',True)])
        g.add(y,'transformation',{'remaining':'work'},'fixture',r,'construction_residual',[(x,'correspondence_basis',True)])
        g.add(z,'transformation',{'remaining':'other'},'fixture',r,'construction_residual',[(b,'actual_relation_basis',True)])
        g.add(j,'relation',{},'fixture',r,'proposed_shared_construction_relationship',[(y,'existing_transformation_exact_member',True),(z,'existing_transformation_exact_member',True),('UNKNOWN','qualified_related_front',True)])
        for t,rows in g.rows().items():
            if rows:c.executemany('INSERT INTO '+t+' VALUES('+','.join('?' for _ in rows[0])+')',rows)
        def ids(out,k):return [e['record']['id'] for e in out[k]['entries']]
        out=constructional_reverse_impact(c,src,10,0)
        self.assertEqual(ids(out,'transformations'),[y]);self.assertEqual(ids(out,'shared_relationships'),[j]);self.assertNotIn(b,ids(out,'actual_context'));self.assertNotIn(z,ids(out,'transformations'))
        self.assertEqual(out['held_route_count'],1) # explicit unresolved shared front, not fabricated dependency
        out=constructional_reverse_impact(c,stale,10,0);self.assertEqual(out['transformations']['total'],0);self.assertEqual(out['held_routes'][0]['route'][0]['binding']['disposition'],'HISTORICAL_PIN_DIVERGED_REVIEW_REQUIRED')
        out=constructional_reverse_impact(c,j,10,0);self.assertEqual(ids(out,'transformations'),[y,z]);self.assertEqual(out['interfront_dependencies']['total'],0)
        c.close()
    def test_native_read_only_queries(self):
        bundle=Path(os.environ.get('NM_REVERSE_TEST_BUNDLE',Path(__file__).parent));db=bundle/'neighbor_mine.sqlite';before=sha(db.read_bytes());d=sha((bundle/'MANIFEST.json').read_bytes());cmd=[sys.executable,'-B',str(Path(__file__).with_name('neighbor_mine.py')),'impact',str(bundle)]
        def run(i,*extra,expected=d):return subprocess.run(cmd+[i,'--organization','--org-limit','1','--max-chars','500000','--expected-package-manifest-sha256',expected,*extra],capture_output=True,text=True)
        trust=run('REL:R87:G4_B31_RECOVERY:trust');self.assertEqual(trust.returncode,0,trust.stderr);t=json.loads(trust.stdout)['constructional_reverse_impact'];self.assertEqual(t['transformations']['total'],3);self.assertEqual(t['correspondence']['total'],10)
        c=conn(db);focus='ACTUAL:SEAM/ORACLE/UM_SOROK_ORGANISM_R3/um_sorok_organism/constitution.py::_positive_reachability';o=constructional_reverse_impact(c,focus,30,0);self.assertGreater(o['transformations']['total'],0);self.assertGreater(o['correspondence']['total'],0);self.assertTrue(any('MINE_B41' in e['record']['id'] or 'B41' in e['record']['id'] for e in o['transformations']['entries']));c.close()
        a=run('A0');self.assertEqual(a.returncode,0,a.stderr);self.assertEqual(json.loads(a.stdout)['original_function']['id'],'A0')
        for i,msg in [('NO_SUCH_ORIGINAL','ID_NOT_IN_PINNED_ORIGINAL_REGISTRY'),('REL:R87:NO_SUCH_RELATION','ORG_FOCUS_NOT_LOCATED_NO_ABSENCE_CLAIM')]:
            r=run(i);self.assertNotEqual(r.returncode,0);self.assertIn(msg,r.stderr)
        r=run('REL:R87:G4_B31_RECOVERY:trust',expected='0'*64);self.assertNotEqual(r.returncode,0);self.assertIn('EXTERNAL_PACKAGE_MANIFEST_MISMATCH',r.stderr)
        self.assertEqual(before,sha(db.read_bytes()))
if __name__=='__main__':unittest.main()
