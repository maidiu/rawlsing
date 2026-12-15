"""Work/care owner-side receipts are not semantic evidence."""
import unittest
from um_sorok_organism.semantics import ValidatingSemanticService,CallbackLLMProvider
from um_sorok_organism.semantics import _semantic_private_settlement_projection as project_recurrent_work_care_semantic_packet
from um_sorok_organism.types import copy

class WorkCareSemanticBoundary(unittest.TestCase):
    def test_nested_native_basis_is_projected_only_at_provider_boundary(self):
        receipt={'id':'receipt','source_ref':'basis','settlements':[{'settlement_kind':'UNPAID','secret':'objective'}],
                 'not_actor_accessible_account_or_current_work_permission':True}
        basis={'id':'basis','recurrent_work_care_courses':[{'work':{'event_ref':'ev'},'care':{'event_ref':'ca'}}],
               'objective_settlements':receipt}
        form={'id':'f','content':'Care and work do not always coincide.',
              'historical_formation':{'work_care_basis':basis}}
        packet={'actor':{'id':'a'},'actor_forms':{'f':form},
                'situated':{'recruited':[form]},'audit_copy':receipt,
                'historically_possible_recurrent_work_care_concerns':[{'id':'basis','work_episode_ref':'local'}],
                'unrelated':{'objective_settlements':'unrelated meaning'}}
        before=copy(packet)
        received=[]
        def provider(task,p):
            received.append(p)
            return {'task':task,'candidates':[]}
        service=ValidatingSemanticService(CallbackLLMProvider(provider))
        self.assertEqual(service.proposal('development',packet),{'task':'development','candidates':[]})
        p,=received
        for f in (p['actor_forms']['f'],p['situated']['recruited'][0]):
            b=f['historical_formation']['work_care_basis']
            self.assertEqual(b['id'],'basis')
            self.assertEqual(b['recurrent_work_care_courses'],basis['recurrent_work_care_courses'])
            self.assertNotIn('objective_settlements',b)
            self.assertEqual(f['content'],form['content'])
        self.assertEqual(p['audit_copy'],{'id':'receipt','source_ref':'basis',
            'objective_work_care_receipt_not_semantic_evidence':True})
        self.assertEqual(p['historically_possible_recurrent_work_care_concerns'],
                         packet['historically_possible_recurrent_work_care_concerns'])
        self.assertEqual(p['unrelated'],packet['unrelated'])
        self.assertEqual(packet,before)
        self.assertEqual(project_recurrent_work_care_semantic_packet(p),p)

if __name__=='__main__':unittest.main()
