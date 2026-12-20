"""H122: an actual independently inhabited public cultural window, not a pair plot."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.ordinary_occasions import (DROP_IN_POLICY,drop_in_ref,occasion_terms,
    history,next_boundary,OFFER,offer_terms,charters)
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService

def model(task,p):
    if task=='actor_attempt':return {'task':task,'action':'WAIT'}
    if task=='development':return {'task':task,'candidates':[]}
    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
    raise AssertionError(task)

def habitat(capacity=2):
    w=blank_world()
    c={'id':'evening','policy':DROP_IN_POLICY,'source_ref':'fictional-open-singing','site':'home',
        'activity':'SING','participants':['a','b','c'],'places':capacity,'start':4,'end':12,
        'public_notice_ref':'song-poster'}
    w['ordinary_occasion_charters']={'evening':c}
    w['public_notices']=[{'id':'song-poster','location':'home','public':True,'effective_from':0,'effective_until':3,
        'public_text':'Singing is available from 4 through 12; two places in this window.',
        'public_terms':['singing','open participation'],'ordinary_occasion_terms':occasion_terms(c)}]
    return w

class OpenOrdinaryLife(unittest.TestCase):
    def test_independent_participation_without_pair_or_required_adult_ends(self):
        with TemporaryDirectory() as d:
            db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(model))
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                w=habitat();people=[adult(a,a.upper()) for a in ('a','b','c')]
                r.ledger.initialize(w,people)
                ref=drop_in_ref('evening')
                self.assertEqual(occasion_terms(w['ordinary_occasion_charters']['evening'])['attendance_policy'],'INDEPENDENT_DROP_IN')
                self.assertIsNone(offer_terms(charters(r.ledger.world()[1]),'evening'))
                self.assertEqual(r.step('a',requested_action=OFFER,target='b',object_ref='evening')['status'],'BLOCKED')
                self.assertEqual(r.step('a',requested_action='SING',object_ref=ref)['status'],'BLOCKED')
                now=r.ledger.world()[1]['clock']
                self.assertEqual(next_boundary(r.ledger.world()[1],20)['at'],4)
                r.background(4-now)
                self.assertEqual(r.step('a',requested_action='SING',object_ref=ref)['status'],'PERFORMED')
                self.assertEqual(r.step('b',requested_action='WAIT')['status'],'PERFORMED')
                self.assertEqual(r.step('b',requested_action='SING',object_ref=ref)['status'],'PERFORMED')
                self.assertEqual(r.step('c',requested_action='SING',object_ref=ref)['status'],'BLOCKED')
                self.assertEqual(r.step('a',requested_action='SING',object_ref=ref)['status'],'BLOCKED')
                w=r.ledger.world()[1];_,offers,accepted,closed,acts=history(w)
                self.assertEqual(set(acts[ref]),{'a','b'})
                self.assertEqual((offers,accepted,closed),({},{},{}))
                self.assertEqual(len(w['ordinary_occasion_history']),2)
                self.assertTrue(all(not a['projects'] for a in r.ledger.actors().values()))
                for mode in ('source','event','charter','publication'):
                    bad=deepcopy(w)
                    if mode=='source':bad['ordinary_occasion_history'][0]['actor']='c'
                    if mode=='event':bad['public_history']=[e for e in bad['public_history'] if e.get('ordinary_occasion_ref')!=acts[ref]['a']['id']]
                    if mode=='charter':bad['ordinary_occasion_charters']['evening']['places']=1
                    if mode=='publication':bad['public_notices']=[]
                    with self.assertRaises(ValueError):history(bad)
                r.background(12-w['clock'])
                self.assertEqual(r.step('c',requested_action='SING',object_ref=ref)['status'],'BLOCKED')
                self.assertEqual(len(r.ledger.world()[1]['ordinary_occasion_history']),2)
                self.assertTrue(r.verify()['valid'])
                snap=(r.ledger.world()[1],r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap)
                self.assertEqual(set(history(r.ledger.world()[1])[-1][ref]),{'a','b'})
                self.assertTrue(r.verify()['valid'])
            finally:r.close()

    def test_unpublished_or_future_or_divergent_charter_cannot_settle(self):
        with TemporaryDirectory() as d:
            for mode in ('missing','future','wrong_terms','nonpublic'):
                with self.subTest(mode=mode):
                    w=habitat()
                    if mode=='missing':w['public_notices']=[]
                    if mode=='future':w['public_notices'][0].update(effective_from=8,effective_until=10)
                    if mode=='wrong_terms':w['public_notices'][0]['ordinary_occasion_terms']['end']=11
                    if mode=='nonpublic':w['public_notices'][0]['public']=False
                    r=ConstitutiveRuntime(str(Path(d)/mode),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                    try:
                        r.ledger.initialize(w,[adult(a,a.upper()) for a in ('a','b','c')])
                        r.background(4)
                        self.assertEqual(r.step('a',requested_action='SING',object_ref=drop_in_ref('evening'))['status'],'BLOCKED')
                        self.assertEqual(history(r.ledger.world()[1])[-1],{})
                        self.assertTrue(r.verify()['valid'])
                    finally:r.close()
