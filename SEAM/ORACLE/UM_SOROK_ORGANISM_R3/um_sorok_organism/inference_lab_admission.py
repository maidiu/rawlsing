"""Local exact owner-admission court for captured developmental workloads.

The existing development.admit function remains the only admission authority.
No world write, new actor state owner, remote witness disclosure, or claim that
acceptance establishes human psychological adequacy. Scratch results are not
committed life. The real continuing owner course supplies all baseline facts.
"""
from collections import Counter
from time import perf_counter_ns

from .types import canonical, copy, digest
from .development import admit, InvalidDevelopment
from .inference_lab import verify_workload, size, MAX_TAPE_BYTES, _local_read, _local_write

SCHEMA_V1="RAWLSING_LOCAL_ADMISSION_WITNESSES_V1"
SCHEMA="RAWLSING_LOCAL_ADMISSION_WITNESSES_V2"

# The runtime constructs these authorizations before the model call. Capture
# the actual owner-issued inputs, not a reconstruction from the model's output.
ISSUED_FIELDS={
    "issued_relation_revisions":"historically_possible_reconstitutive_relation_revisions",
    "issued_lived_affects":"historically_possible_lived_affects",
    "issued_course_affect_revisions":"historically_possible_course_affect_revisions",
    "issued_related_self":"historically_possible_related_self_reconstitutions",
    "issued_received_courses":"historically_possible_received_course_anticipations",
    "issued_affective_motifs":"historically_possible_affective_motifs",
    "issued_aggregate_practice_sources":"historically_possible_aggregate_practice_formations",
    "issued_ordinary_course_end_bases":"historically_possible_ordinary_course_ends",
    "issued_ordinary_course_takeups":"historically_possible_ordinary_course_takeups",
    "issued_co_regulation":"historically_possible_co_regulation",
    "issued_plural_care":"historically_possible_plural_care",
    "issued_reopened_care":"historically_possible_reopened_care",
    "issued_co_regulation_revision":"historically_possible_co_regulation_revision",
    "issued_exercised_coregulation_sources":"historically_exercised_coregulation_sources",
    "issued_vocal_livelihood_sources":"historically_possible_vocal_livelihood_sources",
    "issued_vocal_reproduction_sources":"historically_possible_vocal_reproduction_sources",
    "issued_material_cultural_interactivity":"historically_possible_interactivity_relations",
    "issued_material_cultural_reconstitutions":"historically_possible_material_cultural_reconstitutions",
}

def _issued_from_packet(packet):
    result={}
    for arg,key in ISSUED_FIELDS.items():
        rows=packet.get(key,[])
        if type(rows) is not list or any(type(row) is not dict for row in rows):
            raise ValueError("LAB_ADMISSION_ISSUER_SHAPE")
        if arg=='issued_material_cultural_interactivity':rows=[r for r in rows if r.get('course_relation_kind')=='MATERIAL_CULTURAL_USE_TIME']
        result[arg]=copy(rows)
    from .historical_formation import contextual_meaning_issuers
    result['issued_contextual_meanings']=contextual_meaning_issuers(packet)
    from .historical_routine_reorganization import statement_method_issuers
    result.update(statement_method_issuers(packet.get('historically_possible_regulatory_methods',[]),packet.get('historically_possible_routine_revisions',[]),packet.get('historically_exercised_regulatory_method_sources',[])))
    return result

def _recorded_issued(w,packet):
    expected=_issued_from_packet(packet)
    if "issued_psychological_evidence" not in w:
        # Historical V1 can be replayed only where there was no such evidence.
        if any(expected.values()):
            raise ValueError("LAB_ADMISSION_ISSUER_MISSING")
        return expected
    actual=copy(w["issued_psychological_evidence"])
    # Old V2 captures did not record this new issuer. Only empty absence
    # is compatible; a historical aggregate offer cannot be invented.
    if 'issued_aggregate_practice_sources' not in actual and not expected['issued_aggregate_practice_sources']:
        actual['issued_aggregate_practice_sources']=[]
    if 'issued_ordinary_course_end_bases' not in actual and not expected['issued_ordinary_course_end_bases']:
        actual['issued_ordinary_course_end_bases']=[]
    if 'issued_ordinary_course_takeups' not in actual and not expected['issued_ordinary_course_takeups']:
        actual['issued_ordinary_course_takeups']=[]
    if "issued_co_regulation" not in actual and not expected["issued_co_regulation"]:
        actual["issued_co_regulation"]=[]
    if "issued_plural_care" not in actual and not expected["issued_plural_care"]:
        actual["issued_plural_care"]=[]
    if "issued_reopened_care" not in actual and not expected["issued_reopened_care"]:
        actual["issued_reopened_care"]=[]
    if "issued_co_regulation_revision" not in actual and not expected["issued_co_regulation_revision"]:
        actual["issued_co_regulation_revision"]=[]
    if "issued_exercised_coregulation_sources" not in actual and not expected["issued_exercised_coregulation_sources"]:
        actual["issued_exercised_coregulation_sources"]=[]
    if "issued_vocal_livelihood_sources" not in actual and not expected["issued_vocal_livelihood_sources"]:
        actual["issued_vocal_livelihood_sources"]=[]
    if "issued_vocal_reproduction_sources" not in actual and not expected["issued_vocal_reproduction_sources"]:
        actual["issued_vocal_reproduction_sources"]=[]
    if "issued_material_cultural_interactivity" not in actual and not expected["issued_material_cultural_interactivity"]:
        actual["issued_material_cultural_interactivity"]=[]
    if "issued_material_cultural_reconstitutions" not in actual and not expected["issued_material_cultural_reconstitutions"]:
        actual["issued_material_cultural_reconstitutions"]=[]
    if "issued_course_affect_revisions" not in actual and not expected["issued_course_affect_revisions"]:
        actual["issued_course_affect_revisions"]=[]
    if "issued_related_self" not in actual and not expected["issued_related_self"]:
        actual["issued_related_self"]=[]
    if "issued_received_courses" not in actual and not expected["issued_received_courses"]:
        actual["issued_received_courses"]=[]
    if "issued_statement_methods" not in actual and not expected["issued_statement_methods"]:
        actual["issued_statement_methods"]=[]
    if "issued_statement_method_applications" not in actual and not expected["issued_statement_method_applications"]:
        actual["issued_statement_method_applications"]=[]
    if "issued_statement_method_uses" not in actual and not expected["issued_statement_method_uses"]:
        actual["issued_statement_method_uses"]=[]
    if 'issued_contextual_meanings' not in actual and not expected['issued_contextual_meanings']:
        actual['issued_contextual_meanings']=[]
    if actual!=expected:
        raise ValueError("LAB_ADMISSION_ISSUER_MISMATCH")
    return copy(expected)


def _candidates(proposal,issued_trial):
    if type(proposal) is not dict or type(proposal.get("candidates")) is not list:
        raise ValueError("LAB_INVALID_DEVELOPMENT_PROPOSAL")
    candidates=copy(proposal["candidates"])
    if issued_trial is not None:
        # Exact existing runtime assembly: actual trial recording is not
        # optional semantic narration. Duplicate/forged model records refuse.
        candidates.insert(0,{"kind":"RECORD_POSSIBLE_END_TRIAL","trial":copy(issued_trial)})
    return candidates


class AdmissionCapture:
    """Optional fixture-local observation of the actual runtime.admit call."""
    def __init__(self,capture,*,max_bytes=64*1024*1024):
        if type(max_bytes) is not int or not 1<=max_bytes<MAX_TAPE_BYTES:
            raise ValueError("LAB_ADMISSION_WITNESS_CAP")
        self.capture=capture;self.rows=[];self.seqs=set()
        self.max_bytes=max_bytes;self.bytes=0;self.failed=False

    def invoke(self,owner,actor,experience,event_ref,candidates,*,issued_trial=None,
               issued_relation_revisions=(),issued_lived_affects=(),issued_course_affect_revisions=(),issued_related_self=(),issued_received_courses=(),issued_affective_motifs=(),issued_aggregate_practice_sources=(),issued_ordinary_course_end_bases=(),issued_ordinary_course_takeups=(),issued_co_regulation=(),issued_plural_care=(),issued_reopened_care=(),issued_co_regulation_revision=(),issued_exercised_coregulation_sources=(),issued_vocal_livelihood_sources=(),issued_vocal_reproduction_sources=(),issued_material_cultural_interactivity=(),issued_material_cultural_reconstitutions=(),issued_statement_methods=(),issued_statement_method_applications=(),issued_statement_method_uses=(),issued_contextual_meanings=()):
        if self.failed:raise ValueError("LAB_ADMISSION_CAPTURE_INCOMPLETE")
        if not self.capture.rows:raise ValueError("LAB_ADMISSION_WITHOUT_SEMANTIC_CALL")
        r=self.capture.rows[-1];p=r["packet"]
        if (r["task"]!="development" or r["seq"] in self.seqs
                or p.get("actor",{}).get("id")!=actor.get("id")
                or p.get("experience")!=experience
                or p.get("historical_psychodynamic_context",{}).get("objective_event_ref")!=event_ref
                or _candidates(r["proposal"],issued_trial)!=candidates):
            self.failed=True
            raise ValueError("LAB_ADMISSION_SOURCE_MISMATCH")
        actual={"issued_relation_revisions":issued_relation_revisions,
                "issued_lived_affects":issued_lived_affects,
                "issued_course_affect_revisions":issued_course_affect_revisions,
                "issued_related_self":issued_related_self,
                "issued_received_courses":issued_received_courses,
                "issued_affective_motifs":issued_affective_motifs,
                "issued_aggregate_practice_sources":issued_aggregate_practice_sources,
                "issued_ordinary_course_end_bases":issued_ordinary_course_end_bases,
                "issued_ordinary_course_takeups":issued_ordinary_course_takeups,
                "issued_co_regulation":issued_co_regulation,
                "issued_plural_care":issued_plural_care,
                "issued_reopened_care":issued_reopened_care,
                "issued_co_regulation_revision":issued_co_regulation_revision,
                "issued_exercised_coregulation_sources":issued_exercised_coregulation_sources,
                "issued_vocal_livelihood_sources":issued_vocal_livelihood_sources,
                "issued_vocal_reproduction_sources":issued_vocal_reproduction_sources,
                "issued_material_cultural_interactivity":issued_material_cultural_interactivity,
                "issued_material_cultural_reconstitutions":issued_material_cultural_reconstitutions,
                "issued_statement_methods":issued_statement_methods,
                "issued_statement_method_applications":issued_statement_method_applications,
                "issued_statement_method_uses":issued_statement_method_uses,
                "issued_contextual_meanings":issued_contextual_meanings}
        try:
            if any(type(rows) not in (list,tuple) for rows in actual.values()):
                raise ValueError("LAB_ADMISSION_ISSUER_SHAPE")
            actual={key:copy(list(rows)) for key,rows in actual.items()}
            if actual!=_issued_from_packet(p):
                raise ValueError("LAB_ADMISSION_ISSUER_MISMATCH")
        except Exception:
            self.failed=True
            raise
        rec={"seq":r["seq"],"actor_before":copy(actor),"event_ref":event_ref,
             "issued_psychological_evidence":actual,
             "experience_digest":digest(experience),"issued_trial":copy(issued_trial),
             "packet_digest":r["packet_digest"]}
        if self.bytes+size(rec)>self.max_bytes:
            self.failed=True
            raise ValueError("LAB_ADMISSION_WITNESS_CAP")
        start=perf_counter_ns()
        try:
            effects=owner(actor,experience,event_ref,candidates,issued_trial=issued_trial,**copy(actual))
            rec["owner_elapsed_ns"]=perf_counter_ns()-start
            rec["actor_after_digest"]=digest(actor);rec["effects"]=copy(effects)
            n=size(rec)+1
            if self.bytes+n>self.max_bytes:raise ValueError("LAB_ADMISSION_WITNESS_CAP")
        except Exception:
            self.failed=True
            raise
        self.seqs.add(r["seq"]);self.rows.append(rec);self.bytes+=n
        return effects

    def document(self,workload,state):
        p=verify_workload(workload)
        if self.failed or p["owner_state_sha256"]!=digest(state):
            raise ValueError("LAB_ADMISSION_CAPTURE_INCOMPLETE")
        expected={r["seq"] for r in p["rows"] if r["task"]=="development"}
        if self.seqs!=expected:raise ValueError("LAB_ADMISSION_WITNESS_COVERAGE")
        events={}
        for row in state["events"]:
            env=row["envelope"]
            if env["kind"]=="ACTOR_LIFE_TRANSITION":
                event=env["payload"]["objective_ref"]
                if event in events:raise ValueError("LAB_DUPLICATE_COMMITTED_EVENT")
                events[event]=row
        rows=copy(self.rows)
        for w in rows:
            e=events[w["event_ref"]];env=e["envelope"];aid=w["actor_before"]["id"]
            # Runtime adds the successful registration's exact own routine ref
            # after native admit. Keep native effects unchanged for scratch replay.
            # No arbitrary fields or source aliases are accepted.
            committed_effects=[{**x,'source_ref':x['routine_ref']}
                if x.get('kind') in ('ACQUIRE_RECURRENT_ROUTINE','REVISE_RECURRENT_ROUTINE')
                else x for x in w['effects']]
            if (env["payload"]["developmental_effects"][aid]!=committed_effects
                    or env["actor_digests"][aid]!=w["actor_after_digest"]
                    or digest(env["payload"]["private_actor_experience_receipts"][aid])!=w["experience_digest"]):
                raise ValueError("LAB_ADMISSION_COMMITTED_STATE_MISMATCH")
            w["committed_event_id"]=e["id"]
        payload={"schema":SCHEMA,"workload_sha256":workload["sha256"],
                 "source_head":p["source_head"],"owner_state_sha256":p["owner_state_sha256"],
                 "rows":rows}
        return {"payload":payload,"sha256":digest(payload)}


def verify_admissions(workload,document):
    p=verify_workload(workload)
    if type(document) is not dict or set(document)!={"payload","sha256"}:
        raise ValueError("LAB_ADMISSION_ENVELOPE")
    a=document["payload"]
    if (type(a) is not dict or set(a)!={"schema","workload_sha256","source_head",
                                      "owner_state_sha256","rows"}
            or a["schema"] not in (SCHEMA_V1,SCHEMA) or a["workload_sha256"]!=workload["sha256"]
            or a["source_head"]!=p["source_head"] or a["owner_state_sha256"]!=p["owner_state_sha256"]
            or digest(a)!=document["sha256"] or size(document)>MAX_TAPE_BYTES):
        raise ValueError("LAB_ADMISSION_INTEGRITY")
    expected={r["seq"] for r in p["rows"] if r["task"]=="development"}
    if type(a["rows"]) is not list:raise ValueError("LAB_ADMISSION_ROWS")
    found={}
    fields={"seq","actor_before","event_ref","experience_digest",
            "issued_trial","packet_digest","owner_elapsed_ns","actor_after_digest","effects",
            "committed_event_id"}
    if a["schema"]==SCHEMA:
        fields.add("issued_psychological_evidence")
    for w in a["rows"]:
        if (type(w) is not dict or set(w)!=fields or type(w["seq"]) is not int
                or w["seq"] not in expected or w["seq"] in found):
            raise ValueError("LAB_ADMISSION_WITNESS_COVERAGE")
        r=p["rows"][w["seq"]];packet=r["packet"]
        if (w["packet_digest"]!=r["packet_digest"]
                or w["actor_before"]["id"]!=packet["actor"]["id"]
                or w["event_ref"]!=packet["historical_psychodynamic_context"]["objective_event_ref"]
                or w["experience_digest"]!=digest(packet["experience"])):
            raise ValueError("LAB_ADMISSION_SOURCE_MISMATCH")
        # Reexecute the actual baseline through the original owner, no final
        # actor state used as input. A hash alone is not the reconstruction.
        actor=copy(w["actor_before"])
        effects=admit(actor,copy(packet["experience"]),w["event_ref"],
                      _candidates(r["proposal"],w["issued_trial"]),
                      issued_trial=copy(w["issued_trial"]),**_recorded_issued(w,packet))
        if effects!=w["effects"] or digest(actor)!=w["actor_after_digest"]:
            raise ValueError("LAB_ADMISSION_BASELINE_MISMATCH")
        found[w["seq"]]=copy(w)
    if set(found)!=expected:raise ValueError("LAB_ADMISSION_WITNESS_COVERAGE")
    return found


def evaluate_admissions(workload,document,comparison):
    """Evaluate returned development proposals only; do not rank or mutate life."""
    rows=verify_admissions(workload,document)
    if (comparison.get("workload_sha256")!=workload["sha256"]
            or comparison.get("source_head")!=workload["payload"]["source_head"]):
        raise ValueError("LAB_COMPARISON_SOURCE_MISMATCH")
    results=[];totals={}
    for item in comparison["observations"]:
        if item["task"]!="development":continue
        w=rows.get(item["seq"])
        if w is None or item["packet_digest"]!=w["packet_digest"]:
            raise ValueError("LAB_COMPARISON_PACKET_MISMATCH")
        if digest(item["proposal"])!=item["proposal_digest"]:
            raise ValueError("LAB_COMPARISON_PROPOSAL_MISMATCH")
        r=workload["payload"]["rows"][w["seq"]]
        actor=copy(w["actor_before"]);initial=digest(actor)
        start=perf_counter_ns();effects=None;err=None
        if item["outcome"]!="PROPOSAL_RETURNED":
            outcome="NO_PROPOSAL_TO_ADMIT"
        else:
            try:
                effects=admit(actor,copy(r["packet"]["experience"]),w["event_ref"],
                              _candidates(item["proposal"],w["issued_trial"]),
                              issued_trial=copy(w["issued_trial"]),**_recorded_issued(w,r["packet"]))
                outcome="OWNER_ACCEPTED_SCRATCH"
            except InvalidDevelopment:
                outcome="OWNER_REFUSED_SCRATCH"
            except Exception:
                outcome="OWNER_EVALUATION_ERROR"
        post=digest(actor)
        row={"seq":w["seq"],"arm":item["arm"],"outcome":outcome,
             "packet_digest":w["packet_digest"],"elapsed_ns":perf_counter_ns()-start,
             "effects":effects,"actor_after_digest":post,
             "actor_changed":initial!=post,
             "matches_recorded_admission":outcome=="OWNER_ACCEPTED_SCRATCH"
                  and post==w["actor_after_digest"] and effects==w["effects"],
             "refusal_mutated_scratch":outcome=="OWNER_REFUSED_SCRATCH" and post!=initial}
        results.append(row);totals.setdefault(item["arm"],Counter())[outcome]+=1
    return {"schema":"RAWLSING_SCRATCH_ADMISSION_COMPARISON_V1",
            "scope":"LOCAL_OWNER_ADMISSION_NOT_LIFE_CONTINUATION_OR_SCIENCE",
            "workload_sha256":workload["sha256"],"witness_sha256":document["sha256"],
            "observations":results,"totals":{k:dict(v) for k,v in totals.items()}}
