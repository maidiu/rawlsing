"""Native optional particular care affect, independent from regulation acquisition."""
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from dataclasses import replace
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.bodily_care_contact import POLICY
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.constitution import actor_access,materialize,compose
from um_sorok_organism.inference_handoffs import expand_development_decisions

class ParticularCareAffect(unittest.TestCase):
    def test_distinct_received_care_and_optional_tacit_affect(self):
        for mode in ('accept','decline','anonymous','unseen','forged'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                seen=[]
                def policy(task,p):
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    if task=='actor_attempt':return {'task':task,'action':'WAIT'}
                    if task!='development':raise AssertionError(task)
                    if p['actor']['id']!='child':return {'task':task,'candidates':[]}
                    field='historically_possible_lived_affects'
                    rows=p.get(field,[])
                    for i,b in enumerate(rows):
                        if b.get('source_kind')!='RECEIVED_PARTICULAR_CARE':continue
                        seen.append(deepcopy(b))
                        if mode=='decline':continue
                        if mode=='forged':
                            b=deepcopy(b);b['received_care_affect_scope']['giver_ref']='other'
                            return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b,
                               'affect_name':'warmth','personal_sense':'Particular bodily significance.',
                               'course_orientation':'WITHHOLD'}]}
                        return expand_development_decisions(p,{'task':task,'decisions':[{
                            'offer':field,'index':i,'construct':'LIVED_FORM_AFFECT',
                            'augment':{'affect_name':'warmth','personal_sense':'Particular bodily significance.',
                                       'course_orientation':'WITHHOLD'}}]})
                    return {'task':task,'candidates':[]}
                db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(policy))
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    w=blank_world()
                    w['sites']['home']['ordinary_environment']={'source_ref':'care visibility','origin_clock':0,
                        # The incumbent varying-environment contract requires
                        # two distinct phases. All tested events are in phase 0;
                        # the later phase supplies no new cue to those events.
                        'phases':[{'ticks':12,'light':'dark' if mode in ('anonymous','unseen') else 'lit','sound_path':'audible'},
                                  {'ticks':12,'light':'lit' if mode in ('anonymous','unseen') else 'dark','sound_path':'audible'}]}
                    if mode=='anonymous':
                        w['sites']['home']['direct_care_contact']={'policy':POLICY,'source_ref':'contact','quality':'warm','threshold':.05}
                    child=newborn('child','Child');child['body']['comfort']=.30
                    r.ledger.initialize(w,[adult('giver','Giver'),adult('other','Other'),child])
                    if mode=='forged':
                        snap=(r.ledger.world(),r.ledger.actors())
                        with self.assertRaises(ValueError):
                            r.step('giver',requested_action='CARE',target='child')
                        self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                        self.assertEqual(len(seen),1)
                        continue
                    self.assertEqual(r.step('giver',requested_action='CARE',target='child')['status'],'PERFORMED')
                    a=r.ledger.actor('child')[1];w=r.ledger.world()[1]
                    self.assertEqual(len(seen),int(mode in ('accept','decline')))
                    self.assertEqual(a['memories'],[]);self.assertEqual(a['self_model'],{})
                    self.assertFalse(a['co_regulation_orientations']);self.assertFalse(a['projects'])
                    roots=[f for f in a['forms'].values() if f.get('lived_affect')]
                    self.assertEqual(len(roots),int(mode=='accept'))
                    for f in roots:
                        self.assertEqual(f['scope'],{'locations':['home'],'counterpart':'giver'})
                        self.assertEqual(f['enables'],[]);self.assertEqual(f['access'],'tacit')
                        c=materialize(a,w);access=actor_access(a,w)
                        self.assertTrue(lived_affect_standing(c,f))
                        self.assertIn(f['id'],[q['id'] for q in compose(c,access).recruited])
                        other=replace(access,cues=[q for q in access.cues if q.get('source_actor')!='giver'])
                        self.assertNotIn(f['id'],[q['id'] for q in compose(c,other).recruited])
                        for key in ('experienced_care_events','participation_history','lived_genesis_episodes','evidence_paths'):
                            cut=deepcopy(a);cut[key]=[]
                            self.assertFalse(lived_affect_standing(materialize(cut,w),f),key)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()


class CareExplorationAfterlife(unittest.TestCase):
    def arm(self,db,mode):
        from um_sorok_organism.historical_formation import historical_form_standing,project_free_formation_source_rows
        state={'stage':'first','offers':[],'uses':[]}
        def policy(task,p):
            stage=state['stage']
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if stage=='explore':
                    rows=[o for o in p['practical_options'] if o['operation']=='PRACTICE' and o.get('project_id') is None]
                    self.assertEqual(len(rows),1)
                    return {'task':task,'practical_option_id':rows[0]['option_id']}
                if stage=='exercise':
                    rows=[(o,q) for o in p['practical_options'] for q in o.get('historical_form_exercise_choices',[])
                          if q['source_form_ref']=='exploration' and o['operation']=='PRACTICE']
                    self.assertEqual(len(rows),1)
                    o,q=rows[0]
                    return {'task':task,'practical_option_id':o['option_id'],'historical_form_exercise_ref':q['id']}
                if stage=='attend':return {'task':task,'action':'ORIENT'}
                return {'task':task,'action':'WAIT'}
            if task!='development':raise AssertionError(task)
            if p['actor']['id']!='child':return {'task':task,'candidates':[]}
            if stage=='second' and mode!='no_affect':
                rows=[b for b in p.get('historically_possible_lived_affects',[]) if b.get('source_kind')=='RECEIVED_PARTICULAR_CARE']
                self.assertEqual(len(rows),1)
                return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':rows[0],
                    'affect_name':'bodily warmth','personal_sense':'Particular bodily relief.',
                    'course_orientation':'APPROACH'}]}
            if stage=='explore':
                rows=p.get('historically_possible_care_explorations',[])
                state['offers'].extend(deepcopy(rows))
                if not rows or mode=='decline':return {'task':task,'candidates':[]}
                self.assertEqual(len(rows),1);q=rows[0]
                return {'task':task,'candidates':[{'kind':'ADD_FORM',
                    'care_exploration_basis_ref':'invented' if mode=='forge' else q['id'],
                    'form':{'id':'exploration','kind':'TENSION','content':'Moving in this familiar presence.',
                            'access':'tacit','cues':['practice'],'enables':['PRACTICE'],
                            'scope':{'locations':[q['location']],'counterpart':q['giver_ref']},
                            'tendencies':[{'action':'PRACTICE','polarity':'APPROACH','cue_terms':[]}]},
                    'formation_basis':{'experience_ref':p['experience']['ref'],
                        'cue_refs':[q['current_sign_ref'],q['presence_ref']],
                        'prior_episode_refs':q['prior_episode_refs'],'source_form_refs':[q['affect_form_ref']],
                        'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True}}]}
            if stage=='attend':
                rows=[q for q in p.get('historically_exercised_formation_sources',[])
                      if q['source_form_ref']=='exploration' and q.get('actual_use_kind')=='EXPLICIT_PROJECT_FREE_FORM_EXERCISE']
                state['uses'].extend(deepcopy(rows))
                self.assertTrue(rows)
                q=rows[0];e=p['experience']
                sign=next(c for c in e['perceived_cues'] if c['kind']=='performed_orient' and c.get('source_actor')=='child')
                return {'task':task,'candidates':[{'kind':'ADD_FORM',
                    'form':{'id':'attention','kind':'PRACTICE','content':'Turning toward what is here.',
                            'access':'tacit','cues':['performed_orient'],'enables':['ORIENT'],
                            'scope':{'locations':[e['location']]}},
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],
                        'prior_episode_refs':[q['prior_episode_ref']],'source_form_refs':['exploration'],
                        'exercised_form_source_refs':['exploration']}}]}
            return {'task':task,'candidates':[]}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        def reopen():return ConstitutiveRuntime(str(db),semantic=svc)
        r=reopen()
        try:
            w=blank_world()
            w['sites']['home']['ordinary_environment']={'source_ref':'care visibility','origin_clock':0,
                'phases':[{'ticks':24,'light':'lit','sound_path':'audible'},
                          {'ticks':24,'light':'dark','sound_path':'audible'}]}
            a=newborn('child','Child');a['body']['comfort']=.10
            r.ledger.initialize(w,[adult('giver','Giver'),adult('other','Other'),a])
            self.assertEqual(r.step('giver',requested_action='CARE',target='child')['status'],'PERFORMED')
            state['stage']='second'
            self.assertEqual(r.step('other' if mode=='other_giver' else 'giver',requested_action='CARE',target='child')['status'],'PERFORMED')
            state['stage']='explore'
            if mode=='forge':
                snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                with self.assertRaises(ValueError):r.step('child')
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap)
                self.assertTrue(state['offers']);return
            res=r.step('child',requested_action='PRACTICE') if mode=='injected' else r.step('child')
            self.assertEqual((res['attempt'],res['status']),('PRACTICE','PERFORMED'))
            a=r.ledger.actor('child')[1];w=r.ledger.world()[1]
            self.assertEqual(bool(state['offers']),mode in ('accept','decline'))
            self.assertEqual('exploration' in a['forms'],mode=='accept')
            self.assertFalse(a['projects'])
            self.assertTrue(r.verify()['valid'])
            if mode!='accept':return
            form=a['forms']['exploration'];basis=form['historical_formation']['care_exploration_basis']
            self.assertTrue(historical_form_standing(a,form))
            self.assertEqual(len(basis['prior_care']),2)
            from um_sorok_organism.historical_received_care_affect import qualified_care_exploration_refs
            self.assertEqual(qualified_care_exploration_refs(w,a),[basis['id']])
            for sign in [basis['current_sign_ref']]+[q['source']['received_sign_ref'] for q in basis['prior_care']]:
                damaged=deepcopy(w)
                damaged['public_history']=[q for q in damaged['public_history'] if q.get('primary_occurrence_cue_ref')!=sign]
                self.assertFalse(historical_form_standing(materialize(a,damaged),form))
                self.assertTrue(historical_form_standing(a,form))
            self.assertNotIn('objective_care_exploration',state['offers'][0])
            access=actor_access(a,w)
            self.assertIn('exploration',[q['id'] for q in compose(materialize(a,w),access).recruited])
            for key in ('experienced_care_events','participation_history','lived_genesis_episodes','evidence_paths'):
                cut=deepcopy(a);cut[key]=[]
                self.assertFalse(historical_form_standing(cut,form),key)
            cut=deepcopy(a);cut['forms'].pop(basis['affect_form_ref'])
            self.assertFalse(historical_form_standing(cut,form))
            away=replace(access,cues=[q for q in access.cues if not(q.get('kind')=='coactor_present' and q.get('source_actor')=='giver')])
            self.assertNotIn('exploration',[q['id'] for q in compose(materialize(a,w),away).recruited])
        finally:r.close()
        r=reopen()
        try:
            state['stage']='exercise'
            self.assertEqual(r.step('child')['status'],'PERFORMED')
            a=r.ledger.actor('child')[1];w=r.ledger.world()[1]
            self.assertTrue(project_free_formation_source_rows(a,a['forms']['exploration'],'home',w['clock']+1))
            state['stage']='attend'
            self.assertEqual(r.step('child')['status'],'PERFORMED')
            a=r.ledger.actor('child')[1]
            self.assertTrue(state['uses'])
            self.assertTrue(historical_form_standing(a,a['forms']['attention']))
            w=r.ledger.world()[1];b=a['forms']['exploration']['historical_formation']['care_exploration_basis']
            damaged=deepcopy(w)
            damaged['public_history']=[q for q in damaged['public_history'] if q.get('primary_occurrence_cue_ref')!=b['current_sign_ref']]
            self.assertFalse(historical_form_standing(materialize(a,damaged),a['forms']['attention']))
            self.assertFalse(a['projects']);self.assertFalse(a['self_model'])
            cut=deepcopy(a);cut['forms'].pop('exploration')
            self.assertFalse(historical_form_standing(cut,a['forms']['attention']))
            self.assertTrue(r.verify()['valid'])
        finally:r.close()

    def test_repeated_particular_care_can_become_bodily_exploration_and_later_attention(self):
        for mode in ('accept','decline','other_giver','no_affect','injected','forge'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                self.arm(Path(d)/'life',mode)

class PluralCareExploration(unittest.TestCase):
    def arm(self,db,mode):
        from um_sorok_organism.historical_formation import historical_form_standing
        from um_sorok_organism.historical_received_care_affect import qualified_care_exploration_refs
        state={'stage':'none','giver':None,'offers':[]}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                rows=[q for q in p['practical_options'] if q['operation']=='PRACTICE' and q.get('project_id') is None]
                self.assertEqual(len(rows),1)
                return {'task':task,'practical_option_id':rows[0]['option_id']}
            if task!='development':raise AssertionError(task)
            if p['actor']['id']!='child':return {'task':task,'candidates':[]}
            stage=state['stage'];giver=state['giver'];e=p['experience']
            if stage=='affect':
                rows=[q for q in p.get('historically_possible_lived_affects',[]) if q.get('source_kind')=='RECEIVED_PARTICULAR_CARE'
                      and q.get('received_care_affect_scope',{}).get('giver_ref')==giver]
                self.assertEqual(len(rows),1)
                return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':rows[0],
                    'affect_name':'particular warmth','personal_sense':'Bodily relief in this presence.',
                    'course_orientation':'NO_DIRECT_TENDENCY'}]}
            if stage=='explore':
                rows=[q for q in p.get('historically_possible_care_explorations',[]) if q['giver_ref']==giver]
                self.assertEqual(len(rows),1);q=rows[0]
                return {'task':task,'candidates':[{'kind':'ADD_FORM','care_exploration_basis_ref':q['id'],
                    'form':{'id':'exploration_'+giver,'kind':'TENSION','content':'Particular bodily movement in this presence.',
                            'access':'tacit','cues':['practice'],'enables':['PRACTICE'],
                            'scope':{'locations':[q['location']],'counterpart':giver},
                            'tendencies':[{'action':'PRACTICE','polarity':'APPROACH' if giver=='giver_a' else 'WITHHOLD','cue_terms':[]}]},
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['current_sign_ref'],q['presence_ref']],
                        'prior_episode_refs':q['prior_episode_refs'],'source_form_refs':[q['affect_form_ref']],
                        'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True}}]}
            if stage=='plural':
                rows=p.get('historically_possible_plural_care_configurations',[])
                state['offers'].extend(deepcopy(rows))
                if not rows or mode=='decline':return {'task':task,'candidates':[]}
                self.assertEqual(len(rows),1);q=rows[0]
                return {'task':task,'candidates':[{'kind':'ADD_FORM','plural_care_configuration_basis_ref':'invented' if mode=='forge' else q['id'],
                    'form':{'id':'plural','kind':'MEDIATOR','content':'Differing bodily possibilities together.',
                            'access':'tacit','cues':['practice'],'enables':[],'scope':{'locations':[q['location']]}},
                    'source_links':[{'source_form_ref':fid,'relation':'REINFORCES' if fid=='exploration_giver_a' else 'INHIBITS',
                                     'direction':'FROM_NEW_FORM'} for fid in q['source_form_refs']],
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['current_sign_ref']]+q['presence_refs'],
                        'prior_episode_refs':q['prior_episode_refs'],'source_form_refs':q['source_form_refs'],
                        'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True}}]}
            return {'task':task,'candidates':[]}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        r=ConstitutiveRuntime(str(db),semantic=svc)
        try:
            w=blank_world()
            w['sites']['home']['ordinary_environment']={'source_ref':'plural care visibility','origin_clock':0,
                'phases':[{'ticks':24,'light':'lit','sound_path':'audible'},
                          {'ticks':24,'light':'dark','sound_path':'audible'}]}
            child=newborn('child','Child');child['body']['comfort']=.10
            r.ledger.initialize(w,[adult('giver_a','A'),adult('giver_b','B'),child])
            for giver in ('giver_a','giver_b'):
                state.update(stage='none',giver=giver)
                self.assertEqual(r.step(giver,requested_action='CARE',target='child')['status'],'PERFORMED')
                state['stage']='affect'
                self.assertEqual(r.step(giver,requested_action='CARE',target='child')['status'],'PERFORMED')
                state['stage']='explore'
                self.assertEqual(r.step('child')['status'],'PERFORMED')
            a=r.ledger.actor('child')[1];w=r.ledger.world()[1]
            roots=[a['forms'][x] for x in ('exploration_giver_a','exploration_giver_b')]
            self.assertTrue(all(historical_form_standing(materialize(a,w),f) for f in roots))
            self.assertEqual(len(qualified_care_exploration_refs(w,a)),2)
            if mode=='absent':
                state['stage']='none'
                self.assertEqual(r.step('giver_b',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
            state['stage']='plural'
            if mode=='forge':
                snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                with self.assertRaises(ValueError):r.step('child')
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap)
                self.assertTrue(state['offers']);return
            res=r.step('child',requested_action='PRACTICE') if mode=='injected' else r.step('child')
            self.assertEqual((res['attempt'],res['status']),('PRACTICE','PERFORMED'))
            self.assertEqual(bool(state['offers']),mode in ('accept','decline'))
            a=r.ledger.actor('child')[1];w=r.ledger.world()[1]
            self.assertEqual('plural' in a['forms'],mode=='accept')
            self.assertFalse(a['projects']);self.assertFalse(a['self_model'])
            if mode!='accept':return
            f=a['forms']['plural'];b=f['historical_formation']['plural_care_configuration_basis']
            self.assertEqual(len(qualified_care_exploration_refs(w,a)),3)
            self.assertTrue(historical_form_standing(materialize(a,w),f))
            access=actor_access(a,w)
            self.assertIn('plural',[q['id'] for q in compose(materialize(a,w),access).recruited])
            self.assertNotIn('objective_plural_care_configuration',state['offers'][0])
            for q in b['roots']:
                cut=deepcopy(a);cut['forms'].pop(q['form_ref'])
                self.assertFalse(historical_form_standing(materialize(cut,w),f))
                away=replace(access,cues=[c for c in access.cues if c.get('source_actor')!=q['giver_ref']])
                self.assertNotIn('plural',[x['id'] for x in compose(materialize(a,w),away).recruited])
                source=a['forms'][q['form_ref']]['historical_formation']['care_exploration_basis']
                damaged=deepcopy(w)
                damaged['public_history']=[x for x in damaged['public_history'] if x.get('primary_occurrence_cue_ref')!=source['current_sign_ref']]
                self.assertFalse(historical_form_standing(materialize(a,damaged),f))
            self.assertTrue(r.verify()['valid'])
        finally:r.close()
        r=ConstitutiveRuntime(str(db),semantic=svc)
        try:
            a=r.ledger.actor('child')[1];w=r.ledger.world()[1]
            self.assertTrue(historical_form_standing(materialize(a,w),a['forms']['plural']))
            self.assertTrue(r.verify()['valid'])
        finally:r.close()

    def test_particular_histories_jointly_reconstitute_without_replacing_each_other(self):
        for mode in ('accept','decline','forge','injected','absent'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)


if __name__=='__main__':unittest.main()
