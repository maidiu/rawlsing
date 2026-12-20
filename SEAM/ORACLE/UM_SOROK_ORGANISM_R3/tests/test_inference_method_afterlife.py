"""An acquired method becomes a source of a different symbolic power.

Reuse the exact H48 owner's continuing H18/H19 actual-child course; extend
its existing callback, not its developmental construction or scientific law.
"""
import unittest,tempfile
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import compose,materialize,actor_access
from um_sorok_organism.historical_routine_reorganization import method_formation_sources_standing
from live_turn_port_r38 import LiveTurnSession
from continuing_life_r52 import ordinary_realization
import test_h18_m1_developmental_reconstitution as h18
import test_h19_m1_cross_setting_regulation as h19

class NoProvider:
    def __init__(self):self.calls=0
    def call(self,request):
        self.calls+=1
        raise AssertionError('ordinary reproduction requested a model')

class MethodAfterlife(unittest.TestCase):
    def test_acquired_method_new_symbolic_power_continues(self):
        completed=[]
        def after(db):
            provider=NoProvider();calls=[]
            def semantic(task,p):
                calls.append(task)
                if task=='expression':return {'task':task,'surface':'Look here.'}
                if task=='development':return {'task':task,'candidates':[]}
                if task=='actor_attempt':
                    rows=[q for q in p.get('practical_options',[]) if q.get('project_id')=='new-cultural-activity' and q.get('operation')=='SPEAK']
                    if len(rows)==1:return {'task':task,'practical_option_id':rows[0]['option_id']}
                    return {'task':task,'action':'WAIT'}
                raise AssertionError(task)
            service=ValidatingSemanticService(CallbackLLMProvider(semantic))
            def open_rt():return ConstitutiveRuntime(str(db),semantic=service)
            def offered(a,w):
                return [q for x in compose(materialize(a,w),actor_access(a,w)).candidate_actions
                        for q in x.get('practical_alternatives',[]) if q.get('project_id')=='new-cultural-activity' and q.get('operation')=='SPEAK']
            rt=open_rt()
            try:
                a=rt.ledger.actor('nadia')[1];w=rt.ledger.world()[1];clock=w['clock']
                form=deepcopy(a['forms']['new-cultural-form']);formation=form['historical_formation']
                self.assertTrue(method_formation_sources_standing(a,formation));self.assertEqual(len(offered(a,w)),1)
                source,=formation['regulatory_method_uses']
                with tempfile.TemporaryDirectory() as tmp:
                    session=LiveTurnSession(rt,provider,Path(tmp)/'live.sqlite',sourcefree_attested=True)
                    try:row=session.continue_mixed_segment(clock+1,cadence_origin=clock,ordinary_span=1,detail_beats=1)
                    finally:session.close()
                self.assertFalse(row['provider_attempted']);self.assertEqual(provider.calls,0);self.assertEqual(calls,[])
                seg,=row['segments'];proof=ordinary_realization(rt,seg)
                self.assertTrue(proof['native_course_receipts']);self.assertTrue(proof['revision_material_applications'])
                a=rt.ledger.actor('nadia')[1];w=rt.ledger.world()[1]
                self.assertEqual(a['forms']['new-cultural-form'],form)
                self.assertTrue(method_formation_sources_standing(a,formation));self.assertEqual(len(offered(a,w)),1)
                # Same native state except the exact historical aggregate support
                # of this derived form, in a detached read only. No state write.
                bad=deepcopy(a);routine=next(r for p in bad['projects'] for r in p.get('recurrent_routines',[]) if r['id']==source['routine_ref'])
                receipt=next(q for q in routine['modeled_course_receipts'] if q['period_ref']==source['period_ref'])
                bad['practice_exposures']=[e for e in bad['practice_exposures'] if e['id'] not in receipt['own_aggregate_effect_refs']]
                self.assertFalse(method_formation_sources_standing(bad,formation));self.assertFalse(offered(bad,w))
                ancestry=deepcopy(rt.ledger.events());snapshot=(w,rt.ledger.actors())
            finally:rt.close()
            rt=open_rt()
            try:
                self.assertEqual((rt.ledger.world()[1],rt.ledger.actors()),snapshot)
                # Controlled actor-local semantic callback, not proof of
                # endogenous selection or live-model adequacy.
                outcome=rt.step('nadia');self.assertEqual((outcome['attempt'],outcome['status']),('SPEAK','PERFORMED'))
                self.assertEqual(rt.ledger.events()[:len(ancestry)],ancestry)
                self.assertTrue(rt.verify()['valid']);self.assertTrue(calls)
                print('ACQUIRED_METHOD_AFTERLIFE',{'ordinary_ticks':1,'ordinary_provider_calls':provider.calls,
                    'own_course_receipts':len(proof['native_course_receipts']),
                    'revision_applications':len(proof['revision_material_applications']),
                    'later_actual_operation':outcome['attempt'],'later_semantic_tasks':len(calls)},flush=True)
                completed.append(True)
            finally:rt.close()
        h18.DevelopmentalReconstitution().child_course(lambda db:h19.CrossSettingRegulation().continue_child(db,after))
        self.assertEqual(completed,[True])

if __name__=='__main__':unittest.main(verbosity=2)
