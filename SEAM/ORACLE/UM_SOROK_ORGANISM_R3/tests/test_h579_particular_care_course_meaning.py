"""H579: native particular feeding course can recruit its own acquired affect."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_material_provisioning_r16 import family
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.prospective_course_selection import prospective_course_packet
from modern_generation_port_r28 import ModernDevelopmentOwner,bind_prospective_policy,policy_check
from developmental_recursion.contracts import EventProposal,RecursionRefusal

class ParticularCareCourseMeaning(unittest.TestCase):
    def test_acquired_parent_care_affect_can_solicit_particular_feeding(self):
        for mode in ('accept','decline','wrong_recipient'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                stage={'phase':'training'}
                def model(task,p):
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    aid=p['actor']['id']
                    if task=='actor_attempt':
                        if aid=='mother' and stage['phase']=='training':
                            q,=[q for q in p['practical_options'] if q['operation']=='FEED' and q.get('project_id')=='care:mother'
                                and q['world_request']['addressed_party_ref']=='nadia' and q.get('selected_feeding_source')=='GIVER_HELD_FOOD']
                            return {'task':task,'practical_option_id':q['option_id']}
                        return {'task':task,'action':'WAIT'}
                    if task!='development':raise AssertionError(task)
                    if aid!='mother':return {'task':task,'candidates':[]}
                    if stage['phase']=='training':
                        rows=[q for q in p.get('historically_possible_recurrent_routines',[]) if q['basis']['operation']=='FEED']
                        return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':30,
                            'hours_per_active_day':1.,'provisional_exposure_fraction':1.,'food_units_per_active_day':1.} for q in rows]}
                    if stage['phase']=='appraise':
                        rows=[q for q in p.get('historically_possible_delayed_appraisals',[]) if q['expectation_ref']==stage['ref']]
                        self.assertTrue(rows)
                        q=rows[0]
                        return {'task':task,'candidates':[{'kind':'APPRAISE_EXPECTED_DIFFERENCE','expectation_ref':q['expectation_ref'],
                            'perceived_cue_ref':q['source_perceived_cue_ref'],'appraisal':'ACTOR_INTERPRETS_SUPPORTED'}]}
                    if stage['phase']=='form':
                        rows=[q for q in p.get('historically_possible_activity_affects',[]) if q['expectation_ref']==stage['ref'] and q['object_affect_ref'] is None]
                        self.assertTrue(rows)
                        if mode!='decline':
                            return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':rows[0],
                                'affect_name':'particular solicitude','personal_sense':"This child\u0027s nourishment matters in this ongoing relation.",'course_orientation':'APPROACH'}]}
                    return {'task':task,'candidates':[]}
                r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,a=family();w['positions'].clear();w['holdings']={'mother':{'food':8.}}
                    a['mother']['projects'][0].update(addressed_party_ref='nadia',expected_difference={'feature':'nourishment','direction':'MORE','sign_tags':['nadia']})
                    r.ledger.initialize(w,list(a.values()))
                    for _ in range(3):self.assertEqual(r.step('mother')['status'],'PERFORMED')
                    mother=r.ledger.actor('mother')[1]
                    stage['ref']=mother['expectations'][0]['id']
                    stage['phase']='appraise';self.assertEqual(r.step('mother')['status'],'PERFORMED')
                    stage['phase']='form';self.assertEqual(r.step('mother')['status'],'PERFORMED')
                    ww=r.ledger.world()[1];mother=r.ledger.actor('mother')[1]
                    packet=prospective_course_packet(ww,mother,2)
                    row,=[q for q in packet['options'] if q['scope']=='ORDINARY_OWN' and q['option']['operation']=='FEED']
                    meaning=row['course_constitution']
                    self.assertEqual(meaning['particular_care_context']['recipient_ref'],'nadia')
                    self.assertEqual(len(meaning.get('course_affective_organizations',[])),int(mode!='decline'))
                    rule={'scope':'ORDINARY_OWN','operation':'FEED','course':'OTHER','recipient_ref':'father' if mode=='wrong_recipient' else 'nadia',
                          'course_affect_matches':[{'expectation_ref':stage['ref'],'orientation':'APPROACH'}]}
                    self.assertEqual(bind_prospective_policy([rule],packet),[row['option']['option_id']] if mode=='accept' else [])
                    cut=deepcopy(packet);cut['situated']['currents']=[]
                    self.assertEqual(bind_prospective_policy([rule],cut),[])
                    with self.assertRaises(RecursionRefusal):
                        policy_check({'prospective_courses':[{'scope':'ORDINARY_OWN','operation':'CARE','course':'OTHER','recipient_ref':'nadia','received_provision':{'result':'FULL_DELIVERY'}}]})
                    owner=ModernDevelopmentOwner(r,'mother',str(Path(d)/'checkpoint'),sourcefree_attested=True)
                    try:
                        before=owner.snapshot()
                        proposal=EventProposal('particular-nourishment',before.clock+3,'CONTINUE_ACTOR_LIFE',(owner.source_ref,),('mother',),
                            {'policies':{'mother':{'actions':[{'action':'WAIT'}],'prospective_courses':[rule]}}},{'mode':'ACTUAL','span':2})
                        result=owner.realize('particular-nourishment',proposal,before)
                        self.assertEqual(result.status,'REALIZED')
                        after=r.ledger.world()[1]
                        rows=after.get('material_provisioning_periods',[])
                        self.assertEqual(len(rows),int(mode=='accept'))
                        if rows:self.assertEqual((rows[0]['recipient'],rows[0]['consumed_food_units']),('nadia',2.))
                        self.assertEqual(after['holdings']['mother']['food'],ww['holdings']['mother']['food']-(2. if mode=='accept' else 0.))
                        self.assertTrue(r.verify()['valid'])
                    finally:owner.close()
                finally:r.close()
