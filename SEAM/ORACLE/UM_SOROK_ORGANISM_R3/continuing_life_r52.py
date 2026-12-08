"""Operator-only sourcefree mode coordination, not another organism or scheduler.

All state changes remain with the existing native owner, P2 recursion and
NEIGHBOR. This sidecar only conserves epoch boundaries and attempt custody.
It is serialized and does not authenticate a human, authorize remote export,
or coordinate uncooperative native writers. Ambiguous operations HOLD.
"""
from contextlib import contextmanager
import fcntl
import json
from pathlib import Path
import sqlite3

from modern_generation_port_r28 import (
    ModernDevelopmentOwner, ModernGeneration, link_actual_live_interval,
    require, canonical, detached, digest, text, RecursionRefusal)
from live_turn_port_r38 import LiveTurnSession

GRADE="SOURCEFREE_CONTINUING_LIFE_OPERATOR_NOT_PRODUCTION_AUTHORITY"

def recovery_period_realization(period,world):
    """Bind finite material production to its native aggregate wage receipts.

    This is an analyst custody read, not a new allocator, body effect, title,
    knowledge, or permission. Older owners without this field remain distinct.
    """
    if "recovery_production_period_refs" not in period:return None
    from math import isfinite
    refs=period["recovery_production_period_refs"];wages=period.get("wage_period_refs")
    require(type(refs) is list and bool(refs) and all(text(x,512) for x in refs) and
            len(refs)==len(set(refs)) and type(wages) is list and len(wages)==len(set(wages)),
            "LIFE_RECOVERY_PERIOD_ROSTER")
    rows=[q for q in world.get("wage_labor_periods",[]) if q.get("id") in wages]
    require(len(rows)==len(wages) and {q.get("id") for q in rows}==set(wages),"LIFE_RECOVERY_WAGE_RECEIPTS")
    products=[];seen=set();totals={k:0. for k in ("modeled_labor_hours","requested_recovery_units",
                            "stock_input_consumed","recovery_output_units","input_shortfall_units")}
    for wage in rows:
        q=wage.get("recovery_production")
        if q is None:continue
        require(type(q) is dict and q.get("id") in refs and q["id"] not in seen and
                q.get("labor_ref")==wage["id"] and q.get("worker")==wage.get("worker") and
                q.get("site")==wage.get("site") and q.get("controller")==wage.get("controller") and
                (wage.get("start_clock"),wage.get("end_clock"))==(period["start"],period["end"]) and
                q.get("output_not_worker_title_or_nutrition") is True and
                q.get("aggregate_not_individual_work_events") is True,"LIFE_RECOVERY_PERIOD_BINDING")
        seen.add(q["id"])
        quantities={"modeled_labor_hours":wage.get("modeled_labor_hours"),
                    **{k:q.get(k) for k in totals if k!="modeled_labor_hours"}}
        require(all(type(x) in (float,int) and isfinite(x) and x>=0 for x in quantities.values()),
                "LIFE_RECOVERY_PERIOD_QUANTITIES")
        for k,v in quantities.items():totals[k]+=v
        products.append({"receipt":q["id"],"labor_receipt":wage["id"],"receipt_digest":digest(q)})
    require(seen==set(refs),"LIFE_RECOVERY_PERIOD_MISSING_PRODUCT")
    return {"native_period_ref":period["id"],"native_period_digest":digest(period),
            "product_receipts":sorted(products,key=lambda q:q["receipt"]),
            **{k:round(v,5) for k,v in totals.items()},
            "not_replenishment_or_worker_title_or_inference_savings":True}


def ordinary_realization(runtime,segment):
    """Read actual settled acquired courses from the existing native receipt.

    A segment roster is not exercise. Only the period owner establishes
    material application, actual supported dose and withholding. No actor
    projection, new state writer, historical reconstruction or cost estimate.
    """
    from um_sorok_organism.routine_sources import LIVED_CLASS
    event=runtime.ledger.latest_event()
    require(segment["kind"]=="QUALIFIED_ORDINARY_INTERVAL" and
            event["kind"]=="COMPRESSED_ORDINARY_LIFE" and
            segment["receipt"]==event["id"] and
            segment["through_clock"]==event["clock"],
            "LIFE_ORDINARY_NATIVE_RECEIPT_MISMATCH")
    period=event["envelope"]["payload"]["period"]
    require(period["start"]==segment["from_clock"] and period["end"]==event["clock"],
            "LIFE_ORDINARY_PERIOD_BOUNDARY_MISMATCH")
    world=runtime.ledger.world(runtime.world_id)[1]
    registry=world["routine_source_registry"]
    recovery=recovery_period_realization(period,world)
    refs={r for r in segment["source_refs"] if registry.get(r,{}).get("evidence_class")==LIVED_CLASS}
    settled=[{"source_ref":p["source_ref"],"actor":p["actor"],"kind":p["kind"]}
             for p in period["processes"] if p.get("source_ref") in refs]
    withheld=[{"source_ref":p["source_ref"],"reason":p["reason"]}
              for k in ("structurally_withheld_processes","bodily_withheld_processes",
                        "situationally_withheld_processes")
              for p in period.get(k,[]) if p.get("source_ref") in refs]
    receipts=[]
    for aid,a in runtime.ledger.actors().items():
        for project in a.get("projects",[]):
            for routine in project.get("recurrent_routines",[]):
                ref=routine.get("id")
                if ref not in refs or registry[ref].get("actor")!=aid:continue
                for q in routine.get("modeled_course_receipts",[]):
                    if q.get("period_ref")==period["id"]:
                        receipts.append({"actor":aid,"source_ref":ref,"receipt_digest":digest(q),
                            **{k:q[k] for k in ("coverage","own_modeled_hours",
                                "own_supported_practice_hours","own_supported_practice_ref",
                                "routine_revision_ref") if k in q}})
    applications=[{"routine_ref":q["routine_ref"],"revision_ref":q["revision_ref"],
                   "disposition":q["disposition"],"application_digest":digest(q)}
                  for q in period.get("routine_revision_material_applications",[])
                  if q.get("routine_ref") in refs]
    return {"native_receipt":event["id"],"native_chain_hash":event["chain_hash"],
            "period_ref":period["id"],"period_digest":digest(period),
            "from_clock":period["start"],"through_clock":period["end"],
            "offered_acquired_source_refs":sorted(refs),"settled":settled,"withheld":withheld,
            "native_course_receipts":receipts,"revision_material_applications":applications,
            **({"recovery_production":recovery} if recovery is not None else {}),
            "analyst_only_not_actor_access_or_observed_daily_events":True}


def acquired_period_evidence(period,proof,registry):
    """Read a settled native period, not a model nomination or a quality score.

    The actor-hour totals come from the period owner, not the nominal source
    plan or the operator's copied course receipt. The latter is evidence of
    custody, not standing now. No retrospective reconstruction of access.
    """
    from collections import Counter
    from math import isfinite
    from um_sorok_organism.routine_sources import LIVED_CLASS
    require(type(period) is dict and type(proof) is dict and
            period.get("resolution")=="AGGREGATE_MODELED" and
            period.get("cannot_warrant")=="UNRECORDED_SPECIFIC_OCCURRENCE" and
            period.get("id")==proof.get("period_ref") and
            digest(period)==proof.get("period_digest") and
            type(period.get("start")) is int and type(period.get("end")) is int and
            period["start"]<period["end"] and
            (period["start"],period["end"])==(proof.get("from_clock"),proof.get("through_clock")),
            "LIFE_ACQUIRED_PERIOD_BINDING")
    active=period["processes"]
    held=[q for k in ("structurally_withheld_processes","bodily_withheld_processes",
                     "situationally_withheld_processes") for q in period.get(k,[])]
    refs={q["source_ref"] for q in active+held
          if registry.get(q.get("source_ref"),{}).get("evidence_class")==LIVED_CLASS}
    require(proof.get("offered_acquired_source_refs")==sorted(refs),
            "LIFE_ACQUIRED_PERIOD_ROSTER")
    settled=[{k:q[k] for k in ("source_ref","actor","kind")} for q in active if q.get("source_ref") in refs]
    withheld=[{k:q[k] for k in ("source_ref","reason")} for q in held if q.get("source_ref") in refs]
    apps=[{"routine_ref":q["routine_ref"],"revision_ref":q["revision_ref"],
           "disposition":q["disposition"],"application_digest":digest(q)}
          for q in period.get("routine_revision_material_applications",[]) if q.get("routine_ref") in refs]
    require(settled==proof.get("settled") and withheld==proof.get("withheld") and
            apps==proof.get("revision_material_applications"),"LIFE_ACQUIRED_PERIOD_SETTLEMENT")
    byref={q["source_ref"]:q for q in active if q.get("source_ref") in refs}
    require(len(byref)==len(settled) and not set(byref)&{q["source_ref"] for q in withheld},
            "LIFE_ACQUIRED_PERIOD_AMBIGUOUS_SETTLEMENT")
    hours=0.;positive=zero=0;doses=[];seen=set()
    for q in period.get("supported_practice_doses",[]):
        ref=q.get("source_ref")
        if ref not in refs:continue
        n=q.get("supported_hours");p=byref.get(ref)
        require(p is not None and p["kind"]=="QUALIFIED_ROUTINE_PRACTICE" and
                p["actor"]==q.get("actor")==registry[ref].get("actor") and ref not in seen and
                type(n) in (int,float) and isfinite(n) and n>=0,"LIFE_ACQUIRED_PERIOD_DOSE")
        seen.add(ref);hours+=n;positive+=int(n>0);zero+=int(n==0)
        doses.append(q)
    require(seen=={ref for ref,p in byref.items() if p["kind"]=="QUALIFIED_ROUTINE_PRACTICE"},
            "LIFE_ACQUIRED_PERIOD_MISSING_DOSE")
    return {"acquired_offered_source_rows":len(refs),"acquired_settled_source_rows":len(settled),
            "acquired_withheld_source_rows":len(withheld),
            "acquired_supported_practice_actor_hours_model":round(hours,5),
            "acquired_positive_practice_dose_rows":positive,"acquired_zero_practice_dose_rows":zero,
            "acquired_revision_dispositions":dict(Counter(q["disposition"] for q in apps))}


class ContinuingLife:
    def __init__(self,runtime,directory,actor,*,historical_provider,live_provider,
                 sourcefree_attested=False,period_catalog=None,family_sources=(),
                 selective_memory_context=False,mii_module=None,inference_binding=None):
        require(sourcefree_attested is True,"LIFE_EXPLICIT_SOURCEFREE_ONLY")
        require(hasattr(historical_provider,"call") and hasattr(live_provider,"call"),
                "LIFE_EXPLICIT_PROVIDERS")
        require(type(selective_memory_context) is bool,"LIFE_CONTEXT_PROFILE")
        self.rt=runtime;self.historical_provider=historical_provider
        self.live_provider=live_provider;self.mii=mii_module
        self.directory=Path(directory);self.directory.mkdir(parents=True,exist_ok=True)
        self.actor=actor;self.config=detached({"period_catalog":period_catalog or {},
            "family_sources":sorted(set(family_sources)),
            "selective_memory_context":selective_memory_context,
            **({"inference_binding":inference_binding} if inference_binding is not None else {})})
        self.db=sqlite3.connect(self.directory/"operator.sqlite")
        try:
            with self.lock():
                self.db.execute("CREATE TABLE IF NOT EXISTS session (id INTEGER PRIMARY KEY CHECK(id=1),body TEXT NOT NULL)")
                self.db.execute("CREATE TABLE IF NOT EXISTS attempts (id INTEGER PRIMARY KEY,body TEXT NOT NULL)")
                root=runtime.ledger.events(limit=1)[0]["chain_hash"]
                runtime.ledger.actor(actor)
                head=self.native()
                binding={"root":root,"actor":actor,"world":runtime.world_id,
                         "config_digest":digest(self.config),"grade":GRADE}
                row=self.db.execute("SELECT body FROM session WHERE id=1").fetchone()
                if row is None:
                    require(not any(self.directory.glob("epoch-*")) and
                            not (self.directory/"live.sqlite").exists(),
                            "LIFE_ORPHAN_CUSTODY")
                    require(not self.present(),"LIFE_INITIAL_VISITOR_PRESENT")
                    self.db.execute("INSERT INTO session VALUES (1,?)",(canonical({
                        "binding":binding,"mode":"READY","epoch":0,"expected":head,
                        "pending":None,"terminal":None,"link":None}),))
                    self.db.commit()
                else:
                    require(json.loads(row[0])["binding"]==binding,"LIFE_FOREIGN_BINDING")
        except BaseException:
            self.db.close();raise

    @contextmanager
    def lock(self):
        with (self.directory/"operator.lock").open("a") as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            yield

    def native(self):
        v=self.rt.verify()
        require(v.get("valid") is True,"LIFE_NATIVE_CHAIN_INVALID")
        return v["last_hash"]

    def present(self):
        return any(v.get("present") is True for v in
                   self.rt.ledger.world(self.rt.world_id)[1].get("neighbor_users",{}).values())

    def load(self):
        row=self.db.execute("SELECT body FROM session WHERE id=1").fetchone()
        require(row is not None,"LIFE_MISSING_SESSION")
        return json.loads(row[0])

    def save(self,state):
        self.db.execute("UPDATE session SET body=? WHERE id=1",(canonical(state),))

    def ready(self,*modes):
        s=self.load()
        require(s["pending"] is None,"LIFE_AMBIGUOUS_OPERATION_REQUIRES_DISPOSITION")
        require(s["mode"] in modes,"LIFE_WRONG_MODE")
        require(self.native()==s["expected"],"LIFE_UNRECONCILED_NATIVE_TRANSITION")
        return s

    def reserve(self,s,operation):
        row={"operation":operation,"before":s["expected"],"epoch":s["epoch"],
             "mode":s["mode"],"status":"RESERVED"}
        cur=self.db.execute("INSERT INTO attempts(body) VALUES (?)",(canonical(row),))
        s["pending"]=cur.lastrowid;self.save(s);self.db.commit()
        return row

    def execute(self,s,operation,fn,*,next_mode=None,refusal_is_local=False):
        row=self.reserve(s,operation);attempt=s["pending"]
        try:
            result=fn(s)
            after=self.native()
        except BaseException as exc:
            try:after=self.native()
            except BaseException:after=None
            # Only operations with no provider call may clear a native
            # unchanged refusal. For model calls a zero event delta proves
            # nothing about expenditure or whether a response was received.
            local=refusal_is_local and after==row["before"] and isinstance(exc,ValueError)
            row.update(status="REFUSED_UNCHANGED" if local else "HELD",
                       after=after,error=type(exc).__name__)
            if local:s["pending"]=None;self.save(s)
            self.db.execute("UPDATE attempts SET body=? WHERE id=?",(canonical(row),attempt))
            self.db.commit();raise
        s["expected"]=after;s["pending"]=None
        if next_mode is not None:s["mode"]=next_mode
        row.update(status="RETURNED",after=after,result_digest=digest(result))
        if isinstance(result,dict) and "ordinary_realization" in result:
            row["ordinary_realization"]=detached(result["ordinary_realization"])
        self.db.execute("UPDATE attempts SET body=? WHERE id=?",(canonical(row),attempt))
        self.save(s);self.db.commit()
        return result

    def epoch_path(self,n):
        return self.directory/("epoch-%06d"%n)

    @contextmanager
    def generation(self,s):
        path=self.epoch_path(s["epoch"]);path.mkdir(exist_ok=True)
        owner=ModernDevelopmentOwner(self.rt,self.actor,path/"ops.sqlite",
            sourcefree_attested=True,qualified_interval_cuts=True,
            period_catalog=self.config["period_catalog"],family_sources=self.config["family_sources"],
            selective_memory_context=self.config["selective_memory_context"],continuity_link=s["link"])
        g=None
        try:
            g=ModernGeneration(owner,self.historical_provider,path/"batch.sqlite",path/"cycle.json")
            yield g
        finally:
            if g is not None:g.close()
            else:owner.close()

    def historical_checkpoint(self):
        with self.lock():
            s=self.ready("READY","HISTORY")
            require(not self.present(),"LIFE_HISTORY_PRESENT_VISITOR")
            def work(state):
                with self.generation(state) as g:
                    return g.bootstrap() if state["mode"]=="READY" else g.advance()
            return self.execute(s,"HISTORICAL_CHECKPOINT",work,next_mode="HISTORY")

    def finish_history(self):
        with self.lock():
            s=self.ready("HISTORY")
            require(not self.present(),"LIFE_HISTORY_PRESENT_VISITOR")
            def work(state):
                with self.generation(state) as g:
                    g.finish();state["terminal"]=g.terminal_handoff()
                    return {"terminal_digest":digest(state["terminal"])}
            return self.execute(s,"HISTORICAL_TERMINAL",work,next_mode="LIVE")

    @contextmanager
    def live(self,visitor=None):
        session=LiveTurnSession(self.rt,self.live_provider,self.directory/"live.sqlite",
                                sourcefree_attested=True)
        try:
            yield session if visitor is None else session.bind_neighbor(visitor,mii_module=self.mii)
        finally:session.close()

    def configure_encounter(self,visitor,conditions,*,request_id):
        # Research operator only; never a human-facing grant of access.
        with self.lock():
            s=self.ready("LIVE")
            def work(_):
                with self.live(visitor) as n:
                    return n.install_sourcefree_conditions(conditions,request_id=request_id)
            return self.execute(s,"SOURCEFREE_ENCOUNTER_CONDITIONS",work,refusal_is_local=True)

    def contribute(self,visitor,request_id,operation,**kwargs):
        with self.lock():
            s=self.ready("LIVE")
            def work(_):
                with self.live(visitor) as n:
                    return n.contribute(request_id,operation,**kwargs)
            return self.execute(s,"ACTUAL_VISITOR_CONTRIBUTION",work,refusal_is_local=True)

    def profile_path(self,visitor):
        require(text(visitor,120),"LIFE_VISITOR_ID")
        return self.directory/("mii-"+digest(visitor)+".json")

    def present_until(self,visitor,occasion_ref,target_clock,*,max_beats=24):
        with self.lock():
            s=self.ready("LIVE")
            require(self.present(),"LIFE_NO_PRESENT_VISITOR")
            def work(_):
                with self.live(visitor) as n:
                    path=self.profile_path(visitor)
                    profile=n.load_private_profile(path)
                    out=n.continue_present_life_until(occasion_ref,target_clock,
                            max_beats=max_beats,profile=profile)
                    n.save_private_profile(path,profile)
                    return out
            return self.execute(s,"PRESENT_INDEPENDENT_LIFE",work)

    def own_meetings(self,visitor):
        # Same qualified, finite administrative readback as NEIGHBOR.
        # Not the visitor's perception, another actor's state, or a write.
        with self.lock():
            s=self.ready("LIVE")
            with self.live(visitor) as n:out=n.own_meetings()
            require(self.native()==s["expected"],"LIFE_MEETING_READ_MUTATED_NATIVE")
            return out

    def private_surface(self,visitor,*,command=None,target=None):
        # Same finite MII sidecar and native reader; no actor history returned.
        with self.lock():
            s=self.ready("LIVE")
            with self.live(visitor) as n:
                out=n.private_surface_stored(self.profile_path(visitor),command=command,target=target)
            require(self.native()==s["expected"],"LIFE_SURFACE_MUTATED_NATIVE")
            return out

    def independent_absent_beat(self):
        with self.lock():
            s=self.ready("LIVE")
            require(not self.present(),"LIFE_USE_PRESENT_OWNER")
            # Persist no second scheduler. The live epoch already has a
            # qualified terminal boundary; an actual later departure opens
            # a new absent interval. Recover counts from the native ledger.
            require(s["terminal"] is not None,"LIFE_MISSING_TERMINAL")
            origin=s["terminal"]["state"]["clock"]
            w=self.rt.ledger.world(self.rt.world_id)[1]
            departures=[e["clock"] for e in w.get("neighbor_user_events",[])
                        if e.get("operation")=="LEAVE" and e.get("status")=="PERFORMED"
                        and type(e.get("clock")) is int and origin<=e["clock"]<=w["clock"]]
            origin=max([origin,*departures])
            def work(_):
                with self.live() as session:
                    return session.continue_independent(interval_origin=origin)
            return self.execute(s,"ABSENT_INDEPENDENT_BEAT",work)

    def ordinary_absent_interval(self,target_clock,*,period_ref=None):
        """One native aggregate segment of a continuing acquired life.

        Explicit research resolution choice, not a visitor command, inferred
        actor choice, replacement for detailed life, or automatic cheapness
        criterion. Reuse the native dynamic routine registry, joint allocator,
        temporal boundaries and mixed-history owner. No semantic provider may
        be invoked in this operation; a due detailed occasion remains due.
        """
        from um_sorok_organism.continuity_clock import MAX_HORIZON,next_discontinuity
        from um_sorok_organism.routine_sources import acquired_routine_processes
        with self.lock():
            s=self.ready("LIVE")
            require(not self.present(),"LIFE_USE_PRESENT_OWNER")
            require(s["terminal"] is not None,"LIFE_MISSING_TERMINAL")
            w=self.rt.ledger.world(self.rt.world_id)[1];clock=w["clock"]
            # Do not bypass an already conserved mixed resolution by restarting
            # a cheap ordinary-only phase at the current clock.
            prior=s.get("absent_mixed_resolution")
            terminal=s["terminal"]["state"]
            origin=terminal["clock"];departure=None
            for e in w.get("neighbor_user_events",[]):
                if (e.get("operation")=="LEAVE" and e.get("status")=="PERFORMED"
                        and type(e.get("clock")) is int and origin<=e["clock"]<=clock):
                    origin=e["clock"];departure=e["event_ref"]
            require(not prior or (prior["terminal"],prior["departure"])!=
                    (terminal["state_hash"],departure),"LIFE_USE_CONSERVED_MIXED_RESOLUTION")
            require(type(target_clock) is int and 0<target_clock-clock<=MAX_HORIZON,
                    "LIFE_ORDINARY_INTERVAL_HORIZON")
            catalog=self.config["period_catalog"]
            require((period_ref is None and not catalog) or
                    (type(period_ref) is str and period_ref in catalog),
                    "LIFE_ORDINARY_EXPLICIT_PERIOD_SOURCE_REQUIRED")
            processes=detached(catalog[period_ref]) if period_ref is not None else []
            # A due birth/actor occasion belongs to the native detailed owner,
            # not to this model-free lane. Do not call a provider to decide.
            due=next_discontinuity(w,self.rt.ledger.actors(),target_clock-clock)
            if due and due["at"]==clock:
                return {"status":"AT_NATIVE_DISCONTINUITY","clock":clock,
                        "discontinuity":detached(due),"remote_calls":0,
                        "native_state_unchanged":True,"grade":GRADE}
            refs=[p["source_ref"] for p in acquired_routine_processes(w)
                  if w["routine_source_registry"][p["source_ref"]]["from_clock"]<=clock]
            require(bool(refs),"LIFE_NO_CURRENT_ACQUIRED_ROUTINE_SOURCE")
            # Source presence does NOT guarantee exercise. The actual allocator
            # can withhold for standing, revision, material, body, reciprocal
            # or time constraints. Do not replace those distinctions with a
            # script or preclassify a person as requiring no novelty.
            def work(_):
                class NoInference:
                    def proposal(self,*args,**kwargs):
                        raise RecursionRefusal("LIFE_ORDINARY_UNEXPECTED_SEMANTIC_TASK")
                old=self.rt.semantic;self.rt.semantic=NoInference()
                try:
                    actual=self.rt.continue_mixed_history(target_clock,
                        cadence_origin=clock,ordinary_span=target_clock-clock,
                        detail_beats=1,max_segments=1,period_processes=processes)
                finally:self.rt.semantic=old
                segments=actual["segments"]
                require(len(segments)==1 and
                        segments[0]["kind"]=="QUALIFIED_ORDINARY_INTERVAL" and
                        actual["ordinary_intervals"]==1 and
                        actual["independent_actor_beats"]==0 and
                        actual["conditional_births"]==0,
                        "LIFE_ORDINARY_UNEXPECTED_NATIVE_TRANSITION")
                event=self.rt.ledger.latest_event()
                require(event["kind"]=="COMPRESSED_ORDINARY_LIFE" and
                        event["id"]==segments[0]["receipt"] and
                        event["clock"]==actual["actual_modeled_clock"],
                        "LIFE_ORDINARY_NATIVE_RECEIPT_MISMATCH")
                ordinary=ordinary_realization(self.rt,segments[0])
                ordinary["remote_calls"]=0
                return {"status":"ORDINARY_SEGMENT_RETURNED","requested_clock":target_clock,
                        "ordinary_realization":ordinary,
                        "actual_clock":event["clock"],"native_receipt":event["id"],
                        "native_chain_hash":event["chain_hash"],
                        "source_refs":segments[0]["source_refs"],
                        "acquired_sources_at_start":refs,
                        "discontinuity":segments[0]["discontinuity"],
                        "native_continuation":actual,
                        "remote_calls":0,"not_individual_microevents_or_actor_self_report":True,
                        "not_matched_quality_or_lifetime_economics":True,"grade":GRADE}
            return self.execute(s,"ABSENT_ACQUIRED_ORDINARY_INTERVAL",work)

    def absent_mixed_segment(self,target_clock,*,ordinary_span,detail_beats,period_ref=None):
        """One native segment at an explicit, conserved absence resolution.

        The native cadence uses the actual modeled departure/terminal cut,
        so a cold reopen cannot reset the ordinary phase and erase detail.
        The operator binds resolution/source choice, not an actor's conduct.
        """
        with self.lock():
            return self._absent_mixed_segment_locked(target_clock,ordinary_span=ordinary_span,
                detail_beats=detail_beats,period_ref=period_ref)

    def _absent_mixed_segment_locked(self,target_clock,*,ordinary_span,detail_beats,period_ref):
        from um_sorok_organism.continuity_clock import MAX_HORIZON
        s=self.ready("LIVE")
        require(not self.present(),"LIFE_USE_PRESENT_OWNER")
        require(s["terminal"] is not None,"LIFE_MISSING_TERMINAL")
        w=self.rt.ledger.world(self.rt.world_id)[1];clock=w["clock"]
        terminal=s["terminal"]["state"]
        origin=terminal["clock"];departure=None
        for e in w.get("neighbor_user_events",[]):
            if (e.get("operation")=="LEAVE" and e.get("status")=="PERFORMED"
                    and type(e.get("clock")) is int and origin<=e["clock"]<=clock):
                origin=e["clock"];departure=e["event_ref"]
        require(type(target_clock) is int and clock<=target_clock<=clock+MAX_HORIZON,
                "LIFE_MIXED_TARGET")
        require(type(ordinary_span) is int and 1<=ordinary_span<=MAX_HORIZON and
                type(detail_beats) is int and 1<=detail_beats<=24,"LIFE_MIXED_RESOLUTION")
        catalog=self.config["period_catalog"]
        require((period_ref is None and not catalog) or
                (type(period_ref) is str and period_ref in catalog),
                "LIFE_ORDINARY_EXPLICIT_PERIOD_SOURCE_REQUIRED")
        resolution={"terminal":terminal["state_hash"],"departure":departure,
                    "origin":origin,"ordinary_span":ordinary_span,
                    "detail_beats":detail_beats,"period_ref":period_ref}
        prior=s.get("absent_mixed_resolution")
        if prior and (prior["terminal"],prior["departure"])==(resolution["terminal"],departure):
            require(prior==resolution,"LIFE_MIXED_RESOLUTION_CHANGED_WITHIN_ABSENCE")
        def work(state):
            with self.live() as session:
                out=session.continue_mixed_segment(target_clock,cadence_origin=origin,
                    ordinary_span=ordinary_span,detail_beats=detail_beats,
                    period_processes=detached(catalog[period_ref]) if period_ref is not None else [])
            # A native HOLD remains visible; no loop consumes unresolved
            # occasions. Resolution identity is recorded with this attempt.
            state["absent_mixed_resolution"]=resolution
            if out["segments"] and out["segments"][0]["kind"]=="QUALIFIED_ORDINARY_INTERVAL":
                require(not out["provider_attempted"],"LIFE_ORDINARY_UNEXPECTED_SEMANTIC_TASK")
                out["ordinary_realization"]=ordinary_realization(self.rt,out["segments"][0])
                out["ordinary_realization"]["remote_calls"]=0
            return {**out,"resolution":detached(resolution)}
        return self.execute(s,"ABSENT_MIXED_SEGMENT",work)

    def continue_absent_mixed_until(self,target_clock,*,ordinary_span,detail_beats,
                                    max_segments,period_ref=None):
        """Bounded continuing operation using the existing owner at each beat.

        Every segment retains its own existing reservation and native CAS.
        No caller retry, synthetic clock, new model allowance, or forced
        passage through an unresolved actual obligation. The entire compound
        operation is serialized with other cooperating operator operations.
        """
        require(type(max_segments) is int and 1<=max_segments<=240,
                "LIFE_MIXED_COMPOUND_SEGMENT_LIMIT")
        with self.lock():
            rows=[]
            for _ in range(max_segments):
                row=self._absent_mixed_segment_locked(target_clock,ordinary_span=ordinary_span,
                        detail_beats=detail_beats,period_ref=period_ref)
                rows.append(row)
                # A finite one-segment return is an ordinary custody boundary,
                # not a license to cross a genuine owner hold.
                if row["status"]=="MODELED_HISTORY_CUT_REACHED":break
                if row["hold_reason"]!="FINITE_SEGMENT_BUDGET" or not row["segments"]:break
            last=rows[-1]
            return {"status":last["status"],"hold_reason":last["hold_reason"],
                    "initial_modeled_clock":rows[0]["initial_modeled_clock"],
                    "target_modeled_clock":last["target_modeled_clock"],
                    "actual_modeled_clock":last["actual_modeled_clock"],
                    "segments":[q for r in rows for q in r["segments"]],
                    "provider_attempts":sum(r["provider_attempted"] for r in rows),
                    "ordinary_realizations":[r["ordinary_realization"] for r in rows
                                             if "ordinary_realization" in r],
                    "segment_results":rows,"resolution":last["resolution"],
                    "not_an_expenditure_grant_or_new_scheduler":True,"grade":GRADE}

    def resume_history(self):
        with self.lock():
            s=self.ready("LIVE")
            require(not self.present(),"LIFE_VISITOR_STILL_PRESENT")
            require(s["terminal"] is not None,"LIFE_MISSING_TERMINAL")
            link=link_actual_live_interval(self.rt,s["terminal"],self.epoch_path(s["epoch"])/"cycle.json")
            def work(state):
                state["epoch"]+=1;state["link"]=link;state["terminal"]=None
                with self.generation(state) as g:return g.bootstrap()
            return self.execute(s,"RESUMED_HISTORICAL_BOOTSTRAP",work,next_mode="HISTORY")

    def status(self):
        with self.lock():
            s=self.load();actual=self.native()
            return {"grade":GRADE,"mode":s["mode"],"epoch":s["epoch"],
                    "expected":s["expected"],"actual":actual,
                    "pending":s["pending"],"held":s["pending"] is not None or actual!=s["expected"]}

    def receipts(self):
        with self.lock():
            return [{"id":i,**json.loads(r)} for i,r in self.db.execute("SELECT id,body FROM attempts ORDER BY id")]

    def close(self):self.db.close()
