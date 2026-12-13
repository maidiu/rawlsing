"""Same-current-occasion native peer read: reference equivalence, no cache."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world,canonical
from live_turn_port_r38 import OneTurnPolicy,LiveTurnSession,MAX_PEERS,require,detached
from developmental_recursion.contracts import RecursionRefusal


def reference(self,principal,packet):
    people=self.rt.ledger.actors()
    w=self.rt.ledger.world(self.rt.world_id)[1]
    loc=w['positions'].get(principal)
    relevant={a for a in people if a!=principal and w['positions'].get(a)==loc}
    for pool in ('practical_options','addressed_lexical_options'):
        for q in packet.get(pool,[]):
            peer=q.get('world_request',{}).get('addressed_party_ref')
            if peer in people and peer!=principal:relevant.add(peer)
    require(len(relevant)<=MAX_PEERS,'LIVE_PEER_SCOPE_REQUIRES_EXPLICIT_QUALIFICATION')
    out={}
    for a in sorted(relevant):
        tip=self.rt.situated(a);own=self.rt.see(a)
        out[a]={'actor':{'id':a,'role':people[a]['role'],'body':people[a]['body']},
            'accessible':{k:v for k,v in own.items() if k!='inaccessible_count'},
            'candidate_actions':tip['candidate_actions'],'recruited':tip['recruited'],
            'currents':tip['currents'],'inhibited':tip['inhibited'],'antagonisms':tip['antagonisms'],
            'not_principal_access_or_coactor_consent':True}
    return detached(out)


def setup(path):
    rt=ConstitutiveRuntime(str(path))
    people=[adult('a','A'),adult('b','B'),adult('c','C'),adult('d','D','workshop')]
    for person in people:
        person['projects']=[{'id':'rest','object':'rest','means':['REST'],'priority':.7,'status':'active'}]
    rt.ledger.initialize(blank_world(),people)
    rt.cue('a',tags=['private-b'],private_to='b',lasting_ticks=8)
    return rt


class PeerCurrentReadCourt(unittest.TestCase):
    def test_native_equivalence_and_freshness(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'life.sqlite';rt=setup(p)
            def read(fn,policy):
                stmts=[];rt.ledger.conn.set_trace_callback(stmts.append)
                try:result=fn(policy,'a',{})
                finally:rt.ledger.conn.set_trace_callback(None)
                bodies=[s for s in stmts if s.startswith(('SELECT version,body FROM','SELECT id,body FROM'))]
                return result,len(bodies)
            try:
                before=rt.verify();policy=OneTurnPolicy(rt,None,None,before['last_hash'])
                expected,n=read(reference,policy)
                got,m=read(OneTurnPolicy.peer_tips,policy)
                self.assertEqual(got,expected);self.assertEqual(set(got),{'b','c'})
                self.assertIn('private-b',canonical(got['b']['accessible']))
                self.assertNotIn('private-b',canonical(got['c']['accessible']))
                self.assertEqual((n,m),(10,2));self.assertEqual(rt.verify(),before)
                rt.cue('a',tags=['new-private-c'],private_to='c',lasting_ticks=4)
                with self.assertRaisesRegex(RecursionRefusal,'LIVE_PEER_SOURCE_CHANGED'):
                    policy.peer_tips('a',{})
            finally:rt.close()
            rt=ConstitutiveRuntime(str(p))
            try:
                policy=OneTurnPolicy(rt,None,None,rt.verify()['last_hash'])
                now,m=read(OneTurnPolicy.peer_tips,policy)
                self.assertEqual(now,reference(policy,'a',{}))
                self.assertIn('new-private-c',canonical(now['c']['accessible']))
                self.assertNotIn('new-private-c',canonical(now['b']['accessible']))
                self.assertEqual(m,2)
            finally:rt.close()

    def test_intervening_commit_detected_before_provider(self):
        with TemporaryDirectory() as d:
            rt=setup(Path(d)/'life.sqlite')
            try:
                policy=OneTurnPolicy(rt,None,None,rt.verify()['last_hash'])
                old=rt.ledger.world
                def change(*args):
                    result=old(*args)
                    with patch.object(rt.ledger,'world',old):
                        rt.cue('a',tags=['intervening'],private_to='b')
                    return result
                with patch.object(rt.ledger,'world',change):
                    with self.assertRaisesRegex(RecursionRefusal,'LIVE_PEER_SOURCE_CHANGED'):
                        policy.peer_tips('a',{})
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

    def test_actual_independent_turn_matches_reference(self):
        with TemporaryDirectory() as d:
            outputs=[]
            for i,fn in enumerate((reference,OneTurnPolicy.peer_tips)):
                rt=setup(Path(d)/f'life{i}.sqlite');requests=[]
                class Provider:
                    def call(self,req):
                        requests.append(req)
                        return {'policies':{req['principal']:{'actions':[{'action':'REST'}],
                                      'formation':{'base':'NONE','rules':[]}}}}
                session=LiveTurnSession(rt,Provider(),Path(d)/f'attempt{i}.sqlite',sourcefree_attested=True)
                try:
                    with patch.object(OneTurnPolicy,'peer_tips',fn):
                        out=session.continue_independent()
                    self.assertTrue(rt.verify()['valid']);self.assertEqual(len(requests),1)
                    self.assertEqual(session.custody.receipts()[-1]['outcome'],'ACTUAL_TURN_COMMITTED')
                    outputs.append((out,requests,rt.ledger.actors(),rt.ledger.world(),rt.ledger.events()))
                finally:session.close();rt.close()
            self.assertEqual(outputs[0],outputs[1])
