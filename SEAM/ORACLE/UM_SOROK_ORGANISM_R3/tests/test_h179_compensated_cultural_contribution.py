"""Actual compensated cultural service uses existing ordinary and labor owners."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import blank_world,adult,stable_id
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import DROP_IN_SERIES_POLICY,OPEN_ROSTER_POLICY,occasion_terms,drop_in_ref,history
from um_sorok_organism.labor_dependency import ARREARS_POLICY,inspect_own_wage_statement

def paid_habitat(cash):
    w=blank_world();w['accounts']['workshop_steward']=cash
    spec={'grade':'EXPLICIT_SOURCEFREE_INSTITUTIONAL_SCENARIO','source_ref':'ordinary contracted performance',
          'site':'workshop','controller':'workshop_steward','eligible_workers':['a'],'delegates':['b'],
          'service_program_ref':'song','arrears_repayment_policy':ARREARS_POLICY}
    ref=stable_id('fictional_work_regime',{'site':'workshop','controller':'workshop_steward','source':spec['source_ref']})
    p={'id':'song','policy':DROP_IN_SERIES_POLICY,'source_ref':'public paid performance','site':'workshop',
       'activity':'SING','participants':[],'eligibility_policy':OPEN_ROSTER_POLICY,'places':2,'start':2,'end':18,
       'series_interval':20,'series_occurrences':2,'public_notice_ref':'song-notice',
       'paid_service_terms':{'work_regime_ref':ref,'wage_due':.25}}
    w['ordinary_occasion_charters']={'song':p}
    w['public_notices'].append({'id':'song-notice','location':'workshop','public':True,'effective_from':0,'effective_until':38,
       'public_text':'Contracted singing opportunity. Paid only on actual contracted performance.',
       'ordinary_occasion_terms':occasion_terms(p)})
    return w,spec

def neutral(task,p):
    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
    if task=='development':return {'task':task,'candidates':[]}
    if task=='actor_attempt':return {'task':task,'action':'WAIT'}
    raise AssertionError(task)

class ContractedCulturalContribution(unittest.TestCase):
    def test_paid_performed_service_no_goods_and_independent_withdrawal(self):
        for cash in (.5,.1):
            with self.subTest(cash=cash),TemporaryDirectory() as d:
                r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(neutral)))
                try:
                    w,spec=paid_habitat(cash)
                    r.ledger.initialize(w,[adult('a','A','workshop'),adult('b','B','workshop')])
                    refs=r.register_sourcefree_work_regime(spec);first=drop_in_ref('song',2)
                    r.background(2)
                    self.assertEqual(r.step('a',requested_action='SING',object_ref=first)['status'],'BLOCKED')
                    self.assertFalse(history(r.ledger.world()[1])[4])
                    self.assertEqual(r.step('a',requested_action='SING')['status'],'PERFORMED')
                    self.assertEqual(r.step('a',requested_action='INSPECT',object_ref=refs['terms_notice_ref'])['status'],'PERFORMED')
                    self.assertEqual(r.step('a',requested_action='ACCEPT_WORK_TERMS')['status'],'BLOCKED')
                    self.assertEqual(r.step('a',requested_action='INSPECT',object_ref='song-notice')['status'],'PERFORMED')
                    self.assertEqual(r.step('a',requested_action='ACCEPT_WORK_TERMS')['status'],'PERFORMED')
                    self.assertEqual(r.step('a',requested_action='WORK')['status'],'BLOCKED')
                    before=r.ledger.world()[1];stock=before['sites']['workshop']['stock'];a_cash=before['accounts'].get('a',0)
                    self.assertEqual(r.step('a',requested_action='SING',object_ref=first)['status'],'PERFORMED')
                    w=r.ledger.world()[1];row=history(w)[4][first]['a'];claim=w['material_claims'][row['paid_service_basis']['claim_index']-1]
                    paid=min(cash,.25)
                    self.assertEqual(claim['goods_produced'],0)
                    self.assertEqual(claim['wage'],paid);self.assertEqual(claim['wage_due'],.25)
                    self.assertEqual(w['accounts']['a'],round(a_cash+paid,5))
                    self.assertEqual(w['accounts']['workshop_steward'],round(cash-paid,5))
                    self.assertEqual(w['sites']['workshop']['stock'],stock)
                    self.assertEqual(w['public_history'][-1]['material_claim_ref'],row['paid_service_basis']['claim_index'])
                    self.assertFalse(r.ledger.actor('a')[1]['projects'])
                    desk=next(n for n in w['public_notices'] if n['id']==refs['wage_inquiry_notice_ref'])
                    statement=inspect_own_wage_statement(w,'a','workshop',desk)
                    self.assertEqual(statement['outstanding_arrears'],format(.25-paid,'.5f'))
                    self.assertEqual(r.step('a',requested_action='WITHDRAW_FROM_WAGE_WORK')['status'],'PERFORMED')
                    while r.ledger.world()[1]['clock']<22:
                        from um_sorok_organism.ordinary_occasions import next_boundary
                        now=r.ledger.world()[1]['clock'];b=next_boundary(r.ledger.world()[1],22-now)
                        r.background((b['at'] if b else 22)-now)
                    self.assertEqual(r.step('a',requested_action='SING',object_ref=drop_in_ref('song',22))['status'],'BLOCKED')
                    self.assertEqual(r.step('a',requested_action='SING')['status'],'PERFORMED')
                    w=r.ledger.world()[1]
                    self.assertEqual(history(w)[4][first]['a'],row)
                    bad=deepcopy(w);bad['material_claims'][row['paid_service_basis']['claim_index']-1]['wage']=99
                    with self.assertRaises(ValueError):history(bad)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
