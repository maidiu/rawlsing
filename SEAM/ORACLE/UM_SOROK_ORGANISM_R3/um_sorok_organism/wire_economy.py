"""Content-free exact canonical request accounting; not tokens or billing."""
import json
from .types import canonical

TOP=frozenset(("context","previous","principal_packet","peer_tips","actor_source_packet",
    "checkpoint_context_references","checkpoint_situated_references","principal_exact_aliases","principal_reconstructed_fields",
    "same_call_exact_aliases","reconstructed_fields"))
CONTEXT=frozenset(("actor_contexts","selected_exact_analytic_reads","conditional_family_sources_analyst_only",
    "qualified_routine_windows","prior_generation_and_live_ancestry","period_refs"))
ACTOR=frozenset(("current_situated","accessible_memories","projects","analyst_only_historical_orientations",
    "exact_analytic_domain_index","possible_ends","recent_lived_source_refs","accessible_memory_projection",
    "body","location","role","age_days","situated_wire_values"))
PREVIOUS=frozenset(("events","batch_id","history_hash","event_ids"))
TIP=frozenset(("situated","accessible","options","private_rehearsal_options","private_comparison_options","possible_end_trials",
    "focal_encounter_options","undertaking_attention_options","correspondence_attention_options",
    "historical_psychodynamic_context","selected_constitution","actor","current_situated"))
NESTED={"context":CONTEXT,"context.actor_contexts":ACTOR,"previous":PREVIOUS,
        "principal_packet":TIP,"actor_source_packet":TIP}
FIELDS=("instruction_utf8_bytes","user_utf8_bytes","instruction_json_escape_bytes",
        "user_json_escape_bytes","protocol_envelope_bytes")
TASKS=frozenset(("actor_attempt","development","adult_constructor","blind_adult_interview",
    "expression","family_pathway_selection","developmental_checkpoint","live_conditional_turn"))
def n(x):return len(canonical(x).encode("utf-8"))
def add(target,source):
    for k,v in source.items():target[k]=target.get(k,0)+v
def partition(obj,allowed):
    if type(obj) is not dict:return {"other_fields":n(obj)}
    d={"object_structure":2+max(0,len(obj)-1)}
    for k,v in obj.items():
        label=k if k in allowed else "other_fields"
        d[label]=d.get(label,0)+n(k)+1+n(v)
    if sum(d.values())!=n(obj):raise ValueError("WIRE_SECTION_ACCOUNTING")
    return d
def actors_partition(actors):
    if type(actors) is not dict:return {"other_fields":n(actors)}
    d={"roster_structure":2+max(0,len(actors)-1)}
    for k,v in actors.items():
        d["roster_structure"]+=n(k)+1
        add(d,partition(v,ACTOR))
    if sum(d.values())!=n(actors):raise ValueError("WIRE_ACTOR_ACCOUNTING")
    return d

def wire_attribution(wire):
    total=n(wire);unknown={"grade":"UNCLASSIFIED","request_body_bytes":total}
    if type(wire) is not dict:return unknown
    m=wire.get("messages")
    if type(m) is not list or any(type(x) is not dict for x in m):return unknown
    if "system" in wire and len(m)==1 and m[0].get("role")=="user":
        system,user=wire["system"],m[0].get("content")
    elif "system" not in wire and len(m)==2 and [x.get("role") for x in m]==["system","user"]:
        system,user=(x.get("content") for x in m)
    else:return unknown
    if type(system) is not str or type(user) is not str:return unknown
    s,u=len(system.encode("utf-8")),len(user.encode("utf-8"))
    se,ue=n(system)-2-s,n(user)-2-u
    envelope=total-s-u-se-ue
    if min(se,ue,envelope)<0:raise ValueError("WIRE_ATTRIBUTION_NEGATIVE")
    r={"grade":"EXACT_CANONICAL_HTTP_BODY","request_body_bytes":total,
       "instruction_utf8_bytes":s,"user_utf8_bytes":u,"instruction_json_escape_bytes":se,
       "user_json_escape_bytes":ue,"protocol_envelope_bytes":envelope}
    try:
        packet=json.loads(user)
        if canonical(packet)!=user:return r
    except (ValueError,RecursionError):return r
    r["user_packet_sections"]=partition(packet,TOP)
    detail={}
    if type(packet) is dict:
        for field in ("context","previous","principal_packet","actor_source_packet"):
            if field in packet:detail[field]=partition(packet[field],NESTED[field])
        ctx=packet.get("context")
        if type(ctx) is dict and "actor_contexts" in ctx:
            detail["context.actor_contexts"]=actors_partition(ctx["actor_contexts"])
    r["nested_value_sections"]=detail
    return r

def _valid_sections(d,allowed):
    return (type(d) is dict and not set(d)-(allowed|{"other_fields","object_structure","roster_structure"})
            and all(type(v) is int and v>=0 for v in d.values()))
def summarize_wire_receipts(receipts):
    """Group actual final-compiler receipts; nested totals overlap parents.
    Attempted bytes are not evidence of received requests or charges.
    """
    groups={}
    for r in receipts:
        if type(r) is not dict:raise ValueError("WIRE_RECEIPT_OBJECT")
        task=r.get("task")
        task=task if type(task) is str and task in TASKS else "UNCLASSIFIED"
        mode=r.get("checkpoint_mode")
        mode=mode if mode in ("BOOTSTRAP","ORDINARY","TERMINAL") else "NOT_APPLICABLE"
        transport=r.get("transport")
        transport=transport if transport in ("MOCK","HTTPS") else "UNKNOWN"
        key=task+"/"+mode+"/"+transport
        t=groups.setdefault(key,{"receipts":0,"attempts":0,"preflight_refused":0,
            "unknown_attempts":0,"unattributed":0,"unknown_packet_sections":0,
            "compiled_body_bytes":0,"attempted_body_bytes":0,
            "body_components":{k:0 for k in FIELDS},"packet_sections":{},"nested_value_sections":{}})
        t["receipts"]+=1
        attempts=r.get("attempts")
        if type(attempts) is not int or attempts not in (0,1):
            t["unknown_attempts"]+=1;attempts=None
        else:t["attempts"]+=attempts
        if attempts==0 and r.get("budget_disposition") in ("PREFLIGHT_REFUSED","CONCURRENT_REFUSED"):
            t["preflight_refused"]+=1
        a=r.get("wire_attribution")
        if type(a) is not dict or a.get("grade")!="EXACT_CANONICAL_HTTP_BODY":
            t["unattributed"]+=1;continue
        total=a.get("request_body_bytes")
        if (type(total) is not int or total<0 or total!=r.get("request_bytes")
                or any(type(a.get(k)) is not int or a[k]<0 for k in FIELDS)
                or sum(a[k] for k in FIELDS)!=total):raise ValueError("WIRE_RECEIPT_ACCOUNTING")
        t["compiled_body_bytes"]+=total
        if attempts==1:t["attempted_body_bytes"]+=total
        add(t["body_components"],{k:a[k] for k in FIELDS})
        sections=a.get("user_packet_sections")
        if sections is None:t["unknown_packet_sections"]+=1;continue
        if not _valid_sections(sections,TOP) or sum(sections.values())!=a["user_utf8_bytes"]:
            raise ValueError("WIRE_RECEIPT_PACKET_SECTIONS")
        add(t["packet_sections"],sections)
        detail=a.get("nested_value_sections",{})
        if type(detail) is not dict:raise ValueError("WIRE_RECEIPT_NESTED_SECTIONS")
        for path,values in detail.items():
            if path not in NESTED or not _valid_sections(values,NESTED[path]):
                raise ValueError("WIRE_RECEIPT_NESTED_SECTIONS")
            add(t["nested_value_sections"].setdefault(path,{}),values)
    return {"grade":"COMPILED_REQUEST_BODY_BYTES_NOT_TOKENS_OR_BILLING","groups":groups}
