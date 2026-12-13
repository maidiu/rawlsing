"""H438: real new routes can arise after actual personal history."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.ordinary_mobility import POLICY,route_available,record_crossing
from um_sorok_organism.ordinary_route_interruptions import (
    OPENING_POLICY,post_sourcefree_carrier_route)
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import (drop_in_ref,history,
    read_personally_received_cultural_contacts)
from tests.test_h423_irregular_cultural_life import irregular
from tests.test_h122_open_ordinary_life import model
from tests.test_h435_dynamic_carrier_route import spec as interruption


def edge(ref='new-return',origin='workshop',destination='home',start=19,end=22,amount=.25):
    return {'id':ref,'origin':origin,'destination':destination,
            'first_clock':start,'last_clock':end,'modes':['ACTOR'],
            'fare':{'source_ref':'fare-'+ref,'provider':'transport_board','amount':amount}}


def opening(now=6,**kw):
    return {'policy':OPENING_POLICY,'source_ref':'new-carrier-service','at_world_clock':now,
            'edge':edge(**kw)}


def initial():
    w=irregular()
    w['institutions']['transport_board']={'kind':'DECLARED_TRANSPORT_SERVICE'}
    w['accounts'].update(b=.5,transport_board=0.)
    w['ordinary_route_network']={'policy':POLICY,'source_ref':'initial-outbound-only',
        'edges':[edge('old-outbound','home','workshop',0,100)]}
    return w


class NewCarrierRoute(unittest.TestCase):
    def test_new_service_changes_actual_later_participation_not_prior_receipt(self):
        outcomes={}
        for arm in ('missing','opened','opened_interrupted'):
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
                db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    r.ledger.initialize(initial(),[adult(a,a.upper()) for a in ('a','b','c')])
                    def advance(t):
                        self.assertEqual(r.continue_mixed_history(t,ordinary_span=100,detail_beats=1,
                            period_processes=[])['status'],'MODELED_HISTORY_CUT_REACHED')
                    self.assertEqual(r.step('b',requested_action='INSPECT',object_ref='song-poster')['status'],'PERFORMED')
                    advance(4)
                    self.assertEqual(r.step('a',requested_action='SING',object_ref=drop_in_ref('evening',4))['status'],'PERFORMED')
                    contacts=read_personally_received_cultural_contacts(r.ledger,'b',4,5)['contacts']
                    self.assertEqual(len(contacts),1)
                    self.assertEqual(r.step('b',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                    old=deepcopy(r.ledger.world()[1]);actors=deepcopy(r.ledger.actors())
                    self.assertEqual(old['clock'],6)
                    self.assertFalse(route_available(old,'workshop','home','ACTOR')[0])
                    if arm!='missing':
                        p=r.post_sourcefree_carrier_route(opening())
                        self.assertEqual(p['status'],'POSTED_SOURCEFREE')
                        w=r.ledger.world()[1]
                        self.assertEqual(r.ledger.actors(),actors)
                        for key in ('accounts','positions','ordinary_mobility_history','material_claims','ordinary_route_network','public_history','cues'):
                            self.assertEqual(w[key],old[key])
                        self.assertEqual(r.post_sourcefree_carrier_route(opening())['status'],'ALREADY_POSTED')
                        if arm=='opened_interrupted':
                            r.post_sourcefree_route_interruption(interruption(6,19,20,'new-return'))
                    advance(18)
                    self.assertFalse(route_available(r.ledger.world()[1],'workshop','home','ACTOR')[0])
                    advance(19)
                    allowed=arm=='opened'
                    self.assertEqual(route_available(r.ledger.world()[1],'workshop','home','ACTOR')[0],allowed)
                    x=r.step('b',requested_action='MOVE',object_ref='home')
                    self.assertEqual(x['status'],'PERFORMED' if allowed else 'BLOCKED')
                    w=r.ledger.world()[1]
                    self.assertEqual(w['accounts']['transport_board'],.5 if allowed else .25)
                    self.assertEqual(w['ordinary_mobility_history'][0],old['ordinary_mobility_history'][0])
                    if allowed:self.assertEqual(w['ordinary_mobility_history'][1]['route_ref'],'new-return')
                    x=r.step('b')
                    self.assertEqual((x['attempt'],x['status']),('SING' if allowed else 'WAIT','PERFORMED'))
                    self.assertEqual(bool(packets[-1]),allowed)
                    if allowed:self.assertEqual(packets[-1][0]['personally_received_singing_contexts'][0]['received_sign_ref'],
                                               contacts[0]['received_sign_ref'])
                    w=r.ledger.world()[1];acts=history(w)[-1]
                    self.assertEqual(set(acts.get(drop_in_ref('evening',18),{})),{'b'} if allowed else set())
                    self.assertEqual(read_personally_received_cultural_contacts(r.ledger,'b',4,5)['contacts'],contacts)
                    advance(24)
                    w=r.ledger.world()[1];self.assertFalse(route_available(w,'workshop','home','ACTOR')[0])
                    self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
                    outcomes[arm]=x['attempt']
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
                finally:r.close()
        self.assertEqual(outcomes,{'missing':'WAIT','opened':'SING','opened_interrupted':'WAIT'})

    def test_invalid_ambiguous_retroactive_or_forged_opening_refused(self):
        w=initial();w['clock']=6
        for mutation in ('past','old_id','overlap','provider','human','future_post','empty_source'):
            bad=deepcopy(w);s=opening()
            if mutation=='past':s['edge']['first_clock']=5
            elif mutation=='old_id':s['edge']['id']='old-outbound'
            elif mutation=='overlap':s['edge'].update(origin='home',destination='workshop')
            elif mutation=='provider':s['edge']['fare']['provider']='missing'
            elif mutation=='human':s['edge']['modes'].append('HUMAN')
            elif mutation=='future_post':s['at_world_clock']=7
            else:s['source_ref']=''
            with self.subTest(mutation=mutation),self.assertRaises(ValueError):
                post_sourcefree_carrier_route(bad,s)
            self.assertEqual(bad,w)
        post_sourcefree_carrier_route(w,opening())
        before=deepcopy(w)
        with self.assertRaises(ValueError):
            post_sourcefree_carrier_route(w,opening(end=23))
        self.assertEqual(w,before)
        for field in ('id','base_network_digest','edge_digest','spec_digest'):
            bad=deepcopy(w);bad['ordinary_carrier_route_openings'][0][field]='forged'
            with self.subTest(field=field),self.assertRaises(ValueError):
                route_available(bad,'workshop','home','ACTOR',19)

if __name__=='__main__':unittest.main()
