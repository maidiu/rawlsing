"""Fixed contemporary H19–H21 causal intake; original native assertions retained."""
import unittest
from unittest.mock import patch
from um_sorok_organism.semantics import CallbackLLMProvider
from um_sorok_organism.types import canonical
from modern_generation_port_r28 import ConditionalPolicy,policy_check
import test_h18_m1_developmental_reconstitution as h18
import test_h19_m1_cross_setting_regulation as h19
import test_h20_m1_exercised_formation as h20
import test_h21_m1_contrary_encounter as h21

class DependentIntake(unittest.TestCase):
    def test_actual_child_dependency_chain(self):
        original=CallbackLLMProvider.propose
        counts={};sizes=[]
        def bridge(cb,task,p):
            native=original(cb,task,p)
            if task!="development":return native
            out=[]
            for c in native["candidates"]:
                basis=c.get("formation_basis",{});u=c.get("new_undertaking",{})
                f=c.get("form",{});kind=None
                if u.get("symbolic_means_basis_ref") and f.get("id")=="new-cultural-form":
                    kind="SYMBOLIC_UNDERTAKING";field="historically_qualified_symbolic_means_sources"
                    match={"id":u["symbolic_means_basis_ref"]}
                    aug={"undertaking":{k:v for k,v in u.items() if k in ("id","object","motive","priority")}}
                    if basis["source_form_refs"]:
                        aug["method_match"]={"method_ref":basis["source_form_refs"][0]}
                        # Leave the original deliberate forged-source arm
                        # to native admission; never erase its negative test.
                        if not any(q.get("method_ref")==basis["source_form_refs"][0] for q in p.get("historically_exercised_regulatory_method_sources",[])):
                            out.append(c);continue
                elif f.get("id")=="comparison-form":
                    kind="EXERCISED_FORM_INQUIRY";field="historically_exercised_formation_sources"
                    match={"source_form_ref":basis["source_form_refs"][0],"prior_episode_ref":basis["prior_episode_refs"][0]}
                    aug={"relation":c["source_links"][0]["relation"]}
                    if not any(all(q.get(k)==v for k,v in match.items()) for q in p.get(field,[])):
                        out.append(c);continue
                elif f.get("id")=="changed-comparison":
                    kind="CHANGED_FORMED_ENCOUNTER";field="historically_possible_changed_formed_encounters"
                    match={"basis_ref":basis["changed_encounter_basis_ref"]}
                    aug={"relation":c["source_links"][0]["relation"]}
                    if not any(q.get("basis_ref")==match["basis_ref"] for q in p.get(field,[])):
                        out.append(c);continue
                if kind is None:
                    out.append(c);continue
                aug["form"]={k:v for k,v in f.items() if k in ("id","kind","content","strength","tendencies")}
                rule={"offer":field,"construct":kind,"match":match,"augment":aug}
                policy={"formation":{"base":"NONE","rules":[rule]}}
                policy_check(policy)
                compiler=ConditionalPolicy({p["actor"]["id"]:policy})
                lowered=compiler.propose(task,p)["candidates"]
                self.assertEqual(lowered,[c]);out.extend(lowered)
                counts[kind]=counts.get(kind,0)+1
                sizes.append((len(canonical(c).encode()),len(canonical(rule).encode())))
            return {"task":task,"candidates":out}
        def child(db):
            h19.CrossSettingRegulation().continue_child(db,lambda d:h20.FurtherInquiry().inquiry_course(
                d,h21.ContraryEncounter().changed_course))
        with patch.object(CallbackLLMProvider,"propose",bridge):
            h18.DevelopmentalReconstitution().child_course(child)
        self.assertEqual(set(counts),{"SYMBOLIC_UNDERTAKING","EXERCISED_FORM_INQUIRY","CHANGED_FORMED_ENCOUNTER"})
        print("HANDOFF_R5_CONTEMPORARY",canonical({"nominations":counts,"candidate_bytes":sum(x for x,y in sizes),
            "conditional_bytes":sum(y for x,y in sizes),"fixture_only":True}))
