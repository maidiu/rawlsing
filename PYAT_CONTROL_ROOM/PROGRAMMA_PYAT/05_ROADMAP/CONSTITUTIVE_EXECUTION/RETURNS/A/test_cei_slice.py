import unittest
from cei_slice import blob, load, delta, project

class SliceTests(unittest.TestCase):
    def test_lossless_and_order(self):
        raw = b'{"id":"b","value":2}\r\n{"id":"a","value":1}'
        out = load(raw, 'id', blob(raw))
        self.assertEqual(b''.join(x[0] for x in out.values()), raw)
        self.assertEqual(list(out), ['b','a'])
    def test_wrong_pin_and_mutation_restore(self):
        raw = b'{"id":"a"}\n'
        with self.assertRaisesRegex(ValueError,'WRONG_BLOB'):
            load(raw.replace(b'a',b'b'),'id',blob(raw))
        self.assertIn('a',load(raw,'id',blob(raw)))
    def test_duplicate_identity(self):
        raw = b'{"id":"a"}\n{"id":"a"}\n'
        with self.assertRaisesRegex(ValueError,'DUPLICATE'):
            load(raw,'id',blob(raw))
    def test_comparison_does_not_merge(self):
        a=b'{"id":"a","x":1}\n{"id":"b"}\n'
        b=b'{"id":"a","x":2}\n{"id":"c"}\n'
        self.assertEqual(delta(load(a,'id',blob(a)),load(b,'id',blob(b))),dict(rows=[2,2],added=['c'],removed=['b'],changed=['a']))
    def test_conditional_and_no_authority(self):
        r=dict(edge_id='S-F1F4',current={'status':'PARTIAL'},original_requiredness='IF',original_predicate='learned family only',required_output='facts',required_input='release',actual={'first_import_call_or_absence':'unknown'},smallest_next_work='test reader',functional_succession_r3={'selection_status':'reference','qualification':'sourcefree','remaining':['native held']})
        self.assertEqual(project((b'',r),'INTENT')['predicate'],'learned family only')
        for view in ('INTENT','STATE','BUILD'):
            out=project((b'',r),view)
            self.assertFalse(out['execution_authorized']);self.assertFalse(out['production_certified'])
        self.assertEqual(project((b'',r),'STATE')['actual'],r['actual'])

if __name__=='__main__':unittest.main()
