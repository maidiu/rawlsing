"""NAHAG R2: actual acquired reciprocal practice, not a cached decision."""
import tempfile
import unittest
from pathlib import Path
from copy import deepcopy
from continuing_life_r52 import ContinuingLife
from modern_generation_port_r28 import RecursionRefusal
from test_modern_generation_port_r28 import action, policy, event, retro
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult, blank_world
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.mediated_efficacy import situated_component_efficacy

class Checkpoint:
    def __init__(self):self.requests=[]
    def call(self,r):
        self.requests.append(r)
        if r["mode"]=="TERMINAL":return {"retrospective":retro(r),"prospective":None}
        c=r["context"];t=c["clock"];n=len(self.requests)
        return {"retrospective":retro(r),"prospective":[
            event(c,f"rest-{n}-{i}",t+i+1,a,{a:policy([action("REST"),action("WAIT")])})
            for i,a in enumerate(("a","b","a"))]}

class ForbiddenLive:
    def __init__(self):self.calls=0
    def call(self,r):
        self.calls+=1
        raise AssertionError("ordinary interval attempted live inference")

class AcquiredOrdinaryLife(unittest.TestCase):
    def arm(self,folder,both):
        folder.mkdir();db=folder/"native.sqlite"
        phase={"op":"REST","pause":False}
        counts=[]
        def semantic(task,p):
            counts.append(task)
            if task=="expression":return {"task":task,"surface":"Ordinary life."}
            aid=p["actor"]["id"]
            if task=="actor_attempt":
                op="SING" if p.get("requesting_actor") else phase["op"]
                rows=[q for q in p.get("practical_options",[]) if
                      q.get("operation")==op and q.get("project_id")==aid+"-song"]
                return ({"task":task,"practical_option_id":rows[0]["option_id"]}
                        if rows and op=="SING" else {"task":task,"action":op})
            if task=="development":
                for q in p.get("historically_possible_recurrent_routines",[]):
                    if q["basis"].get("coactivity_partner") and (aid=="a" or both):
                        return {"task":task,"candidates":[{"kind":"ACQUIRE_RECURRENT_ROUTINE",
                          "basis":q["basis"],"window_days":80,"hours_per_active_day":3. if aid=="a" else 2.,
                          "provisional_exposure_fraction":1. if aid=="a" else .5}]}
                return {"task":task,"candidates":[]}
            raise AssertionError(task)
        service=ValidatingSemanticService(CallbackLLMProvider(semantic))
        def open_rt():return ConstitutiveRuntime(str(db),semantic=service)
        rt=open_rt();p=Checkpoint();live=ForbiddenLive()
        def operator(rt):return ContinuingLife(rt,folder/"operator","a",
               historical_provider=p,live_provider=live,sourcefree_attested=True)
        try:
            aa=adult("a","A");bb=adult("b","B")
            aa["projects"]=[{"id":"a-song","object":"a particular shared practice","means":["SING"],
                             "addressed_party_ref":"b","status":"active","priority":.7}]
            bb["projects"]=[{"id":"b-song","object":"a particular shared practice","means":["SING"],
                             "addressed_party_ref":"a","status":"active","priority":.7}]
            rt.ledger.initialize(blank_world(),[aa,bb])
            for _ in range(3):
                for a,op in (("a","REST"),("b","REST"),("a","SING")):
                    phase["op"]=op
                    self.assertEqual(rt.step(a)["status"],"PERFORMED")
            sources=rt.ledger.world()[1]["routine_source_registry"]
            self.assertEqual(len(sources),2 if both else 1)
            self.assertTrue(all(len(q["basis_event_refs"])==3 for q in sources.values()))
            s=operator(rt)
            try:s.historical_checkpoint();s.finish_history()
            finally:s.close()
        finally:rt.close()
        rt=open_rt();s=operator(rt)
        try:
            start=rt.ledger.world()[1]["clock"]
            prior=deepcopy(rt.ledger.actors())
            f0={a:situated_component_efficacy(q,"SING","home")["technical_component_facility_estimate"]
                for a,q in prior.items()}
            n=len(counts);h=len(p.requests)
            with self.assertRaisesRegex(RecursionRefusal,"LIFE_ORDINARY_INTERVAL_HORIZON"):
                s.ordinary_absent_interval(start)
            self.assertFalse(s.status()["held"])
            target=start+20
            while rt.ledger.world()[1]["clock"]<target:
                row=s.ordinary_absent_interval(target)
                self.assertEqual(row["status"],"ORDINARY_SEGMENT_RETURNED")
                self.assertEqual(row["remote_calls"],0)
                self.assertEqual(row["native_continuation"]["independent_actor_beats"],0)
                self.assertEqual(row["native_receipt"],rt.ledger.latest_event()["id"])
                e=row["ordinary_realization"]
                self.assertEqual(e,s.receipts()[-1]["ordinary_realization"])
                self.assertEqual(len(e["settled"]),2 if both else 0)
                self.assertEqual(len(e["native_course_receipts"]),2 if both else 1)
                if both:
                    self.assertTrue(all(q["own_supported_practice_hours"]>0 for q in e["native_course_receipts"]))
                else:
                    self.assertTrue(e["withheld"])
                    self.assertTrue(all(q["own_modeled_hours"]==0 for q in e["native_course_receipts"]))
            self.assertEqual((len(counts),len(p.requests),live.calls),(n,h,0))
            periods=[x for x in rt.ledger.world()[1]["historical_periods"] if x["start"]>=start]
            self.assertTrue(periods)
            for x in periods:
                self.assertEqual(len(x["processes"]),2 if both else 0)
                if both:self.assertEqual(x["actor_time_claims"],{"a":1.,"b":1.})
                else:self.assertTrue(any(y["reason"]=="NO_UNAMBIGUOUS_INDEPENDENT_RECIPROCAL_ROUTINE"
                                          for y in x["situationally_withheld_processes"]))
            after=deepcopy(rt.ledger.actors())
            f1={a:situated_component_efficacy(q,"SING","home")["technical_component_facility_estimate"]
                for a,q in after.items()}
            for a in prior:
                self.assertEqual(after[a]["power_exercises"],prior[a]["power_exercises"])
                self.assertEqual(after[a]["memories"],prior[a]["memories"])
                self.assertEqual(bool(after[a]["practice_exposures"]),both)
                self.assertEqual(f1[a]>f0[a],both)
            ancestry=deepcopy(rt.ledger.events())
            self.assertTrue(rt.verify()["valid"])
        finally:s.close();rt.close()
        rt=open_rt();s=operator(rt)
        try:
            self.assertEqual(rt.ledger.actors(),after)
            self.assertFalse(s.status()["held"])
            s.resume_history()
            self.assertEqual(rt.ledger.events()[:len(ancestry)],ancestry)
            self.assertEqual(live.calls,0)
            self.assertTrue(rt.verify()["valid"])
            print("NAHAG_ACQUIRED_ORDINARY",both,"facility",f0,f1,"native_periods",len(periods),
                  "provider_calls_during_interval",0)
        finally:s.close();rt.close()

    def test_reciprocal_and_unilateral_acquired_power(self):
        with tempfile.TemporaryDirectory() as d:
            for both in (True,False):
                with self.subTest(both=both):self.arm(Path(d)/str(both),both)
