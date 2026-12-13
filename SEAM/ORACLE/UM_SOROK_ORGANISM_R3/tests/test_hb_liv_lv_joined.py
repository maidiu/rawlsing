"""Proposed joined native court; controlled semantic policies, no human claims.

Actual independently selected addressed acts, other actor's receipt, appraisal,
optional first-order affect, then a later actual course. Not an autonomous
human life experiment. No external model calls.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.types import adult,blank_world,canonical
from um_sorok_organism import particular_expectation as h


SENSE='I can still want companionship after a particular disappointing exchange.'


class HBParticularJoined(unittest.TestCase):
    def arm(self,db,take):
        ctl={'phase':'origin','actor':'a','recipient':'b'}
        def policy(task,p):
            aid=p.get('actor',{}).get('id');phase=ctl['phase']
            if task=='expression':
                self.assertNotIn(SENSE,canonical(p))
                words={'origin':'Would you like to talk for a while?',
                       'unrelated':'I have a little time.',
                       'appraise':'Not today.',
                       'affect':'I have a few minutes now.',
                       'later':'Would you like some ordinary company?'}.get(phase,'Ordinary life.')
                if p.get('expression_phase')=='LEXICAL_REALIZATION_BEFORE_EXPERIENCE':
                    return {'task':task,'speech':words,'surface':words}
                return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if p.get('requesting_actor') or aid!=ctl['actor']:
                    return {'task':task,'action':'WAIT'}
                if phase=='idle':return {'task':task,'action':'REST'}
                opts=[q for q in p.get('addressed_lexical_options',[])
                      if q.get('project_id')=='talk:'+aid and q['world_request']['operation']=='SPEAK']
                if phase=='later':
                    b,=[q for q in opts if q['world_request']['addressed_party_ref']=='b']
                    c,=[q for q in opts if q['world_request']['addressed_party_ref']=='c']
                    self.assertTrue(b.get('particular_address_appraisals'))
                    self.assertFalse(c.get('particular_address_appraisals'))
                    self.assertEqual(bool(b.get('particular_address_affective_organizations')),take)
                    self.assertFalse(c.get('particular_address_affective_organizations'))
                    ctl['later_option']=deepcopy(b if take else c)
                    return {'task':task,'practical_option_id':ctl['later_option']['option_id']}
                rows=[q for q in opts if q['world_request']['addressed_party_ref']==ctl['recipient']]
                self.assertEqual(len(rows),1,(aid,phase,opts))
                return {'task':task,'practical_option_id':rows[0]['option_id']}
            self.assertEqual(task,'development')
            if aid!='a':return {'task':task,'candidates':[]}
            rows=[q for q in p.get('historically_possible_delayed_appraisals',[])
                  if q.get('particular_address_appraisal_basis')]
            if phase=='unrelated':self.assertFalse(rows)
            if phase=='appraise':
                row,=[q for q in rows if q['expectation_ref']==ctl['expectation']]
                self.assertEqual(row['particular_address_appraisal_basis']['sign']['source_actor'],'b')
                return {'task':task,'candidates':[{'kind':'APPRAISE_EXPECTED_DIFFERENCE',
                         'expectation_ref':row['expectation_ref'],'perceived_cue_ref':row['source_perceived_cue_ref'],
                         'appraisal':'ACTOR_INTERPRETS_DISAPPOINTED'}]}
            if phase=='affect':
                q,=[q for q in p.get('historically_possible_activity_affects',[])
                    if q.get(h.KEY) and q['expectation_ref']==ctl['expectation']]
                ctl['offered']=deepcopy(q)
                if take:return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':q,
                    'affect_name':'renewed interest with uncertainty','personal_sense':SENSE,'course_orientation':'APPROACH'}]}
            return {'task':task,'candidates':[]}

        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        def runtime():return ConstitutiveRuntime(str(db),semantic=svc)
        rt=runtime()
        def actor():return rt.ledger.actor('a')[1]
        def exp():return next(e for e in actor()['expectations'] if e['id']==ctl['expectation'])
        def speak(who,to,phase):
            ctl.update(actor=who,recipient=to,phase=phase)
            out=rt.step(who)
            self.assertEqual((out['attempt'],out['status']),('SPEAK','PERFORMED'))
            return out
        try:
            actors=[adult(k,k.upper()) for k in ('a','b','c')]
            for a in actors:
                a['body'].update(rest=.99,nutrition=.95)
                a['projects']=[{'id':'talk:'+a['id'],'object':'ordinary conversation',
                                'means':['SPEAK'],'priority':.8,'status':'active','cue_terms':['home']}]
            actors[0]['projects'][0]['expected_difference']={'feature':'ordinary companionship',
                 'direction':'MORE','sign_tags':['speech']}
            rt.ledger.initialize(blank_world(),actors)
            rt.register_sourcefree_recursive_encounter_paths({'grade':'SOURCEFREE_TEST_ONLY',
                'source_ref':'HB LIV/LV joined directional conditions',
                'paths':[{'observer':a,'source_actor':b,'location':'home','from_clock':0,'through_clock':80,
                          'hearing':True,'sound_path':'audible','visual':True,'light':'lit',
                          'sightline':'unobstructed','facing':'source'} for a in ('a','b','c')
                         for b in ('a','b','c') if a!=b]})
            speak('a','b','origin');row,=[e for e in actor()['expectations'] if e.get(h.KEY)]
            ctl['expectation']=row['id'];self.assertEqual(row[h.KEY]['recipient_ref'],'b')
            self.assertTrue(h.origin_stands(actor(),row))
            speak('c','a','unrelated');self.assertEqual(exp()['state'],'STILL_PENDING')
            speak('b','a','appraise');self.assertEqual(exp()['state'],'ACTOR_INTERPRETS_DISAPPOINTED')
            ctl.update(phase='idle',actor='b');rt.step('b',requested_action='REST')
            speak('b','a','affect');self.assertIn('offered',ctl)
            self.assertEqual(len(exp().get('affective_organizations',[])),int(take))
            if take:self.assertTrue(h.particular_affect_stands(actor(),exp(),exp()['affective_organizations'][0]))
            rt.close();rt=runtime()
            ctl.update(phase='idle',actor='a');rt.step('a',requested_action='REST')
            speak('a','b' if take else 'c','later')
            self.assertEqual(ctl['later_option']['world_request']['addressed_party_ref'],'b' if take else 'c')
            paths=actor()['evidence_paths'];q=paths[-1]
            self.assertEqual(bool(q.get('selected_particular_address_appraisals_analytic_only')),take)
            self.assertEqual(bool(q.get('selected_particular_address_affects_analytic_only')),take)
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()

    def test_actual_address_receipt_to_later_selected_course(self):
        with TemporaryDirectory() as d:
            for take in (True,False):
                with self.subTest(take=take):self.arm(Path(d)/str(take),take)
