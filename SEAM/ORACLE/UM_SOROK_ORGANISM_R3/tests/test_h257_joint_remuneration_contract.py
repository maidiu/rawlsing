"""H257: two independently qualified remuneration families share one wage arithmetic.

This is a frozen CONVERGENCE proposal, not a new work regime or shared-owner
publication. No trained contribution can inherit a paid occasion contract,
nor can a particular service bypass trained contribution selection.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import unittest
from tests.test_h179_compensated_cultural_contribution import paid_habitat,neutral
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.labor_dependency import (CONTRIBUTION_POLICY,work_permission,
    detailed_wage_transfer_plan,plan_detailed_wage_transfer,register_work_regime)

class JointRemunerationContract(unittest.TestCase):
    def test_actual_contract_permissions_are_not_interchangeable(self):
        for family in ('trained','service','work'):
            with self.subTest(family=family),TemporaryDirectory() as d:
                r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(neutral)))
                try:
                    if family=='service':w,spec=paid_habitat(.1)
                    else:
                        w=blank_world();w['accounts']['workshop_steward']=.1
                        spec={'grade':'EXPLICIT_SOURCEFREE_INSTITUTIONAL_SCENARIO',
                            'source_ref':'fictional distinct labor','site':'workshop','controller':'workshop_steward',
                            'eligible_workers':['a'],'delegates':['b']}
                        if family=='trained':spec.update(remunerated_operation='SING',contribution_policy=CONTRIBUTION_POLICY)
                    r.ledger.initialize(w,[adult('a','A','workshop'),adult('b','B','workshop')])
                    if family=='trained':
                        trial=deepcopy(r.ledger.world()[1]);before=deepcopy(trial)
                        with self.assertRaisesRegex(ValueError,'DISTINCT_REMUNERATION'):
                            register_work_regime(trial,r.ledger.actors(),{**spec,'service_program_ref':'song'})
                        self.assertEqual(trial,before)
                    refs=r.register_sourcefree_work_regime(spec)
                    self.assertEqual(r.step('a',requested_action='INSPECT',object_ref=refs['terms_notice_ref'])['status'],'PERFORMED')
                    if family=='service':
                        self.assertEqual(r.step('a',requested_action='INSPECT',object_ref='song-notice')['status'],'PERFORMED')
                    self.assertEqual(r.step('a',requested_action='ACCEPT_WORK_TERMS')['status'],'PERFORMED')
                    w=r.ledger.world()[1]
                    good='QUALIFIED_WORK_CONTRACT_ACTIVE'
                    self.assertEqual(work_permission(w,'a','workshop')==good,family=='work')
                    self.assertEqual(work_permission(w,'a','workshop',operation='SING')==good,family=='trained')
                    self.assertEqual(work_permission(w,'a','workshop',service_program_ref='song')==good,family=='service')
                    self.assertEqual(work_permission(w,'a','workshop',operation='SING',service_program_ref='song')==good,family=='service')
                    self.assertNotEqual(work_permission(w,'a','workshop',operation='WORK',service_program_ref='song'),good)
                    self.assertNotEqual(work_permission(w,'a','workshop',service_program_ref='wrong'),good)
                    self.assertNotEqual(work_permission(w,'b','workshop',operation='SING',service_program_ref='song'),good)
                    before=deepcopy(w)
                    for amount in (0.,.1,.25,.7):
                        q=deepcopy(w);q['accounts'].update(workshop_steward=amount,a=.12345)
                        snap=deepcopy(q)
                        x=plan_detailed_wage_transfer(q,'a','workshop_steward',.25)
                        self.assertEqual(detailed_wage_transfer_plan(q,'a','workshop_steward'),
                            (x['due'],x['paid'],x['unpaid'],x['employer_after'],x['worker_after']))
                        self.assertEqual(x['paid'],min(.25,amount))
                        self.assertAlmostEqual(x['employer_after']+x['worker_after'],amount+.12345)
                        self.assertEqual(q,snap)
                    self.assertEqual(w,before)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
