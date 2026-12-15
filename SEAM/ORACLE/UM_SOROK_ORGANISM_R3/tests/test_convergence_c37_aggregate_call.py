"""Separate actual caregiver period and child-owned later call significance."""
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.types import adult,newborn,blank_world,digest
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY,require_regulation_admission_sources
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.constitution import materialize
from um_sorok_organism.plural_care_paths import choose_one_grounded_plural_acquisition

class AggregateCall(unittest.TestCase):
    def test_particular_period_origin_and_later_call(self):
        for mode in ('relief','unfinished','decline','abstain','forge'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                state={'stage':'train','count':0}
                def cb(task,p):
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    aid=p['actor']['id'];stage=state['stage']
                    if task=='prospective_course_election':
                        q,=[q for q in p['options'] if q['scope']=='ORDINARY_OWN' and q['option']['operation']=='FEED']
                        return {'task':task,'selected_option_ids':[] if mode=='abstain' else [q['option']['option_id']]}
                    if task=='actor_attempt':
                        if aid=='mother' and stage=='train':
                            q,=[q for q in p['practical_options'] if q['operation']=='FEED' and q.get('project_id')=='care' and q.get('selected_feeding_source')=='GIVER_HELD_FOOD']
                            return {'task':task,'practical_option_id':q['option_id']}
                        if aid=='mother' and stage=='call' and p.get('requesting_actor')=='nadia':return {'task':task,'action':'WAIT' if mode=='unfinished' else 'CARE'}
                        if aid=='nadia' and stage=='call':
                            q,=[q for q in p['practical_options'] if q.get('grounds_status')=='HISTORICALLY_ACQUIRED_CO_REGULATION' and q['world_request']['addressed_party_ref']=='mother']
                            self.assertEqual(q['particular_care_affective_currents_analytic_only']['status'],'WITHHOLD')
                            return {'task':task,'practical_option_id':q['option_id']}
                        return {'task':task,'action':'WAIT'}
                    if task!='development':raise AssertionError(task)
                    if aid=='mother' and stage=='train':
                        rows=[q for q in p.get('historically_possible_recurrent_routines',[]) if q['basis']['operation']=='FEED']
                        return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':30,'hours_per_active_day':1.,'provisional_exposure_fraction':1.,'food_units_per_active_day':1.} for q in rows]}
                    if aid!='nadia':return {'task':task,'candidates':[]}
                    if stage=='acquire':return {'task':task,'candidates':choose_one_grounded_plural_acquisition(p.get('historically_possible_plural_care',[]))}
                    kind='RECEIVED_PARTICULAR_CARE' if stage=='train' else ('PARTICULAR_CALL_NONRESPONSE_AFFECT' if mode=='unfinished' else 'PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT')
                    rows=[q for q in p.get('historically_possible_lived_affects',[]) if q['source_kind']==kind]
                    if stage=='train' and state['count']:return {'task':task,'candidates':[]}
                    if stage not in ('train','call'):return {'task':task,'candidates':[]}
                    q,=rows;state['count']+=1
                    if stage=='call' and mode=='decline':return {'task':task,'candidates':[]}
                    q=deepcopy(q)
                    if stage=='call' and mode=='forge':q['particular_call_relief_source']['exercised_coregulation_source']['aggregate_origin_care_refs']=['invented']
                    return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':q,'affect_name':'particular significance','personal_sense':'This relation can matter differently in this experience.','course_orientation':'WITHHOLD' if stage=='train' else 'APPROACH'}]}
                r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
                try:
                    w=blank_world();w['sites']['home']['ordinary_lived_course']=LIVED_COURSE_POLICY;w['holdings']={'mother':{'food':8.}}
                    m=adult('mother','Mother');m['projects']=[{'id':'care','object':'nourishment','means':['CARE','FEED'],'addressed_party_ref':'nadia','status':'active'}]
                    n=newborn('nadia','Nadia');n['body'].update(comfort=.12,nutrition=.15)
                    r.ledger.initialize(w,[m,n])
                    for _ in range(3):self.assertEqual(r.step('mother')['status'],'PERFORMED')
                    n0=r.ledger.actor('nadia')[1];root,=[f for f in n0['forms'].values() if f.get('lived_affect')]
                    before=r.ledger.world()[1];state['stage']='period';period=r.background(4,[],electing_actor_ids=['mother'])
                    n=r.ledger.actor('nadia')[1];after=r.ledger.world()[1]
                    self.assertEqual(n['experienced_care_events'],n0['experienced_care_events']);self.assertEqual(after['public_history'],before['public_history'])
                    self.assertFalse(n['co_regulation_orientations'])
                    if mode=='abstain':
                        self.assertFalse(n['undergone_care_periods']);self.assertFalse(after['material_provisioning_periods']);self.assertEqual(after['holdings'],before['holdings'])
                        self.assertTrue(r.verify()['valid']);continue
                    exposure,=n['undergone_care_periods'];self.assertEqual(exposure['historical_exposure_kind'],'MODELED_BODILY_PROVISIONING')
                    self.assertEqual(after['material_provisioning_periods'][-1]['consumed_food_units'],4.)
                    state['stage']='acquire';self.assertEqual(r.step('nadia',requested_action='ORIENT')['status'],'PERFORMED')
                    o,=r.ledger.actor('nadia')[1]['co_regulation_orientations'];self.assertEqual(o['source_care_period_refs'],[exposure['id']])
                    state['stage']='call'
                    if mode=='forge':
                        snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                        with self.assertRaises(ValueError):r.step('nadia')
                        self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap);self.assertTrue(r.verify()['valid']);continue
                    x=r.step('nadia');self.assertEqual((x['attempt'],x['status']),('SIGNAL','PARTIAL' if mode=='unfinished' else 'PERFORMED'))
                    n=r.ledger.actor('nadia')[1];w=r.ledger.world()[1];later=[f for f in n['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('source_kind') in ('PARTICULAR_CALL_NONRESPONSE_AFFECT','PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT')]
                    self.assertEqual(len(later),int(mode!='decline'))
                    if later:
                        f=later[0];b=f['lived_affect']['basis'];self.assertEqual(n['forms'][root['id']],root)
                        if mode=='unfinished':self.assertEqual(b['particular_call_nonresponse_source']['original_aggregate_care_basis'],[{'period_ref':exposure['id'],'period_digest':digest(exposure)}])
                        else:self.assertEqual(b['particular_call_relief_source']['exercised_coregulation_source']['aggregate_origin_care_refs'],[exposure['id']])
                        self.assertTrue(lived_affect_standing(materialize(n,w),f))
                        for k in ('historical_periods','historical_time_allocations','material_provisioning_periods'):
                            cut=deepcopy(w);cut[k]=[]
                            self.assertFalse(lived_affect_standing(materialize(n,cut),f));self.assertTrue(lived_affect_standing(materialize(n,cut),root))
                            with self.assertRaisesRegex(ValueError,'LIVED_CARE_DESCENDANT_UNQUALIFIED_WORLD_SOURCE'):require_regulation_admission_sources(cut,n,[{'kind':'ADD_FORM','formation_basis':{'source_form_refs':[f['id']]}}])
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
