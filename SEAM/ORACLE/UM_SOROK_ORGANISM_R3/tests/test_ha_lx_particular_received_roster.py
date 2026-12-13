"""HA LX: controlled historical receipt roster, not an independently lived history."""
import unittest
from copy import deepcopy
from um_sorok_organism.reflective_regulation import (
    _received_event_memory_witness, offer_private_rehearsals, offer_private_comparisons)


def add(a,clock,other):
    ev=f'event-{clock}';ex=f'experience-{clock}';sign=f'sign-{clock}'
    s={'ref':sign,'kind':'performed_turn_object','source_actor':other,'tags':['play']}
    r={'actor':'a','event_ref':ev,'experience_ref':ex,'clock':clock,'location':'home',
       'signs':[deepcopy(s)],'no_own_attempt_or_other_mind_inferred':True}
    a['evidence_paths'].append({'event':ev,'experience_ref':ex,'own_action':None,
        'purpose_status':'NO_ACTOR_AUTHORED_ATTEMPT','practical_option_ref':None,
        'received_event_source_analytic_only':r,'received_cue_refs':[sign],
        'lived_affect_signs_analytic_only':[deepcopy(s)]})
    m={'id':f'memory-{clock}','origin':[ev],'experience':ex,'content':f'Recalled occasion {clock}.',
       'cue_terms':['play'],'status':'ACTOR_ACCESSIBLE'}
    m['received_event_memory']=_received_event_memory_witness(a,'a',m,sign)
    a['memories'].append(m)
    return m


class ParticularReceivedRoster(unittest.TestCase):
    def fixture(self):
        a={'id':'a','body':{'language':1.,'regulation':1.,'rest':1.},
           'memories':[],'evidence_paths':[],'lived_genesis_episodes':[],'forms':{},
           'expectations':[],'links':[],'relational_motifs':[]}
        for clock,other in [(1,'b'),(2,'c'),(3,'b'),(4,'c')]+[(n,'d') for n in range(5,22)]:
            add(a,clock,other)
        return a

    def test_older_distinct_others_and_occasions(self):
        a=self.fixture();before=deepcopy(a)
        base=offer_private_rehearsals(a,30,'elsewhere',['WAIT','REST'],comparison=True)
        self.assertEqual(len(base),12)
        self.assertTrue(all(q['received_event_memory']['source_actor']=='d' for q in base))
        rows=offer_private_comparisons(a,30,'elsewhere',['WAIT','REST'])
        self.assertEqual(rows[:12],base)
        self.assertEqual([q['memory_ref'] for q in rows[12:]],['memory-4','memory-3','memory-2','memory-1'])
        self.assertEqual(a,before)

    def test_access_and_ancestry_still_bind(self):
        a=self.fixture()
        a['memories'][0]['status']='INACCESSIBLE'
        a['evidence_paths'][2]['received_cue_refs']=[]
        rows=offer_private_comparisons(a,30,'away',['WAIT','REST'])
        self.assertEqual([q['memory_ref'] for q in rows[12:]],['memory-4','memory-2'])
        self.assertEqual(offer_private_comparisons(a,30,'away',['REST']),[])
        a['body']['rest']=0
        self.assertEqual(offer_private_comparisons(a,30,'away',['WAIT','REST']),[])

    def test_cap_and_reissue(self):
        a=self.fixture()
        for n in range(22,42):add(a,n,'other-'+str(n))
        rows=offer_private_comparisons(a,50,'away',['WAIT','REST'])
        self.assertLessEqual(len(rows),20)
        self.assertEqual(rows,offer_private_comparisons(a,50,'away',['WAIT','REST']))
        self.assertEqual(len({q['rehearsal_id'] for q in rows}),len(rows))


if __name__=='__main__':unittest.main()
