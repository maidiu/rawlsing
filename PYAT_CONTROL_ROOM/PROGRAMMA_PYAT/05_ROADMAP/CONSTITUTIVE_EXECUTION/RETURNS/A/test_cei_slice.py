import unittest
from cei_slice import blob, load, delta, project, field_delta, field_summary, row_diff, source_lock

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

    def test_preimage_conservation(self):
        a={'actual':{'reader':'old','array':[1,2]},'held':False,'gone':None}
        b={'actual':{'reader':'new','array':[2,1],'fresh':0},'held':0}
        changes=list(field_delta(a,b))
        self.assertEqual({tuple(c['path']):c['kind'] for c in changes}, {
            ('actual','array'):'replaced',('actual','fresh'):'added',('actual','reader'):'replaced',
            ('gone',):'removed',('held',):'replaced'})
        self.assertEqual(changes[2],dict(path=['actual','reader'],kind='replaced',old='old',new='new'))
        self.assertEqual(list(field_delta(a,a)),[])
        self.assertEqual(list(field_delta([True],[1]))[0]['kind'],'replaced')
    def test_summary_expansion(self):
        a={'x':(b'',{'id':'x','reader':'old'}),'y':(b'',{'id':'y'})}
        b={'x':(b'',{'id':'x','reader':'new','proof':'candidate'}),'z':(b'',{'id':'z'})}
        self.assertEqual(field_summary(a,b),dict(added=1,removed=0,replaced=1,replacement_locations=[dict(id='x',path=['reader'])]))
        self.assertEqual(row_diff(a,b,'x')['fields'][1],dict(path=['reader'],kind='replaced',old='old',new='new'))
        self.assertEqual(row_diff(a,b,'y')['kind'],'removed_record')
        self.assertEqual(row_diff(a,b,'z')['kind'],'added_record')
        with self.assertRaisesRegex(ValueError,'UNKNOWN_NATIVE_ID'):
            row_diff(a,b,'missing')
    def test_distinct_cut_policies(self):
        a=source_lock('CURRENT_SEAM_STATES.jsonl',0);b=source_lock('CURRENT_SEAM_STATES.jsonl',1)
        self.assertNotEqual(a['cut'],b['cut']);self.assertNotEqual(a['blob'],b['blob'])
        self.assertEqual(b['policy'],'UNRECEIVED_NAMED_CANDIDATE')
    def test_recorded_executor_not_selection(self):
        r=dict(edge_id='S-C11',current={},actual={},smallest_next_work='held',functional_succession_r3={
            'selection_status':'historical reference','golddust':{'priority':'reference','reference':{},
            'common_executor':{'frontier':{'head':'old'}},'paused':{}}})
        out=project((b'',r),'BUILD')
        self.assertEqual(out['golddust']['common_executor_selection'],'NOT_ESTABLISHED_BY_THIS_VIEW')
        self.assertEqual(out['golddust']['common_executor']['head'],'old')
        self.assertFalse(out['execution_authorized'])

if __name__=='__main__':unittest.main()
