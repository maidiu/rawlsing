"""H49 source producer -> inference selector, detached at owner boundary.

The pinned M2 runtime does not yet consume title_alternatives in its actor
attempt roster. The actual owner creates, qualifies and settles the material
offer. The specialist court explicitly projects the exact native alternatives;
the final research-authored settlement is not an independent runtime choice.
"""
import os,unittest,tempfile
from pathlib import Path
from um_sorok_organism.types import copy
from modern_generation_port_r28 import ConditionalPolicy,policy_check
from um_sorok_organism.inference_handoffs import expand_live_principal_selection

def response_policy(op,ref,partner,ceiling=None):
    r={"action":op,"option_match":{"grounds_status":"ACTOR_ACCESSIBLE_OBJECT_TITLE_COURSE",
       "world_request":{"material_object_ref":ref,"addressed_party_ref":partner}}}
    if ceiling is not None:r["title_price_ceiling"]=ceiling
    return {"actions":[r,{"action":"WAIT"}]}

class TitleHandoffCourt(unittest.TestCase):
    def test_private_source_terms_and_actual_price(self):
        op="ACCEPT_OBJECT_TITLE"
        row={"actor":"buyer","as_of_clock":5,"operation":op,"option_id":"current","project_id":None,
             "grounds_status":"ACTOR_ACCESSIBLE_OBJECT_TITLE_COURSE","not_world_outcome":True,
             "binding_status":"OWN_RECEIVED_LIVE_TITLE_OFFER_NOT_ASSENT","offered_price":.25,
             "qualified_own_source_cue_ref":"sign","world_request":{"operation":op,"material_object_ref":"object","addressed_party_ref":"seller"}}
        p={"actor":{"id":"buyer"},"requesting_actor":None,"accessible":{"world_clock":5,
             "cues":[{"id":"sign","kind":"addressed_object_title_offer","private_to":"buyer",
                "source_actor":"seller","material_object_ref":"object","offered_price":.25}]},
             "options":[{"action":op},{"action":"WAIT"}],"practical_options":[row]}
        def run(p,pol=response_policy(op,"object","seller",.25)):
            policy_check(pol);return ConditionalPolicy({"buyer":pol}).propose("actor_attempt",p)
        expected={"task":"actor_attempt","practical_option_id":"current"}
        self.assertEqual(run(p),expected)
        self.assertEqual(run(p,response_policy(op,"object","seller",.20))["action"],"WAIT")
        # Prior native receipt remains eligible without a new visible sign.
        old=copy(p);old["accessible"]["cues"]=[]
        self.assertEqual(run(old),expected)
        req={"principal":"buyer","principal_packet":p,"peer_tips":{}}
        selected={"principal_selection":{"selection":{"roster":"practical_options","index":0}},
            "principal_policy":{"formation":{"base":"NONE","rules":[]}}}
        policy=expand_live_principal_selection(req,selected)["policies"]["buyer"]
        self.assertEqual(run(p,policy),expected)
        for change in ("foreign","stale","missing_source","wrong_price","wrong_sign","duplicate","no_offer","requested","boolean_price"):
            bad=copy(p);q=bad["practical_options"][0]
            if change=="foreign":q["actor"]="other"
            if change=="stale":q["as_of_clock"]=4
            if change=="missing_source":q["qualified_own_source_cue_ref"]=None
            if change=="wrong_price":q["offered_price"]=.5
            if change=="wrong_sign":bad["accessible"]["cues"][0]["private_to"]="other"
            if change=="duplicate":bad["practical_options"]*=2
            if change=="no_offer":bad["practical_options"]=[]
            if change=="requested":bad["requesting_actor"]="seller"
            if change=="boolean_price":q["offered_price"]=True
            self.assertEqual(run(bad)["action"],"WAIT",change)
        with self.assertRaises(ValueError):policy_check({"actions":[{"action":op}]})
        with self.assertRaises(ValueError):policy_check(response_policy(op,"object","seller",True))

    def test_exact_H49_native_projection_and_settlement(self):
        try:
            from test_h49_m2_title_succession import fixture
            from test_h43_m2_produced_cultural_life import produced,FORM
            from test_h37_m2_food_production_household import semantic
            from test_h42_m2_dependent_care import do
            from um_sorok_organism.material_succession import projected_title_opportunities,title_alternatives,title_state
        except ImportError:
            if os.getenv("IE_REQUIRE_H49")=="1":raise
            self.skipTest("Exact H49 owner overlay required")
        from dataclasses import asdict,replace
        from um_sorok_organism.constitution import actor_access,materialize
        from um_sorok_organism.runtime import ConstitutiveRuntime
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/"w"),semantic=semantic({}))
            try:
                w,people=fixture();r.ledger.initialize(w,people)
                self.assertEqual(do(r,"father","MAKE_OBJECT",obj=FORM)["status"],"PERFORMED")
                ref=produced(r)
                def packet(actor):
                    w=r.ledger.world()[1];a=r.ledger.actor(actor)[1];access=actor_access(a,w)
                    offers=projected_title_opportunities(a,w,access)
                    # C24 consumes this exact owner projection natively. Preserve
                    # the detached C23 court without duplicating issued options.
                    native=[c for c in access.cues if c.get('kind')=='actor_object_title_opportunity']
                    if native:self.assertEqual(native,offers)
                    else:access=replace(access,cues=access.cues+offers)
                    const=materialize(a,w)
                    rows=[q for op in ("OFFER_OBJECT_TITLE","ACCEPT_OBJECT_TITLE","DECLINE_OBJECT_TITLE","WITHDRAW_OBJECT_TITLE")
                          for q in title_alternatives(const,access,op)]
                    return {"actor":{"id":actor},"requesting_actor":None,"accessible":asdict(access),
                            "options":[{"action":op} for op in sorted({"WAIT",*[q["operation"] for q in rows]})],
                            "practical_options":rows}
                def choose(actor,policy):
                    p=packet(actor);policy_check(policy)
                    return p,ConditionalPolicy({actor:policy}).propose("actor_attempt",p)
                p,out=choose("father",response_policy("OFFER_OBJECT_TITLE",ref,"neighbor"))
                self.assertIn("practical_option_id",out)
                self.assertEqual(do(r,"father","OFFER_OBJECT_TITLE","neighbor",ref)["status"],"PERFORMED")
                p,out=choose("neighbor",response_policy("ACCEPT_OBJECT_TITLE",ref,"father",.25))
                chosen,=[q for q in p["practical_options"] if q["option_id"]==out.get("practical_option_id")]
                self.assertEqual(chosen["offered_price"],.25)
                self.assertTrue(chosen["qualified_own_source_cue_ref"])
                self.assertEqual(choose("neighbor",response_policy("ACCEPT_OBJECT_TITLE",ref,"father",.20))[1]["action"],"WAIT")
                self.assertFalse(any(q["operation"]=="ACCEPT_OBJECT_TITLE" and q["world_request"]["material_object_ref"]==ref
                    for q in packet("mother")["practical_options"]))
                # Material execution is explicitly research-authored while the
                # H49 runtime consumer remains outside this specialist branch.
                self.assertEqual(do(r,"neighbor","ACCEPT_OBJECT_TITLE","father",ref)["status"],"PERFORMED")
                w=r.ledger.world()[1];self.assertEqual(title_state(w,w["material_objects"][ref])["owner"],"neighbor")
                self.assertEqual(w["material_objects"][ref]["ordinary_product_origin"]["owner"],"workshop_steward")
                self.assertEqual(w["accounts"]["neighbor"],.25)
                self.assertEqual(choose("neighbor",response_policy("ACCEPT_OBJECT_TITLE",ref,"father",.25))[1]["action"],"WAIT")
                self.assertTrue(r.verify()["valid"])
            finally:r.close()
