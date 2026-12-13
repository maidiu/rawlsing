import json
import pathlib
import unittest
import cei_slice as a
import cei_views as v

ROOT=pathlib.Path(__file__).resolve().parents[1]

def rows(table,side=1):
    key,old,new=a.TABLES[table];raw=(ROOT/'cuts'/(a.BASE,a.CANDIDATE)[side]/table).read_bytes()
    return a.load(raw,key,(old,new)[side])

class ViewCourt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seams=rows(v.SEAMS);cls.index=rows(v.INDEX);cls.lock=a.source_lock(v.SEAMS,1)
    def test_n10w_actual_and_required_separate(self):
        result=v.impact(self.seams,self.index,'PYAT:ASTRA:N10W',self.lock,a.blob,limit=100)
        group=next(x for x in result['required_groups'] if x['destination']=='PYAT:ASTRA:N10W')
        self.assertEqual({x['edge'] for x in group['members']},{'ASTRA:REQ:N9:N10W','ASTRA:REQ:N10E:N10W'})
        self.assertEqual(group['satisfaction'],'NOT_ESTABLISHED__NO_CROSS_CUT_OR_GRADE_PROMOTION')
        self.assertFalse(result['execution_authorized'])
        self.assertEqual(result['relations']['total'],sum(result['exact_direct_relation_counts'].values()))
        for e in result['relations']['items']:
            self.assertFalse(e['actual_operation_verified_by_view']);self.assertEqual(e['predicate_evaluation'],'NOT_EVALUATED')
    def test_conditional_not_must_and_reverse(self):
        res=v.impact(self.seams,self.index,'ASTRA:IF:N3:N10E:2',self.lock,a.blob)
        e=res['relations']['items'][0];self.assertEqual(e['relation_kind'],'IF');self.assertIn('Family release',e['predicate'])
        self.assertFalse(any(m['edge']==e['id'] for g in res['required_groups'] for m in g['members']))
        for node,d in [('PYAT:ASTRA:N1','OUTGOING'),('PYAT:ASTRA:N4','INCOMING')]:
            out=v.impact(self.seams,self.index,node,self.lock,a.blob,limit=100)
            self.assertEqual(next(x for x in out['relations']['items'] if x['id']=='S-C11')['direction'],d)
    def test_pagination_and_unknown_label(self):
        whole=v.impact(self.seams,self.index,'PYAT:ASTRA:N4',self.lock,a.blob,limit=100)['relations']['items']
        first=v.impact(self.seams,self.index,'PYAT:ASTRA:N4',self.lock,a.blob,limit=3)['relations']
        self.assertEqual(first['items'],whole[:3]);self.assertEqual(first['next_offset'],3)
        with self.assertRaisesRegex(ValueError,'UNKNOWN_NATIVE_SCOPE'):v.impact(self.seams,self.index,'N10E provider',self.lock,a.blob)
    def test_frontier_exact_occurrences(self):
        agenda=(ROOT/'cuts'/a.BASE/v.AGENDA).read_bytes();out=v.frontier(self.seams,self.index,'PYAT:ASTRA:N4',self.lock,a.blob,agenda,a.BASE,limit=100)
        self.assertEqual(out['agenda']['planning_front'],'UNFILLED_AT_EXACT_DESIGNATED_CUT')
        self.assertFalse(out['execution_authorized'])
        pin=next(x for x in out['shared_exact_frontier_occurrences'] if x['path']=='rawlsing_next/pre553_issued_workload.py')
        self.assertTrue({'S-C11','S-BATCH'}.issubset(pin['edges']))
        self.assertTrue(any({'S-C11','S-I03','S-I05','S-BATCH'}.issubset(x['edges']) for x in out['shared_exact_residual_text']))
        with self.assertRaisesRegex(ValueError,'WRONG_DESIGNATED_AGENDA_BLOB'):v.frontier(self.seams,self.index,'S-C11',self.lock,a.blob,agenda+b'!',a.BASE)
    def test_receive_expected_preimage_and_nonpromotion(self):
        table='COMPONENT_STATUS.jsonl';rec=rows(table);lock=a.source_lock(table,1);raw,r=rec['ROADMAP:S04.4'];before=r['g4_missing_task'];proposal=dict(id=r['id'],source_lock=lock,expected_row_blob=a.blob(raw),field='g4_missing_task',expected_before=before,proposed_after=before+'\nIndependent generated-source component court only.',evidence=[dict(commit='9'*40,path='existing/receipt.md',blob='8'*40,grade='SOURCEFREE_COMPONENT')],justification='Preserve historical and observed separately',adverse='No native or protected proof')
        out=v.receive_preview(rec,proposal,lock,a.blob,a.same_value);self.assertEqual(out['field_delta']['old'],before);self.assertFalse(out['execution_authorized']);self.assertEqual(rec[r['id']][1]['g4_missing_task'],before)
        for key,value,reason in [('source_lock',a.source_lock(table,0),'STALE_OR_CROSS_CUT'),('expected_row_blob','0'*40,'STALE_ROW'),('field','status','FIELD_NOT_EXISTING'),('expected_before','other','STALE_FIELD'),('proposed_after','replacement','HISTORICAL_TEXT_NOT_CONSERVED')]:
            with self.subTest(key=key),self.assertRaisesRegex(ValueError,reason):v.receive_preview(rec,dict(proposal,**{key:value}),lock,a.blob,a.same_value)
        self.assertEqual(v.receive_preview(rec,proposal,lock,a.blob,a.same_value),out)

if __name__=='__main__':unittest.main()
