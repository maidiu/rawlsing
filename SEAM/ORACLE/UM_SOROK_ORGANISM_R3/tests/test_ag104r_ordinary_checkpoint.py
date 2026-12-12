"""Actual checkpoint-issued future ordinary possibility, trial, undertaking and cold live use.

Mock providers only. No predicted native ids, paid calls or new execution owner.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import blank_world,newborn,digest
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY
from um_sorok_organism.semantics import ValidatingSemanticService,CallbackLLMProvider
from um_sorok_organism.live_psychological_llm import ExplicitDevelopmentalCheckpointProvider,ExplicitLiveTurnProvider,expand_live_wire_request
from um_sorok_organism.inference_handoffs import expand_actor_attempt_selection
from modern_generation_port_r28 import ConditionalPolicy,ModernDevelopmentOwner,ModernGeneration,policy_check,RecursionRefusal
from live_turn_port_r38 import LiveTurnSession
from test_modern_generation_port_r28 import event,retro,action,policy
from test_inference_handoffs_r1 import SONNET,DEEP,opts,body,system,reply
from tests import test_ag104r_h133_ordinary_end as fixture

OBJECT='Explore this ordinary movement again'
TRIAL={'action':'PRACTICE','pool':'possible_end_trials','option_match':{'operation':'PRACTICE','hypothesized_difference':OBJECT},'ordinary_course_trial':True}

class OrdinaryCheckpoint(unittest.TestCase):
    def prepare(self,db):
        f=fixture.JoinedOrdinaryCourse();stage={'action':'SIGNAL'}
        def cb(task,p):
            if task=='actor_attempt':return {'task':task,'action':stage['action']}
            if task=='development':return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary activity.'}
            raise AssertionError(task)
        rt=ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
        w=blank_world();w['sites']['home']['ordinary_lived_course']=LIVED_COURSE_POLICY
        rt.ledger.initialize(w,[newborn('nadia','Nadia')]);rt.step('nadia')
        rt.background(100,[f.source(rt,'SIGNAL',f.anchor(rt,'SIGNAL'),100)])
        stage['action']='PRACTICE';rt.step('nadia');rt.background(20,[f.source(rt,'PRACTICE',f.anchor(rt,'PRACTICE'),20)])
        rt.step('nadia',requested_action='REST');rt.step('nadia',requested_action='REST')
        a=rt.ledger.actor('nadia')[1];source,=[q for q in a['practice_exposures'] if q['operation']=='PRACTICE'];self.assertFalse(a['possible_ends']);self.assertFalse(a['projects']);return rt,source

    def arm(self,root,profile,mode):
        db=root/'life.db';rt,source=self.prepare(db);calls=[]
        end_rule={'offer':'historically_possible_ordinary_course_ends','construct':'ORDINARY_COURSE_END','match':{'source':{'practice_ref':source['id']}},'augment':{'possible_object':OBJECT,'cue_terms':[]}}
        takeup_rule={'offer':'historically_possible_ordinary_course_takeups','construct':'ORDINARY_COURSE_TAKEUP','match':{'ordinary_course_takeup_basis':{'operation':'PRACTICE'}},'augment':{}}
        def checkpoint(wire):
            q=body(wire);calls.append(q['mode'])
            if q['mode']=='TERMINAL':return reply(profile,{'retrospective':retro(q),'prospective':None})
            self.assertEqual(q['mode'],'BOOTSTRAP');self.assertIn('ordinary_course_trial',system(wire));ctx=q['context'];clock=ctx['clock']
            policies=[policy([action('PRACTICE')],[end_rule] if mode!='decline_end' else []),
                      policy([TRIAL,action('WAIT')]),policy([action('PRACTICE')],[takeup_rule] if mode=='admit' else [])]
            return reply(profile,{'retrospective':None,'prospective':[event(ctx,'ordinary-'+str(i),clock+i+1,'nadia',{'nadia':p}) for i,p in enumerate(policies)]})
        hp=ExplicitDevelopmentalCheckpointProvider(**opts(profile),sourcefree_checkpoint_attested=True,transport=checkpoint)
        owner=ModernDevelopmentOwner(rt,'nadia',root/'owner.sqlite',sourcefree_attested=True)
        g=ModernGeneration(owner,hp,root/'batch.sqlite',root/'cycle.json')
        try:
            batch=g.bootstrap();expected=['PRACTICE','WAIT' if mode=='decline_end' else 'PRACTICE','PRACTICE']
            self.assertEqual([r['objective']['attempt'] for r in batch['records']],expected)
            self.assertTrue(all(r['objective']['status']=='PERFORMED' for r in batch['records']))
            self.assertTrue(all(r['consequences']['remote_calls_during_event']==0 for r in batch['records']))
            self.assertEqual(batch['records'][1]['consequences']['conditional_routes']['checkpoint_ordinary_course_trial_'+('unmet' if mode=='decline_end' else 'matched')],1)
            a=rt.ledger.actor('nadia')[1];self.assertEqual(len(a['possible_ends']),int(mode!='decline_end'));self.assertEqual(len(a['projects']),int(mode=='admit'))
            if a['possible_ends']:
                e=a['possible_ends'][0];self.assertEqual(e['possible_object'],OBJECT);self.assertEqual(len(e['trial_history']),1)
                self.assertEqual(e['trial_history'][0]['ordinary_course_basis_ref'],e['ordinary_course_end_basis']['id'])
            g.finish();g.terminal_handoff();self.assertTrue(g.engine.verify());self.assertTrue(rt.verify()['valid']);self.assertEqual(calls,['BOOTSTRAP','TERMINAL'])
        finally:g.close();rt.close()
        rt=ConstitutiveRuntime(str(db));live_calls=[]
        a=rt.ledger.actor('nadia')[1];pid=a['projects'][0]['id'] if mode=='admit' else None
        # Actual recovery is a real intervening activity, not a direct edit.
        rt.step('nadia',requested_action='REST')
        def live(wire):
            q=expand_live_wire_request(body(wire));live_calls.append(q);self.assertIn('ordinary_course_trial',system(wire));p=q['principal_packet']
            if mode=='admit':
                rows=[x for x in p['practical_options'] if x.get('project_id')==pid and x.get('operation')=='PRACTICE' and x['world_request'].get('material_object_ref') is None and x['world_request'].get('addressed_party_ref') is None]
                row,=rows
                form={'offer':'historically_possible_aggregate_practice_formations','construct':'AGGREGATE_PRACTICE_FORMATION','match':{'practice_ref':source['id']},'augment':{'form':{'id':'checkpoint_play','kind':'PRACTICE','content':'Familiar movement','access':'tacit','cues':['performed_practice']},'aggregate_recruitment_mode':'INHABITED_LOCAL_CONTEXT'}}
                return reply(profile,{'policies':{'nadia':policy([action('PRACTICE',{'project_id':pid,'world_request':row['world_request']})],[form])}})
            return reply(profile,{'policies':{'nadia':policy([action('WAIT')])}})
        lp=ExplicitLiveTurnProvider(**opts(profile),sourcefree_live_attested=True,transport=live)
        session=LiveTurnSession(rt,lp,root/'live.sqlite',sourcefree_attested=True)
        try:
            session.continue_independent();e=rt.ledger.latest_event()['envelope']['payload'];self.assertEqual(e['attempt']['action'],'PRACTICE' if mode=='admit' else 'WAIT')
            a=rt.ledger.actor('nadia')[1];self.assertEqual('checkpoint_play' in a['forms'],mode=='admit');self.assertEqual(len(live_calls),1);self.assertTrue(rt.verify()['valid'])
            return digest({'world':rt.ledger.world(),'actors':rt.ledger.actors(),'events':rt.ledger.events()})
        finally:session.close();rt.close()

    def test_checkpoint_then_cold_live(self):
        results=[]
        for profile in (SONNET,DEEP):
            for mode in ('admit','decline_end','decline_takeup'):
                with self.subTest(profile=profile.family,mode=mode),TemporaryDirectory() as tmp:results.append(self.arm(Path(tmp),profile,mode))
        self.assertEqual(results[:3],results[3:]);self.assertEqual(len(set(results)),3)

    def test_trial_selector_fails_closed_on_actual_packet(self):
        with TemporaryDirectory() as tmp:
            rt,source=self.prepare(Path(tmp)/'life.db');seen=[]
            form={'offer':'historically_possible_ordinary_course_ends','construct':'ORDINARY_COURSE_END','match':{'source':{'practice_ref':source['id']}},'augment':{'possible_object':OBJECT,'cue_terms':[]}}
            base=ConditionalPolicy({'nadia':policy([action('PRACTICE')],[form])})
            rt.semantic=ValidatingSemanticService(base);rt.step('nadia')
            selector=policy([TRIAL,action('WAIT')]);policy_check(selector);compiler=ConditionalPolicy({'nadia':selector})
            def cb(task,p):
                if task=='actor_attempt':
                    row,=[q for q in p['possible_end_trials'] if q.get('ordinary_course_basis_ref')];native=compiler.propose(task,p);self.assertEqual(native,{'task':task,'possible_end_trial_id':row['trial_id']})
                    idx={'task':task,'selection':{'roster':'possible_end_trials','index':p['possible_end_trials'].index(row)}};self.assertEqual(expand_actor_attempt_selection(p,idx),native)
                    for mode in ('foreign','clock','duplicate','nested','basis','identity','meaning','requester'):
                        q=deepcopy(p);t=q['possible_end_trials'][idx['selection']['index']]
                        if mode=='foreign':t['actor']='foreign'
                        elif mode=='clock':t['as_of_clock']+=1
                        elif mode=='duplicate':q['possible_end_trials'].append(deepcopy(t))
                        elif mode=='nested':
                            for o in q['options']:o.pop('possible_end_trials',None)
                        elif mode=='basis':t['ordinary_course_basis_ref']=None
                        elif mode=='identity':t['trial_id']='forged'
                        elif mode=='meaning':t['hypothesized_difference']='other meaning'
                        else:q['requesting_actor']='other'
                        self.assertEqual(compiler.propose(task,q),{'task':task,'action':'WAIT'},mode)
                        if mode!='duplicate':
                            with self.assertRaisesRegex(ValueError,'ACTOR_INDEX_ORDINARY_COURSE_TRIAL_UNBOUND'):expand_actor_attempt_selection(q,idx)
                    seen.append(row);return native
                return {'task':task,'candidates':[]} if task=='development' else {'task':task,'surface':'Ordinary activity.'}
            try:
                rt.semantic=ValidatingSemanticService(CallbackLLMProvider(cb));self.assertEqual(rt.step('nadia')['status'],'PERFORMED');self.assertEqual(len(seen),1);self.assertTrue(rt.verify()['valid'])
                for bad in (False,{'possible_object':OBJECT,'future_trial_id':'made-up'}):
                    q=deepcopy(selector);q['actions'][0]['ordinary_course_trial']=bad
                    with self.assertRaisesRegex(RecursionRefusal,'GEN_ORDINARY_COURSE_TRIAL_SELECTOR'):policy_check(q)
            finally:rt.close()
