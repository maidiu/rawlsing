"""Synthetic source-qualified receipt crowding, not actual developmental life."""
import unittest
from copy import deepcopy
from um_sorok_organism.types import adult
from um_sorok_organism.reflective_regulation import (
    _received_event_memory_witness, _comparison_source_witness,
    offer_private_rehearsals, offer_private_comparisons)


def received_memory(actor, origin, clock, count):
    ex,sign = origin+'_experience',origin+'_sign'
    signs=[{'ref':sign+str(i),'kind':'performed_speak','source_actor':'other','tags':['voice']} for i in range(count)]
    receipt={'actor':actor['id'],'event_ref':origin,'experience_ref':ex,'clock':clock,
             'location':'home','signs':deepcopy(signs),'no_own_attempt_or_other_mind_inferred':True}
    actor['evidence_paths'].append({'event':origin,'experience_ref':ex,'own_action':None,
        'purpose_status':'NO_ACTOR_AUTHORED_ATTEMPT','practical_option_ref':None,
        'received_event_source_analytic_only':receipt,'received_cue_refs':[s['ref'] for s in signs],
        'lived_affect_signs_analytic_only':deepcopy(signs)})
    for i in range(count):
        m={'id':origin+str(i),'origin':[origin],'experience':ex,
           'content':'A personally acquired interpretation '+str(i),'cue_terms':['voice'],
           'status':'ACTOR_ACCESSIBLE'}
        m['received_event_memory']=_received_event_memory_witness(actor,actor['id'],m,sign+str(i))
        actor['memories'].append(m)


class HistoricalComparisonCrowding(unittest.TestCase):
    def test_actual_source_roster_and_severance(self):
        a=adult('a','A')
        received_memory(a,'old',1,1)
        received_memory(a,'recent',2,13)
        args=(a,10,'hall',['WAIT','ORIENT'])
        incumbent=offer_private_rehearsals(*args,comparison=True)
        self.assertEqual(len(incumbent),12)
        self.assertEqual({q['memory_event_ref'] for q in incumbent},{'recent'})
        actual=offer_private_comparisons(*args)
        self.assertEqual(len(actual),12)
        self.assertEqual(actual[:11],incumbent[:11])
        self.assertEqual(actual[-1]['memory_event_ref'],'old')
        self.assertTrue(all(_comparison_source_witness(a,'a',q) for q in actual))
        self.assertEqual(offer_private_comparisons(*args),actual)
        self.assertEqual(offer_private_rehearsals(*args),[])
        broken=deepcopy(a);broken['evidence_paths'][0]['received_cue_refs']=[]
        self.assertEqual(offer_private_comparisons(broken,10,'hall',['WAIT','ORIENT']),[])
        hidden=deepcopy(a);hidden['memories'][0]['status']='ACTOR_INACCESSIBLE'
        self.assertEqual(offer_private_comparisons(hidden,10,'hall',['WAIT','ORIENT']),[])
        self.assertEqual(offer_private_comparisons(a,10,'hall',['ORIENT']),[])
        immature=deepcopy(a);immature['body']['language']=0
        self.assertEqual(offer_private_comparisons(immature,10,'hall',['WAIT','ORIENT']),[])
