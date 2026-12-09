"""Bounded exact analyst retrieval of native care and material historical records."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from test_ag104r_care_wire import CareWire
from test_pod52_joined_material_concern import JoinedMaterialConcern
from modern_generation_port_r28 import exact_selected_domain_rows,RecursionRefusal,ModernDevelopmentOwner
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import digest

class SelectiveHistory(unittest.TestCase):
    def test_actual_care_history_selective_read(self):
        state=CareWire().arm();rows=state['actors']['nadia']['co_regulation_orientations'];before=deepcopy(rows);row,=rows
        for member,ref in [('source_care_period_refs',row['source_care_period_refs'][0]),('response_history.id',row['response_history'][0]['id']),('response_history.event_ref',row['response_history'][0]['event_ref'])]:
            out=exact_selected_domain_rows(rows,'co_regulation_orientations',{'caregiver_ref':row['caregiver_ref']},{member:ref},0,8)
            self.assertEqual(out['matched_count'],1);self.assertEqual(out['rows'][0]['value'],row);self.assertEqual(out['rows'][0]['row_digest'],digest(row))
        self.assertEqual(rows,before)
        self.assertEqual(exact_selected_domain_rows(rows,'co_regulation_orientations',{}, {'response_history.id':'absent'},0,8)['matched_count'],0)
        with self.assertRaises(RecursionRefusal):exact_selected_domain_rows(rows+rows,'co_regulation_orientations',{'id':row['id']},{},0,8)
        with self.assertRaises(RecursionRefusal):exact_selected_domain_rows(rows,'co_regulation_orientations',{'response_history.0.id':row['id']},{},0,8)
    def test_actual_current_material_history_through_native_owner(self):
        with TemporaryDirectory() as d:
            root=Path(d);db=str(root/'life.db');JoinedMaterialConcern().arm(db,'revise');r=ConstitutiveRuntime(db)
            owner=ModernDevelopmentOwner(r,'a',root/'receipts.db',sourcefree_attested=True)
            try:
                state=owner.snapshot();rows=r.ledger.actor('a')[1]['material_investments'];row=rows[-1];basis=row['material_revision_basis'];query={'kind':'ACTOR_DOMAIN_SELECT','actor':'a','domain':'material_investments','equals':{'material_revision_basis.prior_investment_ref':basis['prior_investment_ref'],'material_revision_basis.later_inspection.event_ref':basis['later_inspection']['event_ref']},'contains':{},'offset':0,'limit':8}
                out=owner.resolve_analytic_reads([query])[0]['value'];self.assertEqual(out['matched_count'],1);self.assertEqual(out['rows'][0]['value'],row);self.assertEqual(out['rows'][0]['row_digest'],digest(row))
                bad=deepcopy(query);bad['actor']='absent';self.assertRaises(RecursionRefusal,owner.resolve_analytic_reads,[bad])
                bad=deepcopy(query);bad['equals']['material_revision_basis.later_inspection.event_ref']='absent';self.assertEqual(owner.resolve_analytic_reads([bad])[0]['value']['matched_count'],0)
                self.assertEqual(owner.snapshot(),state);self.assertEqual(r.ledger.actor('a')[1]['material_investments'],rows)
            finally:owner.close();r.close()
    def test_relational_and_coactivation_named_paths_only(self):
        # Structural read controls; no simulated relation admission or current recruitment.
        row={'id':'r','source':'a','target':'b','relation':'RESONATES','relational_history':[{'event':'old'}]}
        out=exact_selected_domain_rows([row],'links',{'source':'a'},{'relational_history.event':'old'},0,8);self.assertEqual(out['rows'][0]['native_relation_ref'],'r');self.assertEqual(out['rows'][0]['value'],row)
        self.assertRaises(RecursionRefusal,exact_selected_domain_rows,[row,row],'links',{'source':'a'},{},0,8)
        motif={'id':'m','coactivation_origin':{'earlier_receipt_ref':'old','current_receipt_ref':'new'},'coactivation_effect_revisions':[{'id':'v','basis':{'event_ref':'actual'}}]}
        self.assertEqual(exact_selected_domain_rows([motif],'relational_motifs',{'coactivation_origin.earlier_receipt_ref':'old'},{'coactivation_effect_revisions.basis.event_ref':'actual'},0,8)['rows'][0]['value'],motif)
        self.assertRaises(RecursionRefusal,exact_selected_domain_rows,[motif],'relational_motifs',{'coactivation_origin.nonexistent':'old'},{},0,8)
