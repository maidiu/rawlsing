"""C81 exact owner continuation through the specialist economy compiler."""
import os,unittest
from copy import deepcopy
from unittest.mock import patch
from modern_generation_port_r28 import ConditionalPolicy,policy_check,RecursionRefusal
from um_sorok_organism.inference_handoffs import expand_actor_attempt_selection,expand_live_principal_selection

class C81HistoricalLife(unittest.TestCase):
    def test_posted_material_play_in_actual_continuing_life(self):
        try:
            from tests import test_h163_actor_selected_material_play as selected
            from tests import test_h164_continuing_life_material_play as continuing
            from um_sorok_organism.semantics import CallbackLLMProvider
        except ImportError:
            if os.getenv("IE_REQUIRE_C81")=="1":raise
            self.skipTest("exact C81 owner required")
        outer=self;counts={"read":0,"participation":0}
        class Compiled(CallbackLLMProvider):
            def propose(self,task,p):
                native=super().propose(task,p)
                if task!="actor_attempt" or "practical_option_id" not in native:return native
                rows=[q for q in p["practical_options"] if q["option_id"]==native["practical_option_id"]]
                if len(rows)!=1:return native
                q=rows[0];op=q["operation"]
                if not q.get("occasion_notice_ref") or q.get("grounds_status")!="ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION":return native
                m={k:q[k] for k in ("occasion_notice_ref","occasion_basis")}
                if q.get("occasion_terms",{}).get("activity_object_ref"):m["activity_object_ref"]=q["occasion_terms"]["activity_object_ref"]
                rule={"action":op,"posted_occasion_match":m}
                pol={"actions":[rule,{"action":"WAIT"}]};policy_check(pol)
                aid=p["actor"]["id"];cp=ConditionalPolicy({aid:pol})
                out=cp.propose(task,p);outer.assertEqual(out,native)
                selection={"roster":"practical_options","index":p["practical_options"].index(q)}
                outer.assertEqual(expand_actor_attempt_selection(p,{"task":task,"selection":selection}),native)
                live=expand_live_principal_selection({"principal":aid,"principal_packet":p,"peer_tips":{}},
                    {"principal_selection":{"selection":selection},"principal_policy":{}})
                outer.assertEqual(ConditionalPolicy(live["policies"]).propose(task,p),native)
                for cut in ("stale","foreign","duplicate","no_read"):
                    bad=deepcopy(p)
                    if cut=="stale":bad["accessible"]["world_clock"]-=1
                    elif cut=="foreign":bad["requesting_actor"]="other"
                    elif cut=="duplicate":bad["practical_options"].append(deepcopy(q))
                    else:
                        for alt in bad["practical_options"]:
                            if alt["option_id"]==q["option_id"]:alt["occasion_basis"]="UNRECEIVED"
                    outer.assertEqual(cp.propose(task,bad)["action"],"WAIT")
                counts["read" if m["occasion_basis"]=="VISIBLE_PUBLIC_NOTICE_NOT_YET_READ" else "participation"]+=1
                return out
        for mod,cls in ((selected,selected.ActorSelectedPlay),(continuing,continuing.ContinuingLifeMaterialPlay)):
            with patch.object(mod,"CallbackLLMProvider",Compiled):
                result=unittest.TestResult();unittest.defaultTestLoader.loadTestsFromTestCase(cls).run(result)
                self.assertTrue(result.wasSuccessful(),str(result.errors+result.failures))
        self.assertGreaterEqual(counts["read"],2);self.assertGreaterEqual(counts["participation"],2)
        print("IE_C81_POSTED_OCCASIONS",counts,flush=True)
