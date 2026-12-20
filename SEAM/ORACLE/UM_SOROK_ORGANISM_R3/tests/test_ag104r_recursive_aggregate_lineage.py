"""Actual aggregate-origin undertaking, repeated own course, new settled dose.
The original practice, end, trial and later exercise remain distinct; source
cuts are derived views only. No direct state injection of acquired psyche.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests import test_ag104r_h133_ordinary_end as fixture
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import newborn,blank_world
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.mediated_efficacy import settled_aggregate_practice_witness
from um_sorok_organism.ordinary_course_formation import ordinary_course_world_standing
from um_sorok_organism.release_course_election import ordinary_own_course_options
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.historical_formation import historical_form_standing

class RecursiveAggregateLineage(unittest.TestCase):
    def test_actual_two_generations_and_severed_earlier_source(self):
        self.run_lineage()

    def run_lineage(self, dispatch=None):
        with TemporaryDirectory() as d:
            db=Path(d)/'life';f=fixture.JoinedOrdinaryCourse();state={'action':'SIGNAL','phase':'plain','project':None,'source':None,'end':None};offers=[]
            def baseline_policy(task,p):
                if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                if task=='prospective_course_election':
                    rows=[q['option'] for q in p['options'] if q['scope']=='ORDINARY_OWN' and q['option']['project_ref']==state['project']]
                    self.assertEqual(len(rows),1);return {'task':task,'selected_option_ids':[rows[0]['option_id']]}
                if task=='actor_attempt':
                    if state['phase']=='trial':
                        q,=[q for q in p.get('possible_end_trials',[]) if q.get('possible_end_ref')==state['end']]
                        return {'task':task,'possible_end_trial_id':q['trial_id']}
                    if state['phase'] in ('exercise','formation'):
                        q,=[q for q in p.get('practical_options',[]) if q.get('project_id')==state['project'] and q.get('operation')=='PRACTICE' and not q['world_request'].get('material_object_ref') and not q['world_request'].get('addressed_party_ref')]
                        return {'task':task,'practical_option_id':q['option_id']}
                    if state['phase']=='later':
                        rows=[q for q in p['options'] if q.get('action')=='PRACTICE' and 'recursive_play' in q.get('basis',[])]
                        return {'task':task,'action':'PRACTICE' if rows else 'WAIT'}
                    return {'task':task,'action':state['action']}
                if task=='development':
                    if state['phase']=='notice':
                        rows=[q for q in p.get('historically_possible_ordinary_course_ends',[]) if q['source'].get('practice_ref')==state['source']]
                        self.assertEqual(len(rows),1);q=rows[0]
                        return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END','possible_object':'Explore again '+state['source'],'possible_means':['PRACTICE'],'cue_terms':[],'perceived_cue_ref':q['perceived_cue_ref'],'ordinary_course_end_basis':q}]}
                    if state['phase']=='takeup':
                        rows=[q for q in p.get('historically_possible_ordinary_course_takeups',[]) if q['possible_end_ref']==state['end']]
                        self.assertEqual(len(rows),1);return {'task':task,'candidates':rows}
                    if state['phase']=='exercise':
                        rows=[q for q in p.get('historically_possible_recurrent_routines',[]) if q['basis']['project_ref']==state['project'] and q['basis']['operation']=='PRACTICE']
                        if rows:return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':rows[0]['basis'],'window_days':4,'hours_per_active_day':1.,'provisional_exposure_fraction':1.}]}
                    if state['phase']=='formation':
                        rows=[q for q in p.get('historically_possible_aggregate_practice_formations',[]) if q['practice_ref']==state['source']]
                        self.assertEqual(len(rows),1);q=rows[0];offers.append(deepcopy(q));e=p['experience'];sign=next(c for c in e['perceived_cues'] if c['id']==q['current_sign_ref'])
                        return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{'id':'recursive_play','kind':'PRACTICE','content':'Familiar bodily exploration','cues':[sign['kind']],'enables':['PRACTICE'],'scope':{'locations':['home']},'access':'tacit'},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['current_sign_ref']],'prior_episode_refs':[q['prior_episode_ref']],'source_form_refs':[],'aggregate_practice_basis_ref':q['id'],'aggregate_recruitment_mode':'INHABITED_LOCAL_CONTEXT'}}]}
                    return {'task':task,'candidates':[]}
                raise AssertionError(task)
            def policy(task,p):
                expected=baseline_policy(task,p)
                return expected if dispatch is None else dispatch(task,p,expected)
            svc=ValidatingSemanticService(CallbackLLMProvider(policy));r=ConstitutiveRuntime(str(db),semantic=svc)
            def actor():return r.ledger.actor('nadia')[1]
            def world():return r.ledger.world()[1]
            def rest():
                r.step('nadia',requested_action='REST');r.step('nadia',requested_action='REST')
            def project_from(source):
                state.update(source=source,action='PRACTICE',phase='plain');rest();state['phase']='notice'
                x=r.step('nadia');self.assertEqual((x['attempt'],x['status']),('PRACTICE','PERFORMED'))
                e,=[e for e in actor()['possible_ends'] if (e.get('ordinary_course_end_basis') or {}).get('source',{}).get('practice_ref')==source];state.update(end=e['id'],phase='trial')
                x=r.step('nadia');self.assertEqual((x['attempt'],x['status']),('PRACTICE','PERFORMED'))
                state['phase']='takeup';x=r.step('nadia');self.assertEqual(x['status'],'PERFORMED');state['phase']='plain'
                p,=[p for p in actor()['projects'] if p.get('possible_end_ref')==e['id']];state['project']=p['id'];return p
            def native_period(project):
                state['phase']='plain';rest();state['phase']='exercise'
                for i in range(3):
                    x=r.step('nadia');self.assertEqual((x['attempt'],x['status']),('PRACTICE','PERFORMED'))
                state['phase']='plain'
                p,=[p for p in actor()['projects'] if p['id']==project['id']];self.assertEqual(len(p['recurrent_routines']),1)
                n=len(actor()['practice_exposures']);pub=deepcopy(world()['public_history'])
                # Four-day native routine; elect two hours without any extra authored envelope.
                period=r.background(2,[],electing_actor_ids=['nadia'])['period']
                self.assertEqual(world()['public_history'],pub)
                q,=actor()['practice_exposures'][n:];self.assertEqual(q['practice_project_ref'],project['id'])
                self.assertEqual(q['modeled_practice_hours'],2.0)
                self.assertIsNotNone(settled_aggregate_practice_witness(world(),actor(),q['id']))
                return q,period
            try:
                w=blank_world();w['sites']['home']['ordinary_lived_course']=LIVED_COURSE_POLICY
                r.ledger.initialize(w,[newborn('nadia','Nadia')]);r.step('nadia')
                p=f.source(r,'SIGNAL',f.anchor(r,'SIGNAL'),100);r.background(100,[p]);state['action']='PRACTICE';r.step('nadia')
                p=f.source(r,'PRACTICE',f.anchor(r,'PRACTICE'),20);r.background(20,[p]);root=next(q for q in actor()['practice_exposures'] if q['operation']=='PRACTICE')
                first=project_from(root['id']);q1,p1=native_period(first)
                # Expire the first recurrence without attributing new exercise; next typed undertaking has its own three actual anchors.
                r.background(2,[])
                second=project_from(q1['id']);self.assertNotEqual(first['id'],second['id']);q2,p2=native_period(second)
                self.assertEqual(len(actor()['projects']),2)
                state.update(phase='plain',source=q2['id']);rest();state['phase']='formation';r.step('nadia');state['phase']='plain'
                a=actor();w=world();form=a['forms']['recursive_play'];self.assertTrue(historical_form_standing(materialize(a,w),form));self.assertEqual(len(offers),1)
                # All three exact positive world histories are necessary to final formation, independently of stored actor history.
                for ref in (root['id'],q1['id'],q2['id']):
                    with self.subTest(cut=ref):
                        cut=deepcopy(w);period=next(p for p in cut['historical_periods'] if ref in p['qualified_aggregate_practice_refs']);cut['historical_time_allocations']=[x for x in cut['historical_time_allocations'] if x['id']!=period['qualified_material_time_allocation_ref']]
                        self.assertIsNone(settled_aggregate_practice_witness(cut,a,q2['id']))
                        view=materialize(a,cut);self.assertIn('recursive_play',view.forms);self.assertFalse(historical_form_standing(view,view.forms['recursive_play']))
                # Earlier typed takeup is a constitutive dependency; an unrelated
                # practice exposure is not. Both are independently derived views.
                cut=deepcopy(a)
                next(p for p in cut['projects'] if p['id']==first['id'])['takeup_evidence']={}
                self.assertIsNone(settled_aggregate_practice_witness(w,cut,q2['id']))
                other=deepcopy(a)
                other['practice_exposures']=[q for q in other['practice_exposures'] if q['operation']!='SIGNAL']
                self.assertIsNotNone(settled_aggregate_practice_witness(w,other,q2['id']))
                snap=(r.ledger.world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(str(db),semantic=svc);self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                self.assertIsNotNone(settled_aggregate_practice_witness(world(),actor(),q2['id']));r.step('nadia',requested_action='WAIT');state['phase']='later';x=r.step('nadia');self.assertEqual(x['attempt'],'PRACTICE');self.assertTrue(r.verify()['valid'])
                return {'world':world(),'actors':r.ledger.actors(),'events':r.ledger.events(),'verification':r.verify()}
            finally:r.close()
