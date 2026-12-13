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
    def arm(self,db,take,mediated=False,interactivity=None):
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
                if p.get('expression_phase')=='PRIVATE_SELF_LANGUAGE_AFTER_SETTLEMENT':
                    self.assertEqual(len(p['actor_accessible']['selected_remembered_contents']),2)
                    return {'task':task,'private_self_language':'Wanting company does not require arranging all my life around it.'}
                if p.get('expression_phase')=='LEXICAL_REALIZATION_BEFORE_EXPERIENCE':
                    return {'task':task,'speech':words,'surface':words}
                return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if p.get('requesting_actor') or aid!=ctl['actor']:
                    return {'task':task,'action':'WAIT'}
                if phase=='idle':return {'task':task,'action':'REST'}
                if phase=='private':
                    rows=p.get('private_comparison_options',[])
                    selected=[]
                    for sign in (ctl['affect_sign'],ctl['appraisal_sign']):
                        q,=[q for q in rows if q.get('received_event_memory',{}).get('sign_ref')==sign
                              and not any(k in q for k in ('relation_object','lived_affect_object','affective_motif_object',
                                                         'material_investment_object','operative_self_object'))]
                        selected.append(q)
                    return {'task':task,'action':'WAIT','private_rehearsal_id':selected[0]['rehearsal_id'],
                        'private_rehearsal_companion_id':selected[1]['rehearsal_id'],
                        'private_rehearsal_realization':'ACTOR_LIMITED_SELF_LANGUAGE'}
                opts=[q for q in p.get('addressed_lexical_options',[])
                      if q.get('project_id')=='talk:'+aid and q['world_request']['operation']=='SPEAK']
                if phase in ('allocate_speech','allocate_ordinary','co_use','ordinary_afterlife'):
                    rest,=[q for q in p['practical_options'] if q.get('project_id')=='rest:a'
                           and q.get('operation')=='REST' and q.get('binding_status')=='NO_ADDRESSED_PARTY']
                    from um_sorok_organism.particular_interactivity import KIND
                    currents=[q for q in rest.get('interactivity_currents',[]) if q.get('course_relation_kind')==KIND]
                    b=[q for q in opts if q['world_request']['addressed_party_ref']=='b']
                    if phase=='ordinary_afterlife':
                        self.assertFalse(b)
                        self.assertEqual(bool(currents),interactivity)
                        if interactivity:
                            self.assertEqual(currents[0]['particular_current_kind'],'ORDINARY_AFTERLIFE')
                            self.assertTrue(currents[0]['not_current_interpersonal_opportunity'])
                        return {'task':task,'practical_option_id':rest['option_id'],
                                **({'interactivity_relation_ref':currents[0]['relation_ref']} if currents else {})}
                    talk,=b
                    if phase=='allocate_speech':
                        self.assertTrue(talk.get('particular_address_affective_organizations'))
                        return {'task':task,'practical_option_id':talk['option_id'],
                                'speech_intent':'Ask about an ordinary conversation.',
                                'defer_course_option_id':rest['option_id']}
                    if phase=='allocate_ordinary':
                        return {'task':task,'practical_option_id':rest['option_id'],
                                'defer_course_option_id':talk['option_id']}
                    self.assertEqual(bool(currents),interactivity)
                    if interactivity:
                        self.assertEqual(currents[0]['particular_current_kind'],'CO_OFFERED')
                        self.assertIn(currents[0],talk['interactivity_currents'])
                    return {'task':task,'practical_option_id':rest['option_id'],
                            **({'interactivity_relation_ref':currents[0]['relation_ref']} if currents else {})}
                if phase=='later':
                    b,=[q for q in opts if q['world_request']['addressed_party_ref']=='b']
                    c,=[q for q in opts if q['world_request']['addressed_party_ref']=='c']
                    self.assertTrue(b.get('particular_address_appraisals'))
                    self.assertFalse(c.get('particular_address_appraisals'))
                    self.assertEqual(bool(b.get('particular_address_affective_organizations')),take)
                    if take and mediated:
                        self.assertEqual([a['course_orientation'] for a in b['particular_address_affective_organizations']],
                                         ['APPROACH','WITHHOLD'])
                    self.assertFalse(c.get('particular_address_affective_organizations'))
                    ctl['later_option']=deepcopy(b if take else c)
                    return {'task':task,'practical_option_id':ctl['later_option']['option_id'],'speech_intent':'Offer ordinary company.'}
                rows=[q for q in opts if q['world_request']['addressed_party_ref']==ctl['recipient']]
                self.assertEqual(len(rows),1,(aid,phase,opts))
                return {'task':task,'practical_option_id':rows[0]['option_id'],'speech_intent':'Speak in the actual ordinary encounter.'}
            self.assertEqual(task,'development')
            if aid!='a':return {'task':task,'candidates':[]}
            rows=[q for q in p.get('historically_possible_delayed_appraisals',[])
                  if q.get('particular_address_appraisal_basis')]
            if phase=='unrelated':self.assertFalse(rows)
            if phase=='appraise':
                row,=[q for q in rows if q['expectation_ref']==ctl['expectation']]
                self.assertEqual(row['particular_address_appraisal_basis']['sign']['source_actor'],'b')
                basis=row['particular_address_appraisal_basis']
                self.assertEqual(bool(basis.get('indirect_evidence_not_a_direct_reply')),mediated)
                cs=[{'kind':'APPRAISE_EXPECTED_DIFFERENCE','expectation_ref':row['expectation_ref'],
                     'perceived_cue_ref':row['source_perceived_cue_ref'],'appraisal':'ACTOR_INTERPRETS_DISAPPOINTED'}]
                if mediated:
                    ctl['appraisal_sign']=row['source_perceived_cue_ref']
                    self.assertTrue(any(q['received_event_memory_ref']==ctl['appraisal_sign']
                                        for q in p.get('historically_possible_received_event_memories',[])))
                    cs.append({'kind':'MEMORY','received_event_memory_ref':ctl['appraisal_sign'],
                               'content':'I heard the other person speak.','cue_terms':['speech']})
                return {'task':task,'candidates':cs}
            if phase=='affect':
                q,=[q for q in p.get('historically_possible_activity_affects',[])
                    if q.get(h.KEY) and q['expectation_ref']==ctl['expectation']]
                ctl['offered']=deepcopy(q)
                cs=[]
                if take:cs.append({'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':q,
                    'affect_name':'renewed interest with uncertainty','personal_sense':SENSE,'course_orientation':'APPROACH'})
                if take and mediated:
                    ctl['affect_sign']=q['current_cue_ref']
                    self.assertTrue(any(v['received_event_memory_ref']==ctl['affect_sign']
                                        for v in p.get('historically_possible_received_event_memories',[])))
                    cs.append({'kind':'MEMORY','received_event_memory_ref':ctl['affect_sign'],
                               'content':'A later address had a different meaning for me.','cue_terms':['speech']})
                return {'task':task,'candidates':cs}
            if phase in ('allocate_speech','allocate_ordinary'):
                from um_sorok_organism.particular_interactivity import KIND
                rels=[q for q in p.get('historically_possible_interactivity_relations',[]) if q.get('course_relation_kind')==KIND]
                if phase=='allocate_speech':self.assertFalse(rels)
                else:
                    q,=rels
                    ctl['interactivity_basis']=deepcopy(q)
                    if interactivity:return {'task':task,'candidates':[{'kind':'ACQUIRE_INTERACTIVITY_RELATION',
                        'basis':q,'personal_sense':'Rest can become time of my own, rather than time spent waiting for company.'}]}
                return {'task':task,'candidates':[]}
            if phase=='private':
                q,=[q for q in p.get('historically_possible_activity_affects',[])
                    if q.get('particular_private_comparison_basis')]
                self.assertIsNone(q['current_cue_ref'])
                return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':q,
                    'affect_name':'ambivalence about my wish for company','personal_sense':'I can hesitate at the very wish without erasing it.',
                    'course_orientation':'WITHHOLD'}]}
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
            if interactivity is not None:
                actors[0]['projects'].append({'id':'rest:a','object':'ordinary pause of my own',
                    'means':['REST'],'priority':.5,'status':'active','cue_terms':['home']})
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
            speak('b','c' if mediated else 'a','appraise');self.assertEqual(exp()['state'],'ACTOR_INTERPRETS_DISAPPOINTED')
            ctl.update(phase='idle',actor='b');rt.step('b',requested_action='REST')
            speak('b','a','affect');self.assertIn('offered',ctl)
            self.assertEqual(len(exp().get('affective_organizations',[])),int(take))
            if take:self.assertTrue(h.particular_affect_stands(actor(),exp(),exp()['affective_organizations'][0]))
            if mediated and take:
                ctl.update(phase='private',actor='a')
                out=rt.step('a');self.assertEqual((out['attempt'],out['status']),('WAIT','PERFORMED'))
                self.assertEqual([f['depth'] for f in exp()['affective_organizations']],[1,2])
                self.assertTrue(h.particular_affect_stands(actor(),exp(),exp()['affective_organizations'][-1]))
            rt.close();rt=runtime()
            ctl.update(phase='idle',actor='a');rt.step('a',requested_action='REST')
            speak('a','b' if take else 'c','later')
            self.assertEqual(ctl['later_option']['world_request']['addressed_party_ref'],'b' if take else 'c')
            paths=actor()['evidence_paths'];q=paths[-1]
            self.assertEqual(bool(q.get('selected_particular_address_appraisals_analytic_only')),take)
            self.assertEqual(bool(q.get('selected_particular_address_affects_analytic_only')),take)
            if interactivity is not None:
                from um_sorok_organism import particular_interactivity as pi
                for phase,op in (('allocate_speech','SPEAK'),('allocate_ordinary','REST'),('co_use','REST')):
                    ctl.update(phase=phase,actor='a',recipient='b')
                    out=rt.step('a');self.assertEqual((out['attempt'],out['status']),(op,'PERFORMED'))
                self.assertIn('interactivity_basis',ctl)
                rels=[r for p in actor()['projects'] for r in p.get('interactivity_relations',[]) if r['basis'].get('course_relation_kind')==pi.KIND]
                self.assertEqual(len(rels),int(interactivity))
                if interactivity:self.assertTrue(pi.stands(actor(),rels[0],rels[0]['basis']['selected_project']))
                # Controlled actual change of opportunity, NOT an independent
                # B policy choice or a fabricated actor-local memory.
                ctl.update(phase='idle',actor='b')
                out=rt.step('b',requested_action='MOVE',object_ref='workshop')
                self.assertEqual((out['attempt'],out['status']),('MOVE','PERFORMED'))
                rt.close();rt=runtime()
                ctl.update(phase='ordinary_afterlife',actor='a')
                out=rt.step('a');self.assertEqual((out['attempt'],out['status']),('REST','PERFORMED'))
                row=actor()['evidence_paths'][-1].get(pi.EXERCISE)
                self.assertEqual(bool(row),interactivity)
                if row:self.assertEqual(row['particular_current_kind'],'ORDINARY_AFTERLIFE')
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()

    def test_actual_address_receipt_to_later_selected_course(self):
        with TemporaryDirectory() as d:
            for take in (True,False):
                with self.subTest(take=take):self.arm(Path(d)/str(take),take)

    def test_indirect_encounter_and_actual_private_comparison_to_later_course(self):
        with TemporaryDirectory() as d:
            self.arm(Path(d)/'mediated',True,mediated=True)

    def test_particular_relation_into_independently_continuing_ordinary_practice(self):
        with TemporaryDirectory() as d:
            for take in (True,False):
                with self.subTest(take=take):
                    self.arm(Path(d)/str(take),True,interactivity=take)
