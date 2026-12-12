"""Explicit local laboratory for existing semantic operations, not a psyche.

Private, sourcefree research only. A digest proves integrity against accidental
change, not provenance, authorization, or model adequacy. No network by default.
"""
from collections import Counter, deque
from pathlib import Path
from time import perf_counter_ns
from threading import Lock
from uuid import uuid4
import json
import os
import re

from .types import canonical, copy, digest
from .live_psychological_llm import ExplicitJSONLLMProvider

SCHEMA="RAWLSING_SOURCEFREE_INFERENCE_WORKLOAD_V1"
GRADE="SOURCEFREE_FIXTURE_ONLY_NOT_EMPIRICAL"
TASKS=frozenset(("actor_attempt","development","expression","adult_constructor",
                 "blind_adult_interview","family_pathway_selection"))
CHECKPOINT_TASK="developmental_checkpoint"
LIVE_TURN_TASK="live_conditional_turn"
CAPTURE_TASKS=TASKS|{CHECKPOINT_TASK,LIVE_TURN_TASK}


def _packet_limit(task):
    return 1024*1024 if task==CHECKPOINT_TASK else 512*1024 if task==LIVE_TURN_TASK else MAX_PACKET_BYTES


def _call_task(provider,task,packet):
    if task in (CHECKPOINT_TASK,LIVE_TURN_TASK) and callable(getattr(provider,"call",None)):
        return provider.call(packet)
    return provider.propose(task,packet)
MAX_PACKET_BYTES=128000
MAX_PROPOSAL_BYTES=256000
MAX_TAPE_BYTES=128*1024*1024


def size(value):
    return len(canonical(value).encode("utf-8"))


def _integer(v,lo,hi):
    if type(v) is not int or not lo<=v<=hi:
        raise ValueError("LAB_INVALID_INTEGER_LIMIT")
    return v


def _head(value):
    if type(value) is not str or not re.fullmatch("[0-9a-f]{40}",value):
        raise ValueError("LAB_EXACT_SOURCE_HEAD_REQUIRED")
    return value


def _local_write(path,value):
    """Exclusive private file, no overwrite or symlink-follow at destination."""
    raw=canonical(value).encode("utf-8")
    if len(raw)>MAX_TAPE_BYTES:raise ValueError("LAB_FILE_LIMIT")
    fd=os.open(Path(path),os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,"wb") as out:
        out.write(raw);out.flush();os.fsync(out.fileno())


def _local_read(path):
    with open(path,"rb") as src:
        raw=src.read(MAX_TAPE_BYTES+1)
    if len(raw)>MAX_TAPE_BYTES:raise ValueError("LAB_FILE_LIMIT")
    result=json.loads(raw.decode("utf-8"))
    if canonical(result).encode("utf-8")!=raw:
        raise ValueError("LAB_NONCANONICAL_FILE")
    return result


class WorkloadCapture:
    """Explicit sourcefree local capture; no production logging or runtime change.

    The caller MUST own the fictional test fixture and verify source rights.
    Neither grade nor a hash is an authentication of source rights.
    """
    def __init__(self,*,source_head,fixture,sourcefree_fixture_attested=False,
                 max_rows=10000,max_bytes=64*1024*1024):
        if sourcefree_fixture_attested is not True:
            raise ValueError("LAB_SOURCEFREE_ATTESTATION_REQUIRED")
        if type(fixture) is not str or not re.fullmatch("[A-Za-z0-9_.-]{1,100}",fixture):
            raise ValueError("LAB_FIXTURE_ID_INVALID")
        self.meta={"schema":SCHEMA,"grade":GRADE,"source_head":_head(source_head),
                   "fixture":fixture}
        self.max_rows=_integer(max_rows,1,100000)
        self.max_bytes=_integer(max_bytes,1,MAX_TAPE_BYTES-65536)
        self.rows=[];self.bytes=0;self.failed=False

    def invoke(self,provider,task,packet):
        if self.failed:raise RuntimeError("LAB_CAPTURE_INCOMPLETE")
        if task not in CAPTURE_TASKS or type(packet) is not dict:
            raise ValueError("LAB_INVALID_PACKET")
        frozen=copy(packet);n=size(frozen)
        if (n>_packet_limit(task) or len(self.rows)>=self.max_rows
                or self.bytes+n>self.max_bytes):
            self.failed=True
            raise ValueError("LAB_CAPTURE_CAP")
        # Snapshot before semantic work: a callback cannot rewrite its input.
        start=perf_counter_ns()
        try:
            answer=_call_task(provider,task,copy(frozen))
            if type(answer) is not dict or size(answer)>MAX_PROPOSAL_BYTES:
                raise ValueError("LAB_INVALID_PROPOSAL")
            if answer.get("task") not in (None,task):
                raise ValueError("LAB_TASK_MISMATCH")
            row={"seq":len(self.rows),"task":task,"packet":frozen,
                 "packet_digest":digest(frozen),"proposal":copy(answer),
                 "proposal_digest":digest(answer),
                 "elapsed_ns":perf_counter_ns()-start}
            row_bytes=size(row)+1
            if self.bytes+row_bytes>self.max_bytes:
                raise ValueError("LAB_CAPTURE_CAP")
        except Exception:
            self.failed=True
            raise
        self.rows.append(row);self.bytes+=row_bytes
        return copy(answer)

    def document(self,*,owner_state_sha256=None):
        if self.failed or not self.rows:raise ValueError("LAB_CAPTURE_INCOMPLETE")
        if owner_state_sha256 is not None and (type(owner_state_sha256) is not str
                or not re.fullmatch("[0-9a-f]{64}",owner_state_sha256)):
            raise ValueError("LAB_OWNER_STATE_DIGEST_INVALID")
        payload={**self.meta,"rows":copy(self.rows),"owner_state_sha256":owner_state_sha256}
        return {"payload":payload,"sha256":digest(payload)}

    def save(self,path):
        _local_write(path,self.document())


class CaptureProvider:
    """Preserve the installed provider's grade and original operation."""
    def __init__(self,provider,capture):
        self.provider=provider;self.capture=capture
        self.grade=getattr(provider,"grade","UNSPECIFIED_SEMANTIC_ADAPTER_NO_PROVEN_GRADE")

    def propose(self,task,packet):
        return self.capture.invoke(self.provider,task,packet)


def verify_workload(doc,*,source_head=None):
    if type(doc) is not dict or set(doc)!={"payload","sha256"}:
        raise ValueError("LAB_WORKLOAD_ENVELOPE")
    p=doc["payload"]
    if type(p) is not dict or set(p)!={"schema","grade","source_head","fixture","rows","owner_state_sha256"}:
        raise ValueError("LAB_WORKLOAD_SHAPE")
    if (p["schema"]!=SCHEMA or p["grade"]!=GRADE or digest(p)!=doc["sha256"]
            or size(doc)>MAX_TAPE_BYTES):
        raise ValueError("LAB_WORKLOAD_INTEGRITY")
    _head(p["source_head"])
    state_sha=p["owner_state_sha256"]
    if state_sha is not None and (type(state_sha) is not str or not re.fullmatch("[0-9a-f]{64}",state_sha)):
        raise ValueError("LAB_OWNER_STATE_DIGEST_INVALID")
    if source_head is not None and p["source_head"]!=_head(source_head):
        raise ValueError("LAB_SOURCE_HEAD_MISMATCH")
    if type(p["fixture"]) is not str or not re.fullmatch("[A-Za-z0-9_.-]{1,100}",p["fixture"]):
        raise ValueError("LAB_FIXTURE_ID_INVALID")
    rows=p["rows"]
    if type(rows) is not list or not 1<=len(rows)<=100000:
        raise ValueError("LAB_WORKLOAD_ROWS")
    for i,row in enumerate(rows):
        if (type(row) is not dict or set(row)!={"seq","task","packet","packet_digest",
                    "proposal","proposal_digest","elapsed_ns"} or type(row["seq"]) is not int
                or row["seq"]!=i or row["task"] not in CAPTURE_TASKS
                or type(row["packet"]) is not dict or type(row["proposal"]) is not dict
                or row["proposal"].get("task") not in (None,row["task"])
                or digest(row["packet"])!=row["packet_digest"]
                or digest(row["proposal"])!=row["proposal_digest"]
                or size(row["packet"])>_packet_limit(row["task"])
                or size(row["proposal"])>MAX_PROPOSAL_BYTES):
            raise ValueError("LAB_WORKLOAD_ROW_INTEGRITY")
        _integer(row["elapsed_ns"],0,10**20)
    return copy(p)


def load_workload(path,*,source_head=None):
    doc=_local_read(path)
    verify_workload(doc,source_head=source_head)
    return doc


class ExactTapeProvider:
    """Exact callback replay for actual owner continuation, NOT a history-only LLM.

    No output is reused if the current packet or operation differs. The replay
    has zero authority to adapt an old proposal to a new actor or occurrence.
    """
    def __init__(self,document,*,source_head,original_grade):
        self.rows=verify_workload(document,source_head=source_head)["rows"]
        self.index=0
        # Exact reproduction of the recorded provider's externally supplied
        # grade for hermetic state comparison; never claim a live model ran.
        self.grade=original_grade

    def propose(self,task,packet):
        if self.index>=len(self.rows):raise ValueError("LAB_TAPE_EXHAUSTED")
        row=self.rows[self.index]
        if task!=row["task"] or digest(packet)!=row["packet_digest"]:
            raise ValueError("LAB_TAPE_CONTEXT_MISMATCH")
        self.index+=1
        return copy(row["proposal"])

    def finish(self):
        if self.index!=len(self.rows):raise ValueError("LAB_TAPE_UNUSED_ROWS")


def selected_rows(document,*,per_task=1,tasks=None):
    """Deterministic first-N per task, independent of semantic answers."""
    _integer(per_task,1,10000)
    p=verify_workload(document)
    want=TASKS if tasks is None else frozenset(tasks)
    if not want or not want<=CAPTURE_TASKS:raise ValueError("LAB_TASK_SELECTION")
    counts=Counter();out=[]
    for row in p["rows"]:
        t=row["task"]
        if t in want and counts[t]<per_task:
            counts[t]+=1;out.append(row)
    if not out:raise ValueError("LAB_EMPTY_SELECTION")
    return out


def compare_frozen(document,arms,*,per_task=1,tasks=None,sequence_ids=None,
                   rotate_arms=False,on_observation=None,include_wire_attribution=False):
    """Matched frozen proposal workloads, not owner admission or life equivalence.

    No choice of winner, auto escalation, retry, or psychological rating.
    A provider exception remains an observed failure. A budget stop retains
    all completed observations and prevents any subsequent provider call.
    """
    if sequence_ids is None:
        rows=selected_rows(document,per_task=per_task,tasks=tasks)
    else:
        all_rows=verify_workload(document)["rows"]
        if (type(sequence_ids) is not list or not sequence_ids
                or any(type(i) is not int or not 0<=i<len(all_rows) for i in sequence_ids)
                or len(set(sequence_ids))!=len(sequence_ids)):
            raise ValueError("LAB_SEQUENCE_SELECTION")
        rows=[all_rows[i] for i in sequence_ids]
    if type(include_wire_attribution) is not bool:raise ValueError("LAB_WIRE_ATTRIBUTION_FLAG")
    if type(rotate_arms) is not bool or (on_observation is not None and not callable(on_observation)):
        raise ValueError("LAB_COMPARISON_OPTIONS")
    if type(arms) is not dict or not arms:raise ValueError("LAB_ARMS_REQUIRED")
    for name in arms:
        if type(name) is not str or not re.fullmatch("[A-Za-z0-9_.-]{1,80}",name):
            raise ValueError("LAB_ARM_ID_INVALID")
    observations=[];stopped=False
    order=list(arms)
    for i,row in enumerate(rows):
        if stopped:break
        shift=i%len(order) if rotate_arms else 0
        for name in order[shift:]+order[:shift]:
            provider=arms[name]
            prior=provider.usage_snapshot()["total"] if hasattr(provider,"usage_snapshot") else None
            start=perf_counter_ns()
            try:
                proposal=_call_task(provider,row["task"],copy(row["packet"]))
                if type(proposal) is not dict or size(proposal)>MAX_PROPOSAL_BYTES:
                    raise ValueError("LAB_INVALID_PROPOSAL")
                outcome="PROPOSAL_RETURNED"
            except BudgetStop:
                proposal=None;outcome="BUDGET_STOP";stopped=True
            except Exception:
                proposal=None;outcome="REJECTED_OR_FAILED"
            metric=None
            if prior is not None:
                snap=provider.usage_snapshot()
                if snap["total"]==prior+1 and snap["receipts"]:
                    metric=snap["receipts"][-1]
                else:raise ValueError("LAB_PROVIDER_RECEIPT_MISSING")
            observations.append({"arm":name,"seq":row["seq"],"task":row["task"],
                  "packet_digest":row["packet_digest"],"outcome":outcome,
                  "proposal":copy(proposal),"proposal_digest":digest(proposal),
                  "equals_recorded_proposal":proposal==row["proposal"],
                  "elapsed_ns":perf_counter_ns()-start,"metric":metric})
            if on_observation is not None:on_observation(copy(observations[-1]))
            if stopped:break
    return {"schema":"RAWLSING_FROZEN_PROPOSAL_COMPARISON_V1",
            "planned_observations":len(rows)*len(arms),
            "status":"STOPPED_BUDGET_OR_UNKNOWN_SPEND" if stopped else "COMPLETED",
            "workload_sha256":document["sha256"],
            "source_head":document["payload"]["source_head"],
            "scope":"PROPOSAL_ONLY_NOT_ADMITTED_DEVELOPMENT",
            "observations":observations,"totals":summarize(observations),
            **({"wire_attribution":_wire_comparison_totals(observations)} if include_wire_attribution else {})}

def _wire_comparison_totals(observations):
    from .wire_economy import summarize_wire_receipts
    arms={}
    for row in observations:
        arms.setdefault(row["arm"],[]).append(row.get("metric") or {"task":row["task"]})
    return {name:summarize_wire_receipts(rows) for name,rows in arms.items()}


def summarize(observations):
    """Retain missing usage as missing, never manufacture free calls."""
    groups={}
    for row in observations:
        key=row["arm"]+"/"+row["task"]
        t=groups.setdefault(key,{"calls":0,"proposal_returned":0,"attempts":0,
            "request_bytes":0,"elapsed_ns":0,"input_tokens":0,"output_tokens":0,
            "unknown_usage_calls":0,"unknown_request_bytes_calls":0})
        t["calls"]+=1;t["proposal_returned"]+=row["outcome"]=="PROPOSAL_RETURNED"
        t["elapsed_ns"]+=row["elapsed_ns"]
        m=row.get("metric") or {};t["attempts"]+=m.get("attempts",0)
        if type(m.get("request_bytes")) is int:t["request_bytes"]+=m["request_bytes"]
        else:t["unknown_request_bytes_calls"]+=1
        u=m.get("usage") or {}
        if type(u.get("input_tokens")) is int and type(u.get("output_tokens")) is int:
            t["input_tokens"]+=u["input_tokens"];t["output_tokens"]+=u["output_tokens"]
        else:t["unknown_usage_calls"]+=1
    for t in groups.values():
        if t["unknown_usage_calls"]:
            t["known_input_tokens"]=t.pop("input_tokens")
            t["known_output_tokens"]=t.pop("output_tokens")
            t["input_tokens"]=None;t["output_tokens"]=None
    return groups


class BudgetStop(RuntimeError):
    pass


def assess_compiled_context(request,*,model,endpoint,context_tokens,input_ceiling,output_limit,
                            per_request_wire_limit,completion_limit_field,evidence):
    """Exact final-wire context preflight, not tokenization or cost proof.

    Evidence comes from the caller's qualified model tokenizer/counting
    mechanism; this code authenticates binding, not its external truth.
    No byte-to-token guess, silent fallback or additional provider call.
    """
    if (type(request) is not dict or request.get("model")!=model
            or type(model) is not str or not model or type(endpoint) is not str or not endpoint
            or completion_limit_field not in ("max_tokens","max_completion_tokens")
            or request.get(completion_limit_field)!=output_limit):
        raise BudgetStop("LAB_CONTEXT_PROVIDER_BINDING")
    for x in (context_tokens,input_ceiling,output_limit,per_request_wire_limit):
        if type(x) is not int or x<=0:raise ValueError("LAB_CONTEXT_LIMIT")
    if size(request)>per_request_wire_limit:raise BudgetStop("LAB_CONTEXT_WIRE_LIMIT")
    if (type(evidence) is not dict or set(evidence)!={"model","endpoint_sha256","request_sha256",
            "input_tokens","grade","count_source"} or evidence["model"]!=model
            or evidence["endpoint_sha256"]!=digest(endpoint) or evidence["request_sha256"]!=digest(request)
            or evidence["grade"] not in ("EXACT_MODEL_INPUT_TOKENS","CONSERVATIVE_MODEL_INPUT_TOKEN_UPPER_BOUND")
            or type(evidence["count_source"]) is not str or not evidence["count_source"]
            or type(evidence["input_tokens"]) is not int or evidence["input_tokens"]<0):
        raise BudgetStop("LAB_CONTEXT_COUNT_UNQUALIFIED")
    n=evidence["input_tokens"]
    if n>input_ceiling:raise BudgetStop("LAB_CONTEXT_INPUT_CEILING")
    if n+output_limit>context_tokens:raise BudgetStop("LAB_CONTEXT_WINDOW")
    return {"grade":"DECLARED_MODEL_CONTEXT_PREFLIGHT_NOT_BILLING_GUARANTEE",
            "request_sha256":digest(request),"model":model,"wire_bytes":size(request),
            "count_grade":evidence["grade"],"input_tokens":n,"output_reservation_tokens":output_limit,
            "context_tokens":context_tokens,"input_ceiling":input_ceiling,
            "context_remaining_after_reservation":context_tokens-n-output_limit}


class LiveBudget:
    """Single-process, single-use spend authorization with durable reservations.

    Currency in integer nanodollars; declared conservative ceiling/rate, not
    billing truth. Provider tokenization, hidden fees, price or cap violations
    can invalidate monetary assumptions. Never claim a guaranteed bill cap.
    No retry; failed/unknown transport consumes its reservation and stops.
    """
    def __init__(self,*,journal,max_calls,max_wire_bytes,input_token_ceiling,
                 completion_token_limit,input_nanos_per_token,output_nanos_per_token,
                 max_budget_nanos,sourcefree_live_authorized=False,profiles=None):
        if sourcefree_live_authorized is not True:
            raise ValueError("LAB_LIVE_AUTHORIZATION_REQUIRED")
        self.max_calls=_integer(max_calls,1,100000)
        self.max_wire_bytes=_integer(max_wire_bytes,1,10**12)
        self.input_ceiling=_integer(input_token_ceiling,1,10**7)
        self.output_limit=_integer(completion_token_limit,1,131072)
        self.input_rate=_integer(input_nanos_per_token,1,10**9)
        self.output_rate=_integer(output_nanos_per_token,1,10**9)
        self.max_budget=_integer(max_budget_nanos,1,10**15)
        self.reserve=self.input_ceiling*self.input_rate+self.output_limit*self.output_rate
        if self.reserve>self.max_budget:raise ValueError("LAB_BUDGET_BELOW_ONE_RESERVATION")
        self._profiles={}
        if profiles is not None:
            if type(profiles) is not dict or not profiles or len(profiles)>32:
                raise ValueError("LAB_PROFILE_TABLE")
            for name,p in profiles.items():
                if (type(name) is not str or not re.fullmatch("[A-Za-z0-9_.-]{1,64}",name)
                        or name=="legacy" or type(p) is not dict or set(p)!={"model","endpoint",
                            "input_token_ceiling","completion_token_limit","input_nanos_per_token",
                            "output_nanos_per_token"} or type(p["model"]) is not str or not p["model"]
                        or type(p["endpoint"]) is not str or not p["endpoint"]):
                    raise ValueError("LAB_PROFILE_INVALID")
                a=_integer(p["input_token_ceiling"],1,10**7)
                b=_integer(p["completion_token_limit"],1,131072)
                c=_integer(p["input_nanos_per_token"],1,10**9)
                e=_integer(p["output_nanos_per_token"],1,10**9)
                if a*c+b*e>self.max_budget:raise ValueError("LAB_PROFILE_RESERVATION_TOO_LARGE")
                self._profiles[name]={"model":p["model"],"endpoint":p["endpoint"],
                    "input_ceiling":a,"output_limit":b,"input_rate":c,"output_rate":e,
                    "reserve":a*c+b*e}
        self.pending_profile=None
        self.identity=uuid4().hex
        self.calls=0;self.wire_bytes=0;self.reserved=0;self.estimated_reported=0
        self.stopped=False;self.pending=False
        # One shared allowance across historical and live providers in this process.
        # Reject overlap rather than racing or borrowing another call's reservation.
        self.dispatch_lock=Lock()
        self.path=Path(journal)
        _local_write(self.path,{"schema":"RAWLSING_LIVE_BUDGET_V1","budget_identity":self.identity,
             "max_calls":self.max_calls,"max_wire_bytes":self.max_wire_bytes,
             "reserve_per_call_nanos":self.reserve,"max_budget_nanos":self.max_budget,
             "input_token_ceiling":self.input_ceiling,"completion_token_limit":self.output_limit,
             "input_nanos_per_token":self.input_rate,"output_nanos_per_token":self.output_rate,
             "billing_guarantee":False,**({"profiles":{k:{x:y for x,y in v.items() if x!="endpoint"}
                for k,v in self._profiles.items()}} if self._profiles else {})})
        # Journal is append-only in this single-process lab; no resume.
        self.log=Path(str(self.path)+".jsonl")
        fd=os.open(self.log,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        os.close(fd)

    def _append(self,row):
        with open(self.log,"ab") as f:
            f.write(canonical(row).encode("utf-8")+b"\n");f.flush();os.fsync(f.fileno())

    def profile(self,name):
        if name is None:
            # A heterogeneous allowance cannot silently fall back to legacy rates.
            if self._profiles:raise ValueError("LAB_NAMED_PROFILE_REQUIRED")
            return {"input_ceiling":self.input_ceiling,"output_limit":self.output_limit,
                    "input_rate":self.input_rate,"output_rate":self.output_rate,"reserve":self.reserve}
        if name not in self._profiles:raise ValueError("LAB_UNKNOWN_PROFILE")
        return copy(self._profiles[name])

    def begin(self,request,*,profile=None):
        p=self.profile(profile)
        if profile is not None and request.get("model")!=p["model"]:
            raise BudgetStop("LAB_PROFILE_MODEL_MISMATCH")
        if self.stopped or self.pending:raise BudgetStop("LAB_LIVE_STOPPED")
        n=size(request)
        if (self.calls>=self.max_calls or self.wire_bytes+n>self.max_wire_bytes
                or self.reserved+p["reserve"]>self.max_budget):
            self.stopped=True
            raise BudgetStop("LAB_LIVE_BUDGET_EXHAUSTED")
        self.calls+=1;self.wire_bytes+=n;self.reserved+=p["reserve"];self.pending=True
        self.pending_profile=profile
        self._append({"event":"RESERVED_BEFORE_SEND","attempt":self.calls,
                      "wire_bytes":n,"request_sha256":digest(request),"reserved_nanos":p["reserve"],
                      "budget_profile":profile,
                      "cumulative_reserved_nanos":self.reserved})

    def settle(self,usage):
        if not self.pending:raise BudgetStop("LAB_NO_PENDING_RESERVATION")
        p=self.profile(self.pending_profile)
        a=usage.get("input_tokens");b=usage.get("output_tokens")
        if (type(a) is not int or type(b) is not int or a<0 or b<0
                or a>p["input_ceiling"] or b>p["output_limit"]):
            self._append({"event":"USAGE_REJECTED","attempt":self.calls,"budget_profile":self.pending_profile,
                          "input_tokens":a if type(a) is int and a>=0 else None,
                          "output_tokens":b if type(b) is int and b>=0 else None})
            self.fail()
            raise BudgetStop("LAB_USAGE_UNKNOWN_OR_ABOVE_DECLARED_CEILING")
        self.pending=False
        profile=self.pending_profile;self.pending_profile=None
        estimated=a*p["input_rate"]+b*p["output_rate"]
        self.estimated_reported+=estimated
        self._append({"event":"USAGE_REPORTED","attempt":self.calls,"budget_profile":profile,"input_tokens":a,
                      "output_tokens":b,"declared_rate_estimate_nanos":estimated})
        # Retain the whole reservation, including unspent allowance, for
        # conservative authorization. Cached tokens receive no price discount.

    def fail(self):
        self.stopped=True
        if self.pending:
            self.pending=False
            self._append({"event":"UNCERTAIN_SPEND_STOP","attempt":self.calls,
                          "budget_profile":self.pending_profile})
            self.pending_profile=None

    def snapshot(self):
        return {"attempts":self.calls,"wire_bytes":self.wire_bytes,
                "reserved_nanos":self.reserved,
                "reported_usage_rate_estimate_nanos":self.estimated_reported,
                "stopped":self.stopped,"pending":self.pending,"billing_guarantee":False}


class _BudgetedWireMixin:
    """One existing LiveBudget for ordinary, historical and one-response live wire dispatch."""
    def __init__(self,*,budget,budget_profile=None,context_policy=None,context_evidence=None,**kwargs):
        if not isinstance(budget,LiveBudget):raise TypeError("LAB_BUDGET_REQUIRED")
        if (context_policy is None)!=(context_evidence is None):
            raise ValueError("LAB_CONTEXT_POLICY_EVIDENCE_PAIR")
        if context_policy is not None:
            if (type(context_policy) is not dict or set(context_policy)!={"context_tokens","per_request_wire_limit","count_source"}
                    or type(context_policy["count_source"]) is not str or not context_policy["count_source"]
                    or not callable(context_evidence)):
                raise ValueError("LAB_CONTEXT_POLICY")
            _integer(context_policy["context_tokens"],1,10**7)
            _integer(context_policy["per_request_wire_limit"],1,10**12)
        self.context_policy=copy(context_policy);self.context_evidence=context_evidence
        self._context_receipt=None
        if kwargs.get("transport") is not None:
            raise ValueError("LAB_LIVE_NO_TRANSPORT_OVERRIDE")
        if "completion_token_limit" in kwargs:
            raise ValueError("LAB_BUDGET_OWNS_COMPLETION_LIMIT")
        self.budget=budget;self.budget_profile=budget_profile
        p=budget.profile(budget_profile)
        if budget_profile is not None and (kwargs.get("model")!=p["model"]
                or kwargs.get("endpoint")!=p["endpoint"]):
            raise ValueError("LAB_PROFILE_PROVIDER_MISMATCH")
        super().__init__(completion_token_limit=p["output_limit"],**kwargs)

    def _dispatch_wire(self,payload,receipt):
        # Provider counters are not evidence of sending if a budget rejects
        # preflight. Bind this invocation to its own durable reservation.
        if not self.budget.dispatch_lock.acquire(blocking=False):
            if receipt is not None:receipt.update(attempts=0,budget_disposition="CONCURRENT_REFUSED")
            raise BudgetStop("LAB_SHARED_BUDGET_CONCURRENT_DISPATCH")
        before=self.budget.calls;self._context_receipt=None
        try:
            if self.context_policy is not None:
                p=self.budget.profile(self.budget_profile)
                evidence=self.context_evidence(copy(payload))
                if type(evidence) is not dict or evidence.get("count_source")!=self.context_policy["count_source"]:
                    raise BudgetStop("LAB_CONTEXT_COUNT_SOURCE")
                self._context_receipt=assess_compiled_context(payload,model=self.model,endpoint=self.endpoint,
                    context_tokens=self.context_policy["context_tokens"],input_ceiling=p["input_ceiling"],
                    output_limit=p["output_limit"],per_request_wire_limit=self.context_policy["per_request_wire_limit"],
                    completion_limit_field=self.completion_limit_field,evidence=evidence)
            return super()._dispatch_wire(payload,receipt)
        finally:
            if receipt is not None:
                if self.context_policy is not None:
                    receipt["context_preflight"]=copy(self._context_receipt)
                    if self._context_receipt is None:receipt["context_disposition"]="REFUSED"
                n=self.budget.calls-before
                receipt["attempts"]=n
                receipt["budget_profile"]=self.budget_profile
                receipt["budget_identity"]=self.budget.identity
                receipt["budget_request_sha256"]=digest(payload) if n else None
                receipt["budget_attempt"]=self.budget.calls if n else None
                receipt["budget_disposition"]=("RESERVATION_UNCERTAIN" if n and self.budget.stopped else
                    "RESERVATION_SETTLED" if n else "PREFLIGHT_REFUSED")
            self.budget.dispatch_lock.release()

    def _request(self,payload):
        if payload.get(self.completion_limit_field)!=self.budget.profile(self.budget_profile)["output_limit"]:
            raise BudgetStop("LAB_OUTPUT_CAP_MISSING")
        self.budget.begin(payload,profile=self.budget_profile)
        try:
            result=super()._request(payload)
            self.budget.settle(self._reported_usage(result))
            return result
        except BaseException as exc:
            self.budget.fail()
            if not isinstance(exc,Exception):raise
            raise BudgetStop("LAB_LIVE_TRANSPORT_OR_USAGE_FAILURE") from None


class BudgetedLiveProvider(_BudgetedWireMixin,ExplicitJSONLLMProvider):
    """Existing isolated-task laboratory provider, unchanged external API."""


def budgeted_combined_provider(mode,*,budget,**kwargs):
    """Use the existing reservation for either actual combined inference ABI.

    Lazy import preserves the laboratory's older-owner overlay compatibility.
    No automatic network dispatch, retry, model choice or disclosure authority.
    Two instances may share one allowance; they remain different causal modes.
    """
    from .live_psychological_llm import (ExplicitDevelopmentalCheckpointProvider,
                                         ExplicitLiveTurnProvider)
    if mode=="HISTORICAL":base=ExplicitDevelopmentalCheckpointProvider
    elif mode=="LIVE":base=ExplicitLiveTurnProvider
    else:raise ValueError("LAB_COMBINED_PROVIDER_MODE")
    class CombinedBudgetedProvider(_BudgetedWireMixin,base):
        pass
    return CombinedBudgetedProvider(budget=budget,**kwargs)



class CombinedCaptureProvider:
    """Capture real combined owner requests with the existing private tape.
    No additional invocation, projection, or owner mutation.
    """
    def __init__(self,provider,capture,mode):
        if mode not in ("HISTORICAL","LIVE"):raise ValueError("LAB_COMBINED_PROVIDER_MODE")
        self.provider=provider;self.capture=capture
        self.task=CHECKPOINT_TASK if mode=="HISTORICAL" else LIVE_TURN_TASK
        self.grade=getattr(provider,"grade","UNSPECIFIED_SEMANTIC_ADAPTER_NO_PROVEN_GRADE")

    def call(self,request):
        return self.capture.invoke(self.provider,self.task,request)



# A whole-request structural demand envelope, not a measure of inner life.
# Known map containers are normalized by value shape, but new field families
# elsewhere remain visible. No text, actor names or latent values are retained.
_DEMAND_MAP_FIELDS=frozenset(("actor_contexts","peer_tips","conditional_family_sources_analyst_only"))
_DEMAND_AXES=("packet_bytes","nodes","max_depth","max_list","max_map","text_bytes","max_text")
_DEMAND_SCHEMA="RAWLSING_COMBINED_DEMAND_ENVELOPE_R61_V1"


def combined_demand(mode,request):
    if mode=="HISTORICAL":
        if type(request) is not dict or set(request)!={"mode","context","previous"} or request["mode"] not in ("BOOTSTRAP","ORDINARY","TERMINAL"):
            raise ValueError("LAB_DEMAND_REQUEST")
        stage=request["mode"];limit=_packet_limit(CHECKPOINT_TASK)
    elif mode=="LIVE":
        if type(request) is not dict or set(request)!={"grade","source","principal","principal_packet","peer_tips"}:
            raise ValueError("LAB_DEMAND_REQUEST")
        stage="LIVE";limit=_packet_limit(LIVE_TURN_TASK)
    else:raise ValueError("LAB_COMBINED_PROVIDER_MODE")
    n=size(request)
    if n>limit:raise ValueError("LAB_DEMAND_SIZE")
    axes=dict.fromkeys(_DEMAND_AXES,0);axes["packet_bytes"]=n
    def visit(value,depth=0,field=None):
        axes["nodes"]+=1;axes["max_depth"]=max(axes["max_depth"],depth)
        if depth>96 or axes["nodes"]>250000:raise ValueError("LAB_DEMAND_COMPLEXITY")
        typ=type(value)
        if typ is dict:
            axes["max_map"]=max(axes["max_map"],len(value))
            if field in _DEMAND_MAP_FIELDS:
                shapes=sorted({visit(v,depth+1) for v in value.values()})
                return digest(["MAP",shapes])
            return digest(["OBJECT",[(k,visit(v,depth+1,k)) for k,v in sorted(value.items())]])
        if typ is list:
            axes["max_list"]=max(axes["max_list"],len(value))
            return digest(["LIST",sorted({visit(v,depth+1) for v in value})])
        if typ is str:
            m=len(value.encode("utf-8"));axes["text_bytes"]+=m
            axes["max_text"]=max(axes["max_text"],m)
        if typ not in (str,int,float,bool,type(None)):raise ValueError("LAB_DEMAND_VALUE")
        return typ.__name__
    return {"shape":digest([_DEMAND_SCHEMA,mode,stage,visit(request)]),"axes":axes,"stage":stage}


# The following are read-only observations of the existing constitutive
# owner packet, NOT a new psychological state, ontology, or measure of depth.
# Unknown/unrepresented is None, never evidence of absence. Keep one row per
# actor; a distribution is not an averaged personality or pooled knowledge.
_CONSTITUTIVE_DOMAIN_COUNTS=("forms","links","projects","memories","traces",
    "historical_orientations","lived_genesis_episodes","power_exercises",
    "activity_links","composition_methods","relational_motifs","possible_ends",
    "evidence_paths","joint_practices","functional_bindings","history_refs")
_CONSTITUTIVE_SITUATED_COUNTS=("recruited","dormant","inhibited","currents",
    "antagonisms","disagreements","suspended_actions","candidate_actions",
    "accessible_cues","learned_compositions","readset","unknowns")
_CONSTITUTIVE_LIVE_OFFERS=("practical_options","possible_end_trials",
    "private_rehearsal_options","private_comparison_options","nondeclarative_representation_options",
    "mature_nondeclarative_companion_options","undertaking_attention_options",
    "correspondence_attention_options","focal_encounter_options",
    "addressed_lexical_options","ensemble_options")

def _evidence_count(row,field):
    if field not in row:return None
    value=row[field]
    if type(value) not in (list,dict):raise ValueError("LAB_CONSTITUTIVE_FIELD_SHAPE")
    return len(value)

def _situated_evidence(s):
    if type(s) is not dict:raise ValueError("LAB_CONSTITUTIVE_SITUATED")
    out={k:_evidence_count(s,k) for k in _CONSTITUTIVE_SITUATED_COUNTS}
    currents=s.get("currents")
    if currents is None:
        out["mediated_currents_with_inhibited_source"]=None
    else:
        if type(currents) is not list or any(type(c) is not dict for c in currents):
            raise ValueError("LAB_CONSTITUTIVE_CURRENTS")
        # Positive, explicit native mediation evidence only. Neither no
        # recognized current nor no packet field proves no indirect efficacy.
        out["mediated_currents_with_inhibited_source"]=sum(
            c.get("kind")=="RELATIONALLY_MEDIATED_ACTION_CURRENT" and
            c.get("has_inhibited_source") is True for c in currents)
    actions=s.get("candidate_actions")
    if actions is None:
        out["offered_project_courses"]=None
        out["offered_practical_alternatives"]=None
    else:
        if type(actions) is not list or any(type(a) is not dict for a in actions):
            raise ValueError("LAB_CONSTITUTIVE_ACTIONS")
        out["offered_project_courses"]=sum(_evidence_count(a,"project_courses") or 0 for a in actions)
        out["offered_practical_alternatives"]=sum(_evidence_count(a,"practical_alternatives") or 0 for a in actions)
    return out

def _historical_actor_evidence(row):
    if type(row) is not dict:raise ValueError("LAB_CONSTITUTIVE_ACTOR")
    index=row.get("exact_analytic_domain_index",{})
    if type(index) is not dict:raise ValueError("LAB_CONSTITUTIVE_DOMAIN_INDEX")
    domains={}
    for k in _CONSTITUTIVE_DOMAIN_COUNTS:
        entry=index.get(k)
        n=entry.get("count") if type(entry) is dict else None
        if n is not None and (type(n) is not int or n<0):
            raise ValueError("LAB_CONSTITUTIVE_DOMAIN_COUNT")
        domains[k]=n
    projection=row.get("accessible_memory_projection")
    standing=projection.get("full_accessible_count") if type(projection) is dict else None
    if standing is not None and (type(standing) is not int or standing<0):
        raise ValueError("LAB_CONSTITUTIVE_ACCESSIBLE_COUNT")
    included=_evidence_count(row,"accessible_memories")
    if standing is not None and (included is None or standing<included):
        raise ValueError("LAB_CONSTITUTIVE_ACCESSIBLE_PROJECTION")
    age=row.get("age_days")
    if age is not None and (type(age) is not int or age<0):raise ValueError("LAB_CONSTITUTIVE_AGE")
    return {"scope":"HISTORICAL_ANALYST_NOT_ACTOR_SELF_REPORT",
            "age_days":age,"durable_domain_row_counts":domains,
            "standing_accessible_memory_count_when_explicit":standing,
            "included_accessible_memories":included,
            "historical_orientations_in_working_set":_evidence_count(row,"analyst_only_historical_orientations"),
            "situated":_situated_evidence(row.get("current_situated",{}))}

def constitutive_request_evidence(mode,request):
    """Observe native distinctions for evaluation; no packet mutation/selection.

    This is evidence of what this qualified read represents, not a complete
    census of a psyche, a relevance classifier, or authority to reduce context.
    Counts of dormant forms, memories, recruited forms and actor awareness are
    independent; they must never be subtracted to infer inaccessible causes.
    No text, values, actor IDs, memory refs or source handles are returned.
    """
    combined_demand(mode,request)  # existing shape/size limits and mode checks
    if mode=="HISTORICAL":
        c=request["context"];roster=c.get("actor_contexts",{})
        if type(roster) is not dict:raise ValueError("LAB_CONSTITUTIVE_ROSTER")
        actors=sorted((_historical_actor_evidence(row) for row in roster.values()),key=canonical)
        prev=request["previous"]
        if prev is not None and type(prev) is not dict:raise ValueError("LAB_CONSTITUTIVE_PREVIOUS")
        prior=_evidence_count(prev,"events") if prev is not None else None
        return {"schema":"RAWLSING_CONSTITUTIVE_REQUEST_EVIDENCE_V1",
            "scope":"OBSERVED_NATIVE_REPRESENTATION_NOT_PSYCHIC_EQUIVALENCE",
            "mode":mode,"stage":request["mode"],"actors":actors,
            "prior_actual_event_count":prior,
            "selected_analyst_read_count":_evidence_count(c,"selected_exact_analytic_reads"),
            "material_routine_windows":_evidence_count(c,"qualified_routine_windows")}
    p=request["principal_packet"];peers=request["peer_tips"]
    if type(p) is not dict or type(peers) is not dict:
        raise ValueError("LAB_CONSTITUTIVE_LIVE_PACKET")
    accessible=p.get("accessible",{})
    if type(accessible) is not dict:raise ValueError("LAB_CONSTITUTIVE_ACCESSIBLE")
    principal={"scope":"PRINCIPAL_CURRENT_SITUATED_NOT_TRANSPARENT_MOTIVE",
        "situated":_situated_evidence(p.get("situated",{})),
        "standing_accessible_memory_count_when_explicit":None,
        "durable_domain_row_counts":None,
        "received_cues":_evidence_count(accessible,"cues"),
        "current_offers":{k:_evidence_count(p,k) for k in _CONSTITUTIVE_LIVE_OFFERS}}
    others=[]
    for peer in peers.values():
        if type(peer) is not dict:raise ValueError("LAB_CONSTITUTIVE_PEER")
        pa=peer.get("accessible",{})
        if type(pa) is not dict:raise ValueError("LAB_CONSTITUTIVE_PEER_ACCESS")
        others.append({"scope":"PEER_OWN_TIP_NOT_PRINCIPAL_ACCESS_OR_CONSENT",
            "situated":_situated_evidence(peer),
            "received_cues":_evidence_count(pa,"cues"),
            "durable_domain_row_counts":None})
    return {"schema":"RAWLSING_CONSTITUTIVE_REQUEST_EVIDENCE_V1",
        "scope":"OBSERVED_NATIVE_REPRESENTATION_NOT_PSYCHIC_EQUIVALENCE",
        "mode":mode,"principal":principal,"peers":sorted(others,key=canonical)}

def constitutive_workload_evidence(document,*,source_head=None):
    """Derive independent request evidence from existing, verified actual tape."""
    p=verify_workload(document,source_head=source_head)
    rows=[]
    for row in p["rows"]:
        mode={CHECKPOINT_TASK:"HISTORICAL",LIVE_TURN_TASK:"LIVE"}.get(row["task"])
        if mode is None:continue
        rows.append({"seq":row["seq"],"request_digest":row["packet_digest"],
            "evidence":constitutive_request_evidence(mode,row["packet"])})
    return {"schema":"RAWLSING_CONSTITUTIVE_WORKLOAD_EVIDENCE_V1",
        "source_head":p["source_head"],"workload_sha256":document["sha256"],
        "owner_state_sha256":p["owner_state_sha256"],"rows":rows,
        "scope":"SOURCEFREE_NATIVE_PACKET_OBSERVATION_NOT_QUALITY_OR_ROUTING"}


def _within(d,bounds):
    return all(bounds[k][0]<=d["axes"][k]<=bounds[k][1] for k in _DEMAND_AXES)


class CombinedDemandEnvelope:
    """Fit on explicitly reviewed paired courses; veto failures, test held-out.

    Reuses verified private workload tapes. Each review refers to a particular
    captured request and separately retained actual owner evidence. The caller
    supplies review judgments: a digest does not authenticate them. This is an
    experimental coverage mechanism, not validation of model adequacy or a
    claim that structural similarity proves psychological interchangeability.
    No labels, proposals, or private packet content in the compiled envelope.
    """
    def __init__(self,*,mode,owner_head,reference_profile,candidate_profile,
                 reference_identity,candidate_identity,courses,sourcefree_review_attested=False,
                 constitutive_review=False):
        if sourcefree_review_attested is not True:raise ValueError("LAB_DEMAND_REVIEW_REQUIRED")
        self.mode=mode;self.owner_head=_head(owner_head)
        if type(constitutive_review) is not bool:raise ValueError("LAB_CONSTITUTIVE_REVIEW_FLAG")
        self.constitutive_review=constitutive_review
        self.reference=reference_profile;self.candidate=candidate_profile
        self.reference_identity=reference_identity;self.candidate_identity=candidate_identity
        if (mode not in ("HISTORICAL","LIVE") or type(reference_profile) is not str
                or type(candidate_profile) is not str or reference_profile==candidate_profile
                or any(type(v) is not str or not re.fullmatch("[0-9a-f]{64}",v)
                       for v in (reference_identity,candidate_identity))):
            raise ValueError("LAB_DEMAND_PROFILE_BINDING")
        if type(courses) not in (list,tuple) or not 3<=len(courses)<=1000:
            raise ValueError("LAB_DEMAND_COURSES")
        task=CHECKPOINT_TASK if mode=="HISTORICAL" else LIVE_TURN_TASK
        groups={};course_ids=set();request_ids=set();evidence_ids=set();manifest=[]
        for c in courses:
            if (type(c) is not dict or set(c)!={"workload","partition","reviews"}
                    or c["partition"] not in ("FIT","HOLDOUT")):
                raise ValueError("LAB_DEMAND_COURSE")
            tape=c["workload"];p=verify_workload(tape,source_head=owner_head)
            cid=tape["sha256"]
            # Distinct actual course state and fixture identity, not simply a
            # different elapsed time or name on a duplicated workload.
            course_key=p["owner_state_sha256"]
            if course_key is None or course_key in course_ids:raise ValueError("LAB_DEMAND_COURSE_STATE")
            course_ids.add(course_key)
            want={r["seq"]:r for r in p["rows"] if r["task"]==task}
            if not want or type(c["reviews"]) is not list:raise ValueError("LAB_DEMAND_EMPTY")
            seen=set()
            for review in c["reviews"]:
                required={"seq","request_digest","reference_identity","candidate_identity",
                          "reference_disposition","candidate_disposition","quality_verdict",
                          "reference_cost_nanos","candidate_cost_nanos","review_digest"}
                if type(review) is not dict or set(review)!=required:raise ValueError("LAB_DEMAND_REVIEW")
                i=review["seq"]
                if type(i) is not int or i not in want or i in seen:raise ValueError("LAB_DEMAND_REVIEW_SEQUENCE")
                seen.add(i);row=want[i];rd=row["packet_digest"]
                if (review["request_digest"]!=rd or rd in request_ids
                        or review["reference_identity"]!=reference_identity
                        or review["candidate_identity"]!=candidate_identity
                        or type(review["review_digest"]) is not str
                        or not re.fullmatch("[0-9a-f]{64}",review["review_digest"])
                        or review["review_digest"] in evidence_ids
                        or review["quality_verdict"] not in ("ADEQUATE","INADEQUATE","UNRESOLVED")):
                    raise ValueError("LAB_DEMAND_REVIEW_BINDING")
                request_ids.add(rd);evidence_ids.add(review["review_digest"])
                costs=[]
                for k in ("reference_cost_nanos","candidate_cost_nanos"):
                    v=review[k]
                    if v is not None:_integer(v,0,10**15)
                    costs.append(v)
                ok=(review["quality_verdict"]=="ADEQUATE"
                    and review["reference_disposition"]==review["candidate_disposition"]=="OWNER_OPERATION_RETURNED"
                    and None not in costs and costs[1]<costs[0])
                d=combined_demand(mode,row["packet"])
                g=groups.setdefault(d["shape"],{"FIT":[],"HOLDOUT":[]})
                g[c["partition"]].append((course_key,d,ok))
                manifest.append({"workload":cid,"partition":c["partition"],"review":copy(review),
                    **({"constitutive_evidence_sha256":digest(constitutive_request_evidence(self.mode,row["packet"]))}
                        if self.constitutive_review else {})})
            # No dropping adverse or unreviewed operations from a course.
            if seen!=set(want):raise ValueError("LAB_DEMAND_INCOMPLETE_REVIEW")
        self._rules={};self._summary={}
        for shape,g in groups.items():
            fit=g["FIT"];hold=g["HOLDOUT"];reason="QUALIFIED_EXPERIMENTAL_ENVELOPE"
            if any(not x[2] for x in fit+hold):reason="ADVERSE_OR_UNKNOWN_REVIEW"
            elif len({x[0] for x in fit})<2 or not hold:reason="INSUFFICIENT_DISTINCT_COURSES"
            else:
                bounds={k:[min(x[1]["axes"][k] for x in fit),max(x[1]["axes"][k] for x in fit)]
                        for k in _DEMAND_AXES}
                if any(not _within(x[1],bounds) for x in hold):reason="HELDOUT_OUTSIDE_FIT"
                else:self._rules[shape]=bounds
            self._summary[shape]={"disposition":reason,"fit_rows":len(fit),"holdout_rows":len(hold)}
        self.digest=digest({"schema":_DEMAND_SCHEMA,"mode":mode,"owner_head":owner_head,
            "reference_profile":reference_profile,"candidate_profile":candidate_profile,
            "reference_identity":reference_identity,"candidate_identity":candidate_identity,
            "reviews":manifest,"rules":self._rules,
            **({"constitutive_review":"EXACT_REVIEW_ONLY_NO_PSYCHIC_EQUIVALENCE"} if self.constitutive_review else {})})
        self._request_ids=frozenset(request_ids)

    def summary(self):
        return {"schema":_DEMAND_SCHEMA,"qualification_digest":self.digest,
                "scope":"SOURCEFREE_REVIEW_ASSERTIONS_NOT_MODEL_ADEQUACY",
                "qualified_shapes":len(self._rules),"shapes":copy(self._summary),
                **({"constitutive_review":"EXACT_REVIEW_ONLY_NO_PSYCHIC_EQUIVALENCE"} if self.constitutive_review else {})}

    def assess(self,request):
        try:d=combined_demand(self.mode,request)
        except (TypeError,ValueError,RecursionError):return "UNSUPPORTED_REQUEST"
        if d["shape"] not in self._rules:return "NO_QUALIFIED_SHAPE"
        if not _within(d,self._rules[d["shape"]]):return "OUTSIDE_DEMAND_BOUNDS"
        if digest(request) in self._request_ids:return "MATCHED_REVIEWED_ENVELOPE"
        # Structural resemblance and observed constitutive counts cannot
        # authorize novel transfer of a lower-capability model. Existing
        # legacy sourcefree experiments remain separately reproducible.
        if self.constitutive_review:return "NOVEL_CONSTITUTIVE_REVIEW_REQUIRED"
        return "NOVEL_WITHIN_REVIEWED_ENVELOPE"


class CombinedAllocationProvider:
    """Select an explicitly qualified profile at an actual owner request.

    Exact owner HEAD + whole request + mode are required for transfer.
    A reviewed qualification is an external assertion, not proof of scientific
    adequacy; this sourcefree operator cannot authenticate that assertion.
    Unmatched requests use the reference profile, not a cheap-model guess.
    No retry or automatic fallback after any attempt, even after rejection.
    """
    def __init__(self,mode,*,owner_head,budget,reference_profile,provider_options,
                 qualifications=(),sourcefree_allocation_authorized=False,metrics_capacity=128,
                 demand_envelope=None,sourcefree_envelope_dispatch=False):
        if sourcefree_allocation_authorized is not True:
            raise ValueError("LAB_ALLOCATION_AUTHORIZATION_REQUIRED")
        if mode not in ("HISTORICAL","LIVE"):raise ValueError("LAB_COMBINED_PROVIDER_MODE")
        self.mode=mode;self.owner_head=_head(owner_head);self.reference=reference_profile
        if (type(provider_options) is not dict or reference_profile not in provider_options
                or not 1<=len(provider_options)<=32):
            raise ValueError("LAB_ALLOCATION_PROVIDERS")
        self.providers={};self.identities={}
        for name,options in provider_options.items():
            if type(name) is not str or type(options) is not dict or "metrics_capacity" in options:
                raise ValueError("LAB_ALLOCATION_PROVIDER_OPTIONS")
            self.providers[name]=budgeted_combined_provider(mode,budget=budget,
                budget_profile=name,metrics_capacity=1,**options)
            p=self.providers[name];profile=budget.profile(name)
            self.identities[name]=digest({"mode":mode,"owner_head":self.owner_head,
                "profile":name,"declared":{k:v for k,v in profile.items() if k!="endpoint"},
                "endpoint_digest":digest(profile["endpoint"]),
                "completion_limit_field":p.completion_limit_field,
                "compact_exact_packet":p.compact_exact_packet,
                "compact_structured_packet":p.compact_structured_packet,
                "compact_task_prompt":p.compact_task_prompt,
                "timeout_seconds":p.timeout_seconds,
                **({"context_policy":p.context_policy} if p.context_policy is not None else {}),
                "wire_contract":p.configured_wire_contract_identity()})
        self.envelope=demand_envelope;self.envelope_dispatch=sourcefree_envelope_dispatch
        if type(sourcefree_envelope_dispatch) is not bool or (sourcefree_envelope_dispatch and demand_envelope is None):
            raise ValueError("LAB_DEMAND_DISPATCH_OPTIONS")
        if demand_envelope is not None:
            e=demand_envelope
            if (not isinstance(e,CombinedDemandEnvelope) or e.mode!=mode or e.owner_head!=owner_head
                    or e.reference!=reference_profile or e.candidate not in self.providers
                    or e.reference_identity!=self.identities[reference_profile]
                    or e.candidate_identity!=self.identities[e.candidate]):
                raise ValueError("LAB_DEMAND_ROUTER_BINDING")
        self.routes={}
        if type(qualifications) not in (list,tuple) or len(qualifications)>100000:
            raise ValueError("LAB_ALLOCATION_QUALIFICATIONS")
        for row in qualifications:
            if (type(row) is not dict or set(row)!={"owner_head","mode","request_digest",
                        "reference_profile","candidate_profile","qualification_digest",
                        "reference_identity","candidate_identity"}
                    or row["owner_head"]!=self.owner_head or row["mode"]!=mode
                    or row["reference_profile"]!=reference_profile
                    or row["candidate_profile"] not in self.providers
                    or row["candidate_profile"]==reference_profile
                    or row["reference_identity"]!=self.identities[reference_profile]
                    or row["candidate_identity"]!=self.identities[row["candidate_profile"]]
                    or any(type(row[k]) is not str or not re.fullmatch("[0-9a-f]{64}",row[k])
                           for k in ("request_digest","qualification_digest"))
                    or row["request_digest"] in self.routes):
                raise ValueError("LAB_ALLOCATION_QUALIFICATION_INVALID")
            self.routes[row["request_digest"]]=copy(row)
        self._metrics=deque(maxlen=_integer(metrics_capacity,1,100000))
        self._total=0;self._lock=Lock()
        self.grade="SOURCEFREE_EXACT_QUALIFICATION_ROUTER_NOT_MODEL_ADEQUACY"

    def profile_identity(self,name):
        return self.identities[name]

    def usage_snapshot(self):
        return {"total":self._total,"evicted":self._total-len(self._metrics),
                "receipts":copy(list(self._metrics))}

    def call(self,request):
        if not self._lock.acquire(blocking=False):
            raise BudgetStop("LAB_ALLOCATION_CONCURRENT_CALL")
        try:
            d=digest(request);row=self.routes.get(d)
            name=row["candidate_profile"] if row else self.reference
            basis="EXACT_REVIEWED_REQUEST" if row else "REFERENCE_UNMATCHED"
            qualification=row["qualification_digest"] if row else None
            envelope_decision=None
            if not row and self.envelope is not None:
                envelope_decision=self.envelope.assess(request)
                if self.envelope_dispatch and envelope_decision in ("MATCHED_REVIEWED_ENVELOPE","NOVEL_WITHIN_REVIEWED_ENVELOPE"):
                    name=self.envelope.candidate;basis="SOURCEFREE_EXPERIMENTAL_ENVELOPE"
                    qualification=self.envelope.digest
            p=self.providers[name];before=p.usage_snapshot()["total"]
            try:
                return p.call(copy(request))
            finally:
                after=p.usage_snapshot()
                if after["total"]==before+1 and after["receipts"]:
                    receipt=after["receipts"][-1]
                else:
                    receipt={"attempts":None,"outcome":"ALLOCATION_RECEIPT_MISSING"}
                receipt.update(allocation_profile=name,allocation_identity=self.identities[name],
                    allocation_basis=basis,allocation_owner_head=self.owner_head,
                    allocation_qualification_digest=qualification,
                    envelope_decision=envelope_decision,
                    envelope_qualification_digest=self.envelope.digest if self.envelope else None)
                self._metrics.append(receipt);self._total+=1
        finally:self._lock.release()



def reconcile_budget_owner_receipts(budget,*,historical_receipts=(),live_receipts=()):
    """Join the existing durable budget and owner receipts; never infer admission.

    This is a local completed/held operation accounting view, not a billing
    statement, psychological quality grade, or additional ledger. Native
    cycle/turn completion is distinguished from formation admission and from
    model adequacy. Unlinked or uncertain reservations remain in the cost.
    """
    if not isinstance(budget,LiveBudget):raise TypeError("LAB_BUDGET_REQUIRED")
    if not budget.dispatch_lock.acquire(blocking=False):
        raise BudgetStop("LAB_ACCOUNTING_DURING_DISPATCH")
    try:
        raw=budget.log.read_bytes()
        if len(raw)>MAX_TAPE_BYTES:raise ValueError("LAB_ACCOUNTING_LOG_LIMIT")
        rows=[json.loads(line) for line in raw.splitlines()]
        attempts={}
        for row in rows:
            i=row.get("attempt");event=row.get("event")
            if type(i) is not int or i<1:raise ValueError("LAB_ACCOUNTING_ATTEMPT")
            if event=="RESERVED_BEFORE_SEND":
                if i in attempts or i!=len(attempts)+1:raise ValueError("LAB_ACCOUNTING_SEQUENCE")
                p=budget.profile(row.get("budget_profile"))
                if row.get("reserved_nanos")!=p["reserve"]:
                    raise ValueError("LAB_ACCOUNTING_RESERVATION")
                attempts[i]={"attempt":i,"budget_profile":row.get("budget_profile"),
                    "wire_bytes":row["wire_bytes"],"wire_sha256":row["request_sha256"],
                    "reserved_nanos":row["reserved_nanos"],"usage_state":"UNSETTLED",
                    "rate_estimate_nanos":None,"owner_disposition":"UNLINKED"}
            else:
                if i not in attempts or row.get("budget_profile")!=attempts[i]["budget_profile"]:
                    raise ValueError("LAB_ACCOUNTING_PROFILE_LINK")
                a=attempts[i]
                if event=="USAGE_REPORTED" and a["usage_state"]=="UNSETTLED":
                    p=budget.profile(a["budget_profile"])
                    x=_integer(row["input_tokens"],0,p["input_ceiling"])
                    y=_integer(row["output_tokens"],0,p["output_limit"])
                    estimate=x*p["input_rate"]+y*p["output_rate"]
                    if row.get("declared_rate_estimate_nanos")!=estimate:
                        raise ValueError("LAB_ACCOUNTING_RATE")
                    a.update(usage_state="REPORTED",input_tokens=x,output_tokens=y,rate_estimate_nanos=estimate)
                elif event=="USAGE_REJECTED" and a["usage_state"]=="UNSETTLED":
                    a.update(usage_state="REJECTED",input_tokens=row.get("input_tokens"),
                             output_tokens=row.get("output_tokens"))
                elif event=="UNCERTAIN_SPEND_STOP" and a["usage_state"] in ("UNSETTLED","REJECTED"):
                    a["usage_state"]="UNCERTAIN"
                else:raise ValueError("LAB_ACCOUNTING_EVENT_ORDER")
        if (len(attempts)!=budget.calls or sum(a["reserved_nanos"] for a in attempts.values())!=budget.reserved
                or sum(a["wire_bytes"] for a in attempts.values())!=budget.wire_bytes
                or sum(a["rate_estimate_nanos"] or 0 for a in attempts.values())!=budget.estimated_reported):
            raise ValueError("LAB_ACCOUNTING_BUDGET_MISMATCH")
        unlinked_receipts=0;preflight=0
        for mode,receipts in (("HISTORICAL",historical_receipts),("LIVE",live_receipts)):
            for row in receipts:
                m=row.get("transport_receipt") or {}
                if m.get("attempts")==0 and m.get("budget_disposition") in ("PREFLIGHT_REFUSED","CONCURRENT_REFUSED"):
                    preflight+=1;continue
                i=m.get("budget_attempt")
                if i is None:
                    unlinked_receipts+=1;continue
                if type(i) is not int or i not in attempts:
                    raise ValueError("LAB_ACCOUNTING_UNKNOWN_OWNER_ATTEMPT")
                a=attempts[i]
                if (a["owner_disposition"]!="UNLINKED" or m.get("attempts")!=1
                        or m.get("budget_identity")!=budget.identity
                        or m.get("budget_profile")!=a["budget_profile"]
                        or m.get("budget_request_sha256")!=a["wire_sha256"]
                        or (m.get("request_sha256") is not None and m["request_sha256"]!=a["wire_sha256"])):
                    raise ValueError("LAB_ACCOUNTING_OWNER_LINK")
                d=row.get("cycle_disposition") if mode=="HISTORICAL" else row.get("outcome")
                status=("OWNER_OPERATION_RETURNED" if d==("CYCLE_RETURNED" if mode=="HISTORICAL"
                         else "ACTUAL_TURN_COMMITTED") else "HELD_OR_OTHER")
                a.update(owner_mode=mode,owner_disposition=status,owner_raw_disposition=d,
                         allocation_basis=m.get("allocation_basis"),envelope_decision=m.get("envelope_decision"))
        groups={}
        for a in attempts.values():
            key=a["budget_profile"] or "legacy"
            g=groups.setdefault(key,{"attempts":0,"owner_operations_returned":0,"held_or_other":0,
                "unlinked":0,"reserved_nanos":0,"known_rate_estimate_nanos":0,"unknown_usage_attempts":0})
            g["attempts"]+=1;g["reserved_nanos"]+=a["reserved_nanos"]
            if a["owner_disposition"]=="OWNER_OPERATION_RETURNED":g["owner_operations_returned"]+=1
            elif a["owner_disposition"]=="UNLINKED":g["unlinked"]+=1
            else:g["held_or_other"]+=1
            if a["rate_estimate_nanos"] is None:g["unknown_usage_attempts"]+=1
            else:g["known_rate_estimate_nanos"]+=a["rate_estimate_nanos"]
        return {"scope":"OWNER_OPERATION_DISPOSITION_NOT_SEMANTIC_ADEQUACY_OR_BILLING",
                "attempts":list(attempts.values()),"profiles":groups,"preflight_refusals":preflight,
                "unlinked_owner_receipts":unlinked_receipts,"billing_guarantee":False}
    finally:budget.dispatch_lock.release()



def paired_owner_review(workload,seq,*,mode,budget,reference_receipt,candidate_receipt,
                        reference_identity,candidate_identity,quality_verdict,quality_evidence_digest):
    """Derive paired costs and owner outcomes from the actual existing custody.

    Psychological judgment is still an explicit external input. Never infer
    adequacy from equal state, returned proposal, lower expense, or completion.
    The digest binds evidence supplied by the caller, not its authenticity.
    """
    p=verify_workload(workload)
    rows=p["rows"]
    if type(seq) is not int or not 0<=seq<len(rows):raise ValueError("LAB_PAIR_SEQUENCE")
    if mode not in ("HISTORICAL","LIVE"):raise ValueError("LAB_PAIR_MODE")
    row=rows[seq];task=CHECKPOINT_TASK if mode=="HISTORICAL" else LIVE_TURN_TASK
    if (row["task"]!=task or quality_verdict not in ("ADEQUATE","INADEQUATE","UNRESOLVED")
            or type(quality_evidence_digest) is not str or not re.fullmatch("[0-9a-f]{64}",quality_evidence_digest)
            or reference_identity==candidate_identity
            or any(type(x) is not str or not re.fullmatch("[0-9a-f]{64}",x)
                   for x in (reference_identity,candidate_identity))):
        raise ValueError("LAB_PAIR_REVIEW")
    pair=(reference_receipt,candidate_receipt)
    for receipt,identity in zip(pair,(reference_identity,candidate_identity)):
        if (type(receipt) is not dict or receipt.get("request_digest")!=row["packet_digest"]
                or (receipt.get("transport_receipt") or {}).get("allocation_identity")!=identity):
            raise ValueError("LAB_PAIR_RECEIPT_BINDING")
    args={"historical_receipts":pair} if mode=="HISTORICAL" else {"live_receipts":pair}
    report=reconcile_budget_owner_receipts(budget,**args)
    by_attempt={a["attempt"]:a for a in report["attempts"]}
    linked=[]
    for receipt in pair:
        a=by_attempt.get(receipt["transport_receipt"].get("budget_attempt"))
        if a is None or a["owner_disposition"]=="UNLINKED":
            linked.append({"owner_disposition":"UNLINKED","rate_estimate_nanos":None})
        else:linked.append(a)
    ref,cand=linked
    return {"seq":seq,"request_digest":row["packet_digest"],
        "reference_identity":reference_identity,"candidate_identity":candidate_identity,
        "reference_disposition":ref["owner_disposition"],"candidate_disposition":cand["owner_disposition"],
        "quality_verdict":quality_verdict,"reference_cost_nanos":ref["rate_estimate_nanos"],
        "candidate_cost_nanos":cand["rate_estimate_nanos"],
        "review_digest":digest({"scope":"PAIRED_OWNER_CUSTODY_WITH_EXTERNAL_QUALITY_ASSERTION",
            "workload":workload["sha256"],"seq":seq,"mode":mode,
            "reference_receipt":digest(reference_receipt),"candidate_receipt":digest(candidate_receipt),
            "accounted_attempts":linked,"quality_verdict":quality_verdict,
            "quality_evidence_digest":quality_evidence_digest})}



def open_budgeted_continuing_life(runtime,directory,actor,*,owner_head,budget,mode_options,
                                sourcefree_attested=False,period_catalog=None,family_sources=(),
                                selective_memory_context=True,mii_module=None):
    """Compose the existing owner/operator and inference machinery, not a scheduler.

    Both modes share exactly one explicit single-process allowance. The mode
    configurations, reviewed qualifications and allowance identity are bound
    to existing operator custody, so a cold reopen cannot silently change
    economics or reinterpret an ambiguous operation. No default endpoint,
    credentials, network call, model qualification or spend/export authority.
    """
    from continuing_life_r52 import ContinuingLife
    if sourcefree_attested is not True or not isinstance(budget,LiveBudget):
        raise ValueError("LAB_CONTINUING_LIFE_AUTHORIZATION")
    if type(mode_options) is not dict or set(mode_options)!={"HISTORICAL","LIVE"}:
        raise ValueError("LAB_CONTINUING_LIFE_MODES")
    providers={};binding={}
    for mode,options in sorted(mode_options.items()):
        if (type(options) is not dict or set(options)-{"reference_profile","provider_options",
                "qualifications","metrics_capacity","demand_envelope","sourcefree_envelope_dispatch"}):
            raise ValueError("LAB_CONTINUING_LIFE_OPTIONS")
        p=CombinedAllocationProvider(mode,owner_head=owner_head,budget=budget,
                sourcefree_allocation_authorized=True,**options)
        providers[mode]=p
        binding[mode]={"reference":p.reference,"profile_identities":copy(p.identities),
            "exact_qualifications_digest":digest(p.routes),
            "envelope_digest":p.envelope.digest if p.envelope else None,
            "experimental_dispatch":p.envelope_dispatch}
    return ContinuingLife(runtime,directory,actor,historical_provider=providers["HISTORICAL"],
        live_provider=providers["LIVE"],sourcefree_attested=True,period_catalog=period_catalog,
        family_sources=family_sources,selective_memory_context=selective_memory_context,
        mii_module=mii_module,inference_binding={"owner_head":_head(owner_head),
            "budget_identity":budget.identity,"modes":binding})


# Existing native R28 operation receipts and R38 turn custody record the
# local semantic operations and actual consequence after an LLM checkpoint.
# Read them where they already live. No new scheduler, ledger, actor state or
# provider invocation; this is an explicit sourcefree laboratory operation.
_CONSTITUTIVE_LOCAL_ROUTES=frozenset((
    "checkpoint_family_selection","retrospective_rehearsal_selected",
    "retrospective_rehearsal_not_currently_eligible","private_rehearsal_selected",
    "private_rehearsal_absent_or_ambiguous","private_comparison_selected",
    "private_comparison_absent_or_ambiguous","private_reconstitution_nominated","private_reconstitution_unmet",
    "nondeclarative_representation_selected","nondeclarative_representation_absent_or_ambiguous",
    "receipt_focal_memory","receipt_undertaking_memory","receipt_correspondence_memory","receipt_construct_unmet",
    "checkpoint_current_guard_unmet","checkpoint_recruited_form_guard_met","checkpoint_recruited_form_guard_unmet",
    "receipt_material_exercise_form","checkpoint_received_care_offer_matched","checkpoint_received_care_offer_unmet",
    "checkpoint_title_option_matched","checkpoint_title_option_unmet",
    "checkpoint_recovery_option_matched","checkpoint_recovery_option_unmet",
    "receipt_private_product_memory","memory_access_offer_unmet","memory_access_decrease_nominated","memory_access_restore_nominated",
    "checkpoint_current_project_rank","checkpoint_project_rank_tie_or_absent",
    "option_not_unique_or_absent","project_not_currently_offered",
    "checkpoint_actor_selection","retrospective_revision_nominated",
    "retrospective_no_qualified_revision","private_end_nominated",
    "private_end_takeup_nominated","checkpoint_direct_candidate",
    "existing_plural_care_resolution","nomination_not_unique_or_absent",
    "ordinary_affect_memory_unqualified","typed_conditional_offer_unmet",
    "nomination_augmentation_conflict","checkpoint_exact_offer_nomination",
    "checkpoint_lexical","checkpoint_surface",
))
def _continuation_counts(raw,kind):
    if type(raw) is not dict:raise ValueError("LAB_CONSTITUTIVE_RECEIPT_COUNTS")
    out=Counter()
    for k,v in raw.items():
        if type(k) is not str or type(v) is not int or v<0:
            raise ValueError("LAB_CONSTITUTIVE_RECEIPT_COUNT")
        if kind=="task":
            label=k if k in TASKS else "unclassified_local_task"
        elif k in _CONSTITUTIVE_LOCAL_ROUTES:label=k
        elif k.startswith("typed_"):label="typed_constructor_nominations"
        elif k.startswith("development_"):label="local_development_base"
        elif k.startswith("existing_local_"):label="existing_local_semantic_fallback"
        else:label="unclassified_route"
        out[label]+=v
    return out

def _constitutive_group():
    return {"committed_operations":0,"held_or_unresolved_operations":0,
        "elapsed_owner_clock_ticks":0,"interval_bearing_operations":0,
        "material_interval_segments":0,"material_interval_clock_ticks":0,
        "material_active_segments_clock_ticks":0,"material_no_active_process_clock_ticks":0,
        "material_reported_withholding_segments_clock_ticks":0,
        "material_active_process_rows":0,"material_withheld_process_rows":0,
        "aggregate_practice_dose_rows":0,"aggregate_developmental_effect_rows":0,
        "actor_life_transitions":0,"distinct_primary_actors":0,
        "historical_event_remote_calls_recorded":0,
        "live_provider_reservations":0,"live_wire_attempts_known":0,
        "live_wire_attempts_unknown":0,"local_packet_bytes":0,
        "actual_developmental_effect_rows":0,"operations_with_developmental_effects":0,
        "local_semantic_tasks":Counter(),"conditional_routes":Counter()}

def _constitutive_receipt_tally(g,consequences,effects):
    n=consequences.get("local_packet_bytes")
    if type(n) is not int or n<0:raise ValueError("LAB_CONSTITUTIVE_LOCAL_BYTES")
    g["local_packet_bytes"]+=n
    g["local_semantic_tasks"].update(_continuation_counts(consequences.get("local_semantic_tasks"),"task"))
    g["conditional_routes"].update(_continuation_counts(consequences.get("conditional_routes"),"route"))
    if type(effects) is not dict or any(type(v) is not list for v in effects.values()):
        raise ValueError("LAB_CONSTITUTIVE_EFFECT_ROWS")
    count=sum(len(v) for v in effects.values())
    g["actual_developmental_effect_rows"]+=count
    g["operations_with_developmental_effects"]+=int(count>0)

def local_task_role_evidence(row):
    """Partition recorded local work, not economic value or causal adequacy.

    Historical receipts lacking the new partition remain explicitly unknown.
    Actor identifiers are checked but not exposed by this evidence read.
    """
    def counts(value):
        if type(value) is not dict or any(type(k) is not str or not k or type(v) is not int or v<0
                                          for k,v in value.items()):
            raise ValueError("LAB_LOCAL_TASK_ROLE_COUNTS")
        return Counter(value)
    def classify(value):
        out=Counter()
        for k,v in value.items():out[k if k in TASKS else "unclassified_local_task"]+=v
        return dict(out)
    total=counts(row.get("local_semantic_tasks"))
    fields=("principal_local_semantic_tasks","other_local_semantic_tasks","unattributed_local_semantic_tasks")
    present=[k in row for k in fields]
    if not any(present):
        return {"status":"LEGACY_UNPARTITIONED","unpartitioned":classify(total)}
    if not all(present):raise ValueError("LAB_LOCAL_TASK_ROLE_PARTIAL")
    principal=row.get("principal");others=row[fields[1]]
    if (type(principal) is not str or not principal or type(others) is not dict
            or any(type(k) is not str or not k or k==principal for k in others)):
        raise ValueError("LAB_LOCAL_TASK_ROLE_ACTOR")
    p=counts(row[fields[0]]);u=counts(row[fields[2]]);o=Counter()
    for value in others.values():o.update(counts(value))
    combined=p.copy();combined.update(o);combined.update(u)
    if dict(combined)!=dict(total):raise ValueError("LAB_LOCAL_TASK_ROLE_TOTAL")
    return {"status":"ROLE_PARTITIONED","principal":classify(p),"other":classify(o),"unattributed":classify(u)}


def _constitutive_continuation_locked(life,state):
    # Caller already holds ContinuingLife's actual lock. No independent
    # writer/scheduler is introduced. Verify native ancestry before reading
    # operation receipts, and check its tail again before returning.
    native=life.rt.verify()
    if native.get("valid") is not True:raise ValueError("LAB_CONSTITUTIVE_NATIVE_INVALID")
    tail=native["last_hash"];wid=life.rt.world_id
    conn=life.rt.ledger.conn
    groups={"HISTORICAL":_constitutive_group(),"LIVE":_constitutive_group()}
    actors={"HISTORICAL":set(),"LIVE":set()}
    seen=set()
    def native_event(ref,*,payload=False):
        if type(ref) is not str or not ref:raise ValueError("LAB_CONSTITUTIVE_NATIVE_REF")
        cols="eid,clock,actor_id,kind,previous_hash,chain_hash"
        if payload:cols+=",payload"
        row=conn.execute("SELECT "+cols+" FROM events WHERE world_id=? AND eid=?",(wid,ref)).fetchone()
        if row is None:raise ValueError("LAB_CONSTITUTIVE_NATIVE_EVENT_MISSING")
        return row
    def check_step(ref):
        evt=native_event(ref,payload=True)
        if evt[3]!="ACTOR_LIFE_TRANSITION" or ref in seen:
            raise ValueError("LAB_CONSTITUTIVE_STEP_BINDING")
        seen.add(ref)
        return evt,json.loads(evt[6])["payload"]
    def interval_tally(g,interval,before,after,readset):
        if interval is None:return
        if type(interval) is not dict:raise ValueError("LAB_CONSTITUTIVE_INTERVAL_SHAPE")
        segments=interval["segments"] if set(interval)=={"segments"} else [interval]
        if type(segments) is not list or not segments:
            raise ValueError("LAB_CONSTITUTIVE_INTERVAL_SEGMENTS")
        cursor=before
        for seg in segments:
            if type(seg) is not dict:raise ValueError("LAB_CONSTITUTIVE_INTERVAL_SEGMENT")
            ref=seg["receipt"];evt=native_event(ref,payload=True)
            if (ref in seen or evt[3]!="COMPRESSED_ORDINARY_LIFE" or evt[5] not in readset):
                raise ValueError("LAB_CONSTITUTIVE_INTERVAL_RECEIPT")
            seen.add(ref)
            payload=json.loads(evt[6])["payload"];p=payload["period"]
            if (canonical(p)!=canonical(seg["period"])
                    or canonical(payload["changes"])!=canonical(seg["effects"])
                    or payload.get("no_unwritten_microevents") is not True
                    or p.get("resolution")!="AGGREGATE_MODELED"
                    or p.get("cannot_warrant")!="UNRECORDED_SPECIFIC_OCCURRENCE"
                    or type(p["start"]) is not int or type(p["end"]) is not int
                    or p["start"]!=cursor or p["end"]!=evt[1] or p["end"]<=cursor
                    or p["end"]>after):
                raise ValueError("LAB_CONSTITUTIVE_INTERVAL_CHAIN")
            duration=p["end"]-cursor;cursor=p["end"]
            active=_evidence_count(p,"processes")
            if active is None:raise ValueError("LAB_CONSTITUTIVE_INTERVAL_PROCESSES")
            withheld=sum(_evidence_count(p,k) or 0 for k in
                ("structurally_withheld_processes","bodily_withheld_processes",
                 "situationally_withheld_processes"))
            changes=payload["changes"]
            if type(changes) is not dict or any(type(v) is not list for v in changes.values()):
                raise ValueError("LAB_CONSTITUTIVE_AGGREGATE_EFFECTS")
            g["material_interval_segments"]+=1
            g["material_interval_clock_ticks"]+=duration
            g["material_active_segments_clock_ticks"]+=duration if active else 0
            g["material_no_active_process_clock_ticks"]+=0 if active else duration
            g["material_reported_withholding_segments_clock_ticks"]+=duration if withheld else 0
            g["material_active_process_rows"]+=active
            g["material_withheld_process_rows"]+=withheld
            g["aggregate_practice_dose_rows"]+=_evidence_count(p,"supported_practice_doses") or 0
            g["aggregate_developmental_effect_rows"]+=sum(len(v) for v in changes.values())
    maximum=state["epoch"]+(1 if state["pending"] is not None else 0)
    import sqlite3
    history=groups["HISTORICAL"]
    for p in sorted(life.directory.glob("epoch-*")):
        if not p.is_dir() or not re.fullmatch("epoch-[0-9]{6}",p.name) or int(p.name[6:])>maximum:
            raise ValueError("LAB_CONSTITUTIVE_UNEXPECTED_EPOCH")
        path=p/"ops.sqlite"
        if not path.exists():continue
        with sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True) as db:
            for op,raw in db.execute("SELECT id,result FROM operations ORDER BY rowid"):
                if raw is None:history["held_or_unresolved_operations"]+=1;continue
                row=json.loads(raw);c=row["consequences"];o=row["objective"]
                before,after=row["before"],row["after"]
                if (row["operation_id"]!=op or row["status"]!="REALIZED"
                    or row["receipt_ref"]!=o["native_receipt"]
                    or c["native_chain_hash"]!=after["state_hash"]
                    or type(before["clock"]) is not int or type(after["clock"]) is not int
                    or after["clock"]<before["clock"]
                    or type(c["remote_calls_during_event"]) is not int or c["remote_calls_during_event"]!=0):
                    raise ValueError("LAB_CONSTITUTIVE_HISTORICAL_RECEIPT")
                terminal=native_event(row["receipt_ref"])
                if terminal[5]!=after["state_hash"] or terminal[1]!=after["clock"]:
                    raise ValueError("LAB_CONSTITUTIVE_HISTORICAL_CHAIN")
                step=o.get("step_receipt")
                effects=c["developmental_effects"]
                if step is not None:
                    evt,payload=check_step(step)
                    if (evt[1]!=after["clock"] or evt[5] not in row["readset"]
                        or canonical(effects)!=canonical(payload["developmental_effects"])):
                        raise ValueError("LAB_CONSTITUTIVE_HISTORICAL_EFFECT_BINDING")
                    actors["HISTORICAL"].add(evt[2]);history["actor_life_transitions"]+=1
                elif effects:raise ValueError("LAB_CONSTITUTIVE_NO_STEP_EFFECTS")
                history["committed_operations"]+=1
                history["elapsed_owner_clock_ticks"]+=after["clock"]-before["clock"]
                history["interval_bearing_operations"]+=int(o.get("interval") is not None)
                interval_tally(history,o.get("interval"),before["clock"],after["clock"],row["readset"])
                history["historical_event_remote_calls_recorded"]+=c["remote_calls_during_event"]
                _constitutive_receipt_tally(history,c,effects)
    live=groups["LIVE"];path=life.directory/"live.sqlite"
    role_totals={k:Counter() for k in ("principal","other","unattributed","unpartitioned")}
    role_status=Counter()
    if path.exists():
        with sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True) as db:
            for raw, in db.execute("SELECT receipt FROM turns ORDER BY rowid"):
                row=json.loads(raw)
                # Reservations are not physical HTTP sends. Held receipts
                # retain their call expenditure and are not committed life.
                if row.get("provider_called") is True:
                    live["live_provider_reservations"]+=1
                    n=(row.get("transport_receipt") or {}).get("attempts")
                    if type(n) is int and n in (0,1):live["live_wire_attempts_known"]+=n
                    else:live["live_wire_attempts_unknown"]+=1
                if row.get("outcome")!="ACTUAL_TURN_COMMITTED":
                    live["held_or_unresolved_operations"]+=1;continue
                evt,payload=check_step(row["native_receipt"])
                if (evt[2]!=row["principal"] or evt[4]!=row["source"]
                    or evt[5]!=row["after_hash"] or row.get("provider_called") is not True):
                    raise ValueError("LAB_CONSTITUTIVE_LIVE_CHAIN")
                prior=conn.execute("SELECT clock FROM events WHERE world_id=? AND chain_hash=?",
                    (wid,row["source"])).fetchone()
                if prior is None or prior[0]>evt[1]:raise ValueError("LAB_CONSTITUTIVE_LIVE_CLOCK")
                live["committed_operations"]+=1;live["actor_life_transitions"]+=1
                live["elapsed_owner_clock_ticks"]+=evt[1]-prior[0];actors["LIVE"].add(evt[2])
                _constitutive_receipt_tally(live,row,payload["developmental_effects"])
                roles=local_task_role_evidence(row);role_status[roles["status"]]+=1
                for k in role_totals:role_totals[k].update(roles.get(k,{}))
    # R52 native ordinary segments never open a semantic turn reservation.
    # They are continuing life nevertheless. Read the existing operator
    # custody and reuse interval_tally against the actual immutable period.
    # Do not count detailed live turns twice.
    from continuing_life_r52 import acquired_period_evidence,recovery_period_realization
    world=life.rt.ledger.world(wid)[1];registry=world["routine_source_registry"]
    recovery_totals=Counter();recovery_refs=set();recovery_bound=recovery_legacy=recovery_unrepresented=0
    acquired=Counter();revisions=Counter()
    ordinary_receipts=ordinary_missing=zero_progress=operator_held=births=0
    for _,raw in life.db.execute("SELECT id,body FROM attempts ORDER BY id"):
        row=json.loads(raw)
        if row.get("operation") not in ("ABSENT_ACQUIRED_ORDINARY_INTERVAL","ABSENT_MIXED_SEGMENT"):continue
        if row.get("status")!="RETURNED":
            operator_held+=1;continue
        before,after=row["before"],row["after"]
        proof=row.get("ordinary_realization")
        if before==after:
            if proof is not None:raise ValueError("LAB_CONSTITUTIVE_ZERO_EVENT_PROOF")
            zero_progress+=1;continue
        evt=conn.execute("SELECT eid,clock,actor_id,kind,previous_hash,chain_hash,payload FROM events WHERE world_id=? AND chain_hash=?",(wid,after)).fetchone()
        prior=conn.execute("SELECT clock FROM events WHERE world_id=? AND chain_hash=?",(wid,before)).fetchone()
        if evt is None or prior is None or evt[4]!=before:
            raise ValueError("LAB_CONSTITUTIVE_MIXED_NATIVE_CHAIN")
        if evt[3]=="ACTOR_LIFE_TRANSITION":
            if proof is not None or evt[0] not in seen:
                raise ValueError("LAB_CONSTITUTIVE_MIXED_DETAIL_BINDING")
            continue
        if evt[3]=="FAMILY_CHILD_BORN":
            if proof is not None or evt[0] in seen or evt[1]!=prior[0]:
                raise ValueError("LAB_CONSTITUTIVE_MIXED_BIRTH_BINDING")
            seen.add(evt[0]);births+=1;live["committed_operations"]+=1
            continue
        if evt[3]!="COMPRESSED_ORDINARY_LIFE":
            raise ValueError("LAB_CONSTITUTIVE_MIXED_NATIVE_KIND")
        payload=json.loads(evt[6])["payload"];period=payload["period"]
        interval_tally(live,{"receipt":evt[0],"period":period,"effects":payload["changes"]},
                       prior[0],evt[1],[after])
        live["committed_operations"]+=1;live["interval_bearing_operations"]+=1
        live["elapsed_owner_clock_ticks"]+=evt[1]-prior[0]
        recovery=recovery_period_realization(period,world)
        if recovery is None:
            if proof is not None and "recovery_production" in proof:
                raise ValueError("LAB_CONSTITUTIVE_UNREPRESENTED_RECOVERY_PRODUCTION")
            recovery_unrepresented+=1
        elif proof is None or "recovery_production" not in proof:
            recovery_legacy+=1
        else:
            if recovery!=proof["recovery_production"]:
                raise ValueError("LAB_CONSTITUTIVE_RECOVERY_PRODUCTION_BINDING")
            refs={q["receipt"] for q in recovery["product_receipts"]}
            if refs&recovery_refs:raise ValueError("LAB_CONSTITUTIVE_DUPLICATE_RECOVERY_PRODUCTION")
            recovery_refs.update(refs);recovery_bound+=1
            recovery_totals.update({k:recovery[k] for k in ("modeled_labor_hours","requested_recovery_units",
                        "stock_input_consumed","recovery_output_units","input_shortfall_units")})
        if proof is None:
            ordinary_missing+=1;continue
        if (proof.get("native_receipt")!=evt[0] or proof.get("native_chain_hash")!=after
                or proof.get("remote_calls")!=0):
            raise ValueError("LAB_CONSTITUTIVE_ACQUIRED_ORDINARY_BINDING")
        tally=acquired_period_evidence(period,proof,registry);ordinary_receipts+=1
        revisions.update(tally.pop("acquired_revision_dispositions"));acquired.update(tally)
    live["local_task_role_evidence"]={"receipt_status_counts":dict(role_status),
        **{k:dict(v) for k,v in role_totals.items()},
        "scope":"COMMITTED_LIVE_LOCAL_TASKS_NOT_PROVIDER_CALLS_OR_ACTOR_ADEQUACY"}
    if recovery_bound or recovery_legacy:
        # Native owner performs the complete finite inventory/recovery
        # conservation check once per report, not once per source/actor.
        from .bodily_vulnerability import history as bodily_material_history
        bodily_material_history(world)
    live["finite_material_recovery_production"]={
        "receipt_bound_periods":recovery_bound,"legacy_periods_without_recovery_proof":recovery_legacy,
        "periods_without_native_recovery_production_field":recovery_unrepresented,
        "distinct_product_receipts":len(recovery_refs),
        "actual_receipted_quantities":{k:round(v,5) for k,v in recovery_totals.items()},
        "scope":"FINITE_MATERIAL_PRODUCTION_NOT_ACCESS_OR_BODILY_REPLENISHMENT_OR_INFERENCE_SAVINGS"}
    live["acquired_ordinary_reproduction"]={
        "receipt_bound_periods":ordinary_receipts,"legacy_periods_without_acquired_receipt":ordinary_missing,
        "zero_event_operator_returns":zero_progress,"unresolved_operator_attempts":operator_held,
        "conditional_birth_events":births,
        **{k:round(acquired[k],5) for k in ("acquired_offered_source_rows","acquired_settled_source_rows",
            "acquired_withheld_source_rows","acquired_supported_practice_actor_hours_model",
            "acquired_positive_practice_dose_rows","acquired_zero_practice_dose_rows")},
        "acquired_revision_dispositions":dict(revisions),
        "not_a_measure_of_quality_or_savings":True}
    for mode,g in groups.items():
        g["distinct_primary_actors"]=len(actors[mode])
        for k in ("local_semantic_tasks","conditional_routes"):g[k]=dict(g[k])
    if life.rt.ledger.latest_event()["chain_hash"]!=tail:
        raise ValueError("LAB_CONSTITUTIVE_NATIVE_CHANGED_DURING_READ")
    return {"schema":"RAWLSING_CONSTITUTIVE_CONTINUATION_EVIDENCE_V1",
        "scope":"SOURCEFREE_OWNER_RECEIPTS_NOT_FULL_PSYCHIC_OR_MODEL_ADEQUACY",
        "native_head":tail,"mode":state["mode"],"epoch":state["epoch"],
        "held":state["pending"] is not None or life.native()!=state["expected"],
        "groups":groups,
        "interpretation":{"historical_local_tasks":"LOCAL_POLICY_PROPOSALS_NOT_REMOTE_CALLS",
            "effects":"ACTUAL_OWNER_RECORDED_EFFECT_ROWS_NOT_NEW_FORM_COUNT_OR_QUALITY",
            "clock":"SUM_OF_RECEIPTED_OPERATION_SPANS_NOT_DAYS_OR_COMPLETE_WORLD_HISTORY",
            "material_intervals":"ACTUAL_NATIVE_AGGREGATE_MODELED_PERIODS_NOT_MICROEVENTS",
            "withholding":"REPORTED_WITHHOLDING_MAY_COEXIST_WITH_ACTIVE_PROCESS_IN_SAME_SEGMENT",
            "aggregate_effects":"NATIVE_AGGREGATE_CHANGES_NOT_EPISODIC_MEMORY_OR_MODEL_QUALITY",
            "routes":"POLICY_NOMINATIONS_NOT_ADMISSION_OR_INDEPENDENT_OTHER_CONSENT",
            "unrecorded_activity":"NOT_INFERRED_ABSENT",
            "provider_tokens_cost":"USE_SEPARATE_BOUND_BUDGET_REPORT"}}

def constitutive_continuation_report(life,*,sourcefree_attested=False):
    if sourcefree_attested is not True:raise ValueError("LAB_CONSTITUTIVE_SOURCEFREE_REQUIRED")
    with life.lock():
        return _constitutive_continuation_locked(life,life.load())


def continuing_life_economic_report(life,budget,*,include_constitutive=False):
    """Read existing operator/epoch/turn custody; no parallel ledger or dispatch.

    The allowance is still process-bound. A different or restarted allowance
    cannot masquerade as the one bound to this continuing-life instance.
    Missing owner links remain cost-bearing and visible.
    """
    if not isinstance(budget,LiveBudget):raise TypeError("LAB_BUDGET_REQUIRED")
    if type(include_constitutive) is not bool:raise ValueError("LAB_CONSTITUTIVE_REPORT_FLAG")
    with life.lock():
        binding=life.config.get("inference_binding")
        if not binding or binding.get("budget_identity")!=budget.identity:
            raise ValueError("LAB_CONTINUING_LIFE_BUDGET_BINDING")
        state=life.load()
        # A held resume may have created the next epoch before the operator
        # could commit its mode change. Read existing custody there too.
        maximum=state["epoch"]+(1 if state["pending"] is not None else 0)
        history=[];live=[]
        def read(path,table,order):
            if not path.exists():return []
            import sqlite3
            with sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True) as db:
                return [json.loads(row[0]) for row in db.execute(
                    "SELECT receipt FROM "+table+" ORDER BY "+order)]
        for p in sorted(life.directory.glob("epoch-*")):
            if not p.is_dir() or not re.fullmatch("epoch-[0-9]{6}",p.name) or int(p.name[6:])>maximum:
                raise ValueError("LAB_CONTINUING_LIFE_UNEXPECTED_EPOCH")
            history.extend(read(p/"ops.sqlite","checkpoint_attempts","id"))
        live=read(life.directory/"live.sqlite","turns","rowid")
        report=reconcile_budget_owner_receipts(budget,historical_receipts=history,live_receipts=live)
        from .wire_economy import summarize_owner_wire_receipts
        report["owner_wire_attribution"]=summarize_owner_wire_receipts(history,live)
        actual=life.native()
        report.update(operator={"mode":state["mode"],"epoch":state["epoch"],
            "pending":state["pending"],"held":state["pending"] is not None or actual!=state["expected"],
            "native_head":actual,"historical_receipts":len(history),"live_receipts":len(live),
            "owner_head":binding["owner_head"]})
        if include_constitutive:report["constitutive_continuation"]=_constitutive_continuation_locked(life,state)
        return report


# NEIGHBOR has an independently continuing native time/initiative owner.
# Read actual committed windows, not visitor-facing narrative or an invented
# second scheduler. Counts describe represented native records, not inferred
# psychology, hours of work, or remote model requests.
_NATIVE_WINDOW_PERIOD_FIELDS=(
    "care_period_refs","wage_period_refs","material_feeding_period_refs",
    "material_feeding_shortfall_refs","material_self_meal_period_refs",
    "material_self_meal_shortfall_refs","material_purchase_period_refs",
    "food_production_period_refs","household_support_settlement_refs",
    "institutional_supply_boundary_refs","recovery_production_period_refs","elapsed_human_offer_commitment_refs",
    "elapsed_meeting_refs","material_wear_refs",
)

def native_interval_evidence(runtime,start_hash,end_hash,*,sourcefree_attested=False):
    """Read an exact start-exclusive/end-inclusive native owner interval.

    Sourcefree local laboratory only. No actor names, signs, motives, source
    handles, private history or event payloads returned. Never infer a model
    call count from committed events. Native chain verification is a
    separate integrity cost, not part of production scheduling.
    """
    if sourcefree_attested is not True:raise ValueError("LAB_NATIVE_WINDOW_ATTESTATION")
    if any(type(x) is not str or not re.fullmatch("[0-9a-f]{64}",x)
           for x in (start_hash,end_hash)):raise ValueError("LAB_NATIVE_WINDOW_HASH")
    verified=runtime.verify()
    if verified.get("valid") is not True:raise ValueError("LAB_NATIVE_WINDOW_INVALID")
    tail=verified["last_hash"];db=runtime.ledger.conn;wid=runtime.world_id
    def anchor(h):
        rows=db.execute("SELECT seq,clock,world_id FROM events WHERE chain_hash=?",(h,)).fetchall()
        if len(rows)!=1 or rows[0][2]!=wid:raise ValueError("LAB_NATIVE_WINDOW_ANCHOR")
        return rows[0]
    start,end=anchor(start_hash),anchor(end_hash)
    if end[0]<start[0] or end[1]<start[1]:raise ValueError("LAB_NATIVE_WINDOW_ORDER")
    n=0;prior=start_hash;clock=start[1];actors=set()
    kinds=Counter();status=Counter();selection=Counter()
    result={"schema":"RAWLSING_NATIVE_INTERVAL_EVIDENCE_V1",
        "scope":"SOURCEFREE_NATIVE_OWNER_WINDOW_NOT_VISITOR_REPORT_OR_MODEL_ADEQUACY",
        "start_chain_hash":start_hash,"end_chain_hash":end_hash,
        "elapsed_modeled_clock_ticks":end[1]-start[1],
        "aggregate_interval_count":0,"aggregate_interval_ticks":0,
        "aggregate_active_ticks":0,"aggregate_no_active_process_ticks":0,
        "aggregate_withheld_process_rows":0,"aggregate_active_process_rows":0,
        "aggregate_developmental_effect_rows":0,"actor_life_transitions":0,
        "actor_transition_developmental_effect_rows":0,"distinct_primary_actors":0,
        "human_contribution_rows":0,"human_performed_contribution_rows":0,
        "committed_event_count":0,"remote_model_calls":None,
        "note":"Counts reflect represented native receipts, not absence of unrepresented life or causal equivalence."}
    refs={k:None for k in _NATIVE_WINDOW_PERIOD_FIELDS}
    known={"ACTOR_LIFE_TRANSITION","COMPRESSED_ORDINARY_LIFE","NEIGHBOR_USER_CONTRIBUTION",
           "SOURCE_SEAL","FAMILY_CONCEPTION","FAMILY_BIRTH"}
    for eid,c,aid,k,raw,prev,h,w in db.execute(
            "SELECT eid,clock,actor_id,kind,payload,previous_hash,chain_hash,world_id "
            "FROM events WHERE seq>? AND seq<=? ORDER BY seq",(start[0],end[0])):
        if w!=wid or prev!=prior or type(c) is not int or c<clock:
            raise ValueError("LAB_NATIVE_WINDOW_CHAIN")
        envelope=json.loads(raw);p=envelope["payload"]
        if type(p) is not dict:raise ValueError("LAB_NATIVE_WINDOW_PAYLOAD")
        n+=1;kinds[k if k in known else "OTHER_NATIVE_EVENT"]+=1
        if k=="COMPRESSED_ORDINARY_LIFE":
            period=p["period"];changes=p["changes"]
            if (period.get("resolution")!="AGGREGATE_MODELED" or
                    p.get("no_unwritten_microevents") is not True or
                    period.get("cannot_warrant")!="UNRECORDED_SPECIFIC_OCCURRENCE" or
                    period.get("start")!=clock or period.get("end")!=c or c<=clock):
                raise ValueError("LAB_NATIVE_WINDOW_AGGREGATE")
            active=_evidence_count(period,"processes")
            if active is None:raise ValueError("LAB_NATIVE_WINDOW_PROCESSES")
            withheld=sum(_evidence_count(period,x) or 0 for x in
                ("structurally_withheld_processes","bodily_withheld_processes","situationally_withheld_processes"))
            if type(changes) is not dict or any(type(v) is not list for v in changes.values()):
                raise ValueError("LAB_NATIVE_WINDOW_AGGREGATE_CHANGES")
            result["aggregate_interval_count"]+=1
            result["aggregate_interval_ticks"]+=c-clock
            result["aggregate_active_ticks"]+=c-clock if active else 0
            result["aggregate_no_active_process_ticks"]+=0 if active else c-clock
            result["aggregate_active_process_rows"]+=active
            result["aggregate_withheld_process_rows"]+=withheld
            result["aggregate_developmental_effect_rows"]+=sum(len(v) for v in changes.values())
            for field in refs:
                if field not in period:continue
                rows=period[field]
                if type(rows) is not list or any(type(r) is not str or not r for r in rows):
                    raise ValueError("LAB_NATIVE_WINDOW_PERIOD_REFS")
                if refs[field] is None:refs[field]=set()
                refs[field].update(rows)
        elif k=="ACTOR_LIFE_TRANSITION":
            if type(aid) is not str or not aid:raise ValueError("LAB_NATIVE_WINDOW_ACTOR")
            actual=p.get("actual",{});effects=p.get("developmental_effects")
            if type(actual) is not dict or type(effects) is not dict or any(type(v) is not list for v in effects.values()):
                raise ValueError("LAB_NATIVE_WINDOW_TRANSITION")
            result["actor_life_transitions"]+=1;actors.add(aid)
            outcome=actual.get("status")
            status[outcome if outcome in ("PERFORMED","PARTIAL","BLOCKED","REFUSED") else "OTHER_OR_UNREPRESENTED"]+=1
            grade=p.get("actor_selection_grade")
            selection["INJECTED" if grade=="INJECTED_NOT_NATIVE_ACTOR_CHOICE" else
                      "OTHER_RECORDED_SELECTION" if type(grade) is str else "UNREPRESENTED"]+=1
            result["actor_transition_developmental_effect_rows"]+=sum(len(v) for v in effects.values())
        elif k=="NEIGHBOR_USER_CONTRIBUTION":
            result["human_contribution_rows"]+=1
            result["human_performed_contribution_rows"]+=int(p.get("performed") is True)
        prior=h;clock=c
    if prior!=end_hash or clock!=end[1] or runtime.ledger.latest_event()["chain_hash"]!=tail:
        raise ValueError("LAB_NATIVE_WINDOW_CHANGED_OR_INCOMPLETE")
    result.update(committed_event_count=n,distinct_primary_actors=len(actors),
                  event_kind_counts=dict(kinds),actor_outcomes=dict(status),
                  actor_selection_grades=dict(selection),
                  unique_represented_aggregate_refs={k:None if v is None else len(v) for k,v in refs.items()})
    return result


def save_report(path,report):
    _local_write(path,report)
