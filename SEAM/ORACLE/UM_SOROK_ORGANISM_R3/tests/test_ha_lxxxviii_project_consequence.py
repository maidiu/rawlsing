"""Native continuation court for actual private comparison into material activity.

Authored sourcefree initial project and controlled callback; no authored receipts.
The callback conditionally selects a legal project course, not an inferred motive.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult, blank_world
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.constitution import compose, materialize, actor_access
from um_sorok_organism.historical_formation import (
    historical_form_standing, exercised_formation_source_rows)
from test_hb_lxxvii_joined_life import FIRST, SECOND, PRIVATE, RELATION

PID='household_work'
FID='quiet_work'
MEANING='Provisioning can be a way of attending to the people and things around me.'

class ProjectConsequence(unittest.TestCase):
    def arm(self,db,mode):
        state={'stage':'origin','source':None,'later_link':False}
        paired=mode=='paired'
        formed=mode in ('paired','private_only')

        def policy(task,p):
            stage=state['stage']
            if task=='expression':
                if p.get('expression_phase')=='PRIVATE_SELF_LANGUAGE_AFTER_SETTLEMENT':return {'task':task,'private_self_language':PRIVATE}
                return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if stage=='origin':return {'task':task,'action':'REST'}
                if stage in ('first','second'):
                    choices=[(o,q) for o in p['practical_options'] if o['operation']=='REST'
                             and o.get('project_id') is None
                             for q in o.get('historical_form_exercise_choices',[])
                             if q['source_form_ref']=='pause']
                    self.assertEqual(len(choices),1,choices);o,q=choices[0]
                    return {'task':task,'practical_option_id':o['option_id'],
                            'historical_form_exercise_ref':q['id']}
                if stage=='compare':
                    def plain(content):
                        rows=[q for q in p['private_comparison_options']
                              if q['remembered_content_hypothesis']==content and q.get('affect_ref') is None
                              and not any(k in q for k in ('relation_object','lived_affect_object',
                                   'affective_motif_object','operative_self_object','material_investment_object'))]
                        self.assertEqual(len(rows),1,rows);return rows[0]['rehearsal_id']
                    return {'task':task,'action':'WAIT','private_rehearsal_id':plain(FIRST),
                            'private_rehearsal_companion_id':plain(SECOND),'private_rehearsal_realization':'ACTOR_LIMITED_SELF_LANGUAGE'}
                if stage in ('receive','later','independent'):
                    if stage=='later':
                        state['later_link']=any('FORM_LINK:'+FID in c.get('recruitment_basis',[])
                            for o in p['options'] if o['action']=='WORK' for c in o.get('project_courses',[])
                            if c['project_id']==PID)
                        if not state['later_link']:return {'task':task,'action':'WAIT'}
                    rows=[q for q in p['practical_options'] if q['operation']=='WORK' and q.get('project_id')==PID
                          and q['world_request'].get('addressed_party_ref') is None
                          and q['world_request'].get('material_object_ref') is None]
                    self.assertEqual(len(rows),1,rows)
                    return {'task':task,'practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':'WAIT'}
            self.assertEqual(task,'development');e=p['experience'];cs=[]
            def formation(fid,op,content,**basis):
                sign,=[c for c in e['perceived_cues'] if c['kind']=='performed_'+op.lower() and c.get('source_actor')=='a']
                return {'kind':'ADD_FORM','form':{'id':fid,'kind':'PRACTICE','content':content,
                    'cues':[sign['kind']],'enables':[op],'scope':{'locations':[e['location']]},'access':'tacit'},
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],
                        'prior_episode_refs':[],'source_form_refs':[],**basis}}
            if stage=='origin':cs=[formation('pause','REST','Settling into quiet.')]
            elif stage in ('first','second'):
                cs=[{'kind':'MEMORY','content':FIRST if stage=='first' else SECOND,'cue_terms':['rest']}]
            elif stage=='compare' and paired:
                q,=[q for q in p.get('historically_possible_compared_formed_exercises',[]) if q['source_form_ref']=='pause']
                cs=[{'kind':'ADD_FORM','form':{'id':'reconstituted','kind':'MEDIATOR','content':RELATION,
                       'cues':['performed_rest'],'enables':[],'scope':{'locations':[e['location']]},'access':'tacit'},
                     'formation_basis':{'experience_ref':e['ref'],'cue_refs':[],
                         'prior_episode_refs':q['prior_episode_refs'],'source_form_refs':['pause'],
                         'private_comparison_ref':q['comparison_ref'],'compared_formed_exercise_ref':q['basis_ref']},
                     'source_links':[{'source_form_ref':'pause','direction':'FROM_NEW_FORM','relation':'SUPPORTS'}]}]
            elif stage=='receive':
                q,=p.get('historically_exercised_private_integration_sources',[])
                self.assertEqual(q['receiving']['project_receipt']['project_ref'],PID)
                self.assertEqual([r['source_form_ref'] for r in q.get('prior_comparison_reconstitution_forms',[])],
                                 ['reconstituted'] if paired else [])
                state['source']=deepcopy(q)
                if formed or mode=='forge':
                    c=formation(FID,'WORK',MEANING,prior_episode_refs=[q['comparison_episode_ref']],
                        source_form_refs=['reconstituted'] if paired else [],exercised_private_integration_source_ref=q['id'])
                    c['activity_refs']=[PID if mode!='forge' else 'unselected'];cs=[c]
            return {'task':task,'candidates':cs}

        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        def open_rt():return ConstitutiveRuntime(str(db),semantic=svc)
        def actor(r):return r.ledger.actor('a')[1]
        def world(r):return r.ledger.world()[1]
        def stock(r):return world(r)['sites']['home']['stock']
        def step(r,stage,op):
            state['stage']=stage;result=r.step('a');self.assertEqual((result['attempt'],result['status']),(op,'PERFORMED'))
        def recruited_course(r,a):
            s=compose(materialize(a,world(r)),actor_access(a,world(r)))
            return any('FORM_LINK:'+FID in c.get('recruitment_basis',[]) for o in s.candidate_actions
                       if o['action']=='WORK' for c in o.get('project_courses',[]) if c['project_id']==PID)
        r=open_rt()
        try:
            a=adult('a','A');a['body'].update(rest=.99,nutrition=.95)
            a['projects']=[{'id':PID,'object':'household provision','means':['WORK'],
                            'cue_terms':['opening_ritual'],'contextual_only':True,'status':'active'},
                           {'id':'unselected','object':'another project','means':['WORK'],
                            'cue_terms':['absent_ritual'],'contextual_only':True,'status':'active'}]
            r.ledger.initialize(blank_world(),[a])
            for stage in ('origin','first','second'):step(r,stage,'REST')
            step(r,'compare','WAIT')
            recs=[q for m in actor(r).get('memories',[]) for q in m.get('private_rehearsals',[])]
            self.assertTrue(any(q.get('realization_mode')=='ACTOR_LIMITED_SELF_LANGUAGE' for q in recs))
            print('R98_REALIZATION',mode,flush=True)
            r.cue(kind='ritual',tags=['opening_ritual'])
            before=(world(r),r.ledger.actors(),r.ledger.events())
            if mode=='forge':
                from um_sorok_organism.development import InvalidDevelopment
                state['stage']='receive'
                with self.assertRaisesRegex(InvalidDevelopment,'UNEXERCISED_ACTIVITY'):
                    r.step('a')
                self.assertEqual((world(r),r.ledger.actors(),r.ledger.events()),before)
                self.assertTrue(r.verify()['valid']);print('R98_FORGE_REFUSED',mode,flush=True);return
            old=stock(r);step(r,'receive','WORK');self.assertEqual(stock(r),old+2)
            a=actor(r);self.assertEqual(FID in a['forms'],formed)
            if formed:
                f=a['forms'][FID];self.assertTrue(historical_form_standing(a,f))
                use=f['historical_formation']['exercised_private_integration_use']
                self.assertEqual(use['receiving']['project_receipt']['project_ref'],PID)
                self.assertTrue(recruited_course(r,a))
                cut=deepcopy(a);p=next(p for p in cut['projects'] if p['id']==PID)
                p['operational_history']=[q for q in p['operational_history'] if q['event']!=use['receiving']['event_ref']]
                self.assertFalse(historical_form_standing(cut,cut['forms'][FID]))
                self.assertFalse(recruited_course(r,cut))
                self.assertTrue(historical_form_standing(a,f))
            self.assertTrue(r.verify()['valid'])
        finally:r.close()
        r=open_rt()
        try:
            old=stock(r);step(r,'later','WORK' if formed else 'WAIT')
            self.assertEqual(state['later_link'],formed)
            self.assertEqual(stock(r),old+2 if formed else old)
            print('R98_LATER',mode,'WORK' if formed else 'WAIT',old,stock(r),flush=True)
            if formed:
                a=actor(r);rows=exercised_formation_source_rows(a,a['forms'][FID],'home',world(r)['clock']+1)
                self.assertEqual(len(rows),1,rows);self.assertEqual(rows[0]['project_ref'],PID)
                self.assertEqual(rows[0]['semantic_substance_at_choice']['content'],MEANING)
            else:
                r.cue(kind='ritual',tags=['opening_ritual']);old=stock(r)
                step(r,'independent','WORK');self.assertEqual(stock(r),old+2)
            self.assertTrue(r.verify()['valid'])
        finally:r.close()

    def test_comparison_project_formation_changes_later_material_activity(self):
        for mode in ('paired','private_only','abstain','forge'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)

if __name__=='__main__':unittest.main()
