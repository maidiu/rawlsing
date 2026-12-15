"""Actual caregiver valuation, distinct from the child's own experience."""
from copy import deepcopy
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
from tests.test_material_provisioning_r16 import family
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY
from um_sorok_organism.prospective_course_selection import prospective_course_packet,_particular_caregiver_affect

class ParticularCaregiverAffect(unittest.TestCase):
    def test_own_particular_feeding_affect_and_election(self):
        for mode in ('approach','withhold','nonformation'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                stage={'n':0,'offers':[]}
                def policy(task,p):
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    aid=p['actor']['id']
                    if task=='actor_attempt':
                        if aid!='mother':return {'task':task,'action':'WAIT'}
                        if stage['n']==4:stage['micro_options']=deepcopy(p['practical_options'])
                        q,=[q for q in p['practical_options'] if q['operation']=='FEED'
                            and q.get('project_id')=='care:mother'
                            and q['world_request']['addressed_party_ref']=='nadia'
                            and q.get('selected_feeding_source')=='GIVER_HELD_FOOD']
                        return {'task':task,'practical_option_id':q['option_id']}
                    if task=='development':
                        if aid!='mother':return {'task':task,'candidates':[]}
                        if stage['n']==0:
                            return {'task':task,'candidates':[{'kind':'REORGANIZE_PROJECT','project_id':'care:mother',
                                'expected_difference':{'feature':'My particular feeding of Nadia','direction':'UNKNOWN','sign_tags':['feed']}}]}
                        if stage['n']==1:return {'task':task,'candidates':[]}
                        if stage['n']==2:
                            q=next(q for q in p['historically_possible_delayed_appraisals'] if q['expectation_ref']==stage['expectation'])
                            return {'task':task,'candidates':[{'kind':'APPRAISE_EXPECTED_DIFFERENCE','expectation_ref':q['expectation_ref'],
                                'perceived_cue_ref':q['source_perceived_cue_ref'],'appraisal':'ACTOR_INTERPRETS_SUPPORTED'}]}
                        q,=[q for q in p['historically_possible_recurrent_routines'] if q['basis']['operation']=='FEED']
                        rows=[q for q in p['historically_possible_activity_affects']
                              if q['expectation_ref']==stage['expectation'] and q['object_affect_ref'] is None]
                        self.assertTrue(rows)
                        # The exact own performed-feed sign, not another's sign.
                        refs={c['id'] for c in p['experience']['perceived_cues'] if c.get('kind')=='performed_feed' and c.get('source_actor')=='mother'}
                        b=next(q for q in rows if q['current_cue_ref'] in refs)
                        candidates=[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':30,
                            'hours_per_active_day':1.,'provisional_exposure_fraction':1.,'food_units_per_active_day':1.}]
                        if mode!='nonformation':
                            candidates.append({'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b,'affect_name':'particular lived significance',
                                'personal_sense':'A provisional personal valuation of this actual undertaking.',
                                'course_orientation':mode.upper()})
                        return {'task':task,'candidates':candidates}
                    if task=='prospective_course_election':
                        row,=[q for q in p['options'] if q['scope']=='ORDINARY_OWN' and q['option']['operation']=='FEED']
                        stage['offers'].append(deepcopy(row))
                        return {'task':task,'selected_option_ids':[] if mode=='withhold' else [row['option']['option_id']]}
                    raise AssertionError(task)
                r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
                try:
                    w,a=family();w['positions'].clear();w['sites']['home']['ordinary_lived_course']=LIVED_COURSE_POLICY
                    a['mother']['projects'][0]['addressed_party_ref']='nadia'
                    a['nadia']['body']['nutrition']=.15;w['holdings']={'mother':{'food':8.}}
                    r.ledger.initialize(w,list(a.values()))
                    # Configure an expectation through an actual own act;
                    # only the next actually selected course constitutes its origin.
                    self.assertEqual(r.step('mother')['status'],'PERFORMED')
                    self.assertFalse(r.ledger.actor('mother')[1]['expectations'])
                    for n in range(1,4):
                        stage['n']=n;self.assertEqual(r.step('mother')['status'],'PERFORMED')
                        if n==1:
                            e,=[e for e in r.ledger.actor('mother')[1]['expectations'] if e['project_id']=='care:mother']
                            stage['expectation']=e['id']
                    m=r.ledger.actor('mother')[1];n=r.ledger.actor('nadia')[1];w=r.ledger.world()[1]
                    row,=[q for q in prospective_course_packet(w,m,2)['options'] if q['scope']=='ORDINARY_OWN' and q['option']['operation']=='FEED']
                    opt=row['option'];c=row['course_constitution'];process=w['routine_source_registry'][opt['source_ref']]['process']
                    affs=c.get('course_affective_organizations',[])
                    self.assertEqual([a['course_orientation'] for a in affs],[] if mode=='nonformation' else [mode.upper()])
                    if affs:
                        aff=affs[0];self.assertTrue(_particular_caregiver_affect(m,aff,opt,process))
                        for changed in ({**process,'recipient':'father'},{**process,'supply_origin':'SHARED_SITE_FOOD'}):
                            self.assertFalse(_particular_caregiver_affect(m,aff,opt,changed))
                        cut=deepcopy(m);cut['participation_history']=[]
                        self.assertFalse(_particular_caregiver_affect(cut,aff,opt,process))
                        self.assertFalse(_particular_caregiver_affect(n,aff,opt,process))
                    # Micro selection and the period selector use one scope.
                    stage['n']=4;state=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                    r.plan('mother')
                    self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),state)
                    micros=[q for q in stage['micro_options'] if q.get('project_id')=='care:mother']
                    owned,=[q for q in micros if q.get('operation')=='FEED' and q.get('selected_feeding_source')=='GIVER_HELD_FOOD']
                    shared,=[q for q in micros if q.get('operation')=='FEED' and q.get('selected_feeding_source')=='SHARED_SITE_FOOD']
                    self.assertEqual(owned.get('course_affective_organizations',[]),affs)
                    self.assertFalse(shared.get('course_affective_organizations'))
                    self.assertEqual([b['affect_ref'] for b in owned.get('particular_caregiver_affect_bindings',[])],[a['id'] for a in affs])
                    self.assertFalse(any(q.get('course_affective_organizations') for q in micros if q['operation']=='CARE'
                        or (q['operation']=='FEED' and q.get('selected_feeding_source') is None)))
                    self.assertFalse(n.get('undergone_care_periods'))
                    before=deepcopy(w);r.background(2,[],electing_actor_ids=['mother']);after=r.ledger.world()[1]
                    self.assertEqual(after['public_history'],before['public_history'])
                    self.assertEqual(len(stage['offers']),1)
                    self.assertEqual(stage['offers'][0]['course_constitution'],c)
                    self.assertEqual(after['holdings']['mother']['food'],4. if mode=='withhold' else 2.)
                    self.assertEqual(len(r.ledger.actor('nadia')[1]['undergone_care_periods']),int(mode!='withhold'))
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
