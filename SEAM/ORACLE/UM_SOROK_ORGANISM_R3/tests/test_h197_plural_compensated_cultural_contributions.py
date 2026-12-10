"""A real contract can encompass several particular independent services."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import occasion_terms,drop_in_ref,history,next_boundary
from um_sorok_organism.labor_dependency import SERVICE_WAGE_FORMAT_R3,inspect_own_wage_statement,service_program_records
from test_h179_compensated_cultural_contribution import paid_habitat,neutral


def portfolio_habitat(cash):
    w,spec=paid_habitat(cash)
    spec.pop('service_program_ref')
    spec['service_program_refs']=['song','practice']
    spec['service_wage_statement_format']=SERVICE_WAGE_FORMAT_R3
    p=deepcopy(w['ordinary_occasion_charters']['song'])
    p.update(id='practice',activity='PRACTICE',source_ref='public paid practice',public_notice_ref='practice-notice')
    w['ordinary_occasion_charters']['practice']=p
    w['public_notices'].append({'id':'practice-notice','location':'workshop','public':True,
        'effective_from':0,'effective_until':38,'public_text':'Contracted practice, paid only when enacted.',
        'ordinary_occasion_terms':occasion_terms(p)})
    return w,spec


class PluralContractedCulturalContributions(unittest.TestCase):
    def test_distinct_personally_accepted_services_and_conserved_contributions(self):
        for cash in (.5,.1):
            with self.subTest(cash=cash),TemporaryDirectory() as d:
                r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(neutral)))
                try:
                    w,spec=portfolio_habitat(cash)
                    r.ledger.initialize(w,[adult('a','A','workshop'),adult('b','B','workshop')])
                    refs=r.register_sourcefree_work_regime(spec)
                    r.background(2)
                    self.assertEqual(r.step('a',requested_action='INSPECT',object_ref=refs['terms_notice_ref'])['status'],'PERFORMED')
                    self.assertEqual(r.step('a',requested_action='INSPECT',object_ref='song-notice')['status'],'PERFORMED')
                    self.assertEqual(r.step('a',requested_action='ACCEPT_WORK_TERMS')['status'],'BLOCKED')
                    self.assertEqual(r.step('a',requested_action='INSPECT',object_ref='practice-notice')['status'],'PERFORMED')
                    self.assertEqual(r.step('a',requested_action='ACCEPT_WORK_TERMS')['status'],'PERFORMED')
                    self.assertEqual(r.step('a',requested_action='WORK')['status'],'BLOCKED')
                    self.assertEqual(r.step('a',requested_action='SING',object_ref=drop_in_ref('song',2))['status'],'PERFORMED')
                    self.assertEqual(r.step('a',requested_action='PRACTICE',object_ref=drop_in_ref('practice',2))['status'],'PERFORMED')
                    w=r.ledger.world()[1];reg=w['work_regimes']['workshop']
                    rows=[history(w)[4][drop_in_ref(pid,2)]['a'] for pid in ('song','practice')]
                    self.assertEqual(set(service_program_records(reg)),{'song','practice'})
                    self.assertEqual(rows[0]['paid_service_basis']['contract_ref'],rows[1]['paid_service_basis']['contract_ref'])
                    self.assertNotEqual(rows[0]['id'],rows[1]['id'])
                    self.assertEqual(w['accounts']['a'],cash)
                    desk=next(n for n in w['public_notices'] if n['id']==refs['wage_inquiry_notice_ref'])
                    st=inspect_own_wage_statement(w,'a','workshop',desk)
                    self.assertEqual(st['performed_service_count'],2)
                    self.assertEqual(st['earned_service_wage'],'0.50000')
                    self.assertEqual(st['outstanding_arrears'],format(.5-cash,'.5f'))
                    self.assertEqual([q['program_ref'] for q in st['recent_own_service_lines']],['song','practice'])
                    self.assertEqual([q['operation'] for q in st['recent_own_service_lines']],['SING','PRACTICE'])
                    self.assertEqual(r.step('a',requested_action='WITHDRAW_FROM_WAGE_WORK')['status'],'PERFORMED')
                    while r.ledger.world()[1]['clock']<22:
                        now=r.ledger.world()[1]['clock'];b=next_boundary(r.ledger.world()[1],22-now)
                        r.background((b['at'] if b else 22)-now)
                    self.assertEqual(r.step('a',requested_action='SING',object_ref=drop_in_ref('song',22))['status'],'BLOCKED')
                    self.assertEqual(r.step('a',requested_action='PRACTICE',object_ref=drop_in_ref('practice',22))['status'],'BLOCKED')
                    self.assertEqual(r.step('a',requested_action='SING')['status'],'PERFORMED')
                    w=r.ledger.world()[1]
                    self.assertEqual([history(w)[4][drop_in_ref(pid,2)]['a'] for pid in ('song','practice')],rows)
                    bad=deepcopy(w);bad['work_regimes']['workshop']['service_programs'].pop('practice')
                    with self.assertRaises(ValueError):history(bad)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
