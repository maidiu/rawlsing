"""Finite bodily means produced in the native mixed continuing-life owner."""
import tempfile,unittest
from pathlib import Path
from copy import deepcopy
from continuing_life_r52 import ContinuingLife,recovery_period_realization
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.bodily_vulnerability import history

class Historical:
    def __init__(self):self.requests=[]
    def call(self,r):
        self.requests.append(deepcopy(r));c=r['context'];t=c['clock'];prev=r['previous']
        retro=None if prev is None else {'batch_id':prev['batch_id'],'history_hash':prev['history_hash'],'event_ids':[e['event_id'] for e in prev['events']], 'impressions':[{'event_id':e['event_id'],'interpretations':[]} for e in prev['events']]}
        return {'retrospective':retro,'prospective':None if r['mode']=='TERMINAL' else [
            {'event_id':f'rest-{len(self.requests)}-{i}','event_time':t+i+1,'operation':'CONTINUE_ACTOR_LIFE','source_refs':[c['source_ref']],
            'participants':[a],'circumstances':{'policies':{a:{'actions':[{'action':'REST'},{'action':'WAIT'}],'formation':{'base':'NONE','rules':[]}}}}}
            for i,a in enumerate(('father','neighbor','mother'))]}

class ForbiddenLive:
    def __init__(self):self.calls=0
    def call(self,r):self.calls+=1;raise AssertionError('ordinary material reproduction attempted provider')

class MaterialMeansContinuation(unittest.TestCase):
    def arm(self,folder,inputs,funded):
        from test_h62_m2_reproduced_bodily_means import fixture
        from test_h47_m2_bodily_livelihood import semantic,wage_source
        folder.mkdir();db=folder/'native.sqlite';historical=Historical();live=ForbiddenLive()
        def open_rt():return ConstitutiveRuntime(str(db),semantic=semantic({}))
        rt=open_rt();w,people=fixture(inputs)
        if funded:w['accounts']['father']=.25
        rt.ledger.initialize(w,people)
        rows=[wage_source(rt,aid,0,20,1) for aid in ('father','neighbor')]
        def operator(rt):return ContinuingLife(rt,folder/'operator','father',historical_provider=historical,live_provider=live,sourcefree_attested=True,period_catalog={'wage':rows})
        try:
            s=operator(rt)
            try:s.historical_checkpoint();s.finish_history()
            finally:s.close()
            start=rt.ledger.world()[1]['clock'];prior_public=deepcopy(rt.ledger.world()[1]['public_history'])
        finally:rt.close()
        rt=open_rt();s=operator(rt)
        try:
            result=s.continue_absent_mixed_until(start+4,ordinary_span=10,detail_beats=1,max_segments=24,period_ref='wage')
            self.assertEqual(result['status'],'MODELED_HISTORY_CUT_REACHED');self.assertEqual(result['provider_attempts'],0)
            self.assertEqual(live.calls,0);self.assertEqual(len(historical.requests),2)
            w=rt.ledger.world()[1];self.assertEqual(w['public_history'],prior_public)
            self.assertEqual(w['sites']['workshop']['recovery_stock'],inputs)
            self.assertEqual(w['sites']['workshop']['stock'],0.)
            products=[q['recovery_production'] for q in result['ordinary_realizations'] if 'recovery_production' in q]
            self.assertTrue(products);self.assertEqual(sum(q['recovery_output_units'] for q in products),inputs)
            self.assertEqual(sum(q['stock_input_consumed'] for q in products),inputs)
            self.assertEqual(sum(q['modeled_labor_hours'] for q in products),8.)
            self.assertEqual(len({z['receipt'] for q in products for z in q['product_receipts']}),sum(len(q['product_receipts']) for q in products))
            self.assertEqual([q['ordinary_realization']['recovery_production'] for q in s.receipts() if q.get('ordinary_realization',{}).get('recovery_production')],products)
            periods={p['id']:p for p in w['historical_periods']}
            for proof in products:
                period=periods[proof['native_period_ref']];self.assertEqual(recovery_period_realization(period,w),proof)
                bad=deepcopy(period);bad['recovery_production_period_refs'].append('fabricated')
                with self.assertRaises(ValueError):recovery_period_realization(bad,w)
            history(w);self.assertTrue(rt.verify()['valid']);before=rt.ledger.actor('father')[1]['body']['rest'];native=deepcopy(rt.ledger.events());snap=(w,rt.ledger.actors())
        finally:s.close();rt.close()
        rt=open_rt()
        try:
            self.assertEqual((rt.ledger.world()[1],rt.ledger.actors()),snap)
            # Explicit research intervention, NOT independent actor choice or an R52 mode transition.
            out=rt.step('father',requested_action='USE_BODILY_SUPPORT',object_ref='recovery-resource')
            success=bool(inputs and funded)
            self.assertEqual(out['status'],'PERFORMED' if success else 'BLOCKED')
            if inputs and not funded:self.assertEqual(out['objective_outcome'],'BODILY_SUPPORT_PAYMENT_UNFUNDED')
            if success:self.assertGreater(rt.ledger.actor('father')[1]['body']['rest'],before)
            else:self.assertLessEqual(rt.ledger.actor('father')[1]['body']['rest'],before)
            self.assertEqual(rt.ledger.world()[1]['sites']['workshop']['recovery_stock'],inputs-1 if success else inputs)
            self.assertEqual(rt.ledger.events()[:len(native)],native);history(rt.ledger.world()[1]);self.assertTrue(rt.verify()['valid'])
            print('MATERIAL_MEANS',inputs,funded,{'segments':len(products),'output':sum(q['recovery_output_units'] for q in products),'labor_hours':sum(q['modeled_labor_hours'] for q in products),'ordinary_provider_calls':live.calls,'later_support':out['status'],'rest_before':before,'rest_after':rt.ledger.actor('father')[1]['body']['rest']},flush=True)
        finally:rt.close()
    def test_finite_material_means(self):
        with tempfile.TemporaryDirectory() as d:
            for inputs in (0,3):
                for funded in (False,True):
                    with self.subTest(inputs=inputs,funded=funded):self.arm(Path(d)/f'{inputs}-{funded}',inputs,funded)
if __name__=='__main__':unittest.main(verbosity=2)
