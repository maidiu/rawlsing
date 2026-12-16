"""Real cProfile reverse graph and Python mkdir trace on pinned local fixtures."""
from pathlib import Path
from tempfile import TemporaryDirectory
from time import sleep
import cProfile,json,os,pstats,unittest
import profile_causal as c
from profile_workloads import blob

class Tests(unittest.TestCase):
    def fixture(self,base,source):
        root=base/'candidate';root.mkdir();f=root/'test_fixture.py';f.write_text(source)
        manifest=root/'CEI_EFFECTIVE_SOURCE.json';manifest.write_text(json.dumps({'files':{f.name:blob(f.read_bytes())}}))
        return root,blob(manifest.read_bytes())
    def test_real_graph(self):
        with TemporaryDirectory() as d:
            base=Path(d);root,sha=self.fixture(base,'def test_ok():pass\n');prof=base/'run.pstats'
            def inner():
                p=base/'fresh';p.mkdir();p.mkdir(exist_ok=True)
            def middle(n):
                if n:middle(n-1)
                else:inner()
            def outer():middle(3)
            pr=cProfile.Profile();pr.runcall(outer);pr.dump_stats(str(prof))
            out=base/'graph.json';r=c.analyze(root,sha,'fixture',prof,out,['posix.mkdir'],8,100)
            g=r['graphs'][0];self.assertEqual(g['matched'],1);self.assertEqual(g['targets'][0]['calls'],2)
            self.assertTrue({'mkdir','inner','middle','outer'}<={e['caller'][2] for e in g['edges']})
            self.assertEqual(len({(tuple(e['caller']),tuple(e['callee'])) for e in g['edges']}),len(g['edges']))
            self.assertNotIn(str(base),out.read_text())
            self.assertEqual(c.hash_file(prof),r['profile_sha256'])
            stats=pstats.Stats(str(prof)).stats
            tiny=c.caller_graph(stats,root,'posix.mkdir',1,1);self.assertTrue(tiny['truncated']);self.assertEqual(len(tiny['edges']),1)
            with self.assertRaises(FileExistsError):c.analyze(root,sha,'fixture',prof,out,['posix.mkdir'],8,100)
            self.assertEqual(c.caller_graph(stats,root,'does-not-exist')['matched'],0)
    def test_real_subprocess_trace(self):
        with TemporaryDirectory() as d:
            base=Path(d);root,sha=self.fixture(base,'''from pathlib import Path
import pytest

def required_stage(tmp_path):
    p=tmp_path/'unique-stage';p.mkdir();p.mkdir(exist_ok=True)
    q=tmp_path/'file';q.write_text('x')
    with pytest.raises(FileExistsError):q.mkdir()
    with pytest.raises(FileNotFoundError):(tmp_path/'absent'/'child').mkdir()

def test_publish(tmp_path):required_stage(tmp_path)
''')
            out=base/'result';self.assertEqual(c.trace_run(root,sha,'fixture',out,[],['test_fixture.py::test_publish'],30),0)
            r=json.loads((out/'receipt.json').read_text());self.assertEqual(r['postcheck'],'PASS');self.assertEqual(r['returncode'],0)
            trace=json.loads((out/'mkdir.json').read_text());self.assertEqual(trace['dropped'],0)
            owned=[x for x in trace['stacks'] if any(s[0]=='test_fixture.py' and s[2]=='required_stage' for s in x['stack'])]
            counts={}
            for x in owned:
                for k,v in x['outcomes'].items():counts[k]=counts.get(k,0)+v['calls']
            self.assertEqual(counts,{'RETURNED':1,'EEXIST':2,'OTHER_ERROR':1})
            self.assertNotIn('unique-stage',(out/'mkdir.json').read_text());self.assertNotIn(str(base),(out/'mkdir.json').read_text())
            self.assertEqual([v['outcome'] for v in json.loads((out/'phases.json').read_text())],['passed']*3)
    def test_overflow_and_original_error(self):
        with TemporaryDirectory() as d:
            root=Path(d);t=c.MkdirTrace(root,depth=1,cap=1);f=t.wrap(os.mkdir)
            f(root/'a')
            with self.assertRaises(FileExistsError):f(root/'a')
            r=t.report();self.assertEqual(r['totals']['RETURNED']['calls'],1);self.assertEqual(r['totals']['EEXIST']['calls'],1)
            self.assertEqual(r['overflow']['EEXIST']['calls'],1);self.assertEqual(r['dropped'],0)
    def test_pin_and_failure(self):
        with TemporaryDirectory() as d:
            base=Path(d);root,sha=self.fixture(base,'def test_bad():assert False\n')
            with self.assertRaises(ValueError):c.trace_run(root,sha,'fixture',base/'bad',[],['-q'],10)
            with self.assertRaises(ValueError):c.trace_run(root,sha,'fixture',root/'bad',[],['test_fixture.py'],10)
            out=base/'fail';self.assertEqual(c.trace_run(root,sha,'fixture',out,[],['test_fixture.py'],30),1)
            r=json.loads((out/'receipt.json').read_text());self.assertEqual(r['returncode'],1);self.assertEqual(r['postcheck'],'PASS')
            self.assertTrue(any(x['outcome']=='failed' for x in json.loads((out/'phases.json').read_text())))
            (root/'test_fixture.py').write_text('changed')
            with self.assertRaises(ValueError):c.trace_run(root,sha,'fixture',base/'changed',[],['test_fixture.py'],10)
    def test_timeout(self):
        with TemporaryDirectory() as d:
            base=Path(d);root,sha=self.fixture(base,'import time\ndef test_slow():time.sleep(10)\n');out=base/'timeout'
            self.assertEqual(c.trace_run(root,sha,'fixture',out,[],['test_fixture.py'],1),1)
            self.assertTrue(json.loads((out/'receipt.json').read_text())['timeout'])

if __name__=='__main__':unittest.main(verbosity=2)
