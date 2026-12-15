"""Exact contextual receipt compiler through the existing native formation owner."""
import os,unittest
from copy import deepcopy
from unittest.mock import patch
from modern_generation_port_r28 import (ConditionalPolicy,policy_check,RecursionRefusal,
    CONTEXTUAL_MEANING_OFFER_FIELDS,contextual_meaning_operations)
from um_sorok_organism.inference_handoffs import expand_development_decisions

def rule_for(family,form,**match):
    augment={"form":{k:deepcopy(v) for k,v in form.items() if k in ("id","content","cues","access","strength")}}
    if "scope" in form:augment["locations"]=deepcopy(form["scope"]["locations"])
    return {"receipt_construct":"CONTEXTUAL_MEANING_FORM","match":{"source_family":family,**match},"augment":augment}

def lower(p,r):
    policy={"formation":{"base":"NONE","rules":[r]}}
    policy_check(policy)
    return ConditionalPolicy({p["actor"]["id"]:policy}).propose("development",p)["candidates"]

def indexed(p,r):
    return expand_development_decisions(p,{"task":"development","decisions":[r]})["candidates"]

class ContextualMeaning(unittest.TestCase):
    def test_absent_offer_and_no_new_means(self):
        form={"id":"f","content":"A new relation to the particular place.","cues":["move"],"access":"tacit"}
        r=rule_for("PUBLIC_DESTINATION_ARRIVAL",form)
        p={"actor":{"id":"a"},"experience":{"actor":"a","ref":"e","status":"PERFORMED",
            "participated":True,"own_action":"MOVE","location":"hall","felt_enactment":{"attempted_operation":"MOVE"}},
            "evidence_path":{"experience_ref":"e","event":"current","received_cue_refs":["cue"]}}
        self.assertEqual(lower(p,r),[])
        with self.assertRaisesRegex(ValueError,"DEVELOPMENT_RECEIPT_CONSTRUCT_UNMET"):indexed(p,r)
        for field,val in (("enables",["MOVE"]),("scope",{"locations":["elsewhere"]}),("kind","TENSION"),
                          ("formation_basis",{}),("new_undertaking",{})):
            bad=deepcopy(r);bad["augment"]["form"][field]=val
            with self.assertRaises(RecursionRefusal):lower(p,bad)
        # No native source owner on the older standalone specialist cut.
        if not contextual_meaning_operations():return
        ops=contextual_meaning_operations()
        for family,operation in ops.items():
            q=deepcopy(p);q["experience"].update(own_action=operation,
                felt_enactment={"attempted_operation":operation},
                perceived_cues=[{"id":"cue","kind":"performed_"+operation.lower(),"tags":[]}])
            basis={"experience_ref":"e","cue_refs":["cue"],"prior_episode_refs":["prior"],
                   "source_form_refs":[],"retain_named_prior_episode_witnesses":True,
                   "retain_current_receipt_witness":True}
            q[CONTEXTUAL_MEANING_OFFER_FIELDS[family]]=[{"formation_basis":basis}]
            rr=rule_for(family,{**form,"cues":["performed_"+operation.lower()]})
            out=lower(q,rr)
            self.assertEqual(len(out),1)
            self.assertEqual(out[0]["formation_basis"],basis)
            self.assertEqual(out[0]["form"]["enables"],[])
            self.assertEqual(indexed(q,rr),out)

    def test_current_index_distinguishes_same_length_histories(self):
        from um_sorok_organism.inference_handoffs import development_offer_contract
        if not contextual_meaning_operations():
            if os.getenv("IE_REQUIRE_CONTEXTUAL_MEANING")=="1":self.fail("missing native contextual owner")
            self.skipTest("exact contextual owner required")
        family="PUBLIC_DESTINATION_ARRIVAL";field=CONTEXTUAL_MEANING_OFFER_FIELDS[family]
        form={"id":"f","content":"A particular newly lived significance.","cues":["move"],"access":"tacit"}
        rule=rule_for(family,form)
        p={"actor":{"id":"a"},"experience":{"actor":"a","ref":"e","status":"PERFORMED","participated":True,
             "own_action":"MOVE","location":"hall","felt_enactment":{"attempted_operation":"MOVE"},
             "perceived_cues":[{"id":"cue","kind":"move"}]},
           "evidence_path":{"experience_ref":"e","event":"current","received_cue_refs":["cue"]}}
        basis={"experience_ref":"e","cue_refs":["cue"],"prior_episode_refs":["first","shared"],
               "source_form_refs":[],"retain_named_prior_episode_witnesses":True,"retain_current_receipt_witness":True}
        p[field]=[{"formation_basis":basis},{"formation_basis":{**deepcopy(basis),"prior_episode_refs":["second","shared"]}}]
        self.assertIn("CONTEXTUAL_MEANING_FORM",development_offer_contract(p)[field])
        self.assertEqual(lower(p,rule),[])
        def select(q,i):
            return expand_development_decisions(q,{"task":"development","decisions":[
                {"offer":field,"index":i,"construct":"CONTEXTUAL_MEANING_FORM","augment":rule["augment"]}]})["candidates"]
        before=deepcopy(p)
        for i in (0,1):
            result=select(p,i)
            self.assertEqual(len(result),1)
            self.assertEqual(result[0]["formation_basis"],p[field][i]["formation_basis"])
            self.assertEqual(result[0]["form"]["enables"],[])
        self.assertEqual(p,before)
        bad=deepcopy(p);bad[field].append(deepcopy(bad[field][0]))
        with self.assertRaisesRegex(ValueError,"DEVELOPMENT_AMBIGUOUS_OFFER"):select(bad,0)
        bad=deepcopy(p);bad[field].append({"formation_basis":deepcopy(basis),"different_label":"not a new source"})
        with self.assertRaisesRegex(ValueError,"DEVELOPMENT_INDEXED_OFFER_UNMET"):select(bad,0)
        bad=deepcopy(p);bad["experience"]["actor"]="foreign"
        with self.assertRaisesRegex(ValueError,"DEVELOPMENT_INDEXED_OFFER_UNMET"):select(bad,0)
        with self.assertRaisesRegex(ValueError,"DEVELOPMENT_INDEXED_OFFER"):select(p,2)

    def test_actual_public_arrival_and_purchase_reorganization(self):
        try:
            from test_ha_public_destination import PublicDestinationNative
            from test_ha_household_purchase_recurrence import HouseholdPurchaseRecurrence
            from test_ha_inspected_alternative_market import AlternativeMarketCourse
            from um_sorok_organism.semantics import CallbackLLMProvider
        except ImportError:
            if os.getenv("IE_REQUIRE_CONTEXTUAL_MEANING")=="1":raise
            self.skipTest("exact current contextual meaning owner required")
        if not contextual_meaning_operations():
            if os.getenv("IE_REQUIRE_CONTEXTUAL_MEANING")=="1":self.fail("missing native contextual owner")
            self.skipTest("exact current contextual meaning owner required")
        original=CallbackLLMProvider.propose;outer=self;seen=[]
        def bridge(provider,task,p):
            result=original(provider,task,p)
            if task!="development":return result
            candidates=[]
            for c in result.get("candidates",[]):
                families=[family for family,field in CONTEXTUAL_MEANING_OFFER_FIELDS.items()
                          if c.get("kind")=="ADD_FORM" and any(
                             q.get("formation_basis")==c.get("formation_basis") for q in p.get(field,[]))]
                if not families:candidates.append(c);continue
                outer.assertEqual(len(families),1);family=families[0];field=CONTEXTUAL_MEANING_OFFER_FIELDS[family]
                rr=rule_for(family,c["form"],prior_episode_count=len(c["formation_basis"]["prior_episode_refs"]));prior=deepcopy(p)
                outer.assertEqual(lower(p,rr),[c]);outer.assertEqual(indexed(p,rr),[c])
                outer.assertEqual(p,prior)
                for cut in ("actor","experience","receipt","duplicate","missing","wrong_kind","prior","source","scope","count"):
                    bad=deepcopy(p);br=deepcopy(rr)
                    if cut=="actor":bad["experience"]["actor"]="foreign"
                    elif cut=="experience":bad["experience"]["status"]="BLOCKED"
                    elif cut=="receipt":bad["evidence_path"]["received_cue_refs"]=[]
                    elif cut=="duplicate":bad[field]+=deepcopy(bad[field])
                    elif cut=="missing":bad.pop(field)
                    elif cut=="wrong_kind":br["match"]["source_family"]=next(k for k in CONTEXTUAL_MEANING_OFFER_FIELDS if k!=family)
                    elif cut=="prior":br["match"]["prior_episode_ref"]="unissued"
                    elif cut=="source":br["match"]["source_form_ref"]="unissued"
                    elif cut=="scope":br["augment"]["locations"]=["foreign-site"]
                    else:br["match"]["prior_episode_count"]=16
                    outer.assertEqual(lower(bad,br),[],cut)
                    with outer.assertRaisesRegex(ValueError,"DEVELOPMENT_RECEIPT_CONSTRUCT_UNMET"):indexed(bad,br)
                candidates+=indexed(p,rr);seen.append(family)
            return {**result,"candidates":candidates}
        with patch.object(CallbackLLMProvider,"propose",bridge):
            PublicDestinationNative().test_unread_decline_block_arrive_and_form()
            HouseholdPurchaseRecurrence().test_same_personal_course_distinct_independent_purchasing_power()
            AlternativeMarketCourse().test_actual_inspection_then_optional_alternative_purchase()
        self.assertIn("PUBLIC_DESTINATION_ARRIVAL",seen)
        self.assertIn("HOUSEHOLD_PURCHASE_REORGANIZATION",seen)
        self.assertIn("PROCUREMENT_FORMED_INQUIRY",seen)
        print("IE_CONTEXTUAL_MEANING_ACTUAL",seen,flush=True)

