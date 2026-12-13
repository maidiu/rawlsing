"""H435: dynamically interrupted independent carrier route, not a fixed plot."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.ordinary_mobility import route_available,record_crossing,feasible_dependent_transport
from um_sorok_organism.ordinary_route_interruptions import (
    POLICY,post_sourcefree_route_interruption,actual_route_interruption)
from tests.test_h421_paid_ordinary_mobility import travel_world
from tests.test_h37_m2_food_production_household import semantic

def spec(clock=1,start=1,end=4,route='workshop-home',source='carrier-repair'):
    return {'policy':POLICY,'source_ref':source,'at_world_clock':clock,
            'route_ref':route,'provider':'transport_board',
            'first_withheld':start,'last_withheld':end}

class DynamicCarrierRoute(unittest.TestCase):
    def test_paid_prior_crossing_current_posting_refusal_reopening_cold(self):
        with TemporaryDirectory() as d:
            db=str(Path(d)/'life');svc=semantic({})
            r=ConstitutiveRuntime(db,semantic=svc)
            try:
                w,people=travel_world();cash=sum(w['accounts'].values())
                r.ledger.initialize(w,people)
                self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='workshop')['status'],'PERFORMED')
                before=deepcopy(r.ledger.world()[1]);actors=deepcopy(r.ledger.actors())
                self.assertEqual(before['clock'],1)
                self.assertIsNotNone(feasible_dependent_transport(before,actors,'workshop','mother','nadia','home'))
                s=spec()
                p=r.post_sourcefree_route_interruption(s)
                self.assertEqual(p['status'],'POSTED_SOURCEFREE')
                after=r.ledger.world()[1]
                self.assertEqual(r.ledger.actors(),actors)
                self.assertEqual(after['clock'],before['clock'])
                for k in ('accounts','positions','ordinary_mobility_history','material_claims','ordinary_route_network','public_history','cues'):
                    self.assertEqual(after[k],before[k])
                self.assertEqual(r.post_sourcefree_route_interruption(s)['status'],'ALREADY_POSTED')
                self.assertEqual(r.ledger.world()[1],after)
                self.assertIsNone(actual_route_interruption(after,'workshop-home',1))
                self.assertFalse(route_available(after,'workshop','home','DEPENDENT')[0])
                self.assertIsNone(feasible_dependent_transport(after,actors,'workshop','mother','nadia','home'))
                forged=deepcopy(after)
                edge=forged['ordinary_route_network']['edges'][1]
                with self.assertRaisesRegex(ValueError,'MOBILITY_ROUTE_INTERRUPTED'):
                    record_crossing(forged,'mother','workshop','home','DEPENDENT',edge,dependent='nadia')
                self.assertEqual(forged,after)
                self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='home')['status'],'BLOCKED')
                w=r.ledger.world()[1]
                self.assertEqual(w['positions']['mother'],'workshop')
                self.assertEqual(w['positions']['nadia'],'workshop')
                self.assertEqual(w['ordinary_mobility_history'],before['ordinary_mobility_history'])
                self.assertEqual(w['accounts'],before['accounts'])
                self.assertEqual(actual_route_interruption(w,'workshop-home',1)['interruption_refs'],[p['source']['id']])
                while r.ledger.world()[1]['clock']<5:
                    self.assertEqual(r.step('mother',requested_action='REST')['status'],'PERFORMED')
                w=r.ledger.world()[1]
                self.assertTrue(route_available(w,'workshop','home','DEPENDENT')[0])
                self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='home')['status'],'PERFORMED')
                w=r.ledger.world()[1]
                self.assertEqual(w['positions']['nadia'],'home')
                self.assertEqual(w['accounts']['transport_board'],1.)
                self.assertAlmostEqual(sum(w['accounts'].values()),cash)
                self.assertEqual(len(w['ordinary_mobility_history']),2)
                self.assertEqual(w['ordinary_mobility_history'][0],before['ordinary_mobility_history'][0])
                self.assertTrue(r.verify()['valid']);snapshot=(w,r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=svc)
            try:
                self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snapshot)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()

    def test_invalid_sources_and_conflicting_replays_do_not_mutate(self):
        w,_=travel_world();w['clock']=1
        good=spec()
        for k,v in [('policy','invented'),('provider','unknown'),('at_world_clock',0),
                    ('first_withheld',0),('last_withheld',6),('first_withheld',True),
                    ('route_ref','missing'),('source_ref','')]:
            bad=deepcopy(w);s={**good,k:v};old=deepcopy(bad)
            with self.subTest(k=k),self.assertRaises(ValueError):
                post_sourcefree_route_interruption(bad,s)
            self.assertEqual(bad,old)
        post_sourcefree_route_interruption(w,good)
        old=deepcopy(w)
        with self.assertRaises(ValueError):
            post_sourcefree_route_interruption(w,{**good,'last_withheld':3})
        self.assertEqual(w,old)
        for field in ('id','network_digest','route_digest','spec_digest'):
            bad=deepcopy(w);bad['ordinary_route_interruptions'][0][field]='forged'
            with self.subTest(field=field),self.assertRaises(ValueError):
                route_available(bad,'workshop','home','ACTOR')

    def test_same_personal_cultural_history_different_actual_access(self):
        from tests.test_h423_irregular_cultural_life import irregular
        from tests.test_h122_open_ordinary_life import model
        from um_sorok_organism.types import adult
        from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
        from um_sorok_organism.ordinary_occasions import (drop_in_ref,history,
            read_personally_received_cultural_contacts)
        from um_sorok_organism.ordinary_mobility import POLICY as NETWORK_POLICY
        outcomes={}
        initial_contacts={}
        for arm in ('open','closed','reopened','unaffordable'):
            with self.subTest(arm=arm),TemporaryDirectory() as d:
                packets=[]
                def choose(task,p):
                    if task=='actor_attempt' and p['actor']['id']=='b':
                        opts=[q for q in p.get('practical_options',[])
                              if q.get('operation')=='SING'
                              and q.get('occasion_basis')=='OWN_INSPECTED_PUBLIC_TERMS']
                        packets.append(deepcopy(opts))
                        if opts and opts[0].get('personally_received_singing_contexts'):
                            return {'task':task,'practical_option_id':opts[0]['option_id']}
                    return model(task,p)
                svc=ValidatingSemanticService(CallbackLLMProvider(choose))
                r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=svc)
                try:
                    w=irregular()
                    w['institutions']['transport_board']={'kind':'DECLARED_TRANSPORT_SERVICE'}
                    w['accounts'].update(b=.25 if arm=='unaffordable' else .5,transport_board=0.)
                    w['ordinary_route_network']={'policy':NETWORK_POLICY,'source_ref':'actual-carrier-fixture','edges':[
                        {'id':f'{a}-{b}','origin':a,'destination':b,'first_clock':0,'last_clock':100,
                         'modes':['ACTOR'],'fare':{'source_ref':f'fare-{a}-{b}',
                         'provider':'transport_board','amount':.25}}
                        for a,b in (('home','workshop'),('workshop','home'))]}
                    r.ledger.initialize(w,[adult(a,a.upper()) for a in ('a','b','c')])
                    def advance(t):
                        q=r.continue_mixed_history(t,ordinary_span=100,detail_beats=1,period_processes=[])
                        self.assertEqual(q['status'],'MODELED_HISTORY_CUT_REACHED')
                    self.assertEqual(r.step('b',requested_action='INSPECT',object_ref='song-poster')['status'],'PERFORMED')
                    advance(4)
                    self.assertEqual(r.step('a',requested_action='SING',object_ref=drop_in_ref('evening',4))['status'],'PERFORMED')
                    contacts=read_personally_received_cultural_contacts(r.ledger,'b',4,5)['contacts']
                    self.assertEqual(len(contacts),1)
                    initial_contacts[arm]=deepcopy(contacts)
                    self.assertEqual(r.step('b',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                    now=r.ledger.world()[1]['clock']
                    if arm in ('closed','reopened'):
                        if arm=='closed':start,end=19,22
                        else:start,end=17,18
                        old=deepcopy(r.ledger.actors())
                        r.post_sourcefree_route_interruption(spec(now,start,end))
                        self.assertEqual(r.ledger.actors(),old)
                    advance(19)
                    before=r.ledger.world()[1]
                    allowed=arm in ('open','reopened')
                    self.assertEqual(route_available(before,'workshop','home','ACTOR')[0],arm!='closed')
                    moved=r.step('b',requested_action='MOVE',object_ref='home')
                    self.assertEqual(moved['status'],'PERFORMED' if allowed else 'BLOCKED')
                    at=r.ledger.world()[1]
                    self.assertEqual(at['clock'],20)
                    self.assertEqual(at['positions']['b'],'home' if allowed else 'workshop')
                    self.assertEqual(at['accounts']['transport_board'],.5 if allowed else .25)
                    self.assertEqual(len(at['ordinary_mobility_history']),2 if allowed else 1)
                    self.assertEqual(at['ordinary_mobility_history'][0],before['ordinary_mobility_history'][0])
                    x=r.step('b')
                    self.assertEqual((x['attempt'],x['status']),('SING' if allowed else 'WAIT','PERFORMED'))
                    self.assertEqual(bool(packets[-1]),allowed)
                    if allowed:
                        self.assertEqual(len(packets[-1][0]['personally_received_singing_contexts']),1)
                        self.assertEqual(packets[-1][0]['personally_received_singing_contexts'][0]['received_sign_ref'],
                                         contacts[0]['received_sign_ref'])
                    w=r.ledger.world()[1];acts=history(w)[-1]
                    self.assertEqual(set(acts[drop_in_ref('evening',4)]),{'a'})
                    self.assertEqual(set(acts.get(drop_in_ref('evening',18),{})),{'b'} if allowed else set())
                    self.assertEqual(read_personally_received_cultural_contacts(r.ledger,'b',4,5)['contacts'],contacts)
                    self.assertTrue(r.verify()['valid'])
                    outcomes[arm]=x['attempt']
                finally:r.close()
        self.assertEqual(outcomes,{'open':'SING','closed':'WAIT','reopened':'SING','unaffordable':'WAIT'})
        # Preserve source identity and personal history across matched arms;
        # account changes are independent material terms, not a new psyche.
        for arm in ('closed','reopened','unaffordable'):
            self.assertEqual(initial_contacts[arm][0]['received_sign_ref'],
                             initial_contacts['open'][0]['received_sign_ref'])

if __name__=='__main__':unittest.main()
