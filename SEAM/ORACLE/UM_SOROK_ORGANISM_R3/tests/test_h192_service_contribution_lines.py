"""Opt-in contribution-level material signs preserve exact historical payments."""
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from tests.test_h179_compensated_cultural_contribution import paid_habitat,neutral
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import drop_in_ref,history
from um_sorok_organism.labor_dependency import historical_service_wage_sign_matches,SERVICE_WAGE_FORMAT_R3
from um_sorok_organism.ordinary_life import read_actor_lived_course

class ServiceContributionLines(unittest.TestCase):
    def test_distinct_own_contributions_and_issuance_cut(self):
        with TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(neutral)))
            try:
                w,spec=paid_habitat(.1);w['sites']['workshop']['food_price']=.25
                spec['service_wage_statement_format']=SERVICE_WAGE_FORMAT_R3
                w['accounts'].update(a=0.,b=.25)
                r.ledger.initialize(w,[adult('a','A','workshop'),adult('b','B','workshop')])
                refs=r.register_sourcefree_work_regime(spec);desk=refs['wage_inquiry_notice_ref']
                for n in (refs['terms_notice_ref'],'song-notice'):
                    self.assertEqual(r.step('a',requested_action='INSPECT',object_ref=n)['status'],'PERFORMED')
                self.assertEqual(r.step('a',requested_action='ACCEPT_WORK_TERMS')['status'],'PERFORMED')
                first=drop_in_ref('song',2)
                self.assertEqual(r.step('a',requested_action='SING',object_ref=first)['status'],'PERFORMED')
                self.assertEqual(r.step('a',requested_action='INSPECT',object_ref=desk)['status'],'PERFORMED')
                w=r.ledger.world()[1]
                earlier=deepcopy(next(c for c in w['cues'] if c.get('clock')==w['clock'] and 'own_wage_statement' in c.get('tags',[])))
                performance=deepcopy(history(w)[4][first]['a'])
                self.assertEqual(earlier['own_service_wage_statement']['received_service_wage_total'],'0.10000')
                self.assertEqual(earlier['own_service_wage_statement']['outstanding_arrears'],'0.15000')
                self.assertEqual(r.step('b',requested_action='BUY_FOOD')['status'],'PERFORMED')
                w=r.ledger.world()[1];settlement=w['wage_arrears_settlements'][-1]
                self.assertEqual(settlement['paid_total'],.15)
                self.assertEqual(w['accounts']['a'],.25);self.assertEqual(w['accounts']['b'],0.)
                self.assertEqual(w['accounts']['workshop_steward'],.1)
                self.assertEqual(w['holdings']['b']['food'],1)
                self.assertEqual(history(w)[4][first]['a'],performance)
                self.assertTrue(historical_service_wage_sign_matches(w,'a',earlier,'workshop'))
                self.assertFalse(historical_service_wage_sign_matches(w,'b',earlier,'workshop'))
                # Neither buyer nor worker performed a second service.
                self.assertEqual(len(history(w)[4][first]),1)
                self.assertEqual(r.step('a',requested_action='INSPECT',object_ref=desk)['status'],'PERFORMED')
                w=r.ledger.world()[1]
                later=next(c for c in w['cues'] if c.get('clock')==w['clock'] and 'own_wage_statement' in c.get('tags',[]))
                self.assertEqual(later['own_service_wage_statement']['received_service_wage_total'],'0.25000')
                self.assertEqual(later['own_service_wage_statement']['repaid_arrears'],'0.15000')
                self.assertEqual(later['own_service_wage_statement']['outstanding_arrears'],'0.00000')
                self.assertEqual(later['own_service_wage_statement']['performed_service_count'],1)
                line=earlier['own_service_wage_statement']['recent_own_service_lines'][0]
                self.assertEqual(line['service_ref'],performance['id'])
                self.assertEqual(line['repaid_arrears'],'0.00000')
                self.assertEqual(line['outstanding_arrears'],'0.15000')
                self.assertEqual(later['own_service_wage_statement']['recent_own_service_lines'][0],
                                 dict(line,repaid_arrears='0.15000',outstanding_arrears='0.00000'))
                while r.ledger.world()[1]['clock']<22:
                    from um_sorok_organism.ordinary_occasions import next_boundary
                    now=r.ledger.world()[1]['clock'];boundary=next_boundary(r.ledger.world()[1],22-now)
                    r.background((boundary['at'] if boundary else 22)-now)
                second=drop_in_ref('song',22)
                self.assertEqual(r.step('a',requested_action='SING',object_ref=second)['status'],'PERFORMED')
                self.assertEqual(r.step('a',requested_action='INSPECT',object_ref=desk)['status'],'PERFORMED')
                w=r.ledger.world()[1]
                newest=next(c for c in w['cues'] if c.get('clock')==w['clock'] and 'own_wage_statement' in c.get('tags',[]))
                detail=newest['own_service_wage_statement']
                a,b=detail['recent_own_service_lines']
                self.assertEqual(a,later['own_service_wage_statement']['recent_own_service_lines'][0])
                self.assertEqual(b['service_ref'],history(w)[4][second]['a']['id'])
                self.assertEqual(b['repaid_arrears'],'0.00000')
                self.assertEqual(b['outstanding_arrears'],'0.15000')
                self.assertEqual(detail['earned_service_wage'],'0.50000')
                self.assertEqual(detail['omitted_earlier_service_count'],0)
                self.assertTrue(historical_service_wage_sign_matches(w,'a',earlier,'workshop'))
                self.assertTrue(historical_service_wage_sign_matches(w,'a',later,'workshop'))
                self.assertFalse(historical_service_wage_sign_matches(w,'b',newest,'workshop'))
                forged=deepcopy(newest);forged['own_service_wage_statement']['recent_own_service_lines'][1]['repaid_arrears']='0.15000'
                self.assertFalse(historical_service_wage_sign_matches(w,'a',forged,'workshop'))
                course=read_actor_lived_course(r.ledger,'a',0,w['clock'])
                signs=[s['received_service_wage_statement'] for q in course['timeline'] for s in q.get('received_sign_sources',[]) if 'received_service_wage_statement' in s]
                self.assertEqual(signs,[earlier['own_service_wage_statement'],later['own_service_wage_statement'],newest['own_service_wage_statement']])
                other=read_actor_lived_course(r.ledger,'b',0,w['clock'])
                self.assertFalse(any('received_service_wage_statement' in s for q in other['timeline'] for s in q.get('received_sign_sources',[])))
                self.assertFalse(r.ledger.actor('a')[1]['projects'])
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
