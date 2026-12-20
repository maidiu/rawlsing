"""R19 native interval economics, with contemporary owner-specific exercise.

No provider calls or external state mutations. H40 test uses the actual owner
driver and the existing local capture provider, not a new scheduler.
"""
import tempfile,unittest,os
from pathlib import Path
from collections import Counter
from unittest.mock import patch
from um_sorok_organism.inference_lab import native_interval_evidence,WorkloadCapture,CaptureProvider
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import blank_world,adult,canonical
from um_sorok_organism.semantics import ValidatingSemanticService,CallbackLLMProvider

class NativeIntervalCourt(unittest.TestCase):
    def test_exact_window_and_unknown_not_zero(self):
        def model(task,p):
            if task=="actor_attempt":return {"task":task,"action":"WAIT"}
            if task=="development":return {"task":task,"candidates":[]}
            return {"task":task,"surface":"Ordinary life."}
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/"w"),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
            try:
                r.ledger.initialize(blank_world(),[adult("private-person","Private")])
                start=r.ledger.latest_event()["chain_hash"]
                r.background(5);mid=r.ledger.latest_event()["chain_hash"]
                r.step("private-person");end=r.ledger.latest_event()["chain_hash"]
                before=r.ledger.latest_event()
                a=native_interval_evidence(r,start,mid,sourcefree_attested=True)
                b=native_interval_evidence(r,mid,end,sourcefree_attested=True)
                c=native_interval_evidence(r,start,end,sourcefree_attested=True)
                self.assertEqual(a["aggregate_interval_ticks"],5)
                self.assertEqual(a["actor_life_transitions"],0)
                self.assertEqual(b["actor_life_transitions"],1)
                self.assertEqual(c["committed_event_count"],a["committed_event_count"]+b["committed_event_count"])
                self.assertEqual(c["elapsed_modeled_clock_ticks"],a["elapsed_modeled_clock_ticks"]+b["elapsed_modeled_clock_ticks"])
                self.assertIsNone(c["remote_model_calls"])
                self.assertNotIn("private-person",canonical(c))
                self.assertEqual(native_interval_evidence(r,end,end,sourcefree_attested=True)["committed_event_count"],0)
                self.assertEqual(r.ledger.latest_event(),before)
                for x,y in ((end,start),("0"*64,end),(start,"1"*64)):
                    with self.assertRaises(ValueError):native_interval_evidence(r,x,y,sourcefree_attested=True)
                with self.assertRaises(ValueError):native_interval_evidence(r,start,end)
            finally:r.close()

    def test_actual_H40_independent_household_absence(self):
        try:
            from test_h40_m2_household_continuation import HouseholdContinuation
            from neighbor_runtime import NeighborEncounter
        except ModuleNotFoundError as e:
            if e.name!="test_h40_m2_household_continuation" or os.getenv("R19_REQUIRE_H40"):raise
            self.skipTest("H40 not in specialist ancestor; fixed H40 owner job required")
        original=NeighborEncounter.continue_absent_life_until
        observations=[]
        def observe(n,*a,**kw):
            rt=n.runtime;start=rt.ledger.latest_event()["chain_hash"]
            owner=rt.semantic.provider
            cap=WorkloadCapture(source_head="a0e7cbe544ea9a923f09707fe8ab4fcbf75d06e0",
                fixture="H40-household-absence",sourcefree_fixture_attested=True)
            rt.semantic.provider=CaptureProvider(owner,cap)
            prior_background=rt.background;periods=[]
            def background(*args,**kwargs):
                before=len(cap.rows)
                x=prior_background(*args,**kwargs)
                self.assertEqual(len(cap.rows),before,"aggregate interval invoked semantic provider")
                periods.append(x["period"]["end"]-x["period"]["start"])
                return x
            try:
                with patch.object(rt,"background",background):out=original(n,*a,**kw)
                end=rt.ledger.latest_event()["chain_hash"]
                ev=native_interval_evidence(rt,start,end,sourcefree_attested=True)
                self.assertEqual(ev["elapsed_modeled_clock_ticks"],out["modeled_clock_advance_this_call"])
                self.assertGreater(ev["aggregate_interval_count"],0)
                self.assertEqual(ev["aggregate_interval_ticks"],sum(periods))
                self.assertEqual(ev["human_contribution_rows"],0)
                self.assertIsNone(ev["remote_model_calls"])
                self.assertGreater(ev["unique_represented_aggregate_refs"]["wage_period_refs"],0)
                self.assertGreater(ev["unique_represented_aggregate_refs"]["household_support_settlement_refs"],0)
                self.assertGreater(ev["unique_represented_aggregate_refs"]["institutional_supply_boundary_refs"],0)
                observations.append({"native":ev,"local_callback_tasks":dict(Counter(x["task"] for x in cap.rows)),
                    "aggregate_semantic_invocations":0,"paid_provider_calls":0,
                    "sourcefree_callback_not_model_adequacy":True})
                return out
            finally:rt.semantic.provider=owner
        with patch.object(NeighborEncounter,"continue_absent_life_until",observe):
            HouseholdContinuation().test_actual_absence_supply_wage_pledge_reentry_and_child_provision()
        self.assertEqual(len(observations),1)
        print("R19_H40_NATIVE_WINDOW "+canonical(observations[0]),flush=True)
