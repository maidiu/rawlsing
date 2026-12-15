"""Actual aggregate bodily care can participate in later particular affect.
The parent's labor and the child's personal meaning remain different owners.
No fabricated daily encounters, attachment inference or guaranteed reply.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_material_provisioning_r16 import family
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY, require_regulation_admission_sources
from um_sorok_organism.plural_care_paths import choose_one_grounded_plural_acquisition
from um_sorok_organism.co_regulation_history import sourcefree_co_regulation_proposal
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.constitution import materialize,actor_access,compose

class AggregateParticularCareAffect(unittest.TestCase):
    def test_qualified_care_and_qualified_provision_into_distinct_optional_affect(self):
        for mode in ('care_accept','feed_accept','feed_decline','feed_forged','feed_unnamed_prior','care_unfinished','feed_unfinished','feed_unfinished_decline','feed_unfinished_forged','feed_unfinished_unnamed_prior'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                unfinished='unfinished' in mode
                unnamed=mode.endswith('unnamed_prior')
                forged=mode.endswith('forged')
                declined=mode.endswith('decline')
                stage={'phase':'origin','offers':[]}
                def policy(task,p):
                    aid=p['actor']['id'] if task!='expression' else None
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    if task=='actor_attempt':
                        if stage['phase']=='call' and aid=='mother' and p.get('requesting_actor')=='nadia':
                            return {'task':task,'action':'WAIT' if unfinished else 'CARE'}
                        if stage['phase']=='call' and aid=='nadia':
                            rows=[q for q in p.get('practical_options',[]) if q.get('grounds_status')=='HISTORICALLY_ACQUIRED_CO_REGULATION' and q['world_request']['addressed_party_ref']=='mother']
                            self.assertEqual(len(rows),1)
                            self.assertEqual(rows[0]['particular_care_affective_currents_analytic_only']['status'],'WITHHOLD')
                            return {'task':task,'practical_option_id':rows[0]['option_id']}
                        return {'task':task,'action':'WAIT'}
                    if task!='development':raise AssertionError(task)
                    if aid!='nadia':return {'task':task,'candidates':[]}
                    if stage['phase']=='acquire':
                        if unnamed:
                            return {'task':task,'candidates':sourcefree_co_regulation_proposal(p.get('historically_possible_co_regulation',[]))}
                        return {'task':task,'candidates':choose_one_grounded_plural_acquisition(p.get('historically_possible_plural_care',[]))}
                    kind='RECEIVED_PARTICULAR_CARE' if stage['phase']=='origin' else ('PARTICULAR_CALL_NONRESPONSE_AFFECT' if unfinished else 'PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT')
                    rows=[q for q in p.get('historically_possible_lived_affects',[]) if q['source_kind']==kind]
                    if stage['phase']=='call':stage['offers']=deepcopy(rows)
                    if not rows or stage['phase'] not in ('origin','call') or (stage['phase']=='call' and declined):
                        return {'task':task,'candidates':[]}
                    self.assertEqual(len(rows),1)
                    b=deepcopy(rows[0])
                    if stage['phase']=='call' and forged:
                        if unfinished:b['particular_call_nonresponse_source']['original_aggregate_care_basis'][0]['period_ref']='invented'
                        else:b['particular_call_relief_source']['exercised_coregulation_source']['aggregate_origin_care_refs']=['invented']
                    return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b,'affect_name':'particular bodily significance',
                        'personal_sense':'This lived encounter can have a different significance.',
                        'course_orientation':'WITHHOLD' if stage['phase']=='origin' else 'APPROACH'}]}
                r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
                try:
                    w,a=family();w['positions'].clear();w['sites']['home']['ordinary_lived_course']=LIVED_COURSE_POLICY
                    a['nadia']['body']['comfort']=.12;a['nadia']['body']['nutrition']=.15
                    r.ledger.initialize(w,list(a.values()))
                    feeding=mode.startswith('feed')
                    self.assertEqual(r.step('mother',requested_action='FEED' if feeding else 'CARE',target='nadia')['status'],'PERFORMED')
                    n=r.ledger.actor('nadia')[1];root,=[f for f in n['forms'].values() if f.get('lived_affect')]
                    stage['phase']='period';start=r.ledger.world()[1]['clock'];kind='QUALIFIED_MATERIAL_FEEDING' if feeding else 'QUALIFIED_REPRODUCTIVE_CARE'
                    src=r.register_historical_routine_source({'kind':kind,'actor':'mother','location':'home','start_clock':start,'end_clock':start+4,
                        'max_hours_per_active_day':2,'description':'particular actual care fixture'})
                    process={'kind':kind,'actor':'mother','recipient':'nadia','location':'home','source_ref':src['source_ref'],
                        'hours_per_active_day':2.,'provisional_exposure_fraction':1.}
                    if feeding:process.update(supply_origin='SHARED_SITE_FOOD',food_units_per_active_day=.5)
                    before=r.ledger.world()[1]
                    r.background(4,[process])
                    after=r.ledger.world()[1];n=r.ledger.actor('nadia')[1]
                    self.assertEqual(after['public_history'],before['public_history'])
                    self.assertFalse(n['co_regulation_orientations']);self.assertEqual(len(n['experienced_care_events']),1)
                    exposure,=n['undergone_care_periods'];self.assertEqual(exposure['historical_exposure_kind'],'MODELED_BODILY_PROVISIONING' if feeding else 'MODELED_BODILY_CO_REGULATION')
                    stage['phase']='acquire';self.assertEqual(r.step('nadia',requested_action='ORIENT')['status'],'PERFORMED')
                    n=r.ledger.actor('nadia')[1];o,=n['co_regulation_orientations']
                    self.assertEqual(o['source_care_period_refs'],[exposure['id']])
                    self.assertEqual(len(o['source_lived_care_event_refs']),int(not unnamed))
                    stage['phase']='call'
                    if forged:
                        snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                        with self.assertRaises(ValueError):r.step('nadia')
                        self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap)
                        self.assertEqual(len(stage['offers']),1);self.assertTrue(r.verify()['valid']);continue
                    x=r.step('nadia');self.assertEqual((x['attempt'],x['status']),('SIGNAL','PARTIAL' if unfinished else 'PERFORMED'))
                    self.assertEqual(len(stage['offers']),int(not unnamed))
                    n=r.ledger.actor('nadia')[1];w=r.ledger.world()[1]
                    kind='PARTICULAR_CALL_NONRESPONSE_AFFECT' if unfinished else 'PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT'
                    later=[f for f in n['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('source_kind')==kind]
                    self.assertEqual(len(later),int(not declined and not unnamed))
                    if later:
                        f=later[0];b=f['lived_affect']['basis']
                        if unfinished:
                            from um_sorok_organism.types import digest
                            self.assertEqual(b['particular_call_nonresponse_source']['original_aggregate_care_basis'],[{'period_ref':exposure['id'],'period_digest':digest(exposure)}])
                        else:self.assertEqual(b['particular_call_relief_source']['exercised_coregulation_source']['aggregate_origin_care_refs'],[exposure['id']])
                        self.assertEqual(n['forms'][root['id']],root)
                        self.assertEqual(f['lived_affect']['depth'],2)
                        self.assertTrue(lived_affect_standing(materialize(n,w),f))
                        view=r.situated('nadia')
                        rows=[q for o in view['candidate_actions'] for q in o.get('practical_alternatives',[]) if q.get('grounds_status')=='HISTORICALLY_ACQUIRED_CO_REGULATION']
                        self.assertEqual(rows[0]['particular_care_affective_currents_analytic_only']['status'],'UNRESOLVED_PARTICULAR_CONTRADICTION')
                        for key in ('historical_periods','historical_time_allocations','material_provisioning_periods' if feeding else 'reproductive_labor_periods'):
                            cut=deepcopy(w);cut[key]=[]
                            self.assertFalse(lived_affect_standing(materialize(n,cut),f),key)
                            self.assertTrue(lived_affect_standing(materialize(n,cut),root),key)
                            with self.assertRaisesRegex(ValueError,'LIVED_CARE_DESCENDANT_UNQUALIFIED_WORLD_SOURCE'):
                                require_regulation_admission_sources(cut,n,[{'kind':'ADD_FORM','formation_basis':{'source_form_refs':[f['id']]}}])
                        cut=deepcopy(n);cut['co_regulation_orientations'][0]['response_history']=[]
                        self.assertFalse(lived_affect_standing(materialize(cut,w),f))
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
