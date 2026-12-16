"""Local profiler mechanics; not execution of the CEI candidate."""
from pathlib import Path
import json
import tempfile
import unittest
import profile_workloads as p

class TestProfile(unittest.TestCase):
    def setup(self, base, text):
        root=base/'candidate';root.mkdir();name=p.WORKLOADS['science'][0]
        (root/name).write_text(text)
        manifest=root/'CEI_EFFECTIVE_SOURCE.json'
        manifest.write_text(json.dumps({'files':{name:p.blob((root/name).read_bytes())}}))
        return root,p.blob(manifest.read_bytes())
    def run_profile(self,root,sha,out,mode='both',timeout=30):
        return p.run(root,out,sha,'local fixture',['science'],1,mode,timeout,10)
    def test_plain_profile_and_candidate_hotspot(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d);root,sha=self.setup(base,'def work():\n    return sum(range(1000))\ndef test_work():\n    assert work()==499500\n')
            out=base/'result';self.assertEqual(self.run_profile(root,sha,out),0)
            rec=json.loads((out/'receipt.json').read_text());self.assertEqual([r['returncode'] for r in rec['runs']],[0,0])
            prof=rec['runs'][1];self.assertTrue((out/prof['profile']).is_file())
            self.assertTrue(any(r['function'][2]=='work' for r in prof['statistics']['candidate_calls']))
            self.assertEqual([x['outcome'] for x in prof['phases']],['passed']*3)
    def test_failed_test_not_success(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d);root,sha=self.setup(base,'def test_failure():\n    assert False\n');out=base/'result'
            self.assertEqual(self.run_profile(root,sha,out,'profile'),1)
            row=json.loads((out/'receipt.json').read_text())['runs'][0]
            self.assertEqual(row['returncode'],1);self.assertTrue(any(x['outcome']=='failed' for x in row['phases']))
    def test_timeout(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d);root,sha=self.setup(base,'import time\ndef test_slow():\n    time.sleep(10)\n');out=base/'result'
            self.assertEqual(self.run_profile(root,sha,out,'plain',1),1)
            self.assertTrue(json.loads((out/'receipt.json').read_text())['runs'][0]['timeout'])
    def test_changed_pin_and_unpinned_source(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d);root,sha=self.setup(base,'def test_ok():pass\n')
            with self.assertRaisesRegex(ValueError,'manifest blob'):p.source_cut(root,'0'*40)
            (root/'other.py').write_text('pass\n')
            with self.assertRaisesRegex(ValueError,'unpinned'):p.source_cut(root,sha)
            (root/'other.py').unlink();(root/p.WORKLOADS['science'][0]).write_text('changed\n')
            with self.assertRaisesRegex(ValueError,'source blob'):p.source_cut(root,sha)
    def test_refuse_output_in_candidate(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d);root,sha=self.setup(base,'def test_ok():pass\n')
            with self.assertRaisesRegex(ValueError,'outside'):self.run_profile(root,sha,root/'result')

if __name__=='__main__':unittest.main(verbosity=2)
