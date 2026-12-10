"""Native owner tests: same objective boundary and exact context seal."""
import unittest
from copy import deepcopy
from um_sorok_organism.types import blank_world,adult,digest
from um_sorok_organism.continuity_clock import (settle_external_notice_boundary,
    contingent_notice_context_receipt,qualify_contingent_world_notice)
from tests.test_h38_m2_institutional_supply import contract,HALL,WORK

class ExternalBoundaryOwner(unittest.TestCase):
    def test_external_boundary_uses_existing_independent_delivery(self):
        w=blank_world();w['sites']['hall']['stock']=6;w['sites']['workshop']['stock']=0
        w['accounts'].update(workshop_steward=10.,hall_board=0.)
        w['institutional_supply_contracts']=[contract('external-input',HALL,WORK,units=2,first=1,last=3,interval=2)]
        w['clock']=1;settle_external_notice_boundary(w)
        self.assertEqual(w['sites']['workshop']['stock'],2)
        snap=deepcopy(w);settle_external_notice_boundary(w);self.assertEqual(w,snap)
        w['clock']=2;settle_external_notice_boundary(w)
        self.assertEqual(len(w['institutional_supply_history']),1)
        w['clock']=3;settle_external_notice_boundary(w)
        self.assertEqual(w['sites']['workshop']['stock'],4)
        self.assertEqual([q['clock'] for q in w['institutional_supply_history']],[1,3])
        self.assertFalse(w['public_history'])

    def test_context_sealed_as_analyst_receipt_not_an_actor_fact(self):
        w=blank_world();a=adult('a','A');w['positions']['a']='home'
        w['sites']['home']['ordinary_environment']={'source_ref':'light','origin_clock':0,'phases':[{'ticks':2,'light':'lit','sound_path':'audible'},{'ticks':2,'light':'dark','sound_path':'blocked'}]}
        p={'offer_id':'notice','at_world_clock':0,'location':'home','kind':'ordinary_contact',
            'tags':['ordinary'],'description':'A sound.','required_actor_locations':{'a':'home'},
            'required_context':[{'kind':'CURRENT_ENVIRONMENT','light':'lit','sound_path':'audible'}]}
        v=qualify_contingent_world_notice(w,{'a':a},p)
        q=contingent_notice_context_receipt(p,v)['contingent_context_receipt_analyst_only']
        self.assertEqual(q['proposal_hash'],digest(p))
        self.assertEqual(q['qualified_context_digest'],digest(q['qualified_context_analyst_only']))
        self.assertEqual(q['at_world_clock'],0)
        self.assertTrue(q['not_actor_knowledge_or_fated_outcome'])
        self.assertEqual(w['cues'],[])
        bad=deepcopy(v);bad['qualified_context_digest']='wrong'
        with self.assertRaisesRegex(ValueError,'CONTEXT_RECEIPT_MISMATCH'):
            contingent_notice_context_receipt(p,bad)
        bad=deepcopy(v);bad['status']='INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED'
        with self.assertRaisesRegex(ValueError,'UNQUALIFIED_CONTEXT_RECEIPT'):
            contingent_notice_context_receipt(p,bad)
