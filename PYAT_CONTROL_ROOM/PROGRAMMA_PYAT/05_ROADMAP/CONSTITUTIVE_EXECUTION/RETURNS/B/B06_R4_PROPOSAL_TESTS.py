"""Hostile/positive court of B06 proposed two-file extension; not owner adoption."""
from B06_R4_COURT import *

class ProposedCourt(unittest.TestCase):
    def test_numeric_overflow_refused(self):
        for number in ('1e999','-1e999','9.9E+9999','NaN','Infinity'):
            raw=('{"id":"a","nested":{"value":'+number+'}}\n').encode()
            with self.assertRaisesRegex(ValueError,'NONFINITE_JSON_NUMBER'):a.load(raw,'id',a.blob(raw))
        self.assertEqual(a.strict_json('{"value":1.25e1}'),{'value':12.5})

    def test_actual_frontier_src04_matches_build(self):
        agenda=(ROOT/'cuts'/a.BASE/v.AGENDA).read_bytes()
        for side in (0,1):
            s=rows(v.SEAMS,side);i=rows(v.INDEX,side);lock=a.source_lock(v.SEAMS,side)
            x=v.frontier(s,i,'PYAT:ASTRA:N4',lock,a.blob,agenda,a.BASE,limit=100,source='SRC04')
            for entry in x['residuals']['items']:
                self.assertEqual(entry['source_specific'],a.project(s[entry['id']],'BUILD','SRC04')['source_specific'])
            c=next(x for x in x['residuals']['items'] if x['id']=='S-C11')['source_specific']
            if side:
                expected=s['S-C11'][1]['operational_currentness_r1']['source_specific']['SRC04']['holds_by_mode']['query']
                self.assertEqual(c['record']['holds_by_mode']['query'],expected);self.assertEqual(len(expected),4)
                print('actual query holds',expected)
            else:self.assertIsNone(c['record'])
        unknown=v.frontier(s,i,'S-C11',lock,a.blob,agenda,a.BASE,source='NO_SUCH_SOURCE')['residuals']['items'][0]['source_specific']
        self.assertEqual(unknown['grade'],'NO_RECORD_AT_THIS_CUT_NOT_DENIAL');self.assertIsNone(unknown['record'])

    def test_all_164_impact_actual_scope_and_contract_conserved(self):
        for side in (0,1):
            s=rows(v.SEAMS,side);i=rows(v.INDEX,side);lock=a.source_lock(v.SEAMS,side)
            for k,(_,r) in s.items():
                x=v.impact(s,i,k,lock,a.blob)['relations']['items'][0]['actual_recorded']
                for f in ('emitted_contract_or_artifact','compatibility_and_scope'):self.assertEqual(x[f],r['actual'][f])
                self.assertEqual(x['recorded_version_cut'],r['current']['version_cut'])
                self.assertEqual(x['recorded_this_worker_tests'],r['current']['this_worker_tests'])

    def test_verified_receipt_and_injected_blob(self):
        for name,table in [('B03_I03_PROPOSAL.json',v.SEAMS),('B03_S04_4_PROPOSAL.json','COMPONENT_STATUS.jsonl')]:
            p=a.strict_json((ROOT/'a'/name).read_bytes());rr=rows(table,1);lock=a.source_lock(table,1)
            def reader(c,path):return lookup(ROOT,'show',c+':'+path)
            def run(q,read=reader):return v.receive_preview(rr,q,lock,a.blob,a.same_value,evidence_reader=read)
            good=run(p);baseline=v.receive_preview(rr,p,lock,a.blob,a.same_value)
            self.assertEqual(good['preview_semantic_sha256'],baseline['preview_semantic_sha256'])
            self.assertEqual(good['evidence_verification'],'EXACT_LOCATOR_BYTES_CHECKED__QUALIFICATION_NOT_PROMOTED')
            self.assertFalse(good['execution_authorized']);self.assertFalse(good['production_certified'])
            for field,value,error in [('blob','0'*40,'WRONG_EVIDENCE_BLOB'),('commit','0'*40,'EVIDENCE_BYTES_UNAVAILABLE'),('path','../bad','INVALID_EVIDENCE_PATH'),('path','no-such/receipt','EVIDENCE_BYTES_UNAVAILABLE')]:
                bad=copy.deepcopy(p);bad['evidence'][0][field]=value
                with self.assertRaisesRegex(ValueError,error):run(bad)
            bad=copy.deepcopy(p);bad['evidence'].append(copy.deepcopy(p['evidence'][0]))
            with self.assertRaisesRegex(ValueError,'DUPLICATE_EVIDENCE_LOCATOR'):run(bad)
            with self.assertRaisesRegex(ValueError,'WRONG_EVIDENCE_BLOB'):run(p,lambda c,path:b'changed')

    def test_actual_cli_with_detached_exact_input_replay(self):
        # Use actual CLI parser/entrypoint. Only git show is replayed; no fake solver.
        from contextlib import redirect_stdout,redirect_stderr
        from io import StringIO
        def cli(*args):
            out=StringIO()
            with patch.object(sys,'argv',['cei_slice.py',str(ROOT),*args]),patch.object(a,'git',lookup),redirect_stdout(out):a.main()
            return json.loads(out.getvalue())
        f=cli('FRONTIER','--id','S-C11','--source','SRC04')
        self.assertEqual(len(f['residuals']['items'][0]['source_specific']['record']['holds_by_mode']['query']),4)
        before=cli('FRONTIER','--id','S-C11')
        self.assertNotIn('source_specific',before['residuals']['items'][0])
        for name,table in [('B03_I03_PROPOSAL.json',v.SEAMS),('B03_S04_4_PROPOSAL.json','COMPONENT_STATUS.jsonl')]:
            x=cli('RECEIVE','--table',table,'--proposal',str(ROOT/'a'/name),'--verify-evidence')
            self.assertEqual(x['evidence_verification'],'EXACT_LOCATOR_BYTES_CHECKED__QUALIFICATION_NOT_PROMOTED')
        with redirect_stderr(StringIO()),self.assertRaises(SystemExit):cli('BUILD','--verify-evidence')

if __name__=='__main__':unittest.main(verbosity=2)
