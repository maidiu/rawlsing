"""Historical mobility uses existing compact option matching, not a map."""
import os,unittest
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism.types import stable_id
from modern_generation_port_r28 import (ConditionalPolicy,policy_check,current_historical_destination_options,
    HISTORICAL_DESTINATION_GROUNDS,RecursionRefusal)
from um_sorok_organism.inference_handoffs import expand_actor_attempt_selection,expand_live_principal_selection

def packet(fictional):
    kind="FICTIONAL_AGGREGATE_HISTORICAL_DESTINATION" if fictional else "HISTORICALLY_FAMILIAR_DESTINATION"
    namespace,field,binding=HISTORICAL_DESTINATION_GROUNDS[kind]
    if fictional:
        b={"site":"workshop","actor":"a","practice_sources":[{"practice_ref":"fictional_adult_practice_x",
             "practice_digest":"a"*64,"operation":"WORK","modeled_participation_days":12}],
           "basis_grade":"FICTIONAL_ABDUCTIVE_INITIALIZATION","not_observed_episode_or_conscious_recollection":True,
           "not_current_route_or_entry_permission":True}
    else:
        b={"site":"workshop","episode_ref":stable_id("personally_lived_genesis_episode",
             {"actor":"a","event":"old","experience":"own"}),"event_ref":"old","experience_ref":"own","experienced_clock":1}
    q={"actor":"a","as_of_clock":9,"operation":"MOVE","project_id":None,"grounds_status":kind,
       "binding_status":binding,field:b,"world_request":{"operation":"MOVE","addressed_party_ref":None,
       "material_object_ref":"workshop"},"not_actor_self_account":True,"not_world_outcome":True,
       "option_id":stable_id(namespace,{"actor":"a","clock":9,"source":b,"from":"home"})}
    return {"actor":{"id":"a"},"accessible":{"actor":"a","world_clock":9,"location":"home"},
            "situated":{"actor":"a","clock":9,"currents":[],"candidate_actions":[{"action":"MOVE","practical_alternatives":[deepcopy(q)]}]},
            "options":[{"action":"MOVE","practical_alternatives":[deepcopy(q)]}],"practical_options":[q]}

class HistoricalDestination(unittest.TestCase):
    def test_exact_two_source_kinds_and_adverse_cuts(self):
        policies=[]
        for fictional in (True,False):
            p=packet(fictional);q=p["practical_options"][0]
            selection={"selection":{"roster":"practical_options","index":0}}
            native={"task":"actor_attempt","practical_option_id":q["option_id"]}
            self.assertEqual(expand_actor_attempt_selection(p,{"task":"actor_attempt",**selection}),native)
            lowered=expand_live_principal_selection({"principal":"a","principal_packet":p,"peer_tips":{}},
                {"principal_selection":selection,"principal_policy":{}})
            policies.append(lowered["policies"]);self.assertEqual(ConditionalPolicy(lowered["policies"]).propose("actor_attempt",p),native)
            for cut in ("requesting","actor","clock","nested","duplicate","destination","permission","source"):
                bad=deepcopy(p);row=bad["practical_options"][0]
                if cut=="requesting":bad["requesting_actor"]="other"
                elif cut=="actor":bad["accessible"]["actor"]="other"
                elif cut=="clock":bad["accessible"]["world_clock"]+=1
                elif cut=="nested":bad["situated"]["candidate_actions"]=[]
                elif cut=="duplicate":bad["practical_options"].append(deepcopy(row))
                else:
                    namespace,field,binding=HISTORICAL_DESTINATION_GROUNDS[row["grounds_status"]]
                    b=row[field]
                    if cut=="destination":b["site"]="hall"
                    elif cut=="permission":row["not_world_outcome"]=False
                    elif fictional:b["practice_sources"][0]["modeled_participation_days"]=0
                    else:b["experienced_clock"]=9
                    row["option_id"]=stable_id(namespace,{"actor":"a","clock":9,"source":b,"from":"home"})
                    for roster in (bad["options"],bad["situated"]["candidate_actions"]):
                        roster[0]["practical_alternatives"]=[deepcopy(row)]
                self.assertEqual(current_historical_destination_options(bad,"a",[row]),[],cut)
                with self.assertRaises(ValueError):expand_actor_attempt_selection(bad,{"task":"actor_attempt",**selection})
        for i,p in enumerate((packet(False),packet(True))):
            # Same site, different historically constituted basis. No
            # implicit cross-kind substitution and no fabricated WAIT.
            original=deepcopy(p)
            provider=ConditionalPolicy(policies[i])
            with self.assertRaisesRegex(RecursionRefusal,"GEN_HISTORICAL_DESTINATION_UNBOUND"):
                provider.propose("actor_attempt",p)
            self.assertEqual(provider.routes["checkpoint_actor_selection"],0)
            self.assertEqual(provider.routes["checkpoint_historical_destination_fallback_restricted"],1)
            self.assertEqual(p,original)
            # An actually issued unrelated action remains available.
            p["options"].append({"action":"WAIT","practical_alternatives":[]})
            prior=deepcopy(p)
            actual=ConditionalPolicy(policies[i]).propose("actor_attempt",p)
            self.assertEqual(actual["action"],"WAIT")
            self.assertNotIn("practical_option_id",actual)
            self.assertEqual(p,prior)
            # A later explicit selector for the other kind is not suppressed.
            both=deepcopy(policies[i])
            both["a"]["actions"]+=deepcopy(policies[1-i]["a"]["actions"])
            self.assertEqual(ConditionalPolicy(both).propose("actor_attempt",p),
                             {"task":"actor_attempt","practical_option_id":p["practical_options"][0]["option_id"]})
            # No restriction when no historical selector is present.
            self.assertEqual(ConditionalPolicy({}).propose("actor_attempt",original),
                             ConditionalPolicy({}).local.propose("actor_attempt",original))
            # Preserve a separate actually issued nonhistorical MOVE option.
            other={"operation":"MOVE","project_id":None,"option_id":"ordinary-move",
                   "grounds_status":"ORDINARY_SITUATED"}
            p["practical_options"].append(deepcopy(other))
            p["options"][0]["practical_alternatives"].append(deepcopy(other))
            self.assertEqual(ConditionalPolicy(policies[i]).propose("actor_attempt",p)["practical_option_id"],"ordinary-move")

    def test_actual_owner_constructor_and_independent_route_settlement(self):
        try:
            from test_convergence_adult_spatial_entrance import AdultSpatialEntrance
            from um_sorok_organism.semantics import CallbackLLMProvider
        except ImportError:
            if os.getenv("IE_REQUIRE_ADULT_SPATIAL")=="1":raise
            self.skipTest("exact adult spatial owner required")
        original=CallbackLLMProvider.propose;outer=self;seen=[]
        def bridge(provider,task,p):
            native=original(provider,task,p)
            if task!="actor_attempt" or not native.get("practical_option_id"):return native
            indices=[i for i,q in enumerate(p["practical_options"]) if q["option_id"]==native["practical_option_id"]
                     and q.get("grounds_status") in HISTORICAL_DESTINATION_GROUNDS]
            if not indices:return native
            outer.assertEqual(len(indices),1);selection={"selection":{"roster":"practical_options","index":indices[0]}}
            outer.assertEqual(expand_actor_attempt_selection(p,{"task":task,**selection}),native)
            policy=expand_live_principal_selection({"principal":p["actor"]["id"],"principal_packet":p,"peer_tips":{}},
                {"principal_selection":selection,"principal_policy":{}})
            actual=ConditionalPolicy(policy["policies"]).propose(task,p);outer.assertEqual(actual,native)
            seen.append(p["practical_options"][indices[0]]["grounds_status"]);return actual
        with patch.object(CallbackLLMProvider,"propose",bridge):
            AdultSpatialEntrance().test_constructed_aggregate_not_lived_event_and_actual_world_settlement()
        self.assertEqual(seen,["FICTIONAL_AGGREGATE_HISTORICAL_DESTINATION"]*2)
        print("IE_HISTORICAL_MOVE_ACTUAL",seen,flush=True)
