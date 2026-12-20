"""C19 actual H46 renewed representation -> indexed lowering -> native admission."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace
from um_sorok_organism import runtime as native_runtime
from um_sorok_organism.inference_lab_admission import AdmissionCapture, _recorded_issued
from um_sorok_organism.types import digest
from um_sorok_organism.inference_handoffs import expand_development_decisions
from modern_generation_port_r28 import lived_relational_candidate
import test_h45_m1_general_nondeclarative_reconstitution as owner

FIELD="historically_possible_reconstitutive_relation_revisions"
KIND="RECONSTITUTIVE_RELATION_REVISION"

class JoinedRenewedSources(unittest.TestCase):
    def test_actual_owner_course_and_foreign_receipt_refusals(self):
        original=owner.CallbackLLMProvider
        seen=[];affect_seen=[];admission_seen=[];last={}
        native_admit=native_runtime.admit
        def observe(actor,experience,event_ref,candidates,**kwargs):
            if not any(c.get("kind")=="REVALUE_RELATION" for c in candidates):
                return native_admit(actor,experience,event_ref,candidates,**kwargs)
            row=last["row"];packet=row["packet"]
            self.assertTrue(kwargs["issued_relation_revisions"])
            tape=SimpleNamespace(rows=[row])
            before=deepcopy(actor);bad=AdmissionCapture(tape)
            forged=deepcopy(kwargs);forged["issued_relation_revisions"]=[]
            with self.assertRaisesRegex(ValueError,"LAB_ADMISSION_ISSUER_MISMATCH"):
                bad.invoke(native_admit,actor,experience,event_ref,candidates,**forged)
            self.assertEqual(actor,before)
            recorder=AdmissionCapture(tape)
            effects=recorder.invoke(native_admit,actor,experience,event_ref,candidates,**kwargs)
            witness=recorder.rows[0]
            issued=_recorded_issued(witness,packet)
            replay=deepcopy(before)
            self.assertEqual(native_admit(replay,deepcopy(experience),event_ref,
                deepcopy(candidates),issued_trial=kwargs.get("issued_trial"),**issued),effects)
            self.assertEqual(digest(replay),witness["actor_after_digest"])
            self.assertEqual(replay,actor)
            for missing in (False,True):
                altered=deepcopy(witness)
                if missing:altered.pop("issued_psychological_evidence")
                else:altered["issued_psychological_evidence"]["issued_relation_revisions"]=[]
                with self.assertRaisesRegex(ValueError,"LAB_ADMISSION_ISSUER_(MISSING|MISMATCH)"):
                    _recorded_issued(altered,packet)
            admission_seen.append(witness["actor_after_digest"])
            return effects
        def factory(callback):
            def wrapped(task,p):
                native=callback(task,p)
                if task!="development":return native
                decisions=[]
                field="historically_possible_lived_affects"
                for index,basis in enumerate(p.get(field,[])):
                    if basis.get("source_kind")!="NONDECLARATIVE_REPRESENTATION":continue
                    v={"affect_name":"ambivalence","personal_sense":"A particular private valuation",
                       "course_orientation":"NO_DIRECT_TENDENCY"}
                    item={"offer":field,"index":index,"construct":"LIVED_FORM_AFFECT","augment":v}
                    expected={"kind":"ACQUIRE_ACTIVITY_AFFECT","basis":basis,**v}
                    self.assertEqual(expand_development_decisions(p,{"task":task,"decisions":[item]})["candidates"],[expected])
                    for key in ("representation_digest","object_affect_ref","private_comparison_ref"):
                        bad=deepcopy(p);bad[field][index][key]="foreign"
                        self.assertIsNone(lived_relational_candidate("LIVED_FORM_AFFECT",bad[field][index],v,bad),key)
                    affect_seen.append(basis["private_comparison_ref"])
                    # Native owner course controls actual formation; do not
                    # force the optional extra valuation in the revision arm.
                for candidate in native["candidates"]:
                    if candidate.get("kind")!="REVALUE_RELATION":
                        decisions.append({"candidate":candidate});continue
                    rows=p.get(FIELD,[])
                    matches=[(j,q) for j,q in enumerate(rows)
                             if q["basis_ref"]==candidate["reconstitution_basis_ref"]
                             and q["basis"]["situated_relation_witness"]["kind"]=="RENEWED_NONDECLARATIVE_FORMATIVE_SOURCES"]
                    if not matches:
                        decisions.append({"candidate":candidate});continue
                    self.assertEqual(len(matches),1)
                    j,q=matches[0]
                    augment={"new_relation":candidate["new_relation"]}
                    item={"offer":FIELD,"index":j,"construct":KIND,"augment":augment}
                    self.assertEqual(lived_relational_candidate(KIND,q,augment,p),candidate)
                    for change in ("foreign_event","same_origin","wrong_source","foreign_actor","changed_digest"):
                        bad=deepcopy(p);offer=bad[FIELD][j];basis=offer["basis"]
                        witness=basis["situated_relation_witness"]
                        if change=="foreign_event":bad["actual_private_rehearsal_analyst_only"]["event_ref"]="foreign"
                        elif change=="same_origin":witness["origin_representation_ref"]=witness["representation_ref"]
                        elif change=="wrong_source":witness["source_forms"][0]="foreign"
                        elif change=="foreign_actor":bad["actual_private_rehearsal_analyst_only"]["actor"]="foreign"
                        else:basis["current_witness"]["representation_digest"]="foreign"
                        self.assertIsNone(lived_relational_candidate(KIND,offer,augment,bad),change)
                    decisions.append(item);seen.append(candidate["new_relation"])
                lowered=expand_development_decisions(p,{"task":"development","decisions":decisions})
                self.assertEqual(lowered,native)
                last["row"]={"seq":0,"task":task,"packet":deepcopy(p),
                             "proposal":deepcopy(lowered),"packet_digest":digest(p)}
                return lowered
            return original(wrapped)
        with tempfile.TemporaryDirectory() as d,patch.object(owner,"CallbackLLMProvider",side_effect=factory),patch.object(native_runtime,"admit",side_effect=observe):
            owner.GeneralNondeclarativeReconstitution().arm(Path(d)/"twice","approach","twice")
        self.assertEqual(seen,["INHIBITS","RECRUITS"])
        self.assertGreater(len(affect_seen),0)
        self.assertEqual(len(admission_seen),2)
        print("C19_ACTUAL_RENEWED_SOURCE_REVISION",seen,flush=True)

if __name__=="__main__":unittest.main()
