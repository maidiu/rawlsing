"""One checkpoint can condition later activity on a formation not yet acquired."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import digest
from modern_generation_port_r28 import ConditionalPolicy,policy_check,ModernDevelopmentOwner,ModernGeneration
from um_sorok_organism.live_psychological_llm import ExplicitDevelopmentalCheckpointProvider,ExplicitLiveTurnProvider,expand_live_wire_request
from live_turn_port_r38 import LiveTurnSession
from test_inference_handoffs_r1 import SONNET,DEEP,opts,body,system,reply
from test_modern_generation_port_r28 import event,retro,action,policy
from test_inference_course_affect_dependencies import CourseAffectDependencies,policy as course_policy


class ProspectiveAcquiredAffect(unittest.TestCase):
    def test_checkpoint_formation_then_cold_live(self):
        results=[]
        for profile in (SONNET,DEEP):
            for admit in (True,False):
                with self.subTest(profile=profile.family,admit=admit),TemporaryDirectory() as tmp:
                    root=Path(tmp);db=root/'life.sqlite'
                    old=CourseAffectDependencies().arm(db,False,through=3)[0]
                    eid=old['expectation_ref'];matches=[{'ref':old['id'],'orientation':'APPROACH'},
                        {'expectation_ref':eid,'orientation':'WITHHOLD'}]
                    conditional=course_policy(matches);policy_check(conditional)
                    rt=ConstitutiveRuntime(str(db));calls=[]
                    def hist(wire):
                        req=body(wire);calls.append(req)
                        self.assertIn('expectation_ref,orientation',system(wire))
                        if req['mode']=='TERMINAL':return reply(profile,{'retrospective':retro(req),'prospective':None})
                        self.assertEqual(req['mode'],'BOOTSTRAP');ctx=req['context'];clock=ctx['clock']
                        rows=[a for e in rt.ledger.actor('a')[1]['expectations'] for a in e.get('affective_organizations',[])]
                        self.assertEqual(rows,[old])
                        appraisal={'offer':'historically_possible_delayed_appraisals','construct':'DELAYED_APPRAISAL',
                            'match':{'expectation_ref':eid},'augment':{'appraisal':'MEANING_UNRESOLVED'}}
                        affect={'offer':'historically_possible_activity_affects','construct':'ACTIVITY_AFFECT',
                            'match':{'expectation_ref':eid,'object_affect_ref':None},
                            'augment':{'affect_name':'unease','personal_sense':'Rest carries another significance.',
                                       'course_orientation':'WITHHOLD'}}
                        policies=[policy([action('REST')],[appraisal]),policy([action('REST')],[affect] if admit else []),conditional]
                        return reply(profile,{'retrospective':None,'prospective':[
                            event(ctx,'affect-'+str(i),clock+i+1,'a',{'a':p}) for i,p in enumerate(policies)]})
                    hp=ExplicitDevelopmentalCheckpointProvider(**opts(profile),sourcefree_checkpoint_attested=True,transport=hist)
                    owner=ModernDevelopmentOwner(rt,'a',root/'owner.sqlite',sourcefree_attested=True)
                    g=ModernGeneration(owner,hp,root/'batch.sqlite',root/'cycle.json')
                    try:
                        batch=g.bootstrap();expected='REST' if admit else 'WAIT'
                        self.assertEqual([r['objective']['attempt'] for r in batch['records']],['REST','REST',expected])
                        self.assertTrue(all(r['consequences']['remote_calls_during_event']==0 for r in batch['records']))
                        self.assertEqual(batch['records'][-1]['consequences']['conditional_routes']['checkpoint_course_affects_'+('matched' if admit else 'unmet')],1)
                        g.finish();g.terminal_handoff();self.assertTrue(g.engine.verify());self.assertTrue(rt.verify()['valid'])
                        self.assertEqual(len(calls),2)
                    finally:g.close();rt.close()
                    rt=ConstitutiveRuntime(str(db));rt.cue(kind='ordinary_contact',tags=['rest'],description='A sign.',lasting_ticks=4)
                    live_calls=[]
                    def live(wire):
                        req=expand_live_wire_request(body(wire));live_calls.append(req)
                        self.assertIn('expectation_ref,orientation',system(wire));p=req['principal_packet']
                        if admit:
                            # Two syntactically different selectors cannot spend the same affect twice.
                            bad=course_policy([{'ref':old['id'],'orientation':'APPROACH'},
                                               {'expectation_ref':eid,'orientation':'APPROACH'}])
                            self.assertEqual(ConditionalPolicy({'a':bad}).propose('actor_attempt',p)['action'],'WAIT')
                            # Ambiguous actual affect identity cannot be resolved by order.
                            bad=deepcopy(p)
                            for roster in (bad['practical_options'],*[o['practical_alternatives'] for o in bad['options'] if 'practical_alternatives' in o],
                                           *[o['practical_alternatives'] for o in bad['situated']['candidate_actions'] if 'practical_alternatives' in o]):
                                for row in roster:
                                    if row.get('project_id')=='rest' and row['operation']=='REST':
                                        a=deepcopy(next(a for a in row['course_affective_organizations'] if a['course_orientation']=='WITHHOLD'));a['id']='ambiguous';row['course_affective_organizations'].append(a)
                            self.assertEqual(ConditionalPolicy({'a':conditional}).propose('actor_attempt',bad)['action'],'WAIT')
                        return reply(profile,{'policies':{'a':conditional}})
                    lp=ExplicitLiveTurnProvider(**opts(profile),sourcefree_live_attested=True,transport=live)
                    session=LiveTurnSession(rt,lp,root/'live.sqlite',sourcefree_attested=True)
                    try:
                        session.continue_independent();self.assertEqual(rt.ledger.latest_event()['envelope']['payload']['attempt']['action'],expected)
                        self.assertEqual(len(live_calls),1);self.assertEqual(lp.usage_snapshot()['total'],1)
                        self.assertTrue(rt.verify()['valid']);results.append(digest({'actors':rt.ledger.actors(),'world':rt.ledger.world(),'events':rt.ledger.events()}))
                    finally:session.close();rt.close()
        self.assertEqual(results[:2],results[2:]);self.assertNotEqual(*results[:2])
