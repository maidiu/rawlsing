"""P2 recursion -> modern continuing organism, provisional sourcefree owner port.

The inherited RecursionCycle/BatchEngine still own call custody, order and
interruption holds. ConstitutiveRuntime still owns every actual world/actor
transition. A checkpoint proposes conditional actor-local policies, never
world outcomes or pre-issued future references. No remote call inside a step.
"""
from collections import Counter
from dataclasses import asdict
import hashlib
from inspect import signature
import fcntl
import json
from math import isfinite
from pathlib import Path
import sqlite3
import sys
from time import perf_counter_ns

P2 = Path(__file__).resolve().parents[3] / "WORKER_RETURNS/SOROK-DEVELOPMENTAL-RECURSION-ENGINE-R1"
if str(P2) not in sys.path:
    sys.path.insert(0, str(P2))
from developmental_recursion.contracts import (
    StateIdentity, RealizedEvent, RecursionRefusal, canonical, detached, digest)
from developmental_recursion.engine import BatchEngine
from developmental_recursion.model_cycle import RecursionCycle
from um_sorok_organism.semantics import HeuristicSemanticProvider, ValidatingSemanticService
from um_sorok_organism.historical_parent_bridge import (
    FAMILY_SOURCE, situated_family_pathways, family_encounter_evidence)
from um_sorok_organism.plural_care_paths import choose_one_grounded_plural_acquisition
from um_sorok_organism.relational_metabolism import RELATIONS, POLARITIES, link_ref

GRADE = "PROVISIONAL_SOURCEFREE_MODERN_GENERATION_PORT_NOT_NATIVE_OR_MODEL_ADEQUACY"
MAX_TEXT = 512
MAX_POLICY_ITEMS = 24
# Existing native fields, not a new psychological schema.
ANALYTIC_DOMAINS = (
    "forms","links","projects","activity_links","composition_methods","relational_motifs",
    "possible_ends","functional_bindings","historical_orientations","self_model",
    "expectations","memories","co_regulation_orientations","joint_practices",
    "care_practical_commitments","cultural_reference_practices","vocal_coordination_practices",
    "material_investments","power_exercises","lived_genesis_episodes","evidence_paths",
    "activity_history","participation_history","notice_exposures","object_encounters",
    "practice_exposures","undergone_care_periods","experienced_care_events",
    "performed_feeding_events","institutional_expectations","material_dependency_encounters",
    "labor_dependency_encounters","care_contribution_episodes","cultural_demonstrations",
    "vocal_turn_experiences","traces","other_models","history_refs")
MAX_ANALYTIC_READS = 12
MAX_ANALYTIC_BYTES = 256*1024
MAX_DOMAIN_PAGE=32
MAX_DOMAIN_SELECT=8
# Explicit native attributes; no free-text match, inferred relevance, arbitrary
# nested traversal, or cross-actor join. Each full returned row is exact.
SELECT_FIELDS={
    "co_regulation_orientations":({"id","actor","caregiver_ref","origin_event","experience_ref","status","scope_location","interpretation_phase"},{"source_care_period_refs","source_lived_care_event_refs","response_history.id","response_history.event_ref","response_history.received_sign_ref","interpretation_history.event_ref","interpretation_history.changed_at_event","interpretation_history.new_lived_response_ref","interpretation_history.personally_lived_care_ref"}),
    "material_investments":({"id","actor","material_object_ref","orientation","origin_event","experience_ref","status","material_revision_basis.prior_investment_ref","material_revision_basis.later_inspection.event_ref","open_material_basis.later_inspection.event_ref"},{"source_personal_encounter_refs"}),
    "memories":({"id","status","experience"},{"origin","cue_terms"}),
    "traces":({"id","status","experience"},{"origin","cue_terms"}),
    "lived_genesis_episodes":({"id","actor","event_ref","experience_ref","location","actor_felt_attempt","selection_source"},{"received_sign_refs","received_sign_tags","selected_project_refs"}),
    "evidence_paths":({"event","experience_ref","own_action","purpose_status","situated_coactivation_analytic_only.id","pre_world_operative_policy_witness_analytic_only.relational_coenactment.id","pre_world_operative_policy_witness_analytic_only.relational_coenactment.motif_ref"},{"received_cue_refs","selected_project_refs"}),
    "historical_orientations":({"id","actor","location","origin_event","origin_experience_ref","operation","orientation_mode"},{"coexperienced_other_refs"}),
    "power_exercises":({"id","actor","operation","event_ref","experience_ref","encounter_location","attempt_status_analyst_receipt"},set()),
    "projects":({"id","status","addressed_party_ref"},{"means"}),
    # Actual anticipations, not a derived inventory of actor self-knowledge.
    "expectations":({"id","project_id","state","origin_event","origin_experience_ref"},set()),
    "forms":({"id","kind","lifecycle"},{"origin","cues","enables"}),
    # Standing relations and their past are not the situated current.
    "links":({"id","source","target","relation"},
             {"origin","contexts","relational_history.event","contextual_revaluations.event_ref"}),
    "relational_motifs":({"id","status","experience_ref","witnessed_source_actor_ref","coactivation_origin.earlier_receipt_ref","coactivation_origin.current_receipt_ref"},
             {"source_forms","origin","cue_terms","locations","motif_history.event","coactivation_effect_revisions.id","coactivation_effect_revisions.basis.event_ref","coactivation_effect_revisions.basis.receipt_ref"}),
}
# Only these native owner revision references are selectable; no general path
# traversal or inference over historical meanings. Return the whole owner row.
SELECT_HISTORY_MEMBERS={
    "co_regulation_orientations":{
        "response_history.id":("response_history","id"),
        "response_history.event_ref":("response_history","event_ref"),
        "response_history.received_sign_ref":("response_history","received_sign_ref"),
        "interpretation_history.event_ref":("interpretation_history","event_ref"),
        "interpretation_history.changed_at_event":("interpretation_history","changed_at_event"),
        "interpretation_history.new_lived_response_ref":("interpretation_history","new_lived_response_ref"),
        "interpretation_history.personally_lived_care_ref":("interpretation_history","personally_lived_care_ref"),
    },
    "links":{"relational_history.event":("relational_history","event"),
             "contextual_revaluations.event_ref":("contextual_revaluations","event_ref")},
    "relational_motifs":{"motif_history.event":("motif_history","event"),
                         "coactivation_effect_revisions.id":("coactivation_effect_revisions","id"),
                         "coactivation_effect_revisions.basis.event_ref":("coactivation_effect_revisions","basis","event_ref"),
                         "coactivation_effect_revisions.basis.receipt_ref":("coactivation_effect_revisions","basis","receipt_ref")},
}
SELECT_SCALAR_PATHS={
    "material_investments":{
        "material_revision_basis.prior_investment_ref":("material_revision_basis","prior_investment_ref"),
        "material_revision_basis.later_inspection.event_ref":("material_revision_basis","later_inspection","event_ref"),
        "open_material_basis.later_inspection.event_ref":("open_material_basis","later_inspection","event_ref"),
    },
    "relational_motifs":{k:("coactivation_origin",k.split(".")[-1]) for k in
                         ("coactivation_origin.earlier_receipt_ref","coactivation_origin.current_receipt_ref")},
    "evidence_paths":{
        "situated_coactivation_analytic_only.id":("situated_coactivation_analytic_only","id"),
        "pre_world_operative_policy_witness_analytic_only.relational_coenactment.id":("pre_world_operative_policy_witness_analytic_only","relational_coenactment","id"),
        "pre_world_operative_policy_witness_analytic_only.relational_coenactment.motif_ref":("pre_world_operative_policy_witness_analytic_only","relational_coenactment","motif_ref"),
    },
}
RECENT_ACCESSIBLE_MEMORY=16

def exact_named_path(row,path):
    for key in path:
        if type(row) is not dict:return None
        row=row.get(key)
    return row

def exact_select_scalar(row,domain,field,value):
    actual=exact_named_path(row,SELECT_SCALAR_PATHS.get(domain,{}).get(field,(field,)))
    return type(actual) is str and actual==value

def exact_select_member(row,domain,field,value):
    path=SELECT_HISTORY_MEMBERS.get(domain,{}).get(field)
    if path is None:
        values=row.get(field)
        return type(values) is list and value in values
    history=row.get(path[0])
    return type(history) is list and any(
        type(actual:=exact_named_path(version,path[1:])) is str and actual==value for version in history)


def analytic_domain_metadata(value):
    """Exact P2 canonical digest and byte length from one encoding."""
    encoded=canonical(value).encode("utf-8")
    return {"count":len(value) if isinstance(value,(dict,list)) else None,
            "digest":hashlib.sha256(encoded).hexdigest(),"bytes":len(encoded)}

def analytic_row_metadata(ref,value,unique):
    encoded=canonical(value).encode("utf-8")
    return {"row_ref":ref,"row_digest":hashlib.sha256(encoded).hexdigest(),
            "bytes":len(encoded),"unique":unique}

def exact_selected_domain_rows(value,domain,equals,contains,offset,limit):
    require(domain in SELECT_FIELDS,"GEN_SELECT_DOMAIN")
    eqfields,listfields=SELECT_FIELDS[domain]
    require(type(equals) is dict and type(contains) is dict and
            1<=len(equals)+len(contains)<=4 and set(equals)<=eqfields and set(contains)<=listfields and
            all(text(v,512) for v in (*equals.values(),*contains.values())),
            "GEN_SELECT_PREDICATE")
    require(type(offset) is int and offset>=0 and type(limit) is int and 1<=limit<=MAX_DOMAIN_SELECT,
            "GEN_SELECT_BOUNDS")
    rows=exact_domain_rows(value);counts=Counter(k for k,_ in rows)
    def matches(v):
        return (type(v) is dict and all(exact_select_scalar(v,domain,k,x) for k,x in equals.items())
                and all(exact_select_member(v,domain,k,x) for k,x in contains.items()))
    found=[(k,v) for k,v in rows if matches(v)]
    require(offset<=len(found),"GEN_SELECT_OFFSET")
    # An ambiguous identity is never silently selected by position.
    require(all(counts[k]==1 for k,_ in found),"GEN_SELECT_AMBIGUOUS_ROW")
    page=found[offset:offset+limit]
    native_counts=Counter(link_ref(v) for _,v in rows) if domain=="links" else Counter()
    if domain=="links":
        require(all(native_counts[link_ref(v)]==1 for _,v in found),"GEN_SELECT_AMBIGUOUS_RELATION")
    return {"domain_count":len(rows),"matched_count":len(found),"offset":offset,"limit":limit,
            "next_offset":offset+limit if offset+limit<len(found) else None,
            "rows":[{"row_ref":k,"row_digest":digest(v),"value":detached(v),
                     **({"native_relation_ref":link_ref(v)} if domain=="links" else {})} for k,v in page],
            "exact_predicate_not_relevance_or_actor_access":True}


def exact_domain_rows(value):
    """Derived handles, not a second store or a claim of conscious access."""
    if isinstance(value,dict):
        return [("key:"+k,v) for k,v in sorted(value.items())]
    require(isinstance(value,list),"GEN_ROW_DOMAIN_NOT_COLLECTION")
    return [("id:"+v["id"] if isinstance(v,dict) and text(v.get("id"),512)
             else "digest:"+digest(v),v) for v in value]

def latest_native_event(runtime):
    # Joined owner provides a public bounded tail read. Preserve compatibility
    # with R63 without requiring or modifying its private storage methods.
    fn=getattr(runtime.ledger,"latest_event",None)
    return fn() if callable(fn) else runtime.ledger.events()[-1]

def require(ok, code):
    if not ok:
        raise RecursionRefusal(code)

def text(value, limit=MAX_TEXT):
    return isinstance(value,str) and bool(value.strip()) and len(value)<=limit

def exact_keys(value, required, optional=()):
    return isinstance(value,dict) and set(required)<=set(value)<=set(required)|set(optional)

def subset(row, match):
    return isinstance(row,dict) and all(k in row and (subset(row[k],v) if isinstance(v,dict) else row[k]==v) for k,v in match.items())

# These are existing actor-local opportunity rosters, not new perception or
# psychological authority. Match only stable, explicitly issued attributes.
ACTION_OPTION_MATCH_FIELDS = frozenset({"project_id","world_request","binding_status",
                                               "grounds_status","operation","received_destination_source","procurement_form_source","source_material_object_ref","genesis_family","productive_witness_attention","cross_object_attention_analytic_only","acquired_object_orientations","possible_end_ref","private_rehearsal_ref","counter_due_clock","offered_price","own_care_source_ref","selected_self_meal_source","selected_feeding_source","ordinary_course_basis_ref","hypothesized_difference","practice_ref"})
ATTENTION_POLICY_POOLS = {
    "undertaking_attention_options": ("undertaking_attention_id",
        frozenset(("counterpart_ref","source_kind","source_event_ref","commitment_ref","location"))),
    "correspondence_attention_options": ("correspondence_attention_id",
        frozenset(("message_ref","route_ref","sender_label","location"))),
    "focal_encounter_options": ("focal_encounter_id",
        frozenset(("counterpart_ref","encounter_kind","source_user_event_ref","location"))),
}
_COMPARISON_OBJECT_FIELDS={
    "ORDINARY_MEMORY":None,"ACTIVITY_AFFECT":"affect_ref",
    "RELATION":"relation_object","LIVED_AFFECT":"lived_affect_object","AFFECTIVE_MOTIF":"affective_motif_object",
}
_COMPARISON_OBJECT_KEYS={"RELATION":("source_form_ref","relation_ref","target_form_ref"),
                         "LIVED_AFFECT":("form_ref",),"AFFECTIVE_MOTIF":("motif_ref",)}

def private_comparison_selector_check(s):
    require(exact_keys(s,("object_kind",),("memory_ref","memory_event_ref","object_match"))
            and type(s["object_kind"]) is str and s["object_kind"] in _COMPARISON_OBJECT_FIELDS
            and all(text(s[k],512) for k in ("memory_ref","memory_event_ref") if k in s),
            "GEN_PRIVATE_COMPARISON_SELECTOR")
    kind=s["object_kind"];m=s.get("object_match")
    if "object_match" in s:
        if kind=="ACTIVITY_AFFECT":
            require(text(m,512),"GEN_PRIVATE_COMPARISON_OBJECT")
        else:
            require(kind in _COMPARISON_OBJECT_KEYS and type(m) is dict and bool(m)
                    and set(m)<=set(_COMPARISON_OBJECT_KEYS[kind])
                    and all(text(v,512) for v in m.values()),"GEN_PRIVATE_COMPARISON_OBJECT")
    # A broad kind-only nomination can be selected only if one current
    # source actually matches. Ambiguity never authorizes tie-breaking.

def private_comparison_matches(q,s):
    if type(q) is not dict:return False
    fields=[(kind,field) for kind,field in _COMPARISON_OBJECT_FIELDS.items()
            if field is not None and q.get(field) is not None]
    kind=s["object_kind"]
    if kind=="ORDINARY_MEMORY":
        if fields:return False
    elif len(fields)!=1 or fields[0][0]!=kind:return False
    if any(q.get(k)!=s[k] for k in ("memory_ref","memory_event_ref") if k in s):return False
    if "object_match" in s:
        v=q[fields[0][1]];m=s["object_match"]
        if not (subset(v,m) if type(m) is dict else v==m):return False
    return all(text(q.get(k),512) for k in ("rehearsal_id","memory_ref","memory_event_ref"))

def private_comparison_selection(policy,packet):
    if packet.get("requesting_actor") is not None:return None
    if not any(q.get("action")=="WAIT" for q in packet.get("options",[])):return None
    rows=packet.get("private_comparison_options",[])
    if type(rows) is not list:return None
    aid=packet.get("actor",{}).get("id")
    # Owner-local packets may omit a redundant row actor; explicit foreign
    # identity is never a valid match. Duplicated ids cannot become choices.
    if any(type(q) is not dict or q.get("actor",aid)!=aid for q in rows):return None
    choices=[[q for q in rows if private_comparison_matches(q,policy[k])]
             for k in ("primary","companion")]
    if any(len(q)!=1 for q in choices):return None
    a,b=choices[0][0],choices[1][0]
    if any(a[k]==b[k] for k in ("rehearsal_id","memory_ref","memory_event_ref")):return None
    if any(sum(q.get("rehearsal_id")==s["rehearsal_id"] for q in rows)!=1 for s in (a,b)):return None
    return {"task":"actor_attempt","action":"WAIT","private_rehearsal_id":a["rehearsal_id"],
            "private_rehearsal_companion_id":b["rehearsal_id"],
            "private_rehearsal_content":policy["meaning"]}

def private_reconstitution_meaning_check(v,match):
    # Semantic material only: the old form is selected, not supplied;
    # neither its historical receipts nor the new form's means are invented.
    require(exact_keys(v,("form","source_relations"),("operation","source_form_refs","source_order"))
            and v.get("operation","ADD_FORM") in ("ADD_FORM","DIFFERENTIATE")
            and exact_keys(match,(),("primary","companion")),
            "GEN_PRIVATE_RECONSTITUTION_SHAPE")
    for s in match.values():private_comparison_selector_check(s)
    f=v["form"]
    require(exact_keys(f,("id","kind","content","cues"),("access","strength"))
            and text(f["id"],120) and f["kind"] in ("MEDIATOR","TENSION","RELATIONAL_INVESTMENT")
            and text(f["content"],1024) and type(f["cues"]) is list and len(f["cues"])<=16
            and all(text(c,120) for c in f["cues"])
            and ("access" not in f or f["access"] in ("tacit","articulated","controlled"))
            and ("strength" not in f or type(f["strength"]) in (int,float)
                 and isfinite(f["strength"]) and 0<=f["strength"]<=1),"GEN_PRIVATE_RECONSTITUTION_FORM")
    rows=v["source_relations"]
    require(type(rows) is list and 1<=len(rows)<=4 and
            all(exact_keys(q,("source_form_ref","relation")) and text(q["source_form_ref"],512)
                and type(q["relation"]) is str and q["relation"] in
                   ("RECRUITS","SUPPORTS","ACTIVATES","REINFORCES","INHIBITS","SUPPRESSES","COMPETES") for q in rows)
            and len({q["source_form_ref"] for q in rows})==len(rows),
            "GEN_PRIVATE_RECONSTITUTION_RELATIONS")
    if "source_form_refs" in v:
        refs=v["source_form_refs"]
        require(type(refs) is list and 1<=len(refs)<=8 and all(text(q,512) for q in refs)
                and len(set(refs))==len(refs) and {q["source_form_ref"] for q in rows}<=set(refs),
                "GEN_PRIVATE_RECONSTITUTION_SOURCE_FORMS")
    if "source_order" in v:
        order=v["source_order"]
        require(type(order) is list and len(order)==2 and all(type(i) is int for i in order)
                and sorted(order)==[0,1],"GEN_PRIVATE_RECONSTITUTION_SOURCE_ORDER")

def private_reconstitution_candidate(packet,v,match):
    from um_sorok_organism.types import stable_id
    e=packet.get("experience",{});rec=packet.get("actual_private_rehearsal_analyst_only") or {}
    aid=packet.get("actor",{}).get("id");event=packet.get("evidence_path",{}).get("event")
    site=e.get("location");clock=e.get("clock")
    sel=e.get("own_practical_selection") or {}
    if (not text(aid) or not text(event,512) or not text(site,512) or type(clock) is not int
            or e.get("actor")!=aid or e.get("own_action")!="WAIT" or e.get("status")!="PERFORMED"
            or e.get("participated") is not True or not text(e.get("ref"),512)
            or sel.get("status")!="ACTOR_POLICY_PRACTICAL_ATTEMPT"
            or sel.get("selected_project_refs")!=[] or sel.get("possible_end_trial") is not None
            or rec.get("actor")!=aid or rec.get("event_ref")!=event or rec.get("experience_ref")!=e["ref"]
            or rec.get("clock")!=clock or rec.get("location")!=site or not text(rec.get("id"),512)
            or rec.get("private_activity_not_new_world_event") is not True
            or rec.get("no_new_perception_skill_or_permission") is not True):return None
    sources=rec.get("comparison_sources")
    if type(sources) is not list or len(sources)!=2:return None
    opts=[]
    for source in sources:
        if type(source) is not dict or not all(text(source.get(k),512) for k in ("memory_digest","path_digest","episode_digest")):return None
        q=source.get("option")
        if (type(q) is not dict or q.get("actor")!=aid or q.get("location")!=site
                or q.get("as_of_clock")!=clock-1 or
                not all(text(q.get(k),512) for k in ("memory_ref","memory_event_ref","memory_experience_ref","rehearsal_id"))
                or q["memory_event_ref"]==event):return None
        opts.append(q)
    if any(opts[0][k]==opts[1][k] for k in ("memory_ref","memory_event_ref","rehearsal_id")):return None
    for k,i in (("primary",0),("companion",1)):
        if k in match and not private_comparison_matches(opts[i],match[k]):return None
    forms=packet.get("actor_forms")
    if type(forms) is not dict:return None
    refs=v.get("source_form_refs",[q["source_form_ref"] for q in v["source_relations"]])
    if (v["form"]["id"] in forms or v["form"]["id"] in refs
            or any(type(forms.get(r)) is not dict or forms[r].get("actor")!=aid for r in refs)):return None
    # The comparison owner already retains exact personally lived episode
    # witnesses. Derive their existing native identities from the same
    # actor/event/experience triple, not a reconstructed autobiography.
    prior=[stable_id("personally_lived_genesis_episode",{"actor":aid,"event":q["memory_event_ref"],
                  "experience":q["memory_experience_ref"]}) for q in opts]
    order=v.get("source_order",[0,1])
    return {"kind":v.get("operation","ADD_FORM"),"form":{**detached(v["form"]),"enables":[],"scope":{"locations":[site]}},
            "formation_basis":{"experience_ref":e["ref"],"cue_refs":[],"prior_episode_refs":[prior[i] for i in order],
                 "source_form_refs":detached(refs),"private_comparison_ref":rec["id"]},
            "source_links":[{**detached(q),"direction":"FROM_NEW_FORM"} for q in v["source_relations"]]}

# Current receipt constructors are distinct from a list of prospective
# possibilities. They never produce an occurrence, perception or comparison.
# All three are the same MEMORY construction with noninterchangeable
# existing owner receipts. No message, promise, or remembered meaning is
# made true by a successful attention operation.
ATTENTION_MEMORY_CONSTRUCTS = {
    "FOCAL_MEMORY": ("focal_encounter","focal_encounter_ref",None,
                     frozenset(("counterpart_ref","encounter_kind"))),
    "UNDERTAKING_MEMORY": ("undertaking_attention","undertaking_attention_ref",
                          "actual_undertaking_attention_analyst_only",
                          frozenset(("counterpart_ref","source_kind","commitment_ref","source_event_ref"))),
    "CORRESPONDENCE_MEMORY": ("correspondence_attention","correspondence_attention_ref",
                             "actual_correspondence_attention_analyst_only",
                             frozenset(("message_ref","route_ref","sender_label"))),
}
# Existing native ADD_FORM supports formation from a personally received
# sign during actual exercise. This is a narrow semantic carrier for
# ordinary material/cultural exercise, not a new source or form owner.
MATERIAL_EXERCISE_OPERATIONS = frozenset(("INSPECT","TURN_OBJECT","MARK_OBJECT"))
RECEIPT_CONSTRUCTS = (*ATTENTION_MEMORY_CONSTRUCTS,"MATERIAL_EXERCISE_FORM","PRIVATE_PRODUCT_MEMORY","CONTEXTUAL_MEANING_FORM")

# These fields are the existing world-backed issuers, in runtime order.
# Do not create a parallel contextual formation owner.
CONTEXTUAL_MEANING_OFFER_FIELDS={
    "HOUSEHOLD_PURCHASE_REORGANIZATION":"historically_possible_household_purchase_reorganizations",
    "PROCUREMENT_FORMED_INQUIRY":"historically_possible_procurement_formed_inquiries",
    "PUBLIC_DESTINATION_ARRIVAL":"historically_possible_public_destination_arrivals",
    "STOCK_INPUT_CHANGE":"historically_possible_stock_input_changes",
    "STOCK_CIRCULATION_RESULT":"historically_possible_stock_circulation_results",
}

def contextual_meaning_operations():
    from um_sorok_organism import historical_formation as owner
    operations=getattr(owner,"CONTEXTUAL_MEANING_OPERATIONS",{})
    if not callable(getattr(owner,"issued_contextual_meaning",None)):return {}
    return {k:operations[k] for k in CONTEXTUAL_MEANING_OFFER_FIELDS if k in operations}

def contextual_meaning_check(v,m):
    require(exact_keys(m,("source_family",),("location","prior_episode_ref","source_form_ref","prior_episode_count"))
            and m["source_family"] in CONTEXTUAL_MEANING_OFFER_FIELDS
            and all(text(m[k],512) for k in ("location","prior_episode_ref","source_form_ref") if k in m)
            and ("prior_episode_count" not in m or type(m["prior_episode_count"]) is int and 1<=m["prior_episode_count"]<=16)
            and exact_keys(v,("form",),("locations",)),"GEN_CONTEXTUAL_MEANING_MATCH")
    if "locations" in v:
        sites=v["locations"]
        require(type(sites) is list and 1<=len(sites)<=16 and all(text(x,512) for x in sites)
                and len(set(sites))==len(sites),"GEN_CONTEXTUAL_MEANING_LOCATIONS")
    f=v["form"]
    require(exact_keys(f,("id","content","cues","access"),("strength",))
            and text(f["id"],120) and text(f["content"],1024)
            and type(f["cues"]) is list and 1<=len(f["cues"])<=16
            and all(text(t,120) for t in f["cues"]) and len(set(f["cues"]))==len(f["cues"])
            and f["access"] in ("tacit","articulated","controlled")
            and ("strength" not in f or type(f["strength"]) in (int,float)
                 and isfinite(f["strength"]) and 0<=f["strength"]<=1),"GEN_CONTEXTUAL_MEANING_FORM")

def contextual_meaning_candidate(packet,v,m,*,selected_offer=None):
    """Exact source offer -> optional local no-means form, not admission.

    The existing owner qualifies its current and prior world-backed sources.
    Retain the entire issued basis and delegate its grammar check to that
    owner. No meaning, prior witness, permission, or practical effect is
    generated by the compiler.
    """
    from um_sorok_organism import historical_formation as owner
    operations=contextual_meaning_operations()
    family=m["source_family"];e=packet.get("experience",{});a=packet.get("actor",{})
    path=packet.get("evidence_path",{});site=e.get("location")
    if (family not in operations or operations[family]!=e.get("own_action")
            or a.get("id")!=e.get("actor") or not text(site,512)
            or ("location" in m and m["location"]!=site)
            or path.get("experience_ref")!=e.get("ref") or not text(path.get("event"),512)):
        return None
    issuer=getattr(owner,"contextual_meaning_issuers",None)
    if callable(issuer):
        try:issued=issuer(packet)
        except ValueError:return None
    else:
        # Older exact owner cuts retain the original three-family issuer ABI.
        issued=[]
        for name,field in CONTEXTUAL_MEANING_OFFER_FIELDS.items():
            rows=packet.get(field,[])
            if type(rows) is not list:return None
            for row in rows:
                if type(row) is not dict or type(row.get("formation_basis")) is not dict:return None
                issued.append({"source_family":name,"formation_basis":row["formation_basis"]})
    selected_basis=None
    if selected_offer is not None:
        # Only the current indexed response adapter supplies this argument.
        # It cannot narrow the original issuer roster or hide duplicates.
        original=packet.get(CONTEXTUAL_MEANING_OFFER_FIELDS[family],[])
        if (type(selected_offer) is not dict or type(original) is not list
                or sum(q==selected_offer for q in original)!=1
                or type(selected_offer.get("formation_basis")) is not dict):return None
        selected_basis=selected_offer["formation_basis"]
    matches=[]
    for row in issued:
        if row["source_family"]!=family:continue
        b=row["formation_basis"]
        if selected_basis is not None and b!=selected_basis:continue
        if any(type(b.get(k)) is not list or not all(text(x,512) for x in b[k])
               or len(set(b[k]))!=len(b[k]) for k in ("cue_refs","prior_episode_refs","source_form_refs")):
            continue
        if ("prior_episode_ref" in m and m["prior_episode_ref"] not in b["prior_episode_refs"]
                or "source_form_ref" in m and m["source_form_ref"] not in b["source_form_refs"]
                or "prior_episode_count" in m and m["prior_episode_count"]!=len(b["prior_episode_refs"])):
            continue
        matches.append(b)
    if len(matches)!=1:return None
    b=matches[0]
    received=path.get("received_cue_refs",[])
    cues=[q.get("id") for q in e.get("perceived_cues",[]) if type(q) is dict]
    if (type(received) is not list or any(cues.count(x)!=1 or x not in received for x in b["cue_refs"])):
        return None
    scope=detached(v.get("locations",[site]))
    # Explicit cross-setting meaning must preserve the selected native historical
    # basis. No expansion from standing form inventory or unrelated episodes.
    if site not in scope:return None
    qualified_sites={site}
    rows=packet.get(CONTEXTUAL_MEANING_OFFER_FIELDS[family],[])
    chosen=[q for q in rows if q.get("formation_basis")==b]
    if len(chosen)!=1:return None
    selected=chosen[0]
    for key in ("prior_lived_site","prior_own_procurement_site"):
        if text(selected.get(key),512):qualified_sites.add(selected[key])
    from um_sorok_organism.types import stable_id
    for ep in packet.get("recent_personally_lived_genesis_witnesses_analyst_only",[]):
        if (type(ep) is dict and ep.get("actor")==a.get("id") and ep.get("id") in b["prior_episode_refs"]
                and text(ep.get("event_ref"),512) and text(ep.get("experience_ref"),512)
                and ep["id"]==stable_id("personally_lived_genesis_episode",{"actor":a["id"],
                      "event":ep["event_ref"],"experience":ep["experience_ref"]})
                and text(ep.get("location"),512)):
            qualified_sites.add(ep["location"])
    if not set(scope)<=qualified_sites:return None
    form={**detached(v["form"]),"kind":"MEDIATOR","enables":[],"scope":{"locations":scope}}
    candidate={"kind":"ADD_FORM","form":form,"formation_basis":detached(b)}
    checked=owner.issued_contextual_meaning(a,e,path["event"],candidate,form,issued)
    if not checked or checked.get("source_family")!=family:return None
    return candidate

def private_product_memory_candidate(packet,v,m):
    e=packet.get("experience",{});a=packet.get("actor",{}).get("id")
    rec=packet.get("actual_private_rehearsal_analyst_only") or {}
    offer=packet.get("historically_possible_private_product_memory")
    if (e.get("own_action")!="WAIT" or e.get("status")!="PERFORMED" or e.get("participated") is not True
            or rec.get("private_activity_not_new_world_event") is not True
            or rec.get("no_new_perception_skill_or_permission") is not True
            or not _current_actual_comparison(packet,rec.get("id"))
            or not text(rec.get("imagined_content"),512)
            or type(offer) is not dict or offer!={"kind":"MEMORY","private_product_ref":rec["id"],
                                                "content":rec["imagined_content"]}
            or not subset(offer,m)):return None
    # The product already exists as a private act; only optional retention
    # is nominated. Its content is not another semantic opportunity.
    return {**detached(offer),"cue_terms":detached(v["cue_terms"])}


MEMORY_ACCESS_OFFERS={
    "historically_possible_memory_access_decreases":"ACCESS_DECREASE",
    "historically_possible_memory_reaccess":"ACCESS_RESTORE",
}

def exact_memory_access_candidate(field,q,packet):
    e=packet.get("experience",{});a=packet.get("actor",{}).get("id");b=q.get("basis",{})
    event=packet.get("evidence_path",{}).get("event")
    if (not text(a) or e.get("actor")!=a or e.get("status")!="PERFORMED" or e.get("participated") is not True
            or q.get("kind")!=MEMORY_ACCESS_OFFERS[field] or type(b) is not dict or b.get("actor")!=a
            or not text(b.get("memory_ref"),512)):return None
    if "private_product_origin_digest" in b or "private_origin_digest" in b:
        if (e.get("own_action")!="WAIT" or b.get("current_event_ref")!=event
                or b.get("current_experience_ref")!=e.get("ref") or b.get("current_clock")!=e.get("clock")):return None
        rec=packet.get("actual_private_rehearsal_analyst_only") or {}
        if q["kind"]=="ACCESS_DECREASE":
            if (not _current_actual_comparison(packet,b.get("comparison_ref"))
                    or b.get("comparison_digest")!=digest(rec)):return None
            matches=[s for s in rec["comparison_sources"] if type(s) is dict and
                     s.get("option",{}).get("memory_ref")==b["memory_ref"]]
            if len(matches)!=1 or b.get("comparison_source_digest")!=digest(matches[0]):return None
        elif "private_product_origin_digest" in b:
            if (not _current_actual_comparison(packet,b.get("current_comparison_ref"))
                    or b.get("current_receipt_digest")!=digest(rec)
                    or any(s.get("option",{}).get("memory_ref")==b["memory_ref"] for s in rec["comparison_sources"])):return None
        else:
            current=current_nondeclarative_sources(packet)
            if (current is None or b.get("current_representation_ref")!=current[0]["id"]
                    or b.get("current_receipt_digest")!=digest(current[0])):return None
    return detached(q)


def material_exercise_meaning_check(v,m):
    require(exact_keys(v,("form",)) and exact_keys(m,("operation",),("material_object_ref",))
            and m["operation"] in MATERIAL_EXERCISE_OPERATIONS
            and ("material_object_ref" not in m or text(m["material_object_ref"],512)),
            "GEN_MATERIAL_EXERCISE_MATCH")
    f=v["form"]
    require(exact_keys(f,("id","kind","content","cues"),("access","strength"))
            and text(f["id"],120) and f["kind"] in ("MEDIATOR","TENSION","RELATIONAL_INVESTMENT")
            and text(f["content"],1024) and type(f["cues"]) is list and 1<=len(f["cues"])<=16
            and len(set(f["cues"]))==len(f["cues"])
            and all(text(t,120) and t.startswith("material_surface:") for t in f["cues"])
            and f.get("access","tacit") in ("tacit","articulated","controlled")
            and ("strength" not in f or type(f["strength"]) in (int,float)
                 and isfinite(f["strength"]) and 0<=f["strength"]<=1),"GEN_MATERIAL_EXERCISE_FORM")

def material_exercise_candidate(packet,v,m):
    e=packet.get("experience",{});a=packet.get("actor",{}).get("id")
    path=packet.get("evidence_path",{});sel=e.get("own_practical_selection") or {}
    op=m["operation"];f=v["form"]
    if (not text(a) or e.get("actor")!=a or not text(e.get("ref"),512)
            or e.get("own_action")!=op or e.get("status")!="PERFORMED" or e.get("participated") is not True
            or (e.get("felt_enactment") or {}).get("attempted_operation")!=op
            or sel.get("actor")!=a or sel.get("status")!="ACTOR_POLICY_PRACTICAL_ATTEMPT"
            or not text(path.get("event"),512) or path.get("experience_ref")!=e["ref"]
            or f["id"] in packet.get("actor_forms",{})):return None
    terms=set(f["cues"]);cues=e.get("perceived_cues",[])
    if type(cues) is not list or type(path.get("received_cue_refs")) is not list:return None
    rows=[q for q in cues if type(q) is dict and q.get("kind")=="performed_"+op.lower()
          and q.get("source_actor")==a and text(q.get("id"),512)
          and text(q.get("material_object_ref"),512)
          and ("material_object_ref" not in m or q["material_object_ref"]==m["material_object_ref"])
          and type(q.get("tags")) is list and terms<=set(t for t in q["tags"] if type(t) is str)
          and q["id"] in path["received_cue_refs"]]
    if len(rows)!=1:return None
    return {"kind":"ADD_FORM","form":{**detached(f),"enables":[op],"scope":{}},
            "formation_basis":{"experience_ref":e["ref"],"cue_refs":[rows[0]["id"]],
                               "prior_episode_refs":[],"source_form_refs":[]}}


def receipt_construct_check(rule):
    require(exact_keys(rule,("receipt_construct","augment"),("match",)),
            "GEN_RECEIPT_RULE_SHAPE")
    kind=rule["receipt_construct"];v=rule["augment"];m=rule.get("match",{})
    require(kind in RECEIPT_CONSTRUCTS and type(m) is dict,"GEN_RECEIPT_RULE_KIND")
    if kind=="CONTEXTUAL_MEANING_FORM":
        contextual_meaning_check(v,m);return
    if kind=="MATERIAL_EXERCISE_FORM":
        material_exercise_meaning_check(v,m);return
    if kind=="PRIVATE_PRODUCT_MEMORY":
        require(exact_keys(v,("cue_terms",)) and type(v["cue_terms"]) is list and len(v["cue_terms"])<=12
                and all(text(t,80) for t in v["cue_terms"]) and set(m)<={"private_product_ref"}
                and all(text(t,512) for t in m.values()),"GEN_PRIVATE_PRODUCT_MEMORY")
        return
    _,_,_,fields=ATTENTION_MEMORY_CONSTRUCTS[kind]
    require(set(m)<=fields and all(text(x,512) for x in m.values())
            and exact_keys(v,("content","cue_terms")) and text(v["content"])
            and type(v["cue_terms"]) is list and 1<=len(v["cue_terms"])<=12
            and all(text(t,80) for t in v["cue_terms"]),"GEN_ATTENTION_MEMORY_MEANING")

def receipt_construct_candidate(rule,packet):
    kind=rule["receipt_construct"];v=rule["augment"];m=rule.get("match",{})
    actor=packet.get("actor",{}).get("id");e=packet.get("experience",{})
    if not text(actor) or e.get("actor")!=actor or not text(e.get("ref"),512):return None
    if e.get("status")!="PERFORMED" or e.get("participated") is not True:return None
    if kind=="CONTEXTUAL_MEANING_FORM":return contextual_meaning_candidate(packet,v,m)
    if kind=="MATERIAL_EXERCISE_FORM":return material_exercise_candidate(packet,v,m)
    if kind=="PRIVATE_PRODUCT_MEMORY":return private_product_memory_candidate(packet,v,m)
    if kind in ATTENTION_MEMORY_CONSTRUCTS:
        selected_key,native_key,analyst_key,_=ATTENTION_MEMORY_CONSTRUCTS[kind]
        selection=e.get("own_practical_selection") or {}
        chosen=selection.get(selected_key) or {}
        receipt=e.get(selected_key+"_receipt")
        if (e.get("own_action")!="ORIENT" or type(receipt) is not dict
                or chosen.get("actor")!=actor or receipt.get("actor")!=actor
                or not text(receipt.get("attention_id"),512)
                or chosen.get("attention_id")!=receipt["attention_id"]
                or not subset(chosen,m)):
            return None
        if analyst_key is None:
            q=packet.get("historically_possible_focal_encounter_memory")
            if (type(q) is not dict or q.get("kind")!="MEMORY"
                    or q.get("content_requires_actor_local_semantic_proposal") is not True
                    or q.get("focal_encounter_ref")!=receipt["attention_id"]):return None
        elif packet.get(analyst_key)!=receipt:return None
        # Native owner verifies the selected receipt, perception and unique
        # memory admission; compiler does not interpret the sign for actor.
        return {"kind":"MEMORY",native_key:receipt["attention_id"],**detached(v)}
    return None

# Reuse the current owner-issued nonlinguistic trace and mature memory
# companions. The conditional policy nominates historical source selectors,
# not verbal content, autobiographical recall or new action authority.
NONDECLARATIVE_SOURCE_FIELDS=frozenset(("trace_ref","form_ref","event_ref","source_kind"))
MATURE_COMPANION_FIELDS=frozenset(("form_ref","memory_ref","memory_event_ref"))

def nondeclarative_policy_check(rule):
    require(exact_keys(rule,("primary",),("companion","mature_companion"))
            and not ("companion" in rule and "mature_companion" in rule),
            "GEN_NONDECLARATIVE_POLICY")
    for key in ("primary","companion"):
        if key not in rule:continue
        m=rule[key]
        require(type(m) is dict and bool(m) and set(m)<=NONDECLARATIVE_SOURCE_FIELDS
                and bool(set(m)&{"trace_ref","form_ref","event_ref"})
                and all(text(v,512) for v in m.values())
                and ("source_kind" not in m or m["source_kind"] in ("TYPED_AFFECT","ACQUIRED_FORM")),
                "GEN_NONDECLARATIVE_SOURCE")
    if "mature_companion" in rule:
        m=rule["mature_companion"]
        require(type(m) is dict and bool(m) and set(m)<=MATURE_COMPANION_FIELDS
                and all(text(v,512) for v in m.values()),"GEN_MATURE_COMPANION_SOURCE")

def select_nondeclarative_representation(rule,packet):
    a=packet.get("actor",{}).get("id")
    if not text(a) or packet.get("requesting_actor") is not None or not any(
            q.get("action")=="WAIT" for q in packet.get("options",[]) if type(q) is dict):return None
    rows=packet.get("nondeclarative_representation_options",[])
    if type(rows) is not list or any(type(q) is not dict or q.get("actor")!=a for q in rows):return None
    def select(m):
        chosen=[q for q in rows if type(q.get("source")) is dict
                and q["source"].get("actor")==a and subset(q["source"],m)
                and q.get("carrier_operation")=="WAIT" and q.get("not_current_perception_or_inner_speech") is True
                and text(q.get("rehearsal_id"),512) and text(q["source"].get("event_ref"),512)
                and type(q.get("as_of_clock")) is int and type(q["source"].get("clock")) is int
                and q["source"]["clock"]<q["as_of_clock"]]
        if len(chosen)!=1 or sum(q.get("rehearsal_id")==chosen[0]["rehearsal_id"] for q in rows)!=1:return None
        return chosen[0]
    primary=select(rule["primary"])
    if primary is None:return None
    out={"task":"actor_attempt","action":"WAIT","nondeclarative_rehearsal_id":primary["rehearsal_id"]}
    if "companion" in rule:
        other=select(rule["companion"])
        if (other is None or primary["source"]["event_ref"]==other["source"]["event_ref"]
                or primary["rehearsal_id"]==other["rehearsal_id"]
                or primary.get("as_of_clock")!=other.get("as_of_clock")
                or primary.get("location")!=other.get("location")):return None
        out["nondeclarative_companion_id"]=other["rehearsal_id"]
    if "mature_companion" in rule:
        roster=packet.get("mature_nondeclarative_companion_options",[])
        if type(roster) is not list or any(type(q) is not dict or q.get("actor")!=a for q in roster):return None
        m=rule["mature_companion"]
        selected=[]
        for q in roster:
            memory=q.get("memory_option",{})
            if (type(memory) is dict and memory.get("actor")==a
                    and q.get("later_memory_not_early_trace_recollection") is True
                    and q.get("as_of_clock")==primary["as_of_clock"] and q.get("location")==primary.get("location")
                    and memory.get("memory_event_ref")!=primary["source"]["event_ref"]
                    and text(memory.get("memory_event_ref"),512) and text(q.get("companion_id"),512)
                    and subset({**memory,"form_ref":q.get("form_ref")},m)):
                selected.append(q)
        if len(selected)!=1 or sum(q.get("companion_id")==selected[0]["companion_id"] for q in roster)!=1:return None
        out["mature_nondeclarative_companion_id"]=selected[0]["companion_id"]
    return out


TITLE_OPERATIONS=frozenset(("OFFER_OBJECT_TITLE","ACCEPT_OBJECT_TITLE","DECLINE_OBJECT_TITLE","WITHDRAW_OBJECT_TITLE"))
TITLE_RESPONSES=frozenset(("ACCEPT_OBJECT_TITLE","DECLINE_OBJECT_TITLE"))

def title_price(v):
    return type(v) in (int,float) and isfinite(v) and v>=0

def fresh_own_courses(packet,actor,rows,*,project_required=False,runtime_issued_only=False):
    """Same exact current roster agreement; local linear read for many rows.

    A duplicate in ANY owner roster remains disqualifying. No retained
    index, actor state, previous-call reuse or new practical alternative.
    The default still requires wider situated agreement. Explicit runtime-issued
    pair refinements use only the two actual issued rosters; the wider field
    may precede runtime annotation and can never supply a new issued option.
    """
    if packet.get("requesting_actor") is not None or packet.get("actor",{}).get("id")!=actor:return []
    access=packet.get("accessible",{});situated=packet.get("situated",{})
    clock=access.get("world_clock");location=access.get("location")
    if (type(clock) is not int or access.get("actor")!=actor or situated.get("actor")!=actor
            or situated.get("clock")!=clock or not text(location,512)):return []
    flat=packet.get("practical_options",[]);currents=situated.get("currents",[])
    if not isinstance(flat,list) or not isinstance(currents,list):return []
    candidates=[q for q in rows if q.get("actor")==actor and q.get("as_of_clock")==clock
                and (not project_required or text(q.get("project_id"),512))
                and text(q.get("option_id"),512) and text(q.get("operation"),80)]
    if not candidates:return []
    issued=packet.get("options",[]);wider=situated.get("candidate_actions",[])
    def nested_rows(roster):
        return (a for o in roster if isinstance(o,dict) for a in o.get("practical_alternatives",[])
                if isinstance(a,dict))
    needed={q["option_id"] for q in candidates}
    rosters=(flat,nested_rows(issued)) if runtime_issued_only else (flat,nested_rows(issued),nested_rows(wider))
    if len(needed)==1:
        # Single candidate: preserve the inexpensive direct equality path.
        ident=candidates[0]["option_id"]
        matches=[[a for a in roster if isinstance(a,dict) and a.get("option_id")==ident]
                 for roster in rosters]
        if any(len(m)!=1 for m in matches):return []
        return [q for q in candidates if all(m[0]==q for m in matches)]
    def index(roster):
        hits={}
        for row in roster:
            if not isinstance(row,dict):continue
            ident=row.get("option_id")
            if not isinstance(ident,str) or ident not in needed:continue
            hits[ident]=None if ident in hits else row
        return hits
    indexes=[index(roster) for roster in rosters]
    return [q for q in candidates if all(m.get(q["option_id"])==q for m in indexes)]


def current_course_affects(packet,actor,rows,matches):
    """Match actual co-recruited affective organizations on ONE own course.

    Conditional nomination, not a law of affective determination.
    """
    location=packet.get("accessible",{}).get("location")
    currents=packet.get("situated",{}).get("currents",[])
    out=[]
    for q in fresh_own_courses(packet,actor,rows,project_required=True):
        affects=q.get("course_affective_organizations",[])
        if not isinstance(affects,list):continue
        used=set()
        for m in matches:
            owned=[a for a in affects if isinstance(a,dict) and
                   (a.get("id")==m["ref"] if "ref" in m else
                    a.get("expectation_ref")==m["expectation_ref"] and
                    a.get("course_orientation")==m["orientation"] and
                    ("object_affect_ref" not in m or
                     isinstance(a.get("basis"),dict) and
                     "object_affect_ref" in a["basis"] and
                     a["basis"]["object_affect_ref"]==m["object_affect_ref"]))]
            if len(owned)!=1:break
            a=owned[0];b=a.get("basis",{});ref=a.get("id")
            if not text(ref,512) or ref in used or sum(isinstance(v,dict) and v.get("id")==ref for v in affects)!=1:break
            used.add(ref)
            if (a.get("actor")!=actor or a.get("project_ref")!=q["project_id"]
                    or a.get("course_orientation")!=m["orientation"] or not isinstance(b,dict)
                    or b.get("project_ref")!=q["project_id"] or b.get("location")!=location
                    or b.get("expectation_ref")!=a.get("expectation_ref")
                    or not text(a.get("expectation_ref"),512)):break
            source=[c for c in currents if isinstance(c,dict) and c.get("kind")=="ACTIVITY_AFFECT_CURRENT"
                    and c.get("ref")==ref and c.get("option_ref")==q["option_id"]]
            if len(source)!=1 or not subset(source[0],{"project_ref":q["project_id"],
                    "operation":q["operation"],"orientation":m["orientation"],
                    "object_affect_ref":b.get("object_affect_ref"),"not_public_self_knowledge":True}):break
        else:out.append(q)
    return out


def current_title_options(packet,rule,actor,rows):
    """Consume the existing H49 owner-issued alternative, not title history.

    Received source may be a currently visible terms sign OR an owner-qualified
    earlier receipt. Do not require reading the sign again, infer a balance,
    or infer success. All objective settlement remains with the owner.
    """
    if packet.get("requesting_actor") is not None:return []
    access=packet.get("accessible",{})
    clock=access.get("world_clock")
    if type(clock) is not int:return []
    op=rule["action"];out=[]
    for q in rows:
        w=q.get("world_request",{});binding=q.get("binding_status")
        if (q.get("actor")!=actor or q.get("as_of_clock")!=clock
                or q.get("grounds_status")!="ACTOR_ACCESSIBLE_OBJECT_TITLE_COURSE"
                or q.get("operation")!=op or w.get("operation")!=op
                or not text(w.get("material_object_ref"),512) or not text(w.get("addressed_party_ref"),512)
                or w["addressed_party_ref"]==actor or q.get("project_id") is not None
                or q.get("not_world_outcome") is not True or not text(q.get("option_id"),512)):
            continue
        if op in TITLE_RESPONSES:
            price=q.get("offered_price")
            if (binding!="OWN_RECEIVED_LIVE_TITLE_OFFER_NOT_ASSENT"
                    or not text(q.get("qualified_own_source_cue_ref"),512) or not title_price(price)):continue
            if "title_price_ceiling" in rule and price>rule["title_price_ceiling"]:continue
            # Where currently visible, its actual terms cannot contradict the
            # option. An absent cue is not proof of nonreceipt: owner validates
            # earlier receipts independently.
            signs=[c for c in access.get("cues",[]) if type(c) is dict
                    and c.get("id")==q["qualified_own_source_cue_ref"]]
            if signs and (len(signs)!=1 or signs[0].get("kind")!="addressed_object_title_offer"
                    or signs[0].get("private_to")!=actor or signs[0].get("source_actor")!=w["addressed_party_ref"]
                    or signs[0].get("material_object_ref")!=w["material_object_ref"]
                    or not title_price(signs[0].get("offered_price")) or signs[0]["offered_price"]!=price):continue
        elif binding!=("PRESENT_AUTHORIZED_TITLE_OFFER_NOT_ASSENT" if op=="OFFER_OBJECT_TITLE"
                        else "OWN_ACTUAL_OFFER_MAY_BE_WITHDRAWN"):continue
        out.append(q)
    return out


def current_received_care_offer(packet,rule,actor,rows):
    """Match a fresh native care alternative to its personally received offer.
    No future offer ID, private world history, or presumed provider assent.
    """
    if packet.get("requesting_actor") is not None:return []
    cues=packet.get("accessible",{}).get("cues",[])
    if type(cues) is not list:return []
    match=rule["received_care_offer"]
    received=[q for q in cues if type(q) is dict and q.get("kind")=="dependent_care_offer"
              and q.get("private_to")==actor and subset(q,match)
              and text(q.get("dependent_care_offer_ref"),512)]
    # The same offer can never be inferred from membership alone. Leave
    # duplicate/competing personally received offers unresolved.
    if len(received)!=1:return []
    cue=received[0]
    return [o for o in rows if o.get("grounds_status")=="ACTOR_LOCAL_DEPENDENT_CARE_COURSE"
            and o.get("binding_status")=="OWN_CARE_COURSE_NOT_ASSENT_OR_SUCCESS"
            and o.get("world_request",{}).get("material_object_ref")==cue["dependent_care_offer_ref"]
            and o.get("world_request",{}).get("addressed_party_ref")==cue["source_actor"]]

def current_particular_care_options(packet,actor,rows):
    """Fresh own initiative from an issued recipient-specific practical power."""
    from um_sorok_organism.types import stable_id
    access=packet.get("accessible",{});clock=access.get("world_clock")
    cues=access.get("cues",[]);location=access.get("location")
    out=[]
    for q in fresh_own_courses(packet,actor,rows):
        op=q.get("operation");ref=q.get("practice_ref");w=q.get("world_request",{})
        recipient=w.get("addressed_party_ref");events=q.get("source_event_refs")
        if (op not in ("CARE","FEED") or not text(ref,512) or not text(recipient,512)
                or recipient==actor or q.get("project_id") is not None
                or q.get("grounds_status")!="HISTORICALLY_PRACTICED_PARTICULAR_CARE"
                or q.get("binding_status")!="OTHER_PRESENT_WORLD_STILL_QUALIFIES_CARE"
                or q.get("not_automatic_love_or_recipient_assent") is not True
                or q.get("future_sufficient_bodily_material_resources")!="WORLD_MUST_CHECK"
                or w!={"operation":op,"addressed_party_ref":recipient,"material_object_ref":None}
                or type(events) is not list or len(events)!=2 or not all(text(e,512) for e in events)
                or len(set(events))!=2 or q.get("option_id")!=stable_id("practiced_care_option",
                    {"actor":actor,"clock":clock,"practice":ref,"operation":op})):continue
        if sum(type(c) is dict and c.get("kind")=="coactor_present" and c.get("source_actor")==recipient
               and c.get("location")==location and c.get("clock")==clock for c in cues)==1:out.append(q)
    return out


def current_bodily_support_options(packet,actor,rows):
    """Bind the actual local material alternative, not a predicted bodily effect."""
    from um_sorok_organism.types import stable_id
    if packet.get('requesting_actor') is not None or packet.get('actor',{}).get('id')!=actor:return []
    access=packet.get('accessible',{});clock=access.get('world_clock');location=access.get('location');cues=access.get('cues')
    if type(clock) is not int or access.get('actor')!=actor or not isinstance(location,str) or not isinstance(cues,list):return []
    out=[]
    for q in rows:
        if type(q) is not dict:continue
        w=q.get('world_request',{});ref=q.get('support_resource_ref');kinds=q.get('support_kinds')
        if type(w) is not dict:continue
        recipient=w.get('addressed_party_ref')
        if (q.get('actor')!=actor or q.get('as_of_clock')!=clock or q.get('operation')!='USE_BODILY_SUPPORT'
                or q.get('grounds_status')!='ACTOR_LOCAL_PRESENT_BODILY_SUPPORT' or q.get('binding_status')!='PRESENT_MEANS_NOT_PURCHASE_OR_EFFECT'
                or q.get('project_id') is not None or q.get('not_world_outcome') is not True or q.get('not_actor_self_account') is not True
                or not isinstance(ref,str) or not ref or not isinstance(kinds,list) or not kinds
                or any(k not in ('rest','comfort','illness') for k in kinds) or len(kinds)!=len(set(kinds))
                or w!={'operation':'USE_BODILY_SUPPORT','addressed_party_ref':recipient,'material_object_ref':ref}):continue
        def matches(c):
            if (type(c) is not dict or c.get('clock')!=clock or c.get('location')!=location or c.get('support_resource_ref')!=ref
                    or c.get('support_kinds')!=kinds or not isinstance(c.get('id'),str)):return False
            if stable_id('situated_bodily_support',{'actor':actor,'clock':clock,'cue':c['id']})!=q.get('option_id'):return False
            if recipient is None:return (c.get('kind')=='bodily_support_present' and c.get('source_actor') is None
                     and c.get('not_body_effect_or_future_availability') is True and 'own_care_source_ref' not in q)
            return (isinstance(recipient,str) and recipient and recipient!=actor and c.get('kind')=='bodily_dependent_support_present'
                    and c.get('source_actor')==recipient and c.get('support_recipient_ref')==recipient
                    and isinstance(q.get('own_care_source_ref'),str) and bool(q['own_care_source_ref'])
                    and c.get('own_care_source_ref')==q['own_care_source_ref'] and c.get('not_recipient_need_or_assent_or_future_success') is True
                    and q.get('not_recipient_need_or_assent_inferred') is True)
        if sum(matches(c) for c in cues)==1 and sum(type(x) is dict and x.get('option_id')==q.get('option_id') for x in packet.get('practical_options',[]))==1:out.append(q)
    return out


COURSE_DESK_GROUNDS="ACTOR_ACCESSIBLE_COURSE_STATEMENT_DESK"

FOOD_SOURCE_ALTERNATIVES={
    "EAT":("selected_self_meal_source","PRESENT_SELF_MEAL_SOURCE_ALTERNATIVE","self_meal_source"),
    "FEED":("selected_feeding_source","PRESENT_FEEDING_SOURCE_ALTERNATIVE","feeding_source_option"),
}
FOOD_SOURCE_VALUES={"GIVER_HELD_FOOD","MUTUAL_AID_FOOD","SHARED_SITE_FOOD"}

def _current_roster_unique_reader(roster,field,*,indexed):
    """One-call exact singleton lookup. Duplicate identity is never qualified.

    Keep the cheap original scan for a single requested candidate. For many
    candidates, one index serves all reads; never retain it across a call.
    Native IDs are strings, and no non-string row can match such an ID.
    """
    if not indexed:
        return lambda ident:[x for x in roster if type(x) is dict and x.get(field)==ident]
    hits={}
    for x in roster:
        if type(x) is not dict or type(x.get(field)) is not str:continue
        ident=x[field]
        hits[ident]=None if ident in hits else x
    def read(ident):
        row=hits.get(ident)
        return [] if row is None else [row]
    return read


def current_food_source_options(packet,actor,rows):
    """Match a native material refinement, not a new appetitive or stock model.
    Refined rows are in the actual planning roster, whereas situated
    candidate_actions retains the underlying project course.
    """
    from um_sorok_organism.types import stable_id
    a=packet.get("accessible",{});s=packet.get("situated",{})
    clock=a.get("world_clock")
    if (packet.get("actor",{}).get("id")!=actor or a.get("actor")!=actor
            or s.get("actor")!=actor or type(clock) is not int or s.get("clock")!=clock):return []
    def alternatives(options):
        return [q for o in options if type(o) is dict for q in o.get("practical_alternatives",[]) if type(q) is dict]
    flat=packet.get("practical_options",[])
    nested=alternatives(packet.get("options",[]));base=alternatives(s.get("candidate_actions",[]))
    rows=list(rows);many=len(rows)>1
    base_read=_current_roster_unique_reader(base,"option_id",indexed=many)
    issued_reads=[_current_roster_unique_reader(roster,"option_id",indexed=many) for roster in (flat,nested)]
    out=[]
    for q in rows:
        spec=FOOD_SOURCE_ALTERNATIVES.get(q.get("operation"))
        if spec is None:continue
        field,grounds,prefix=spec;source=q.get(field);ref=q.get("source_base_option_ref")
        if (source not in FOOD_SOURCE_VALUES or q.get("grounds_status")!=grounds
                or q.get("actor")!=actor or q.get("as_of_clock")!=clock or not text(ref,512)):continue
        originals=base_read(ref)
        if len(originals)!=1:continue
        original=originals[0]
        if (original.get("actor")!=actor or original.get("as_of_clock")!=clock
                or original.get("operation")!=q["operation"]
                or original.get("project_id")!=q.get("project_id")
                or original.get("world_request")!=q.get("world_request")
                or original.get("grounds_status")!=q.get("source_base_grounds_status")):continue
        request=q.get("world_request",{});target=request.get("addressed_party_ref")
        basis={"base":ref,"actor":actor,"clock":clock,"source":source}
        if q["operation"]=="EAT":
            if packet.get("requesting_actor") is not None or target is not None or request.get("material_object_ref") is not None:continue
        else:
            if not text(target,512) or target==actor or (packet.get("requesting_actor") not in (None,target)):continue
            if not any(c.get("kind")=="coactor_present" and c.get("source_actor")==target for c in a.get("cues",[]) if type(c) is dict):continue
            basis["recipient"]=target
        ident=q.get("option_id")
        if ident!=stable_id(prefix,basis):continue
        if all(read(ident)==[q] for read in issued_reads):out.append(q)
    return out

def current_course_statement_options(packet,actor,rows):
    """Fresh present desk only; no report contents before actual inspection."""
    from um_sorok_organism.types import stable_id
    access=packet.get("accessible",{});clock=access.get("world_clock");site=access.get("location")
    out=[]
    for q in fresh_own_courses(packet,actor,rows):
        ref=stable_id("posted_own_course_statement",{"site":site})
        presence="public_notice_visible:"+ref+":"+str(clock)
        if (q.get("operation")!="INSPECT" or q.get("project_id") is not None
                or q.get("grounds_status")!=COURSE_DESK_GROUNDS
                or q.get("binding_status")!="PRESENT_DESK_NOT_PRIVATE_CONTENT"
                or q.get("notice_presence_ref")!=presence
                or q.get("option_id")!=stable_id("own_course_statement_inspection",{"actor":actor,"clock":clock,"presence":presence})
                or q.get("world_request")!={"operation":"INSPECT","addressed_party_ref":None,"material_object_ref":ref}
                or q.get("not_actor_self_account") is not True or q.get("not_world_outcome") is not True):continue
        cues=[c for c in access.get("cues",[]) if isinstance(c,dict)
                and c.get("kind")=="public_notice_visible" and c.get("id")==presence
                and c.get("public_notice_ref")==ref and c.get("clock")==clock
                and c.get("location")==site and c.get("modality")=="visual"
                and c.get("prospective_course_statement_desk") is True
                and c.get("public_content_not_yet_experienced") is True
                and "own_course_statement" not in c]
        if len(cues)==1:out.append(q)
    return out

def qualified_statement_revision_offer(packet,offer):
    """A current native offer must have the own actual selected inspection.
    Native admission still requalifies participation and historical standing.
    """
    b=offer.get("basis",{});s=b.get("own_course_statement_basis")
    if s is None:return True
    if type(s) is not dict:return False
    e=packet.get("experience",{});aid=packet.get("actor",{}).get("id")
    sel=e.get("own_practical_selection") or {};event=packet.get("evidence_path",{}).get("event")
    course=s.get("course",{});clock=e.get("clock")
    if (not text(aid,512) or e.get("actor")!=aid or b.get("actor")!=aid
            or e.get("own_action")!="INSPECT" or e.get("status")!="PERFORMED" or e.get("participated") is not True
            or type(clock) is not int or b.get("clock")!=clock or s.get("inspected_at_clock")!=clock
            or not text(event,512) or b.get("event_ref")!=event or s.get("statement_event_ref")!=event
            or b.get("experience_ref")!=e.get("ref") or s.get("statement_experience_ref")!=e.get("ref")
            or b.get("location")!=e.get("location") or not text(b.get("routine_ref"),512)
            or course.get("source_ref")!=b.get("routine_ref")
            or course.get("status") not in ("ELECTED_AND_ALLOCATED","ELECTED_BUT_WITHHELD")
            or sel.get("actor")!=aid or sel.get("status")!="ACTOR_POLICY_PRACTICAL_ATTEMPT"
            or (b.get("own_attempt") or {}).get("option_ref")!=sel.get("option_id")):return False
    cues=[c for c in e.get("perceived_cues",[]) if isinstance(c,dict) and c.get("id")==s.get("statement_cue_ref")]
    if len(cues)!=1:return False
    cue=cues[0];statement=cue.get("own_course_statement",{})
    return (cue.get("private_to")==aid and cue.get("source_actor")==aid
            and cue.get("clock")==clock and cue.get("location")==e.get("location")
            and statement.get("actor")==aid and statement.get("as_of_clock")==clock-1
            and sum(item==course for item in statement.get("courses",[]))==1)

def relational_current_selector(m):
    return isinstance(m,dict) and ("relation_ref" in m or "motif_ref" in m)

def check_relational_current(rule,m):
    k=m.get("kind")
    require("option_match" in rule and rule.get("pool","practical_options")=="practical_options",
            "GEN_RELATIONAL_CURRENT_OPTION")
    if k in ("OPERATIVE_RELATION","INDIRECT_INHIBITED_RELATION"):
        require(exact_keys(m,("kind","relation_ref","relation","source_form_ref","target_form_ref"))
                and isinstance(m["relation"],str) and m["relation"] in RELATIONS
                and m["source_form_ref"]!=m["target_form_ref"]
                and all(text(m[f],512) for f in ("relation_ref","source_form_ref","target_form_ref")),
                "GEN_RELATIONAL_CURRENT_MATCH")
    elif k=="ACQUIRED_RELATIONAL_CONFIGURATION":
        require(exact_keys(m,("kind","motif_ref")) and text(m["motif_ref"],512),
                "GEN_RELATIONAL_CURRENT_MATCH")
    elif k=="RELATIONALLY_MEDIATED_ACTION_CURRENT":
        require(exact_keys(m,("kind","motif_ref","action","polarity")) and text(m["motif_ref"],512)
                and m["action"]==rule["action"] and isinstance(m["polarity"],str)
                and m["polarity"] in POLARITIES,"GEN_RELATIONAL_CURRENT_MATCH")
    else:raise RecursionRefusal("GEN_RELATIONAL_CURRENT_MATCH")

def relational_current_selectors(rule):
    m=rule.get("current_match")
    if relational_current_selector(m):return [m]
    return rule.get("relational_current_matches",[])

def historical_relation_selector(match,field):
    """An explicitly named standing object, not a predicted new native ID."""
    if type(match) is not dict or field not in match:return None
    require(text(match[field],512),"GEN_HISTORICAL_RELATIONAL_SELECTOR")
    out={field:match[field]}
    if field=="relation_ref":
        for key in ("source_form_ref","target_form_ref"):
            if key in match:
                require(text(match[key],512),"GEN_HISTORICAL_RELATIONAL_SELECTOR")
                out[key]=match[key]
        require(not ("source_form_ref" in out and out["source_form_ref"]==out.get("target_form_ref")),
                "GEN_HISTORICAL_RELATIONAL_SELECTOR")
    return out

def historical_relational_selectors(policy):
    """Reuse existing private-comparison and formation match grammars.
    At issuance verify named standing, at dispatch still require actual
    owner-issued comparison/revision basis. Broad future offers may remain
    conditional without pretending to know their future native identity.
    """
    out=[]
    def add(match,field):
        m=historical_relation_selector(match,field)
        if m is not None:out.append(m)
    def comparison(value):
        if type(value) is not dict:return
        for key in ("primary","companion"):
            s=value.get(key,{})
            if type(s) is not dict:continue
            kind=s.get("object_kind")
            if kind in ("RELATION","AFFECTIVE_MOTIF"):
                add(s.get("object_match"),"relation_ref" if kind=="RELATION" else "motif_ref")
    comparison(policy.get("private_comparison"))
    for action in policy.get("actions",[]):add(action.get("relational_coenactment_match"),"motif_ref")
    for rule in policy.get("formation",{}).get("rules",[]):
        m=rule.get("match",{});kind=rule.get("construct")
        if rule.get("private_construct")=="RECONSTITUTE_RELATION":comparison(m)
        if kind=="RECONSTITUTIVE_RELATION_REVISION":
            add(m.get("basis"),"relation_ref")
        elif kind in ("AFFECTIVE_MOTIF_REVISION","COACTIVATION_REVISION"):
            add(m.get("basis"),"motif_ref")
        elif kind=="COENACTMENT_FORMATION":add(m,"motif_ref")
        elif kind=="LIVED_FORM_AFFECT":
            add(m.get("relation_object"),"relation_ref")
            add(m.get("affective_motif_object"),"motif_ref")
    return out

def current_relational_courses(packet,actor,rows,matches):
    """Every typed current must be distinct, simultaneously operative, and
    co-owned with the exact present course. No ranking or force law is added.
    """
    qualified=fresh_own_courses(packet,actor,rows)
    if not qualified:return []
    currents=packet["situated"]["currents"];used=set()
    for m in matches:
        hits=[i for i,c in enumerate(currents) if subset(c,m)]
        if len(hits)!=1 or hits[0] in used:return []
        used.add(hits[0])
    return qualified

COURSE_ELECTION_SCOPES=("RELEASE","ORDINARY_COMPANY","ORDINARY_OWN")

COURSE_DELIVERY_FIELDS={
    "EAT":("requested_food_units","consumed_food_units"),
    "FEED":("requested_food_units","consumed_food_units"),
    "BUY_FOOD":("requested_food_units","purchased_food_units"),
    "WORK":("wage_due_sourcefree_model","actual_paid_model"),
}
COURSE_DELIVERY_STATES={"NO_REQUEST","NONE_DELIVERED","PARTIAL_DELIVERY","FULL_DELIVERY"}

def received_material_delivery_state(course):
    """A comparison of actually received native quantities, not a need or motive.
    Missing material evidence remains unknown; zero request is not deprivation.
    """
    fields=COURSE_DELIVERY_FIELDS.get(course["operation"])
    if fields is None or "own_material_delivery" not in course:return None
    d=course["own_material_delivery"]
    require(course["status"]=="ELECTED_AND_ALLOCATED" and type(d) is dict
            and all(type(d.get(k)) in (int,float) and isfinite(d[k]) and d[k]>=0 for k in fields),
            "GEN_COURSE_RECEIVED_DELIVERY")
    requested,actual=(d[k] for k in fields)
    require(actual<=requested,"GEN_COURSE_RECEIVED_DELIVERY")
    if requested==0:return "NO_REQUEST"
    if actual==0:return "NONE_DELIVERED"
    if actual<requested:return "PARTIAL_DELIVERY"
    return "FULL_DELIVERY"

def course_election_check(rows):
    require(type(rows) is list and len(rows)<=8,"GEN_COURSE_ELECTION_COUNT")
    for row in rows:
        require(exact_keys(row,("scope","project_ref","operation"),("source_ref","location","kind","psychodynamic_status","received_course_match"))
                and row["scope"] in COURSE_ELECTION_SCOPES
                and all(text(v,512) for k,v in row.items() if k!="received_course_match"),"GEN_COURSE_ELECTION_SELECTOR")
        if "received_course_match" in row:
            m=row["received_course_match"]
            require(exact_keys(m,("status",),("statement_event_ref","elected_course_ref","material_delivery","recency"))
                    and m["status"] in ("ELECTED_AND_ALLOCATED","ELECTED_BUT_WITHHELD")
                    and all(text(v,512) for v in m.values()),"GEN_COURSE_RECEIVED_MATCH")
            if "recency" in m:
                require(m["recency"]=="LATEST_SETTLED_RECEIVED","GEN_COURSE_RECEIVED_RECENCY")
            if "material_delivery" in m:
                require(m["status"]=="ELECTED_AND_ALLOCATED" and row["operation"] in COURSE_DELIVERY_FIELDS
                        and m["material_delivery"] in COURSE_DELIVERY_STATES,"GEN_COURSE_RECEIVED_DELIVERY_SELECTOR")
    require(len({canonical(row) for row in rows})==len(rows),"GEN_COURSE_ELECTION_DUPLICATE_SELECTOR")

def qualified_received_course_rows(history,source_ref,operation,clock):
    """Native receipt shape shared by issuance and fresh conditional lowering."""
    require(type(history) is list,"GEN_COURSE_RECEIVED_HISTORY")
    qualified=[]
    for receipt in history:
        require(type(receipt) is dict and type(receipt.get("course")) is dict
                and receipt.get("not_current_perception_or_motive") is True
                and all(text(receipt.get(k),512) for k in ("statement_cue_ref","statement_event_ref","statement_experience_ref","statement_participation_ref"))
                and type(receipt.get("inspected_at_clock")) is int,"GEN_COURSE_RECEIVED_HISTORY")
        c=receipt["course"]
        require(c.get("source_ref")==source_ref and c.get("operation")==operation
                and type(c.get("start_clock")) is int and type(c.get("end_clock")) is int
                and 0<=c["start_clock"]<c["end_clock"]<=receipt["inspected_at_clock"]<=clock
                and text(c.get("elected_course_ref"),512),"GEN_COURSE_RECEIVED_HISTORY")
        qualified.append(receipt)
    return qualified

def received_course_matches(receipt,m):
    c=receipt["course"]
    return (c.get("status")==m["status"]
            and ("statement_event_ref" not in m or receipt["statement_event_ref"]==m["statement_event_ref"])
            and ("elected_course_ref" not in m or c["elected_course_ref"]==m["elected_course_ref"])
            and ("material_delivery" not in m or received_material_delivery_state(c)==m["material_delivery"]))

def bind_course_election(actor,packet,selectors):
    """Lower conditional meanings against the actual native prospective offer.
    No supplied option IDs, quantities, time allocation or coactor assent.
    A missing/ambiguous offer does not nominate anything; malformed owner
    packets and overlapping expenditures are errors, not actor abstention.
    """
    course_election_check(selectors)
    clock=packet.get("clock");days=packet.get("days");rows=packet.get("options")
    require(text(actor,512) and packet.get("actor",{}).get("id")==actor
            and type(clock) is int and type(days) is int and 1<=days<=30
            and type(rows) is list,"GEN_COURSE_ELECTION_PACKET")
    ids=set()
    for row in rows:
        require(type(row) is dict and row.get("scope") in COURSE_ELECTION_SCOPES
                and type(row.get("option")) is dict,"GEN_COURSE_ELECTION_OFFER")
        q=row["option"]
        require(q.get("actor")==actor and q.get("start_clock")==clock and q.get("days")==days
                and all(text(q.get(k),512) for k in ("option_id","source_ref","project_ref","operation"))
                and q["option_id"] not in ids,"GEN_COURSE_ELECTION_OFFER")
        ids.add(q["option_id"])
    chosen=[];sources=set()
    for selector in selectors:
        def matches_receipt(row):
            if "psychodynamic_status" in selector and row.get("psychodynamic_status")!=selector["psychodynamic_status"]:
                return False
            m=selector.get("received_course_match")
            if m is None:return True
            q=row["option"];history=row.get("own_received_course_history",[])
            qualified=qualified_received_course_rows(history,q["source_ref"],q["operation"],clock)
            if m.get("recency")=="LATEST_SETTLED_RECEIVED":
                # Recency is relative to the personally received source-local
                # history, not all actual settlements or the newest matching
                # outcome. Do not break ties or silently erase prior history.
                if not qualified:return False
                last=max(r["course"]["end_clock"] for r in qualified)
                qualified=[r for r in qualified if r["course"]["end_clock"]==last]
                if len(qualified)!=1:return False
            return sum(received_course_matches(receipt,m) for receipt in qualified)==1
        matches=[row["option"] for row in rows if row["scope"]==selector["scope"]
                 and subset(row["option"],{k:v for k,v in selector.items() if k not in ("scope","psychodynamic_status","received_course_match")})
                 and matches_receipt(row)]
        if len(matches)!=1:continue
        q=matches[0]
        require(q["source_ref"] not in sources,"GEN_COURSE_ELECTION_OVERLAP")
        sources.add(q["source_ref"]);chosen.append(q["option_id"])
    return chosen

def supports_course_election(runtime):
    return "electing_actor_ids" in signature(runtime.background).parameters

HISTORICAL_DESTINATION_GROUNDS={
    "HISTORICALLY_FAMILIAR_DESTINATION":("familiar_destination","familiar_destination_basis",
        "PAST_SITE_EXPERIENCED_CURRENT_ACCESS_NOT_ESTABLISHED"),
    "FICTIONAL_AGGREGATE_HISTORICAL_DESTINATION":("fictional_adult_destination","fictional_adult_destination_basis",
        "CONSTRUCTED_PLACE_HISTORY_NOT_CURRENT_ACCESS"),
    "PERSONALLY_INSPECTED_PUBLIC_DESTINATION":("public_destination_attempt","received_destination_source",
        "PUBLICLY_NAMED_DESTINATION_NOT_ROUTE_OR_PERMISSION"),
}


PROCUREMENT_INQUIRY_GROUND="RECRUITED_PROCUREMENT_FORM_AND_PRESENT_PUBLIC_NOTICE"

def current_postcomposed_course(packet,actor,row):
    """Runtime adds these alternatives after compose, not in its earlier roster.

    Require exact issued flat/nested identity and the original composed action.
    A contradictory precomposition copy is not silently accepted.
    """
    access=packet.get("accessible",{});situated=packet.get("situated",{})
    clock=access.get("world_clock");here=access.get("location");op=row.get("operation");ident=row.get("option_id")
    if (packet.get("requesting_actor") is not None or packet.get("actor",{}).get("id")!=actor
            or access.get("actor")!=actor or situated.get("actor")!=actor
            or type(clock) is not int or situated.get("clock")!=clock or not text(here,512)
            or row.get("actor")!=actor or row.get("as_of_clock")!=clock
            or not text(ident,512) or row.get("project_id") is not None):
        return False
    def nested(roster):
        return [(o.get("action"),q) for o in roster if type(o) is dict
                for q in o.get("practical_alternatives",[]) if type(q) is dict and q.get("option_id")==ident]
    flat=[q for q in packet.get("practical_options",[]) if type(q) is dict and q.get("option_id")==ident]
    issued=nested(packet.get("options",[]));wider=situated.get("candidate_actions",[])
    pre=nested(wider)
    return (flat==[row] and issued==[(op,row)] and (not pre or pre==[(op,row)])
            and sum(type(o) is dict and o.get("action")==op for o in wider)==1)

def current_procurement_inquiry_options(packet,actor,rows):
    """Exact native post-composed option, actually recruited source and present notice."""
    from um_sorok_organism import household_reproduction as owner
    constructor=getattr(owner,"_procurement_inquiry_option",None)
    if not callable(constructor):return []
    access=packet.get("accessible",{});situated=packet.get("situated",{})
    clock=access.get("world_clock");here=access.get("location")
    from um_sorok_organism.types import stable_id,digest
    out=[]
    for row in rows:
        if row.get("grounds_status")!=PROCUREMENT_INQUIRY_GROUND or not current_postcomposed_course(packet,actor,row):continue
        src=row.get("procurement_form_source");w=row.get("world_request",{});ref=w.get("material_object_ref")
        if (type(src) is not dict or set(src)!={"form_ref","formation_digest","course_ref","origin_episode_ref",
                     "earlier_notice_ref","origin_clock","origin_site"}
                or not all(text(src[k],512) for k in ("form_ref","course_ref","origin_episode_ref","earlier_notice_ref","origin_site"))
                or type(src["formation_digest"]) is not str or len(src["formation_digest"])!=64
                or any(c not in "0123456789abcdef" for c in src["formation_digest"])
                or type(src["origin_clock"]) is not int or not 0<=src["origin_clock"]<clock
                or not text(ref,512) or row.get("inquiry_site")!=here):continue
        recruited=[f for f in situated.get("recruited",[]) if type(f) is dict and f.get("id")==src["form_ref"]]
        if len(recruited)!=1:continue
        form=recruited[0];formation=form.get("historical_formation")
        # Bind the actual current recruited object, not just its ID. Native
        # owner still qualifies the entire independent material history.
        if (type(formation) is not dict or formation.get("actor")!=actor
                or form.get("enables")!=[] or form.get("tendencies")
                or formation.get("new_undertaking_ref") or formation.get("activity_refs")
                or formation.get("retained_prior_episode_dependency") is not True
                or formation.get("retained_current_receipt_dependency") is not True
                or digest(formation)!=src["formation_digest"]):continue
        presence="public_notice_visible:"+ref+":"+str(clock)
        visible=[c for c in access.get("cues",[]) if type(c) is dict and c.get("id")==presence
                 and c.get("kind")=="public_notice_visible" and c.get("public_notice_ref")==ref
                 and c.get("clock")==clock and c.get("location")==here and c.get("modality")=="visual"
                 and c.get("public_content_not_yet_experienced") is True]
        if len(visible)!=1:continue
        bases=[q for q in packet.get("practical_options",[]) if type(q) is dict
               and q.get("grounds_status")=="ACTOR_ACCESSIBLE_UNREAD_PUBLIC_NOTICE"
               and q.get("notice_presence_ref")==presence]
        if len(bases)!=1 or not current_postcomposed_course(packet,actor,bases[0]):continue
        if (bases[0].get("option_id")!=stable_id("visible_notice_inspection",
                {"actor":actor,"clock":clock,"cue":presence}) or constructor(actor,clock,here,src,bases[0])!=row):
            continue
        out.append(row)
    return out


def current_public_destination_option(actor,clock,here,row):
    """Use the native pure constructor; its world-backed issuer remains owner."""
    from um_sorok_organism import practical_inquiry as owner
    from um_sorok_organism.types import stable_id
    constructor=getattr(owner,"public_destination_option",None)
    if not callable(constructor):return False
    src=row.get("received_destination_source")
    if type(src) is not dict:return False
    refs=("notice_ref","exposure_ref","received_at_site","destination_ref","event_ref","experience_ref",
          "perceived_cue_ref","participation_ref","episode_ref")
    hashes=("exposure_digest","participation_digest","episode_digest")
    if (set(src)!=set(refs)|set(hashes)|{"clock"} or not all(text(src[k],512) for k in refs)
            or type(src["clock"]) is not int or not 0<src["clock"]<=clock
            or any(type(src[k]) is not str or len(src[k])!=64 or
                   any(c not in "0123456789abcdef" for c in src[k]) for k in hashes)):
        return False
    event=src["event_ref"];experience=src["experience_ref"]
    if (src["exposure_ref"]!=stable_id("encountered_public_notice",{"actor":actor,"event":event,
                "notice":src["notice_ref"],"received_cue":src["perceived_cue_ref"]})
            or src["participation_ref"]!=stable_id("participation",{"actor":actor,"event":event,
                "experience":experience,"operation":"INSPECT"})
            or src["episode_ref"]!=stable_id("personally_lived_genesis_episode",{"actor":actor,
                "event":event,"experience":experience})):
        return False
    return constructor(actor,clock,here,src)==row


def current_historical_destination_options(packet,actor,rows):
    """Bind the native own candidate; never infer a route, episode or access."""
    from math import isfinite
    from um_sorok_organism.types import stable_id
    access=packet.get("accessible",{});clock=access.get("world_clock");here=access.get("location")
    out=[]
    public=[q for q in rows if q.get("grounds_status")=="PERSONALLY_INSPECTED_PUBLIC_DESTINATION"]
    earlier=[q for q in rows if q.get("grounds_status")!="PERSONALLY_INSPECTED_PUBLIC_DESTINATION"]
    qualified=fresh_own_courses(packet,actor,earlier)
    qualified+= [q for q in public if current_postcomposed_course(packet,actor,q)]
    for q in qualified:
        spec=HISTORICAL_DESTINATION_GROUNDS.get(q.get("grounds_status"))
        if spec is None:continue
        namespace,field,binding=spec
        if namespace=="public_destination_attempt":
            if current_public_destination_option(actor,clock,here,q):out.append(q)
            continue
        b=q.get(field);w=q.get("world_request")
        if type(b) is not dict or type(w) is not dict:continue
        site=b.get("site")
        if (q.get("operation")!="MOVE" or q.get("project_id") is not None
                or q.get("binding_status")!=binding or q.get("not_actor_self_account") is not True
                or q.get("not_world_outcome") is not True or not text(site,512) or site==here
                or w!={"operation":"MOVE","addressed_party_ref":None,"material_object_ref":site}
                or q.get("option_id")!=stable_id(namespace,{"actor":actor,"clock":clock,"source":b,"from":here})):
            continue
        if namespace=="familiar_destination":
            if ("fictional_adult_destination_basis" in q or
                    set(b)!={"site","episode_ref","event_ref","experience_ref","experienced_clock"}
                    or not all(text(b.get(k),512) for k in ("episode_ref","event_ref","experience_ref"))
                    or type(b["experienced_clock"]) is not int or not 0<=b["experienced_clock"]<clock
                    or b["episode_ref"]!=stable_id("personally_lived_genesis_episode",
                        {"actor":actor,"event":b["event_ref"],"experience":b["experience_ref"]})):continue
        else:
            sources=b.get("practice_sources")
            if ("familiar_destination_basis" in q or
                    set(b)!={"site","actor","practice_sources","basis_grade","not_observed_episode_or_conscious_recollection",
                            "not_current_route_or_entry_permission"}
                    or b.get("actor")!=actor or b.get("basis_grade")!="FICTIONAL_ABDUCTIVE_INITIALIZATION"
                    or b.get("not_observed_episode_or_conscious_recollection") is not True
                    or b.get("not_current_route_or_entry_permission") is not True
                    or type(sources) is not list or not sources):continue
            refs=[]
            for row in sources:
                if (type(row) is not dict or set(row)!={"practice_ref","practice_digest","operation","modeled_participation_days"}
                        or not text(row.get("practice_ref"),512) or not row["practice_ref"].startswith("fictional_adult_practice_")
                        or type(row.get("practice_digest")) is not str or len(row["practice_digest"])!=64
                        or any(c not in "0123456789abcdef" for c in row["practice_digest"])
                        or not text(row.get("operation"),80) or type(row.get("modeled_participation_days")) not in (int,float)
                        or not isfinite(row["modeled_participation_days"]) or row["modeled_participation_days"]<=0):break
                refs.append(row["practice_ref"])
            if len(refs)!=len(sources) or refs!=sorted(set(refs)):continue
        out.append(q)
    return out


def historical_destination_fallback_view(packet,*,destinations=True,procurement=False,singing_memory=False):
    """Exclude implicit historical MOVE substitution, not native possibilities.

    The local actor heuristic reads the issued options. Scope the exclusion
    by exact issued IDs as well as the typed basis on either issued roster;
    no new WAIT, route, permission, or world effect is constructed.
    """
    issued=packet.get("options",[])
    flat=packet.get("practical_options",[])
    def historical(q):
        return ((destinations and q.get("operation")=="MOVE" and q.get("grounds_status") in HISTORICAL_DESTINATION_GROUNDS)
                or (procurement and q.get("operation")=="INSPECT" and q.get("grounds_status")==PROCUREMENT_INQUIRY_GROUND)
                or (singing_memory and q.get("operation")=="SING" and "received_singing_memory_choice" in q))
    blocked={q.get("option_id") for q in flat if historical(q)}
    blocked.update(q.get("option_id") for row in issued if row.get("action") in ("MOVE","INSPECT","SING")
                   for q in row.get("practical_alternatives",[]) if historical(q))
    if not blocked:return packet
    def eligible(q):
        return not historical(q) and q.get("option_id") not in blocked
    options=[]
    for row in issued:
        if row.get("action") not in ("MOVE","INSPECT","SING") or not row.get("practical_alternatives"):
            options.append(row);continue
        alternatives=[q for q in row["practical_alternatives"] if eligible(q)]
        if alternatives:options.append({**row,"practical_alternatives":alternatives})
    result=detached(packet)
    result["options"]=detached(options)
    if "practical_options" in packet:
        result["practical_options"]=detached([q for q in flat if eligible(q)])
    return result


def policy_check(policy):
    require(exact_keys(policy,(),("actions","formation","expression","private_rehearsal","private_comparison","nondeclarative_representation","course_election")),"GEN_POLICY_SHAPE")
    if "course_election" in policy:course_election_check(policy["course_election"])
    if "nondeclarative_representation" in policy:
        require(not ({"private_rehearsal","private_comparison"}&set(policy)),"GEN_PRIVATE_SELECTION_CONFLICT")
        nondeclarative_policy_check(policy["nondeclarative_representation"])
    if "private_comparison" in policy:
        r=policy["private_comparison"]
        require("private_rehearsal" not in policy and exact_keys(r,("primary","companion","meaning"))
                and text(r["meaning"]) and r["primary"]!=r["companion"],"GEN_PRIVATE_COMPARISON_POLICY")
        private_comparison_selector_check(r["primary"]);private_comparison_selector_check(r["companion"])
    if "private_rehearsal" in policy:
        r=policy["private_rehearsal"]
        require(exact_keys(r,("affect","meaning"),("memory_event_ref","memory_ref","affect_ref")) and
                r["affect"] in ("REQUIRED","NONE") and text(r["meaning"]) and
                all(text(r[k]) for k in ("memory_event_ref","memory_ref","affect_ref") if k in r) and
                ("affect_ref" not in r or r["affect"]=="REQUIRED"),"GEN_PRIVATE_REHEARSAL_POLICY")
    actions=policy.get("actions",[])
    require(isinstance(actions,list) and len(actions)<=MAX_POLICY_ITEMS,"GEN_ACTION_POLICY_SIZE")
    for rule in actions:
        require(exact_keys(rule,("action",),("material_cultural_pair_match","option_match","project_id","speech_intent","rank_by","pool","project_course_actions","current_match","relational_current_matches","exclude_affect","course_affect_matches","recruited_form_ref","received_care_offer","title_price_ceiling","ordinary_course_trial","relational_coenactment_match","material_concern_match","open_correspondence_match","posted_occasion_match","care_orientation_match","received_course_match")) and
                text(rule["action"],80),"GEN_ACTION_RULE")
        if "material_cultural_pair_match" in rule:
            m=rule["material_cultural_pair_match"];selected=rule.get("option_match",{})
            require(set(rule)<={"action","pool","option_match","material_cultural_pair_match"}
                    and rule["action"] in ("WORK","SING") and rule.get("pool","practical_options")=="practical_options"
                    and exact_keys(m,("other_project_ref",),("relation_ref",))
                    and all(text(v,512) for v in m.values())
                    and type(selected) is dict and text(selected.get("project_id"),512)
                    and selected["project_id"]!=m["other_project_ref"]
                    and selected.get("operation",rule["action"])==rule["action"],
                    "GEN_MATERIAL_CULTURAL_PAIR_SELECTOR")
        if "received_course_match" in rule:
            m=rule["received_course_match"]
            require(set(rule)=={"action","received_course_match"} and rule["action"] in ("WAIT","TURN_OBJECT")
                    and exact_keys(m,("course_kind","expectation_ref","object_ref"))
                    and m["course_kind"] in ("ORDINARY","INTERRUPTION","REENTRY")
                    and text(m["expectation_ref"],512)
                    and (m["object_ref"] is None if rule["action"]=="WAIT" else text(m["object_ref"],512))
                    and (rule["action"]!="WAIT" or m["course_kind"]=="ORDINARY"),
                    "GEN_RECEIVED_COURSE_SELECTOR")
            continue
        if "care_orientation_match" in rule:
            m=rule["care_orientation_match"]
            require(set(rule)=={"action","care_orientation_match"} and rule["action"]=="SIGNAL"
                    and exact_keys(m,("caregiver_ref",),("orientation_ref","reopened_after_actual_contradiction"))
                    and text(m["caregiver_ref"],512)
                    and ("orientation_ref" not in m or text(m["orientation_ref"],512))
                    and ("reopened_after_actual_contradiction" not in m or type(m["reopened_after_actual_contradiction"]) is bool),
                    "GEN_CARE_ORIENTATION_SELECTOR")
            continue
        if "posted_occasion_match" in rule:
            m=rule["posted_occasion_match"];op=rule["action"]
            require(set(rule)=={"action","posted_occasion_match"} and op in ("INSPECT","TURN_OBJECT","MARK_OBJECT","ERASE_OBJECT_MARK","PRACTICE","SING","REST")
                    and exact_keys(m,("occasion_notice_ref","occasion_basis"),("request_ref","activity_object_ref","activity_mark_form","received_singing_memory_ref","received_singing_sign_ref"))
                    and all(text(v,512) for v in m.values())
                    and ("activity_mark_form" not in m or op=="MARK_OBJECT")
                    and (("received_singing_memory_ref" in m)==("received_singing_sign_ref" in m))
                    and ("received_singing_memory_ref" not in m or op=="SING"
                         and m["occasion_basis"]=="OWN_INSPECTED_PUBLIC_TERMS")
                    and m["occasion_basis"] in ("OWN_INSPECTED_PUBLIC_TERMS","VISIBLE_PUBLIC_NOTICE_NOT_YET_READ")
                    and (m["occasion_basis"]!="VISIBLE_PUBLIC_NOTICE_NOT_YET_READ" or
                         op=="INSPECT" and "activity_object_ref" not in m
                         and m.get("request_ref",m["occasion_notice_ref"])==m["occasion_notice_ref"]),
                    "GEN_POSTED_OCCASION_SELECTOR")
            continue
        if "open_correspondence_match" in rule:
            m=rule["open_correspondence_match"];op=rule["action"]
            require(set(rule)=={"action","open_correspondence_match"} and op in ("INSPECT","SIGNAL")
                    and exact_keys(m,("current_material_object_ref" if op=="INSPECT" else "current_other_ref",),("possible_end_ref",))
                    and all(text(v,512) for v in m.values()),"GEN_OPEN_CORRESPONDENCE_SELECTOR")
            continue
        if "material_concern_match" in rule:
            m=rule["material_concern_match"]
            require(set(rule)=={"action","material_concern_match"} and rule["action"] in ("REPAIR","INSPECT")
                    and exact_keys(m,("material_object_ref",),("investment_ref","orientation"))
                    and all(text(v,512) for v in m.values())
                    and ("orientation" not in m or m["orientation"] in
                         (("SUSTAIN",) if rule["action"]=="REPAIR" else ("WITHHOLD","UNRESOLVED"))),
                    "GEN_MATERIAL_CONCERN_SELECTOR")
            continue
        if "relational_coenactment_match" in rule:
            m=rule["relational_coenactment_match"]
            require(set(rule)=={"action","relational_coenactment_match"} and rule["action"] in ("SING","REST")
                    and type(m) is dict and bool(m) and set(m)<={"direct_form_ref","motif_ref","location"}
                    and all(text(v,512) for v in m.values()),"GEN_COENACTMENT_SELECTOR")
            continue
        if rule["action"] in TITLE_OPERATIONS:
            o=rule.get("option_match",{})
            require(rule.get("pool","practical_options")=="practical_options"
                    and type(o) is dict and o.get("grounds_status")=="ACTOR_ACCESSIBLE_OBJECT_TITLE_COURSE"
                    and "project_id" not in rule and "speech_intent" not in rule,
                    "GEN_TITLE_EXACT_OPTION_REQUIRED")
        if rule["action"]=="USE_BODILY_SUPPORT":
            o=rule.get("option_match",{});w=o.get("world_request",{}) if type(o) is dict else {}
            require(type(o) is dict and o.get("grounds_status")=="ACTOR_LOCAL_PRESENT_BODILY_SUPPORT"
                    and o.get("binding_status")=="PRESENT_MEANS_NOT_PURCHASE_OR_EFFECT"
                    and type(w) is dict and set(w)=={"operation","addressed_party_ref","material_object_ref"}
                    and w["operation"]=="USE_BODILY_SUPPORT" and text(w["material_object_ref"],512)
                    and (w["addressed_party_ref"] is None or text(w["addressed_party_ref"],512))
                    and rule.get("pool","practical_options")=="practical_options"
                    and not ({"project_id","speech_intent","rank_by"}&set(rule)),"GEN_BODILY_SUPPORT_EXACT_OPTION_REQUIRED")
        if rule.get("option_match",{}).get("grounds_status")==COURSE_DESK_GROUNDS:
            m=rule["option_match"];w=m.get("world_request",{})
            require(rule["action"]=="INSPECT" and rule.get("pool","practical_options")=="practical_options"
                    and m.get("binding_status","PRESENT_DESK_NOT_PRIVATE_CONTENT")=="PRESENT_DESK_NOT_PRIVATE_CONTENT"
                    and type(w) is dict and w.get("operation")=="INSPECT" and text(w.get("material_object_ref"),512)
                    and w.get("addressed_party_ref") is None
                    and not ({"project_id","rank_by","speech_intent"}&set(rule)),"GEN_COURSE_DESK_EXACT_OPTION")
        if "practice_ref" in rule.get("option_match",{}) or rule.get("option_match",{}).get("grounds_status")=="HISTORICALLY_PRACTICED_PARTICULAR_CARE":
            m=rule.get("option_match",{});w=m.get("world_request",{})
            require(rule["action"] in ("CARE","FEED") and text(m.get("practice_ref"),512)
                    and m.get("grounds_status")=="HISTORICALLY_PRACTICED_PARTICULAR_CARE"
                    and m.get("binding_status")=="OTHER_PRESENT_WORLD_STILL_QUALIFIES_CARE"
                    and m.get("project_id","missing") is None
                    and type(w) is dict and set(w)=={"operation","addressed_party_ref","material_object_ref"}
                    and w.get("operation")==rule["action"] and text(w.get("addressed_party_ref"),512)
                    and w.get("material_object_ref") is None
                    and rule.get("pool","practical_options")=="practical_options"
                    and set(rule)<={"action","pool","option_match"},"GEN_PARTICULAR_CARE_SELECTOR")
        if "own_care_source_ref" in rule.get("option_match",{}):
            o=rule["option_match"]
            require(rule["action"]=="USE_BODILY_SUPPORT" and text(o["own_care_source_ref"],512)
                    and text(o.get("world_request",{}).get("addressed_party_ref"),512),
                    "GEN_BODILY_SUPPORT_CARE_SOURCE")
        if "title_price_ceiling" in rule:
            require(rule["action"] in TITLE_RESPONSES and title_price(rule["title_price_ceiling"]),
                    "GEN_TITLE_PRICE_CEILING")
        if "offered_price" in rule.get("option_match",{}):
            require(rule["action"] in TITLE_RESPONSES and title_price(rule["option_match"]["offered_price"]),
                    "GEN_TITLE_EXACT_PRICE")
        if "received_care_offer" in rule:
            m=rule["received_care_offer"];o=rule.get("option_match",{})
            require(rule["action"] in ("ACCEPT_DEPENDENT_CARE","DECLINE_DEPENDENT_CARE")
                    and rule.get("pool","practical_options")=="practical_options"
                    and exact_keys(m,("source_actor","care_child_ref","care_program_ref"))
                    and all(text(v,512) for v in m.values())
                    and type(o) is dict and o.get("grounds_status")=="ACTOR_LOCAL_DEPENDENT_CARE_COURSE"
                    and type(o.get("world_request",{})) is dict
                    and "material_object_ref" not in o.get("world_request",{}),
                    "GEN_RECEIVED_CARE_OFFER_MATCH")
        if "recruited_form_ref" in rule:
            require(text(rule["recruited_form_ref"],512) and "option_match" in rule
                    and rule.get("pool","practical_options")=="practical_options",
                    "GEN_RECRUITED_FORM_GUARD")
        if rule.get("pool") in ATTENTION_POLICY_POOLS:
            _,fields=ATTENTION_POLICY_POOLS[rule["pool"]]
            m=rule.get("option_match")
            require(set(rule)=={"action","pool","option_match"} and rule["action"]=="ORIENT"
                    and type(m) is dict and bool(m) and set(m)<=fields
                    and all(text(v,512) for v in m.values()),"GEN_ATTENTION_POLICY")
            continue
        if "option_match" in rule:
            require(isinstance(rule["option_match"],dict) and bool(rule["option_match"]) and
                    set(rule["option_match"])<= ACTION_OPTION_MATCH_FIELDS,
                    "GEN_ACTION_MATCH")
            if rule["option_match"].get("grounds_status") in HISTORICAL_DESTINATION_GROUNDS:
                m=rule["option_match"];w=m.get("world_request");spec=HISTORICAL_DESTINATION_GROUNDS[m["grounds_status"]]
                require(rule["action"]=="MOVE" and rule.get("pool","practical_options")=="practical_options"
                        and type(w) is dict and set(w)=={"operation","addressed_party_ref","material_object_ref"}
                        and w["operation"]=="MOVE" and w["addressed_party_ref"] is None
                        and text(w["material_object_ref"],512) and m.get("project_id") is None
                        and m.get("binding_status",spec[2])==spec[2]
                        and m.get("operation","MOVE")=="MOVE","GEN_HISTORICAL_DESTINATION_SELECTOR")
            m=rule["option_match"]
            if "received_destination_source" in m or m.get("grounds_status")=="PERSONALLY_INSPECTED_PUBLIC_DESTINATION":
                b=m.get("received_destination_source")
                require(m.get("grounds_status")=="PERSONALLY_INSPECTED_PUBLIC_DESTINATION"
                        and exact_keys(b,("notice_ref","destination_ref"),("exposure_ref",))
                        and all(text(v,512) for v in b.values())
                        and b["destination_ref"]==m["world_request"]["material_object_ref"],
                        "GEN_PUBLIC_DESTINATION_SOURCE_SELECTOR")
            if "procurement_form_source" in m or m.get("grounds_status")==PROCUREMENT_INQUIRY_GROUND:
                b=m.get("procurement_form_source");w=m.get("world_request")
                require(rule["action"]=="INSPECT" and rule.get("pool","practical_options")=="practical_options"
                        and m.get("grounds_status")==PROCUREMENT_INQUIRY_GROUND
                        and exact_keys(b,("form_ref","course_ref"))
                        and all(text(v,512) for v in b.values())
                        and exact_keys(w,("operation","addressed_party_ref","material_object_ref"))
                        and w["operation"]=="INSPECT" and w["addressed_party_ref"] is None
                        and text(w["material_object_ref"],512) and m.get("project_id") is None
                        and not ({"project_id","speech_intent","rank_by"}&set(rule)),
                        "GEN_PROCUREMENT_INQUIRY_SELECTOR")
            food_fields={"selected_self_meal_source","selected_feeding_source"}&set(rule["option_match"])
            if food_fields:
                spec=FOOD_SOURCE_ALTERNATIVES.get(rule["action"])
                require(spec is not None and food_fields=={spec[0]}
                        and rule["option_match"][spec[0]] in FOOD_SOURCE_VALUES
                        and rule.get("pool","practical_options")=="practical_options","GEN_FOOD_SOURCE_SELECTOR")
            trial_fields={"ordinary_course_basis_ref","hypothesized_difference"}&set(rule["option_match"])
            if trial_fields or "ordinary_course_trial" in rule:
                require(rule.get("pool")=="possible_end_trials" and
                        rule.get("ordinary_course_trial") is True and rule["action"] in ("SING","PRACTICE")
                        and set(rule["option_match"])<={"operation","possible_end_ref","ordinary_course_basis_ref","hypothesized_difference"}
                        and rule["option_match"].get("operation",rule["action"])==rule["action"]
                        and all(text(v,512) for v in rule["option_match"].values())
                        and not ({"project_id","speech_intent","rank_by","course_affect_matches","exclude_affect","recruited_form_ref"}&set(rule)),
                        "GEN_ORDINARY_COURSE_TRIAL_SELECTOR")
            if "counter_due_clock" in rule["option_match"]:
                require(rule["action"]=="COUNTER_MEETING" and
                        type(rule["option_match"]["counter_due_clock"]) is int and
                        rule["option_match"]["counter_due_clock"]>=0 and
                        rule.get("pool","practical_options")=="practical_options",
                        "GEN_COUNTER_MEETING_MATCH")
        if "current_match" in rule:
            m=rule["current_match"]
            if relational_current_selector(m):
                check_relational_current(rule,m)
            else:
                require(isinstance(m,dict) and bool(m) and set(m)<={"action","kind","ref"} and
                        all(text(v,120) for v in m.values()),"GEN_CURRENT_MATCH")
        if "relational_current_matches" in rule:
            matches=rule["relational_current_matches"]
            require("current_match" not in rule and type(matches) is list and 2<=len(matches)<=4
                    and all(relational_current_selector(m) for m in matches)
                    and len({canonical(m) for m in matches})==len(matches),
                    "GEN_RELATIONAL_CURRENT_CONJUNCTION")
            for m in matches:check_relational_current(rule,m)
        if "course_affect_matches" in rule:
            matches=rule["course_affect_matches"]
            require("option_match" in rule and rule.get("pool","practical_options")=="practical_options"
                    and isinstance(matches,list) and 1<=len(matches)<=4
                    and all((exact_keys(m,("ref","orientation")) and text(m["ref"],512) or
                             exact_keys(m,("expectation_ref","orientation"),("object_affect_ref",)) and
                             text(m["expectation_ref"],512) and
                             ("object_affect_ref" not in m or m["object_affect_ref"] is None or
                              text(m["object_affect_ref"],512)))
                        and m["orientation"] in ("APPROACH","WITHHOLD","NO_DIRECT_TENDENCY") for m in matches)
                    and len({canonical(m) for m in matches})==len(matches)
                    and len({m["ref"] for m in matches if "ref" in m})==sum("ref" in m for m in matches),
                    "GEN_COURSE_AFFECT_MATCH")
        if "exclude_affect" in rule:
            m=rule["exclude_affect"]
            require("option_match" in rule and rule.get("pool","practical_options")=="practical_options" and
                    exact_keys(m,("course_orientation",),("basis",)) and
                    m["course_orientation"] in ("APPROACH","WITHHOLD") and
                    ("basis" not in m or (exact_keys(m["basis"],("formation_source",)) and
                        text(m["basis"]["formation_source"],100))),"GEN_AFFECT_EXCLUSION")
        if "project_course_actions" in rule:
            require(rule["action"]=="SELECT_HIGHEST_CURRENT_PROJECT_COURSE" and
                    isinstance(rule["project_course_actions"],list) and 1<=len(rule["project_course_actions"])<=12
                    and all(text(v,80) for v in rule["project_course_actions"]) and
                    set(rule)=={"action","project_course_actions"},"GEN_PROJECT_COURSE_RANK")
        if "ordinary_course_trial" in rule:
            require(rule.get("ordinary_course_trial") is True and rule.get("pool")=="possible_end_trials"
                    and "option_match" in rule and rule["action"] in ("SING","PRACTICE"),"GEN_ORDINARY_COURSE_TRIAL_SELECTOR")
        if "pool" in rule:
            require(rule["pool"] in ("practical_options","addressed_lexical_options","possible_end_trials","ensemble_options") and
                    "option_match" in rule,"GEN_ACTION_POOL")
            if rule["pool"]=="addressed_lexical_options":
                require(rule["action"]=="SPEAK" and text(rule.get("speech_intent"),500),"GEN_LEXICAL_ADDRESS_INTENT")
            if rule["pool"]=="ensemble_options":
                require(rule["action"]=="SING" and "speech_intent" not in rule and
                        rule["option_match"].get("grounds_status")=="CURRENT_PLURAL_VOCAL_INVITATION",
                        "GEN_ENSEMBLE_POLICY")
            if rule["pool"]=="possible_end_trials":
                require("speech_intent" not in rule and "project_id" not in rule,"GEN_TRIAL_POLICY")
        if "rank_by" in rule:
            require(rule["rank_by"]=="LATEST_PERSONALLY_SENSED_REGULATION" and
                    rule["action"]=="SIGNAL" and
                    rule.get("option_match",{}).get("grounds_status")=="HISTORICALLY_ACQUIRED_CO_REGULATION",
                    "GEN_REGULATION_RANK_SCOPE")
        if "project_id" in rule:
            require(rule["project_id"] is None or text(rule["project_id"]),"GEN_PROJECT_REF")
        if "speech_intent" in rule:
            require(rule["action"]=="SPEAK" and text(rule["speech_intent"],500),"GEN_SPEECH_INTENT")
    if "expression" in policy:
        require(exact_keys(policy["expression"],(),("speech","surface")) and
                all(text(v,500) for v in policy["expression"].values()),"GEN_EXPRESSION_POLICY")
    formation=policy.get("formation",{"base":"LOCAL","rules":[]})
    require(exact_keys(formation,("base","rules")) and formation["base"] in ("LOCAL","NONE") and
            isinstance(formation["rules"],list) and len(formation["rules"])<=MAX_POLICY_ITEMS,
            "GEN_FORMATION_POLICY")
    for rule in formation["rules"]:
        if "receipt_construct" in rule:
            receipt_construct_check(rule)
        elif exact_keys(rule,("private_construct","augment"),("match",)):
            kind=rule["private_construct"];v=rule["augment"];m=rule.get("match",{})
            if kind=="RECONSTITUTE_RELATION":
                private_reconstitution_meaning_check(v,m)
                continue
            if kind=="RECONSTITUTE_NONDECLARATIVE":
                nondeclarative_reconstitution_meaning_check(v,m)
                continue
            require(isinstance(m,dict) and set(m)<={"private_affect_ref","possible_end_ref","possible_object"} and
                    all(text(x) for x in m.values()),"GEN_PRIVATE_CONSTRUCT_MATCH")
            require(kind in ("NOTICE_END","TAKE_UP_END"),"GEN_PRIVATE_CONSTRUCT_KIND")
            require(exact_keys(v,("possible_object","means") if kind=="NOTICE_END" else ("means",)) and
                    ("possible_object" not in v or text(v["possible_object"])) and
                    isinstance(v["means"],list) and 1<=len(v["means"])<=3 and
                    all(x in ("REST","ORIENT","EAT") for x in v["means"]) and
                    len(set(v["means"]))==len(v["means"]),"GEN_PRIVATE_CONSTRUCT_MEANING")
        elif exact_keys(rule,("candidate",),("when",)):
            c=rule["candidate"]
            require(isinstance(c,dict) and c.get("kind") in
                    ("MEMORY","ACQUIRE_HISTORICAL_ORIENTATION"),"GEN_DIRECT_KIND")
            if c["kind"]=="MEMORY":
                require(exact_keys(c,("kind","content","cue_terms")) and text(c["content"]) and
                        isinstance(c["cue_terms"],list) and 1<=len(c["cue_terms"])<=12 and
                        all(text(v,80) for v in c["cue_terms"]),"GEN_DIRECT_MEMORY")
            else:
                require(exact_keys(c,("kind","operation","orientation_mode")) and
                        text(c["operation"],80) and c["orientation_mode"] in ("APPROACH","WITHHOLD"),
                        "GEN_DIRECT_ORIENTATION")
            require(isinstance(rule.get("when",{}),dict) and
                    set(rule.get("when",{}))<= {"own_action","status","participated"},
                    "GEN_DIRECT_CONDITION")
        else:
            require(exact_keys(rule,("offer",),("match","augment","resolver","construct")) and
                    isinstance(rule["offer"],str) and
                    (rule["offer"].startswith(("historically_possible_","historically_proposed_")) or
                     rule.get("construct") in DEPENDENT_FORMATION_OFFERS and
                     rule["offer"] in DEPENDENT_FORMATION_OFFERS[rule["construct"]] or
                     rule.get("construct") in EXERCISED_POWER_SOURCE_FIELDS and
                     rule["offer"]==EXERCISED_POWER_SOURCE_FIELDS[rule["construct"]][0]) and
                    isinstance(rule.get("match",{}),dict) and isinstance(rule.get("augment",{}),dict),
                    "GEN_NOMINATION_RULE")
            if rule["offer"] in ("historically_possible_co_regulation","historically_possible_plural_care","historically_possible_co_regulation_revision","historically_possible_reopened_care"):
                require(rule.get("construct") in CARE_CONSTRUCTS or
                        rule["offer"]=="historically_possible_plural_care" and rule.get("resolver")=="EXISTING_PLURAL_CARE_SOURCE_RESOLUTION",
                        "GEN_CARE_TYPED_OFFER")
            if rule["offer"] in ("historically_possible_open_material_meanings","historically_possible_open_material_revisions"):
                require(rule.get("construct") in ("OPEN_MATERIAL_MEANING","MATERIAL_CONCERN_REVISION"),"GEN_OPEN_MATERIAL_TYPED_OFFER")
            if rule["offer"] in ("historically_possible_aggregate_practice_formations","historically_possible_coenactment_formations"):
                require(rule.get("construct") in ("AGGREGATE_PRACTICE_FORMATION","COENACTMENT_FORMATION"),"GEN_RECEIVING_FORM_TYPED_OFFER")
            if rule["offer"] in ("historically_possible_coactivation_motifs","historically_possible_coactivation_revisions"):
                require(rule.get("construct") in ("COACTIVATION_MOTIF","COACTIVATION_REVISION"),"GEN_COACTIVATION_TYPED_OFFER")
            if rule["offer"] in ("historically_possible_ordinary_course_ends","historically_possible_ordinary_course_takeups"):
                require(rule.get("construct") in ("ORDINARY_COURSE_END","ORDINARY_COURSE_TAKEUP"),
                        "GEN_ORDINARY_COURSE_TYPED_OFFER")
            if rule["offer"] in MEMORY_ACCESS_OFFERS:
                require("construct" not in rule and "resolver" not in rule and not rule.get("augment"),
                        "GEN_MEMORY_ACCESS_EXACT_ONLY")
            if "resolver" in rule:
                require(rule["offer"]=="historically_possible_plural_care" and
                        rule["resolver"]=="EXISTING_PLURAL_CARE_SOURCE_RESOLUTION" and
                        not rule.get("augment"),"GEN_RESOLVER_SCOPE")
            if "construct" in rule:
                require(rule["construct"] in (*TYPED_FORMATION_OFFERS,"LEXICAL_PROJECT_REVALUATION","CROSS_OBJECT_POSSIBLE_END","INCIDENTAL_END_TAKEUP","INDEPENDENT_DIRECTION_POSSIBLE_END","INDEPENDENT_DIRECTION_TAKEUP")
                        and not rule.get("resolver"),"GEN_TYPED_CONSTRUCTION")
                require(rule["offer"] in TYPED_FORMATION_OFFERS.get(rule["construct"],()) or rule["offer"]=={"LEXICAL_PROJECT_REVALUATION":"historically_possible_lexical_project_revaluations",
                    "CROSS_OBJECT_POSSIBLE_END":"historically_possible_cross_object_significance",
                    "INDEPENDENT_DIRECTION_POSSIBLE_END":"historically_possible_independent_directions",
                    "INDEPENDENT_DIRECTION_TAKEUP":"historically_possible_incidental_takeup",
                    "INCIDENTAL_END_TAKEUP":"historically_possible_incidental_takeup"}.get(rule["construct"]),
                    "GEN_TYPED_CONSTRUCTION_OFFER")
            # Only semantic fields, never an invented source ref or owner basis.
            allowed={"interpretive_hypothesis","personal_significance","personal_sense",
                     "affect_name","course_orientation","priority","anticipated_availability",
                     "revision","new_relation","new_polarity"}
            if rule.get("construct") in TYPED_FORMATION_OFFERS:
                rich_meaning_check(rule["construct"],rule.get("augment",{}))
            elif rule.get("construct")=="LEXICAL_PROJECT_REVALUATION":
                v=rule.get("augment",{});require(exact_keys(v,("priority","personal_significance")) and
                    type(v["priority"]) in (int,float) and isfinite(v["priority"]) and v["priority"]>=0 and
                    text(v["personal_significance"]),"GEN_LEXICAL_MEANING")
            elif rule.get("construct") in ("CROSS_OBJECT_POSSIBLE_END","INDEPENDENT_DIRECTION_POSSIBLE_END"):
                v=rule.get("augment",{});require(exact_keys(v,("possible_object","possible_means","cue_terms")) and
                    text(v["possible_object"]) and v["possible_means"]==(["INSPECT","REPAIR"] if rule["construct"]=="INDEPENDENT_DIRECTION_POSSIBLE_END" else ["INSPECT"]) and
                    isinstance(v["cue_terms"],list) and 1<=len(v["cue_terms"])<=12 and
                    all(text(k,80) for k in v["cue_terms"]),"GEN_CROSS_OBJECT_MEANING")
            elif rule.get("construct")=="INCIDENTAL_END_TAKEUP":
                require(rule.get("augment")=={"means":["INSPECT"]},"GEN_TAKEUP_MEANS")
            elif rule.get("construct")=="INDEPENDENT_DIRECTION_TAKEUP":
                require(rule.get("augment")=={"means":["REPAIR"]},"GEN_DIRECTION_TAKEUP_MEANS")
            else:require(set(rule.get("augment",{}))<=allowed,"GEN_NOMINATION_AUGMENT")
    historical_relational_selectors(policy)

# R44: typed wrappers for existing native offer grammars. The offered basis
# is copied at dispatch, never supplied by the remote policy. Semantic choices
# remain conditional and may be withheld; the native development owner admits.
# H33/H34 owners issue these sources only after actual prior exercise and
# a separately qualified receiving activity. Shared binding is transport
# machinery, not a general law of psychological formation.
EXERCISED_POWER_SOURCE_FIELDS={
    "EXERCISED_AFFECT_FORMATION":("historically_exercised_affect_sources","exercised_affect_source_ref"),
    "EXERCISED_COREGULATION_FORMATION":("historically_exercised_coregulation_sources","exercised_coregulation_source_ref"),
    "EXERCISED_CULTURAL_INQUIRY_FORMATION":("historically_exercised_cultural_inquiry_sources","exercised_cultural_inquiry_source_ref"),
    "EXERCISED_FORM_CONTINUATION":("historically_exercised_formation_sources","exercised_form_source_refs"),
}

MATERIAL_CULTURAL_CONSTRUCTS={
    "VOCAL_LIVELIHOOD_FORMATION":("historically_possible_vocal_livelihood_sources","vocal_livelihood_source","vocal_livelihood_source_ref"),
    "VOCAL_REPRODUCTION_FORMATION":("historically_possible_vocal_reproduction_sources","vocal_material_reproduction_source","vocal_reproduction_source_ref"),
    "MATERIAL_CULTURAL_RECONSTITUTION":("historically_possible_material_cultural_reconstitutions","material_cultural_reconstitution","material_cultural_reconstitution_ref"),
}

def material_cultural_meaning_check(kind,v):
    relation=kind=="MATERIAL_CULTURAL_RECONSTITUTION"
    allowed=("relation",) if relation else (("undertaking","recruitment_mode") if kind=="VOCAL_LIVELIHOOD_FORMATION" else ("undertaking",))
    require(exact_keys(v,("form","relation") if relation else ("form",),allowed),"GEN_MATERIAL_CULTURAL_AUGMENT")
    f=v["form"]
    require(exact_keys(f,("id","kind","content"),("access","strength")) and text(f["id"],120)
            and f["kind"] in (("TENSION","RELATIONAL_INVESTMENT") if relation else ("MEDIATOR","TENSION","RELATIONAL_INVESTMENT","PRACTICE"))
            and text(f["content"],1024),"GEN_MATERIAL_CULTURAL_FORM")
    if "access" in f:require(f["access"] in ("tacit","articulated","controlled"),"GEN_MATERIAL_CULTURAL_ACCESS")
    if "strength" in f:require(type(f["strength"]) in (int,float) and isfinite(f["strength"]) and 0<=f["strength"]<=1,"GEN_MATERIAL_CULTURAL_STRENGTH")
    if relation:require(v["relation"] in RELATIONS,"GEN_MATERIAL_CULTURAL_RELATION")
    if "recruitment_mode" in v:require(v["recruitment_mode"] in ("SITUATED_SIGN","INHABITED_LOCAL_CONTEXT"),"GEN_MATERIAL_CULTURAL_MODE")
    if "undertaking" in v:
        u=v["undertaking"]
        require(exact_keys(u,("id","object","motive"),("priority",)) and all(text(u[k],512) for k in ("id","object","motive")),"GEN_MATERIAL_CULTURAL_UNDERTAKING")
        if "priority" in u:require(type(u["priority"]) in (int,float) and isfinite(u["priority"]) and 0<=u["priority"]<=1,"GEN_MATERIAL_CULTURAL_PRIORITY")

def material_cultural_candidate(kind,q,v,packet):
    # Native issued actual material/cultural receipt, not a new world reader.
    # Only meaning, relation and optional undertaking are proposed.
    from um_sorok_organism.types import stable_id
    if type(q) is not dict or type(packet) is not dict:return None
    e=packet.get("experience",{});a=packet.get("actor",{}).get("id")
    ev=packet.get("evidence_path",{}).get("event");loc=e.get("location")
    field,identity,basis_key=MATERIAL_CULTURAL_CONSTRUCTS[kind]
    if (not text(a,512) or q.get("actor")!=a or e.get("actor")!=a
            or not text(e.get("ref"),512) or not text(ev,512) or not text(loc,512)
            or type(e.get("clock")) is not int or not text(q.get("id"),512)
            or sum(type(row) is dict and row.get("id")==q["id"] for row in packet.get(field,[]))!=1
            or q["id"]!=stable_id(identity,{k:x for k,x in q.items() if k!="id"})):return None
    relation=kind=="MATERIAL_CULTURAL_RECONSTITUTION"
    obstruction=relation and q.get("source_kind")=="LIVED_LIVELIHOOD_OBSTRUCTION"
    if e.get("status")!=("BLOCKED" if obstruction else "PERFORMED"):return None
    if not obstruction and (e.get("participated") is not True or
            (e.get("own_practical_selection") or {}).get("status")!="ACTOR_POLICY_PRACTICAL_ATTEMPT"):return None
    try:
        if kind=="VOCAL_LIVELIHOOD_FORMATION":
            op="WORK";current=q["work"];sign=current["sign_ref"]
            priors=[q["vocal"]["episode_ref"]];sources=[]
        elif kind=="VOCAL_REPRODUCTION_FORMATION":
            op="SING";current=q["vocal"];sign=current["own_sign_ref"]
            priors=[q[k]["episode_ref"] for k in ("work","purchase","meal")];sources=[q["livelihood_form_ref"]]
        else:
            op=q["receiving_operation"];current=q["receiving"];sign=q["current_sign_ref"]
            priors=q["prior_episode_refs"];sources=[q["livelihood_form_ref"]]
            if op not in ("WORK","SING") or (obstruction and op!="WORK"):return None
        if (e.get("own_action")!=op or current.get("event_ref")!=ev or current.get("experience_ref")!=e["ref"]
                or current.get("clock")!=e["clock"] or current.get("location")!=loc
                or not text(sign,512) or not isinstance(priors,list) or not priors
                or not all(text(x,512) for x in priors+sources)
                or len(set(priors))!=len(priors)
                or sum(type(s) is dict and s.get("id")==sign and s.get("source_actor")==a
                       and s.get("kind")=="performed_"+op.lower() for s in e.get("perceived_cues",[]))!=1):return None
    except (KeyError,TypeError,AttributeError):return None
    f={**detached(v["form"]),"cues":[op.lower()],"enables":[] if relation else [op],"scope":{"locations":[loc]}}
    basis={"experience_ref":e["ref"],"cue_refs":[sign],"prior_episode_refs":detached(priors),
           "source_form_refs":sources,basis_key:q["id"]}
    if "recruitment_mode" in v:basis["vocal_livelihood_recruitment_mode"]=v["recruitment_mode"]
    c={"kind":"ADD_FORM","form":f,"formation_basis":basis}
    if relation:c["source_links"]=[{"source_form_ref":sources[0],"relation":v["relation"],"direction":"FROM_NEW_FORM"}]
    if "undertaking" in v:c["new_undertaking"]={**detached(v["undertaking"]),"means":[op]}
    return c

def material_cultural_interactivity_candidate(q,v,packet):
    """Bind an existing native offer from actual reciprocal allocations."""
    e=packet.get("experience",{});a=packet.get("actor",{}).get("id")
    ev=packet.get("evidence_path",{}).get("event");sel=e.get("own_practical_selection") or {}
    if (type(q) is not dict or q.get("course_relation_kind")!="MATERIAL_CULTURAL_USE_TIME"
            or not text(a,512) or q.get("actor")!=a or e.get("actor")!=a
            or not text(ev,512) or q.get("origin_event")!=ev or q.get("experience_ref")!=e.get("ref")
            or q.get("location")!=e.get("location") or e.get("status")!="PERFORMED"
            or e.get("participated") is not True or sel.get("actor")!=a
            or sel.get("status")!="ACTOR_POLICY_PRACTICAL_ATTEMPT"
            or q.get("selected_operation")!=e.get("own_action")
            or {q.get("selected_operation"),q.get("deferred_operation")}!={"WORK","SING"}
            or sel.get("selected_project_refs")!=[q.get("selected_project")]
            or not text(q.get("selected_project"),512) or not text(q.get("deferred_project"),512)
            or q["selected_project"]==q["deferred_project"]
            or q.get("not_proof_of_foregone_outcome_or_fixed_priority") is not True):return None
    now=q.get("current_allocation") or {};old=q.get("earlier_reverse_allocation") or {}
    rec=now.get("receipt") or {};prior=old.get("receipt") or {}
    if (now.get("deferral")!=sel.get("interactivity_deferral")
            or now.get("operation")!=q["selected_operation"] or old.get("operation")!=q["deferred_operation"]
            or rec.get("event_ref")!=ev or rec.get("experience_ref")!=e.get("ref")
            or rec.get("clock")!=e.get("clock") or rec.get("location")!=e.get("location")
            or type(prior.get("clock")) is not int or type(rec.get("clock")) is not int
            or prior["clock"]>=rec["clock"] or prior.get("location")!=e.get("location")
            or sum(type(c) is dict and c.get("id")==q.get("received_own_sign_ref")
                   and c.get("source_actor")==a and c.get("kind")=="performed_"+e["own_action"].lower()
                   for c in e.get("perceived_cues",[]))!=1):return None
    return {"kind":"ACQUIRE_INTERACTIVITY_RELATION","basis":detached(q),"personal_sense":v["personal_sense"]}

RECURRENT_SYMBOLIC_CONSTRUCTS={
    "RECURRENT_CONFIGURATION_FORMATION":("historically_possible_recurrent_formations","recurrent_formation_source","recurrent_configuration_basis_ref"),
    "SYMBOLIC_RECOGNITION":("historically_possible_symbolic_recognitions","symbolic_recognition_source","symbolic_recognition_basis_ref"),
}

def symbolic_participation_meaning_check(v):
    require(exact_keys(v,("form",)) and
            exact_keys(v["form"],("id","content","cues","tendencies"),("strength","access")),"GEN_SYMBOLIC_PARTICIPATION_AUGMENT")
    f=v["form"]
    require(text(f["id"],120) and text(f["content"],1024)
            and type(f["cues"]) is list and 1<=len(f["cues"])<=12 and all(text(x,120) for x in f["cues"])
            and type(f["tendencies"]) is list and 1<=len(f["tendencies"])<=8
            and all(exact_keys(t,("action","polarity"),("cue_terms",)) and text(t["action"],80)
                and t["polarity"] in ("APPROACH","WITHHOLD")
                and ("cue_terms" not in t or (type(t["cue_terms"]) is list and len(t["cue_terms"])<=12
                     and all(text(x,120) for x in t["cue_terms"]))) for t in f["tendencies"]),
            "GEN_SYMBOLIC_PARTICIPATION_FORM")
    if "strength" in f:
        x=f["strength"];require(type(x) in (int,float) and isfinite(x) and 0<=x<=1,"GEN_SYMBOLIC_PARTICIPATION_STRENGTH")
    if "access" in f:require(f["access"] in ("tacit","articulated","controlled"),"GEN_SYMBOLIC_PARTICIPATION_ACCESS")


def symbolic_participation_candidate(q,v,packet):
    # Earlier selected exercise and this independently performed different
    # activity are indispensable. Co-recruitment or words alone mint no skill.
    from um_sorok_organism.types import stable_id,digest as native_digest
    from um_sorok_organism.historical_formation import terms
    e=packet.get("experience",{});a=packet.get("actor",{}).get("id")
    event=packet.get("evidence_path",{}).get("event");site=e.get("location")
    sel=e.get("own_practical_selection") or {};op=q.get("receiving_operation")
    refs=q.get("current_sign_refs");prior=q.get("source_episode_ref")
    mediator=q.get("mediator_ref");target=q.get("target_ref")
    if (not text(a) or q.get("actor")!=a or e.get("actor")!=a
            or not text(event,512) or q.get("event_ref")!=event or q.get("experience_ref")!=e.get("ref")
            or not text(e.get("ref"),512) or not text(site,512) or q.get("location")!=site
            or type(e.get("clock")) is not int or q.get("clock")!=e["clock"]
            or not text(op,80) or op in ("WAIT","SPEAK","MOVE") or e.get("own_action")!=op
            or e.get("status")!="PERFORMED" or e.get("participated") is not True
            or sel.get("actor")!=a or sel.get("status")!="ACTOR_POLICY_PRACTICAL_ATTEMPT"
            or sel.get("selected_project_refs")!=[] or sel.get("possible_end_trial") is not None
            or not all(text(q.get(k),512) for k in ("id","source_episode_ref","source_event_ref","mediator_ref","target_ref"))
            or mediator==target or v["form"]["id"] in (mediator,target)
            or q["source_event_ref"]==event or prior==q.get("current_episode_ref")
            or not text(q.get("source_operation"),80) or q["source_operation"]==op
            or q.get("not_transferred_skill_assent_or_sole_cause") is not True
            or q["id"]!=stable_id("symbolic_participation_source",{k:x for k,x in q.items() if k!="id"})
            or sum(type(x) is dict and x.get("id")==q["id"] for x in packet.get("historically_possible_symbolic_participations",[]))!=1
            or type(refs) is not list or not 1<=len(refs)<=8 or not all(text(x,512) for x in refs)
            or refs!=sorted(set(refs))):return None
    use=q.get("source_use");edge=q.get("edge")
    if (type(use) is not dict or type(edge) is not dict
            or use.get("id")!=stable_id("exercised_formation_source",{k:x for k,x in use.items() if k!="id"})
            or use.get("use_kind")!="EXPLICIT_PROJECT_FREE_FORM_EXERCISE"
            or use.get("not_a_conscious_reason_or_new_means_grant") is not True
            or use.get("actor")!=a or use.get("source_form_ref")!=target
            or use.get("episode_ref")!=prior or use.get("event_ref")!=q["source_event_ref"]
            or use.get("operation")!=q["source_operation"] or use.get("location")!=site
            or use.get("as_of_clock")!=e["clock"] or use.get("project_ref") is not None
            or edge.get("id")!=stable_id("symbolic_course_edge",{k:x for k,x in edge.items() if k!="id"})
            or edge.get("actor")!=a or edge.get("mediator_ref")!=mediator or edge.get("target_ref")!=target
            or edge.get("location")!=site or edge.get("not_sole_cause_or_actor_self_account") is not True
            or type(edge.get("choice_clock")) is not int or edge["choice_clock"]>=e["clock"]
            or not text(q.get("mediator_meaning"),1024)
            or edge.get("mediator_meaning_digest")!=native_digest(q["mediator_meaning"])):return None
    signs=[]
    for ref in refs:
        matches=[c for c in e.get("perceived_cues",[]) if type(c) is dict and c.get("id")==ref
                 and c.get("kind")=="performed_"+op.lower() and c.get("source_actor")==a]
        if len(matches)!=1:return None
        signs+=matches
    available=set().union(*(terms(c) for c in signs));f=detached(v["form"])
    if (not {x.casefold() for x in f["cues"]}<=available
            or any(t["action"]!=op or not {x.casefold() for x in t.get("cue_terms",[])}<=available
                   for t in f["tendencies"])):return None
    f.update(kind="TENSION",enables=[op],scope={"locations":[site]})
    return {"kind":"ADD_FORM","form":f,
            "formation_basis":{"experience_ref":e["ref"],"cue_refs":detached(refs),
                               "prior_episode_refs":[prior],"source_form_refs":[mediator,target],
                               "retain_named_prior_episode_witnesses":True,"retain_current_receipt_witness":True,
                               "symbolic_participation_basis_ref":q["id"]}}


def recurrent_symbolic_meaning_check(kind,v):
    recognition=kind=="SYMBOLIC_RECOGNITION"
    require(exact_keys(v,("form","targets") if recognition else ("form",)),"GEN_RECURRENT_SYMBOLIC_AUGMENT")
    f=v["form"]
    require(exact_keys(f,("id","content") if recognition else ("id","content","cues","tendencies"),
                       ("strength",) if recognition else ("access","strength"))
            and text(f["id"],120) and text(f["content"],1024),"GEN_RECURRENT_SYMBOLIC_FORM")
    if "strength" in f:require(type(f["strength"]) in (int,float) and isfinite(f["strength"]) and 0<=f["strength"]<=1,"GEN_RECURRENT_SYMBOLIC_STRENGTH")
    if recognition:
        rows=v["targets"]
        require(type(rows) is list and 1<=len(rows)<=4,"GEN_SYMBOLIC_RECOGNITION_TARGETS")
        indexed=all(exact_keys(q,("index","relation")) and type(q["index"]) is int
                    and 0<=q["index"]<4 and q["relation"] in RELATIONS for q in rows)
        named=all(exact_keys(q,("form_ref","origin_episode_ref","relation"))
                  and text(q["form_ref"],512) and text(q["origin_episode_ref"],512)
                  and q["relation"] in RELATIONS for q in rows)
        require((indexed and len({q["index"] for q in rows})==len(rows))
                or (named and len({q["form_ref"] for q in rows})==len(rows)),
                "GEN_SYMBOLIC_RECOGNITION_TARGETS")
    else:
        require("access" not in f or f["access"] in ("tacit","articulated","controlled"),"GEN_RECURRENT_FORM_ACCESS")
        require(type(f["cues"]) is list and len(f["cues"])<=12 and all(text(x,120) for x in f["cues"])
                and type(f["tendencies"]) is list and 1<=len(f["tendencies"])<=8
                and all(exact_keys(t,("action","polarity"),("cue_terms",))
                    and t["action"] in ("REST","SING") and t["polarity"] in ("APPROACH","WITHHOLD")
                    and ("cue_terms" not in t or type(t["cue_terms"]) is list and len(t["cue_terms"])<=12
                        and all(text(x,120) for x in t["cue_terms"])) for t in f["tendencies"]),
                "GEN_RECURRENT_FORM_TENDENCIES")

def recurrent_symbolic_candidate(kind,q,v,packet):
    """Native received recurrence/recognition; no semantic affinity or assent oracle."""
    from um_sorok_organism.types import stable_id,digest as native_digest
    from um_sorok_organism.historical_formation import terms
    if type(q) is not dict or type(packet) is not dict:return None
    field,identity,basis_key=RECURRENT_SYMBOLIC_CONSTRUCTS[kind]
    e=packet.get("experience",{});a=packet.get("actor",{}).get("id")
    event=packet.get("evidence_path",{}).get("event");site=e.get("location")
    if (not text(a,512) or q.get("actor")!=a or e.get("actor")!=a
            or not text(event,512) or q.get("event_ref")!=event
            or not text(e.get("ref"),512) or q.get("experience_ref")!=e["ref"]
            or not text(site,512) or q.get("location")!=site
            or type(e.get("clock")) is not int or q.get("clock")!=e["clock"]
            or not text(q.get("id"),512) or q["id"]!=stable_id(identity,{k:x for k,x in q.items() if k!="id"})
            or sum(type(x) is dict and x.get("id")==q["id"] for x in packet.get(field,[]))!=1
            or not text(q.get("current_sign_ref"),512)):return None
    sign=[c for c in e.get("perceived_cues",[]) if type(c) is dict and c.get("id")==q["current_sign_ref"]]
    if len(sign)!=1:return None
    sign=sign[0]
    f=detached(v["form"]);basis={"experience_ref":e["ref"],"cue_refs":[sign["id"]],basis_key:q["id"]}
    if kind=="RECURRENT_CONFIGURATION_FORMATION":
        op=q.get("receiving_operation");sel=e.get("own_practical_selection") or {}
        prior=q.get("prior_episode_refs");events=q.get("prior_event_refs")
        if (op not in ("REST","SING") or e.get("own_action")!=op or e.get("status")!="PERFORMED"
                or e.get("participated") is not True or sel.get("actor")!=a
                or sel.get("status")!="ACTOR_POLICY_PRACTICAL_ATTEMPT" or sel.get("selected_project_refs")!=[]
                or sel.get("possible_end_trial") or sign.get("kind")!="performed_"+op.lower()
                or sign.get("source_actor")!=a or q.get("no_automatic_formation_or_new_means") is not True
                or type(prior) is not list or type(events) is not list or len(prior)<3 or len(prior)!=len(events)
                or not all(text(x,512) for x in prior+events)
                or len(set(prior))!=len(prior) or len(set(events))!=len(events)
                or any(t["action"]!=op for t in f["tendencies"])
                or not {x.casefold() for x in f["cues"]}<=terms(sign)
                or any(not {x.casefold() for x in t.get("cue_terms",[])}<=terms(sign) for t in f["tendencies"])):return None
        f.update(kind="TENSION",enables=[op],scope={"locations":[site]})
        basis.update(prior_episode_refs=detached(prior),source_form_refs=[])
        return {"kind":"ADD_FORM","form":f,"formation_basis":basis}
    words=q.get("received_words")
    if (e.get("status")!="OBSERVED" or e.get("own_action") is not None
            or sign.get("kind")!="performed_speak" or sign.get("source_actor")!=q.get("source_actor")
            or not text(q.get("source_actor"),512) or q["source_actor"]==a
            or sign.get("lexical_acquisition_route")!="VOLUNTARILY_ADDRESSED_TO_SELF"
            or sign.get("utterance_grade")!="SOURCEFREE_REALIZED_LEXICAL_OCCURRENCE"
            or sign.get("clock")!=e["clock"] or sign.get("location")!=site
            or not text(words,500) or sign.get("spoken_text")!=words
            or sign.get("utterance_text_hash")!=native_digest(words) or q.get("words_digest")!=native_digest(words)
            or q.get("not_assent_truth_comprehension_or_automatic_formation") is not True):return None
    targets=q.get("targets")
    if type(targets) is not list or not 1<=len(targets)<=4 or any(type(t) is not dict for t in targets):return None
    refs=[];priors=[];links=[]
    for choice in v["targets"]:
        if "index" in choice:
            i=choice["index"]
            if not 0<=i<len(targets):return None
            t=targets[i]
        else:
            hits=[t for t in targets if t.get("form_ref")==choice["form_ref"]
                  and t.get("origin_episode_ref")==choice["origin_episode_ref"]]
            if len(hits)!=1:return None
            t=hits[0]
        ref=t.get("form_ref");prior=t.get("origin_episode_ref")
        if (not text(ref,512) or not text(prior,512) or ref in refs
                or sum(x.get("form_ref")==ref for x in targets)!=1
                or type(t.get("origin_clock")) is not int or t["origin_clock"]>=e["clock"]
                or not isinstance(t.get("personal_meaning"),dict)
                or t.get("form_meaning_digest")!=native_digest(t["personal_meaning"])):return None
        refs.append(ref)
        if prior not in priors:priors.append(prior)
        links.append({"source_form_ref":ref,"relation":choice["relation"],"direction":"FROM_NEW_FORM"})
    f.update(kind="MEDIATOR",cues=["speech"],scope={"locations":[site]},enables=[],access="articulated")
    basis.update(prior_episode_refs=priors,source_form_refs=refs,retain_current_receipt_witness=True)
    return {"kind":"ADD_FORM","form":f,"formation_basis":basis,"source_links":links}

TYPED_FORMATION_OFFERS = {
    **{kind:(spec[0],) for kind,spec in RECURRENT_SYMBOLIC_CONSTRUCTS.items()},
    "SYMBOLIC_PARTICIPATION": ("historically_possible_symbolic_participations",),
    "MATERIAL_CULTURAL_INTERACTIVITY": ("historically_possible_interactivity_relations",),
    **{kind:(spec[0],) for kind,spec in MATERIAL_CULTURAL_CONSTRUCTS.items()},
    **{kind:(fields[0],) for kind,fields in EXERCISED_POWER_SOURCE_FIELDS.items()},
    "DELAYED_APPRAISAL": ("historically_possible_delayed_appraisals",),
    "ACTIVITY_AFFECT": ("historically_possible_activity_affects",
                        "historically_possible_self_expression_affects"),
    "LIVED_FORM_AFFECT": ("historically_possible_lived_affects",),
    "CARE_EXPLORATION": ("historically_possible_care_explorations",),
    "PLURAL_CARE_CONFIGURATION": ("historically_possible_plural_care_configurations",),
    "AFFECTIVE_MOTIF": ("historically_possible_affective_motifs",),
    "PRIVATE_MOTIF_MEMORY": ("historically_possible_affective_motifs",),
    "AFFECTIVE_MOTIF_REVISION": ("historically_possible_affective_motifs",),
    "RECONSTITUTIVE_RELATION_REVISION": ("historically_possible_reconstitutive_relation_revisions",),
    "ORDINARY_AFFECT_MEMORY": ("historically_possible_activity_affects",),
    "EXPRESSIVE_PRACTICE": ("historically_possible_expressive_practices",),
    "RECURRENT_WORK_ORIENTATION": ("historically_possible_recurrent_livelihood_orientation",),
    "LIVED_CROSS_CONTEXT_REVALUATION": ("historically_possible_lived_cross_context_revaluations",),
    "WITNESSED_OTHER_RELATION": ("historically_possible_witnessed_third_party_relations",),
    "REGULATORY_METHOD": ("historically_possible_regulatory_methods",),
    "RECIPROCAL_MATERIAL_MEANING": ("historically_possible_reciprocal_material_meanings",),
    "ORDINARY_OBJECT_INVESTMENT": ("historically_possible_material_meanings",),
    "OPEN_MATERIAL_MEANING": ("historically_possible_open_material_meanings",),
    "MATERIAL_CONCERN_REVISION": ("historically_possible_open_material_revisions",),
    "INCIDENTAL_OBJECT_END": ("historically_possible_incidental_goods",),
    "AGGREGATE_PRACTICE_FORMATION": ("historically_possible_aggregate_practice_formations",),
    "COENACTMENT_FORMATION": ("historically_possible_coenactment_formations",),
    "COACTIVATION_MOTIF": ("historically_possible_coactivation_motifs",),
    "COACTIVATION_REVISION": ("historically_possible_coactivation_revisions",),
    "CARE_ORIENTATION": ("historically_possible_co_regulation","historically_possible_plural_care"),
    "CARE_REVISION": ("historically_possible_co_regulation_revision",),
    "COSTLY_CARE_PRACTICE_REVISION": ("historically_possible_care_practice_revisions",),
    "CARE_REOPENING": ("historically_possible_reopened_care",),
    "ORDINARY_COURSE_END": ("historically_possible_ordinary_course_ends",),
    "ORDINARY_COURSE_TAKEUP": ("historically_possible_ordinary_course_takeups",),
    "RECURRENT_ROUTINE": ("historically_possible_recurrent_routines",),
    "RECURRENT_ROUTINE_REVISION": ("historically_possible_routine_revisions",),
    "ROUTINE_REVISION": ("historically_possible_routine_revisions",),
    "WORK_CARE_CONCERN": ("historically_possible_work_care_concerns",),
    "RECURRENT_WORK_CARE_CONCERN": ("historically_possible_recurrent_work_care_concerns",),
    "WORK_CARE_OBSTRUCTION": ("historically_possible_work_care_obstructions",),
    "CROSS_SETTING_CONCERN": ("historically_possible_cross_setting_concerns",),
    "RECOVERY_CONCERN": ("historically_possible_recovery_formations",),
    "AUTONOMY_CONCERN": ("historically_possible_autonomy_formations",),
    "COLLECTIVE_CONCERN": ("historically_possible_collective_formations",),
    "SYMBOLIC_UNDERTAKING": ("historically_qualified_symbolic_means_sources",),
    "EXERCISED_FORM_INQUIRY": ("historically_exercised_formation_sources",),
    "CHANGED_FORMED_ENCOUNTER": ("historically_possible_changed_formed_encounters",),
    "RETROSPECTIVE_REVALUATION": ("historically_possible_retrospective_orientation_revisions",),
}
DEPENDENT_FORMATION_OFFERS={k:TYPED_FORMATION_OFFERS[k] for k in
    ("SYMBOLIC_UNDERTAKING","EXERCISED_FORM_INQUIRY","CHANGED_FORMED_ENCOUNTER")}

def dependent_method_matches(v):
    """Fresh local method selectors; no invented historical handles."""
    if "method_matches" not in v:return []
    matches=v["method_matches"]
    require("method_match" not in v and type(matches) is list and 1<=len(matches)<=4 and
            all(type(m) is dict and bool(m) and set(m)<={"method_ref","meaning_hypothesis"}
                and all(text(x) for x in m.values()) for m in matches) and
            len({canonical(m) for m in matches})==len(matches),"GEN_DEPENDENT_METHOD_MATCHES")
    return matches


def bind_dependent_methods(candidate,v,packet):
    """All explicitly nominated methods must actually be offered now.

    Preserve independent source episodes and semantic meanings, never import
    their former practical means. Native formation requalifies actual use.
    A missing dependency must not become an independent formation.
    """
    matches=dependent_method_matches(v)
    if not matches:return detached(candidate)
    out=detached(candidate);basis=out["formation_basis"]
    actor=packet.get("actor",{}).get("id");forms=packet.get("actor_forms",{})
    if type(forms) is not dict:return None
    for match in matches:
        rows=[q for q in packet.get("historically_exercised_regulatory_method_sources",[])
              if subset(q,match)]
        if len(rows)!=1:return None
        row=rows[0];fid=row.get("method_ref");prior=row.get("prior_episode_ref")
        if (row.get("optional_source_not_new_operation_or_required_formation") is not True or
                not text(fid,512) or not text(prior,512) or fid==out["form"]["id"] or
                fid in basis["source_form_refs"] or not isinstance(forms.get(fid),dict) or
                forms[fid].get("actor",actor)!=actor or not forms[fid].get("routine_reorganization_basis")):
            return None
        basis["source_form_refs"].append(fid)
        if prior not in basis["prior_episode_refs"]:basis["prior_episode_refs"].append(prior)
        out.setdefault("source_links",[]).append({"source_form_ref":fid,"relation":"DERIVED_FROM"})
    return out


def dependent_formation_meaning_check(kind,v):
    # Semantic proposals, not authority to issue history or permissions.
    require(exact_keys(v,("form","undertaking"),("method_match","method_matches")) if kind=="SYMBOLIC_UNDERTAKING"
            else exact_keys(v,("form","relation"),("method_matches",)),"GEN_DEPENDENT_AUGMENT")
    dependent_method_matches(v)
    f=v["form"]
    require(exact_keys(f,("id","kind","content"),("strength","tendencies")) and
            text(f["id"],120) and f["kind"] in ("MEDIATOR","TENSION","RELATIONAL_INVESTMENT")
            and text(f["content"],1024),"GEN_DEPENDENT_FORM")
    if "strength" in f:
        x=f["strength"]
        require(type(x) in (int,float) and isfinite(x) and 0<=x<=1,"GEN_DEPENDENT_STRENGTH")
    operation="SPEAK" if kind=="SYMBOLIC_UNDERTAKING" else "INSPECT"
    tendencies=f.get("tendencies",[])
    require(type(tendencies) is list and len(tendencies)<=8 and
            all(exact_keys(x,("action","polarity"),("cue_terms",)) and
                x["action"]==operation and x["polarity"] in ("APPROACH","WITHHOLD") and
                ("cue_terms" not in x or x["cue_terms"]==["material_object"]) for x in tendencies),
            "GEN_DEPENDENT_TENDENCIES")
    if kind=="SYMBOLIC_UNDERTAKING":
        u=v["undertaking"]
        require(exact_keys(u,("id","object","motive"),("priority",)) and
                all(text(u[k]) for k in ("id","object","motive")),"GEN_SYMBOLIC_UNDERTAKING")
        if "priority" in u:
            x=u["priority"]
            require(type(x) in (int,float) and isfinite(x) and 0<=x<=1,"GEN_SYMBOLIC_PRIORITY")
        if "method_match" in v:
            match=v["method_match"]
            require(type(match) is dict and set(match)<={"method_ref","meaning_hypothesis"} and
                    all(text(x) for x in match.values()),"GEN_SYMBOLIC_METHOD_MATCH")
    else:
        require(v["relation"] in (("DERIVED_FROM",) if kind=="EXERCISED_FORM_INQUIRY"
                                  else ("REVALUES","CONTRADICTS")),"GEN_DEPENDENT_RELATION")

def dependent_formation_candidate(kind,q,v,packet):
    e=packet.get("experience",{});actor=packet.get("actor",{}).get("id")
    chosen=e.get("own_practical_selection") or {}
    if (not text(actor) or e.get("actor")!=actor or not text(e.get("ref"),512) or
            not text(e.get("location")) or e.get("own_action")!="INSPECT" or
            e.get("status")!="PERFORMED" or e.get("participated") is not True or
            chosen.get("status")!="ACTOR_POLICY_PRACTICAL_ATTEMPT" or chosen.get("possible_end_trial")):
        return None
    obj=(chosen.get("world_request") or {}).get("material_object_ref")
    if not text(obj,512):return None
    signs=[c for c in e.get("perceived_cues",[]) if c.get("kind")=="performed_inspect"
           and c.get("source_actor")==actor and c.get("material_object_ref")==obj]
    if len(signs)!=1:return None
    sign=signs[0]["id"]
    if "material_object" not in signs[0].get("tags",[]):return None
    f=detached(v["form"]);f.update(cues=["material_object"],
        enables=["SPEAK" if kind=="SYMBOLIC_UNDERTAKING" else "INSPECT"],
        scope={"locations":[e["location"]]})
    basis={"experience_ref":e["ref"],"cue_refs":[sign],"prior_episode_refs":[],"source_form_refs":[]}
    c={"kind":"DIFFERENTIATE" if kind=="CHANGED_FORMED_ENCOUNTER" else "ADD_FORM",
       "form":f,"formation_basis":basis}
    if kind=="SYMBOLIC_UNDERTAKING":
        if (q.get("actor")!=actor or q.get("location")!=e["location"] or q.get("object_ref")!=obj
                or q.get("operation")!="SPEAK" or q.get("formation_experience_ref")!=e["ref"]
                or q.get("formation_sign_ref")!=sign or not text(q.get("id"),512)):return None
        if "method_match" in v:
            methods=[x for x in packet.get("historically_exercised_regulatory_method_sources",[])
                     if subset(x,v["method_match"])]
            if len(methods)!=1:return None
            method=methods[0]
            if not text(method.get("method_ref"),512) or not text(method.get("prior_episode_ref"),512):return None
            basis["source_form_refs"]=[method["method_ref"]]
            basis["prior_episode_refs"]=[method["prior_episode_ref"]]
            c["source_links"]=[{"source_form_ref":method["method_ref"],"relation":"DERIVED_FROM"}]
        c["new_undertaking"]={**detached(v["undertaking"]),"means":["SPEAK"],
                              "symbolic_means_basis_ref":q["id"]}
    else:
        projects=chosen.get("selected_project_refs")
        if type(projects) is not list or len(projects)!=1 or not text(projects[0],512):return None
        fid=q.get("source_form_ref");prior=q.get("prior_episode_ref")
        if not text(fid,512) or not text(prior,512):return None
        basis.update(prior_episode_refs=[prior],source_form_refs=[fid],exercised_form_source_refs=[fid])
        c["activity_refs"]=projects
        c["source_links"]=[{"source_form_ref":fid,"relation":v["relation"]}]
        if kind=="CHANGED_FORMED_ENCOUNTER":
            if (q.get("current_sign_ref")!=sign or q.get("object_ref")!=obj or
                    q.get("project_ref")!=projects[0] or not text(q.get("basis_ref"),512) or
                    q.get("earlier_appearance")==q.get("later_appearance")):return None
            basis["changed_encounter_basis_ref"]=q["basis_ref"]
    return bind_dependent_methods(c,v,packet)


# Semantic choice only; native ADD_FORM and historical standing remain owners.
HISTORICAL_CONCERN_MEANS = {
    "WORK_CARE_CONCERN": ("WORK","CARE"),
    "RECURRENT_WORK_CARE_CONCERN": ("WORK","CARE"),
    "CROSS_SETTING_CONCERN": ("SING",),
    "RECOVERY_CONCERN": ("REST",),
    "AUTONOMY_CONCERN": ("CARE","FEED"),
    "COLLECTIVE_CONCERN": ("SIGN_HALL_PETITION",),
}

def historical_concern_meaning_check(kind,v):
    project=kind in ("RECOVERY_CONCERN","AUTONOMY_CONCERN","COLLECTIVE_CONCERN")
    required=("form","undertaking") if project else ("form",)
    if kind=="AUTONOMY_CONCERN":required+=("means",)
    require(exact_keys(v,required),"GEN_CONCERN_AUGMENT")
    form=v["form"]
    require(exact_keys(form,("id","kind","content"),("strength","tendencies")) and
            text(form["id"],120) and form["kind"] in ("RELATIONAL_INVESTMENT","TENSION")
            and text(form["content"],1024),"GEN_CONCERN_FORM")
    if "strength" in form:
        x=form["strength"]
        require(type(x) in (int,float) and isfinite(x) and 0<=x<=1,"GEN_CONCERN_STRENGTH")
    means=v.get("means",list(HISTORICAL_CONCERN_MEANS[kind]))
    require(type(means) is list and bool(means) and len(means)<=len(HISTORICAL_CONCERN_MEANS[kind])
            and all(type(x) is str and x in HISTORICAL_CONCERN_MEANS[kind] for x in means)
            and len(means)==len(set(means)),"GEN_CONCERN_MEANS")
    tendencies=form.get("tendencies",[])
    require(type(tendencies) is list and len(tendencies)<=8 and
            all(exact_keys(q,("action","polarity")) and q["action"] in means
                and q["polarity"] in ("APPROACH","WITHHOLD") for q in tendencies)
            and (kind not in ("WORK_CARE_CONCERN","RECURRENT_WORK_CARE_CONCERN") or bool(tendencies)),"GEN_CONCERN_TENDENCIES")
    if project:
        u=v["undertaking"]
        require(exact_keys(u,("id","object","motive"),("priority",)) and
                text(u["id"],120) and text(u["object"]) and text(u["motive"]),
                "GEN_CONCERN_UNDERTAKING")
        if "priority" in u:
            x=u["priority"]
            require(type(x) in (int,float) and isfinite(x) and 0<=x<=1,"GEN_CONCERN_PRIORITY")

def work_care_obstruction_meaning_check(v):
    require(exact_keys(v,("form","relation"))
            and type(v["relation"]) is str and v["relation"] in RELATIONS
            and exact_keys(v["form"],("id","content"),("strength",))
            and text(v["form"]["id"],120) and text(v["form"]["content"],1024),
            "GEN_WORK_CARE_OBSTRUCTION_MEANING")
    if "strength" in v["form"]:
        x=v["form"]["strength"]
        require(type(x) in (int,float) and isfinite(x) and 0<=x<=1,"GEN_CONCERN_STRENGTH")


def recurrent_work_care_receipt(packet,q):
    # Only the personal handles the actual owner supplies. Objective
    # settlement records are not reconstructed or exposed here.
    e=packet.get("experience",{});a=packet.get("actor",{}).get("id")
    sel=e.get("own_practical_selection") or {};site=q.get("location")
    recipient=q.get("recipient_ref");projects=q.get("project_refs")
    rows=q.get("courses");prior=q.get("prior_episode_refs")
    if (not text(a) or e.get("actor")!=a or e.get("own_action")!="CARE"
            or e.get("status")!="PERFORMED" or e.get("participated") is not True
            or not text(site,512) or e.get("location")!=site
            or not text(recipient,512) or recipient==a or not text(q.get("id"),512)
            or q.get("not_compulsory_conflict_or_resolution") is not True
            or type(projects) is not list or len(projects)!=2
            or not all(text(x,512) for x in projects) or len(set(projects))!=2
            or sel.get("status")!="ACTOR_POLICY_PRACTICAL_ATTEMPT"
            or sel.get("actor")!=a or sel.get("selected_project_refs")!=[projects[1]]
            or sel.get("possible_end_trial") is not None
            or type(rows) is not list or len(rows)!=3 or any(type(x) is not dict for x in rows)
            or type(e.get("clock")) is not int):return False
    episodes=[];clocks=[]
    for row in rows:
        for op in ("work","care"):
            ref=row.get(op+"_episode_ref");clock=row.get(op+"_clock")
            if not text(ref,512) or type(clock) is not int:return False
            episodes.append(ref);clocks.append(clock)
    if (len(set(episodes))!=6 or prior!=episodes[:-1] or clocks[-1]!=e["clock"]
            or any(x>=y for x,y in zip(clocks,clocks[1:]))):return False
    signs=e.get("perceived_cues",[])
    for ref,kind,source in ((q.get("care_sign_ref"),"performed_care",a),
                            (q.get("recipient_presence_ref"),"coactor_present",recipient)):
        if not text(ref,512) or sum(type(c) is dict and c.get("id")==ref
                and c.get("kind")==kind and c.get("source_actor")==source for c in signs)!=1:return False
    return q["care_sign_ref"]!=q["recipient_presence_ref"]


def work_care_obstruction_candidate(q,v,packet):
    e=packet.get("experience",{});a=packet.get("actor",{}).get("id")
    sel=e.get("own_practical_selection") or {};site=q.get("location")
    target=q.get("target_form_ref");sign=q.get("current_sign_ref")
    if (not text(a) or e.get("actor")!=a or e.get("own_action")!="WORK"
            or e.get("status")!="BLOCKED" or e.get("participated") is not True
            or not text(e.get("ref"),512) or not text(site,512) or e.get("location")!=site
            or sel.get("status")!="ACTOR_POLICY_PRACTICAL_ATTEMPT" or sel.get("actor")!=a
            or type(sel.get("selected_project_refs")) is not list or len(sel["selected_project_refs"])!=1
            or sel.get("possible_end_trial") is not None
            or q.get("not_required_revaluation") is not True
            or not all(text(q.get(k),512) for k in ("id","target_form_ref","prior_episode_ref","current_sign_ref","recipient_ref"))
            or v["form"]["id"]==target or q["recipient_ref"]==a
            or sum(type(c) is dict and c.get("id")==sign and c.get("kind")=="performed_work"
                   and c.get("source_actor")==a for c in e.get("perceived_cues",[]))!=1):return None
    return {"kind":"ADD_FORM","work_care_obstruction_basis_ref":q["id"],
            "form":{**detached(v["form"]),"kind":"MEDIATOR","cues":["attempt_not_completed"],
                    "enables":[],"scope":{"locations":[site]}},
            "formation_basis":{"experience_ref":e["ref"],"cue_refs":[sign],
                               "prior_episode_refs":[q["prior_episode_ref"]],"source_form_refs":[target],
                               "retain_named_prior_episode_witnesses":True,"retain_current_receipt_witness":True},
            "source_links":[{"source_form_ref":target,"relation":v["relation"],"direction":"FROM_NEW_FORM"}]}


def historical_concern_candidate(kind,q,v,packet):
    # Unique fresh actor-local offer only; no invented receipt or scope.
    e=packet.get("experience",{})
    if not text(e.get("ref"),512) or e.get("actor")!=packet.get("actor",{}).get("id"):
        return None
    form=detached(v["form"]);means=list(HISTORICAL_CONCERN_MEANS[kind])
    activity=None;project=detached(v.get("undertaking"))
    if kind in ("WORK_CARE_CONCERN","RECURRENT_WORK_CARE_CONCERN"):
        if kind=="RECURRENT_WORK_CARE_CONCERN" and not recurrent_work_care_receipt(packet,q):return None
        key="work_care_basis_ref";target=q["recipient_ref"]
        cues=[q["care_sign_ref"],q["recipient_presence_ref"]]
        prior=q["prior_episode_refs"] if kind=="RECURRENT_WORK_CARE_CONCERN" else [q["work_episode_ref"]];activity=q["project_refs"]
        tags=[target];scope={"locations":[q["location"]],"counterpart":target}
    elif kind=="CROSS_SETTING_CONCERN":
        key="cross_setting_concern_basis_ref";earlier,later=q["courses"]
        cues=later["received_sign_refs"];prior=[earlier["episode_ref"]]
        activity=[earlier["project_ref"],later["project_ref"]]
        tags=["coactor"];scope={"locations":[earlier["location"],later["location"]]}
    elif kind=="RECOVERY_CONCERN":
        key="resumed_care_basis_ref";target=q["recipient_ref"]
        cues=[q["current_sign_ref"],q["recipient_presence_ref"]]
        prior=[q["prior_care_episode_ref"],*q["rest_episode_refs"]]
        tags=[target.lower()];scope={"locations":[q["location"]],"counterpart":target}
    elif kind=="AUTONOMY_CONCERN":
        key="witnessed_autonomy_basis_ref";target=q["recipient_ref"];means=v["means"]
        by_op={}
        for x in q["prior_exercised_care"]:
            if x["operation"] in by_op:return None
            by_op[x["operation"]]=x["episode_ref"]
        if not set(means)<=by_op.keys():return None
        cues=[q["witnessed_eat_cue_ref"],q["recipient_presence_ref"]]
        prior=[by_op[x] for x in means]
        tags=[target.lower()];scope={"locations":[q["location"]],"counterpart":target}
        project["addressed_party_ref"]=target
    elif kind=="COLLECTIVE_CONCERN":
        key="collective_opening_basis_ref"
        if q["possible_operation"]!="SIGN_HALL_PETITION":return None
        cues=[q["received_opening_cue_ref"]];prior=[q["own_episode_ref"]]
        tags=["sign_hall_petition"];scope={"locations":[q["location"]]}
    else:raise RecursionRefusal("GEN_CONCERN_KIND")
    if e.get("location")!=scope["locations"][-1]:return None
    form.update(cues=tags,enables=means,scope=scope)
    c={"kind":"ADD_FORM",key:q["id"],"form":form,
       "formation_basis":{"experience_ref":e["ref"],"cue_refs":cues,
                           "prior_episode_refs":prior,"source_form_refs":[]}}
    if kind=="RECURRENT_WORK_CARE_CONCERN":
        c["formation_basis"].update(retain_named_prior_episode_witnesses=True,retain_current_receipt_witness=True)
    if activity is not None:c["activity_refs"]=activity
    if project is not None:c["new_undertaking"]={**project,"means":means}
    return detached(c)


def exercised_power_meaning_check(kind,v):
    # Optional native ADD_FORM and distinct undertaking. The owner, not
    # this carrier, qualifies actual exercised means and enduring standing.
    optional=("new_undertaking","source_relation") if kind=="EXERCISED_FORM_CONTINUATION" else ("new_undertaking",)
    require(exact_keys(v,("form","receiving_signs"),optional),"GEN_EXERCISED_POWER_AUGMENT")
    if "source_relation" in v:
        require(v["source_relation"]=="DERIVED_FROM","GEN_EXERCISED_FORM_RELATION")
    f=v["form"]
    require(exact_keys(f,("id","kind","content","cues","enables","scope"),
                       ("access","strength","tendencies")) and text(f["id"],120)
            and f["kind"] in ("MEDIATOR","TENSION","RELATIONAL_INVESTMENT")
            and text(f["content"],1024)
            and type(f["cues"]) is list and all(text(x,120) for x in f["cues"])
            and type(f["enables"]) is list and all(text(x,80) for x in f["enables"])
            and type(f["scope"]) is dict and ("access" not in f or type(f["access"]) is str),
            "GEN_EXERCISED_POWER_FORM")
    if "new_undertaking" in v:
        p=v["new_undertaking"]
        require(exact_keys(p,("id","object","motive","means"),("priority",))
                and all(text(p[k],512) for k in ("id","object","motive"))
                and type(p["means"]) is list and 1<=len(p["means"])<=8
                and all(type(x) is str and x in f["enables"] for x in p["means"])
                and len(set(p["means"]))==len(p["means"])
                and ("priority" not in p or type(p["priority"]) in (int,float)
                     and isfinite(p["priority"]) and 0<=p["priority"]<=1),
                "GEN_EXERCISED_POWER_UNDERTAKING")
    signs=v["receiving_signs"]
    require(type(signs) is list and 1<=len(signs)<=8 and
            all(type(s) is dict and bool(s) and set(s)<={"id","kind","source_actor","material_object_ref"}
                and all(text(x,512) for x in s.values()) for s in signs),
            "GEN_EXERCISED_POWER_SIGNS")

def exercised_power_candidate(kind,q,v,packet):
    if type(packet) is not dict or type(q) is not dict:return None
    e=packet.get("experience",{});a=packet.get("actor",{}).get("id")
    current=packet.get("evidence_path",{}).get("event")
    if (not text(a) or e.get("actor")!=a
            or e.get("status")!="PERFORMED" or e.get("participated") is not True
            or not text(e.get("ref"),512) or not text(current,512)
            or type(e.get("clock")) is not int
            or (e.get("own_practical_selection") or {}).get("status")!="ACTOR_POLICY_PRACTICAL_ATTEMPT"
            or (e.get("own_practical_selection") or {}).get("possible_end_trial")):
        return None
    if kind=="EXERCISED_FORM_CONTINUATION":
        # This owner issues a smaller actor-local offer, not an id-bearing
        # exercise receipt. Never manufacture a receipt id or transfer means.
        if (not text(q.get("source_form_ref"),512) or not text(q.get("prior_episode_ref"),512)
                or not text(q.get("exercised_operation"),120)
                or q.get("optional_historical_ingredient_not_current_permission_or_self_account") is not True
                or ("actor" in q and q["actor"]!=a)):
            return None
        if any(k in q for k in ("source_location","receiving_location","requires_independently_exercised_receiving_means")):
            if (not text(q.get("source_location"),512) or q["source_location"]==e.get("location")
                    or q.get("receiving_location")!=e.get("location")
                    or q.get("requires_independently_exercised_receiving_means") is not True):
                return None
    elif (q.get("actor")!=a or q.get("as_of_clock")!=e["clock"]
            or q.get("location")!=e.get("location")
            or not text(q.get("id"),512) or not text(q.get("episode_ref"),512)
            or not text(q.get("event_ref"),512) or q["event_ref"]==current):
        return None
    refs=[]
    for selector in v["receiving_signs"]:
        rows=[c for c in e.get("perceived_cues",[]) if type(c) is dict
              and all(c.get(k)==x for k,x in selector.items())]
        if len(rows)!=1 or not text(rows[0].get("id"),512):return None
        refs.append(rows[0]["id"])
    if len(set(refs))!=len(refs):return None
    if not any(c.get("id") in refs and c.get("kind") not in
               ("coactor_present","material_object_present","public_notice_visible","visitor_vocal_partner")
               for c in e.get("perceived_cues",[]) if type(c) is dict):
        return None
    field=EXERCISED_POWER_SOURCE_FIELDS[kind][1]
    basis={"experience_ref":e["ref"],"cue_refs":refs,"source_form_refs":[]}
    c={"kind":"ADD_FORM","form":detached(v["form"]),"formation_basis":basis,
       **({"new_undertaking":detached(v["new_undertaking"])} if "new_undertaking" in v else {})}
    if kind=="EXERCISED_FORM_CONTINUATION":
        fid=q["source_form_ref"]
        basis.update(prior_episode_refs=[q["prior_episode_ref"]],source_form_refs=[fid],
                     exercised_form_source_refs=[fid])
        if "source_relation" in v:
            c["source_links"]=[{"source_form_ref":fid,"relation":v["source_relation"]}]
    else:
        basis.update(prior_episode_refs=[q["episode_ref"]],**{field:q["id"]})
    return c

_LIVED_RELATIONAL_CONSTRUCTS=frozenset(("LIVED_FORM_AFFECT","AFFECTIVE_MOTIF","AFFECTIVE_MOTIF_REVISION","RECONSTITUTIVE_RELATION_REVISION","PRIVATE_MOTIF_MEMORY"))

def lived_relational_meaning_check(kind,v):
    if kind=="LIVED_FORM_AFFECT":
        require(exact_keys(v,("affect_name","personal_sense","course_orientation"))
                and text(v["affect_name"],80) and text(v["personal_sense"],400)
                and v["course_orientation"] in ("APPROACH","WITHHOLD","NO_DIRECT_TENDENCY"),
                "GEN_LIVED_AFFECT_MEANING")
    elif kind=="PRIVATE_MOTIF_MEMORY":
        require(exact_keys(v,("content",)) and text(v["content"],512),"GEN_PRIVATE_MOTIF_MEMORY_MEANING")
    elif kind=="RECONSTITUTIVE_RELATION_REVISION":
        # Current owner offers constrain the relation subset; older
        # specialist ancestors do not yet have that owner constant.
        require(exact_keys(v,("new_relation",)) and type(v["new_relation"]) is str
                and v["new_relation"] in RELATIONS,"GEN_RECONSTITUTIVE_RELATION_MEANING")
    else:
        keys=("relation","polarity") if kind=="AFFECTIVE_MOTIF" else ("new_relation","new_polarity")
        require(exact_keys(v,keys) and v[keys[0]] in RELATIONS and v[keys[1]] in POLARITIES,
                "GEN_AFFECTIVE_MOTIF_MEANING")

def _current_actual_comparison(packet,ref):
    """Bind only the already performed owner record, never a remembered
    hypothesis or the earlier selection packet."""
    e=packet.get("experience",{});rec=packet.get("actual_private_rehearsal_analyst_only") or {}
    a=packet.get("actor",{}).get("id");event=packet.get("evidence_path",{}).get("event")
    return (text(ref,512) and rec.get("id")==ref and rec.get("actor")==a==e.get("actor")
            and rec.get("event_ref")==event and rec.get("experience_ref")==e.get("ref")
            and rec.get("clock")==e.get("clock") and rec.get("location")==e.get("location")
            and type(rec.get("comparison_sources")) is list and len(rec["comparison_sources"])==2)

def current_nondeclarative_sources(packet):
    """Exact current receipt and represented form/origin pairs, not a new
    historical standing implementation. Owner requalifies each witness.
    """
    e=packet.get("experience",{});a=packet.get("actor",{}).get("id")
    event=packet.get("evidence_path",{}).get("event")
    rec=packet.get("actual_private_rehearsal_analyst_only") or {}
    if (not text(a) or not text(event,512) or e.get("actor")!=a
            or e.get("own_action")!="WAIT" or e.get("status")!="PERFORMED" or e.get("participated") is not True
            or not text(e.get("ref"),512) or not text(e.get("location"),512) or type(e.get("clock")) is not int
            or not text(rec.get("id"),512) or rec.get("actor")!=a or rec.get("event_ref")!=event
            or rec.get("experience_ref")!=e["ref"] or rec.get("clock")!=e["clock"] or rec.get("location")!=e["location"]
            or rec.get("private_activity_not_new_world_event") is not True
            or rec.get("no_inner_speech_or_verified_memory") is not True):return None
    rows=rec.get("representation_sources");comp=rec.get("mature_memory_companion")
    if (type(rows) is not list or len(rows) not in (1,2)
            or any(type(q) is not dict or q.get("actor")!=a or type(q.get("source")) is not dict for q in rows)):return None
    sources=[q["source"] for q in rows]
    if any(s.get("actor")!=a or not text(s.get("event_ref"),512) or not text(s.get("form_ref"),512)
           or s["event_ref"]==event for s in sources):return None
    pairs=[(s["form_ref"],s["event_ref"]) for s in sources]
    if comp is not None:
        if (type(comp) is not dict or comp.get("actor")!=a or len(rows)!=1
                or comp.get("later_memory_not_early_trace_recollection") is not True
                or type(comp.get("memory_option")) is not dict or comp["memory_option"].get("actor")!=a
                or not text(comp.get("form_ref"),512)
                or not text(comp["memory_option"].get("memory_event_ref"),512)):return None
        pairs.append((comp["form_ref"],comp["memory_option"]["memory_event_ref"]))
    if len({f for f,_ in pairs})!=len(pairs) or len({ev for _,ev in pairs})!=len(pairs):return None
    return rec,pairs


def nondeclarative_reconstitution_meaning_check(v,m):
    require(exact_keys(v,("form","source_relations","source_form_refs"),("operation",))
            and v.get("operation","ADD_FORM") in ("ADD_FORM","DIFFERENTIATE")
            and type(v["source_form_refs"]) is list and 1<=len(v["source_form_refs"])<=2
            and all(text(q,512) for q in v["source_form_refs"])
            and len(set(v["source_form_refs"]))==len(v["source_form_refs"])
            and exact_keys(m,(),("representation_ref",))
            and ("representation_ref" not in m or text(m["representation_ref"],512)),
            "GEN_NONDECLARATIVE_RECONSTITUTION_SHAPE")
    private_reconstitution_meaning_check({"form":v["form"],"source_relations":v["source_relations"]},{})
    require(v["form"].get("access","tacit")=="tacit"
            and {q["source_form_ref"] for q in v["source_relations"]}<=set(v["source_form_refs"]),
            "GEN_NONDECLARATIVE_RECONSTITUTION_SCOPE")


def nondeclarative_reconstitution_candidate(packet,v,m):
    current=current_nondeclarative_sources(packet)
    if current is None:return None
    rec,pairs=current;e=packet["experience"];a=packet["actor"]["id"];sel=e.get("own_practical_selection") or {}
    forms=packet.get("actor_forms",{});refs=v["source_form_refs"]
    if ("representation_ref" in m and rec["id"]!=m["representation_ref"]
            or sel.get("status")!="ACTOR_POLICY_PRACTICAL_ATTEMPT"
            or sel.get("selected_project_refs")!=[] or sel.get("possible_end_trial") is not None
            or not set(refs)<={f for f,_ in pairs} or v["form"]["id"] in forms
            or v["form"]["id"] in refs
            or any(type(forms.get(r)) is not dict or forms[r].get("actor",a)!=a for r in refs)):return None
    return {"kind":v.get("operation","ADD_FORM"),
            "form":{**detached(v["form"]),"enables":[],"scope":{"locations":[e["location"]]}},
            "formation_basis":{"experience_ref":e["ref"],"cue_refs":[],"prior_episode_refs":[],
                               "source_form_refs":detached(refs),"nondeclarative_representation_ref":rec["id"]},
            "source_links":[{**detached(q),"direction":"FROM_NEW_FORM"} for q in v["source_relations"]]}


def current_nondeclarative_motif_basis(packet,b):
    e=packet.get("experience",{});a=packet.get("actor",{}).get("id")
    event=packet.get("evidence_path",{}).get("event")
    rec=packet.get("actual_private_rehearsal_analyst_only") or {}
    if (not text(a) or not text(event,512) or b.get("actor")!=a or e.get("actor")!=a
            or e.get("own_action")!="WAIT" or e.get("status")!="PERFORMED" or e.get("participated") is not True
            or b.get("source_kind")!="NONDECLARATIVE_REPRESENTATION"
            or not text(rec.get("id"),512) or b.get("representation_ref")!=rec["id"]
            or rec.get("actor")!=a or rec.get("event_ref")!=event or rec.get("experience_ref")!=e.get("ref")
            or rec.get("clock")!=e.get("clock") or rec.get("location")!=e.get("location")
            or rec.get("private_activity_not_new_world_event") is not True
            or rec.get("no_inner_speech_or_verified_memory") is not True
            or b.get("representation_digest")!=digest(rec)):return False
    rows=rec.get("representation_sources");comp=rec.get("mature_memory_companion")
    if (type(rows) is not list or len(rows) not in (1,2)
            or any(type(q) is not dict or q.get("actor")!=a or type(q.get("source")) is not dict for q in rows)):return False
    sources=[q["source"] for q in rows]
    if any(s.get("actor")!=a or not text(s.get("event_ref"),512) or not text(s.get("form_ref"),512) for s in sources):return False
    if len({s["event_ref"] for s in sources})!=len(sources):return False
    if comp is not None:
        if (type(comp) is not dict or comp.get("actor")!=a or len(sources)!=1
                or sources[0].get("source_kind")!="TYPED_AFFECT"
                or comp.get("later_memory_not_early_trace_recollection") is not True):return False
        refs=[sources[0]["form_ref"],comp.get("form_ref")]
    else:
        if len(sources)!=2 or {s.get("source_kind") for s in sources}!={"TYPED_AFFECT","ACQUIRED_FORM"}:return False
        refs=[next(s["form_ref"] for s in sources if s["source_kind"]==k) for k in ("TYPED_AFFECT","ACQUIRED_FORM")]
    return refs==b.get("source_forms") and all(text(f,512) for f in refs) and refs[0]!=refs[1]


def current_exercised_recovery_basis(packet,b):
    """Bind the issued restorative-affect offer to its current native receipts.
    The owner alone reconstructs historical standing and admits the affect.
    """
    from um_sorok_organism.types import digest as native_digest, stable_id
    e=packet.get("experience",{});a=packet.get("actor",{}).get("id")
    path=packet.get("evidence_path",{});w=path.get("pre_world_operative_policy_witness_analytic_only")
    source=b.get("preproject_recovery_exercise")
    if type(w) is not dict or type(source) is not dict:return False
    selected=w.get("particular_preproject_recovery");sign=b.get("current_cue_ref")
    if (type(selected) is not dict or not text(sign,512)
            or e.get("own_action")!="REST" or e.get("status")!="PERFORMED"
            or e.get("participated") is not True or path.get("own_action")!="REST"
            or path.get("experience_ref")!=e.get("ref") or b.get("path_digest")!=native_digest(path)
            or b.get("object_affect_ref") is not None or b.get("private_comparison_ref") is not None
            or w.get("policy_path")!="OFFLINE_PARTICULAR_PREPROJECT_RECOVERY"
            or w.get("actor")!=a or w.get("chosen_operation")!="REST"
            or w.get("selected_project_refs")!=[] or selected.get("actor")!=a
            or selected.get("operation")!="REST" or selected.get("location")!=e.get("location")
            or type(selected.get("as_of_clock")) is not int
            or selected["as_of_clock"]!=w.get("as_of_clock") or selected["as_of_clock"]+1!=e.get("clock")
            or selected.get("id")!=stable_id("particular_preproject_recovery",{k:v for k,v in selected.items() if k!="id"})
            or source.get("selected_basis_ref")!=selected["id"]
            or source.get("witness_digest")!=native_digest(w)
            or source.get("restorative_expectation_ref")!=selected.get("expectation_ref")
            or source.get("relational_suspensions",[])!=selected.get("relational_suspensions",[])
            or source.get("not_a_required_affect_or_conscious_reason") is not True):return False
    if (sign not in path.get("received_cue_refs",[])
            or not any(type(c) is dict and c.get("id")==sign and c.get("kind")=="performed_rest"
                       for c in e.get("perceived_cues",[]))):return False
    rows=[q for q in packet.get("recent_personally_lived_genesis_witnesses_analyst_only",[])
          if type(q) is dict and q.get("actor")==a and q.get("event_ref")==path.get("event")
          and q.get("experience_ref")==e.get("ref") and q.get("id")==source.get("actual_rest_episode_ref")]
    if len(rows)!=1:return False
    episode=rows[0]
    return (native_digest(episode)==source.get("actual_rest_episode_digest")==b.get("episode_digest")
            and sign in episode.get("received_sign_refs",[])
            and episode.get("received_relief",{}).get("rest",0)>0)


def lived_relational_candidate(kind,q,v,packet):
    # Only binding of an actually issued owner offer. No reconstruction of
    # comparison, affect, historical standing, or current recruitment.
    if type(packet) is not dict or type(q) is not dict:return None
    e=packet.get("experience",{});a=packet.get("actor",{}).get("id")
    b=q if kind=="LIVED_FORM_AFFECT" else q.get("basis",{})
    if kind=="RECONSTITUTIVE_RELATION_REVISION":
        receipt=b.get("current_receipt",{}) if type(b) is dict else {}
        event=packet.get("evidence_path",{}).get("event")
        if (type(b) is not dict or not text(a) or b.get("actor")!=a or e.get("actor")!=a
                or b.get("contexts")!=[e.get("location")] or not text(e.get("location"),512)
                or not text(event,512) or receipt.get("event")!=event
                or not text(e.get("ref"),512) or receipt.get("experience_ref")!=e["ref"]
                or b.get("not_conscious_reason_or_objective_world_fact") is not True
                or not text(q.get("basis_ref"),512) or not text(b.get("relation_ref"),512)
                or v["new_relation"]==b.get("previous_relation")
                or v["new_relation"] not in q.get("allowed_relations",[])):
            return None
        witness=b.get("situated_relation_witness",{})
        if witness.get("relation_ref")!=b["relation_ref"] or witness.get("relation")!=b.get("previous_relation"):return None
        if witness.get("kind")=="REOPENED_WORK_CARE_COURSE":
            # The world owner has separately issued a receipt; the semantic
            # projection may expose only its audit handle. Do not rebuild it.
            objective=b.get("objective_work_reopening");sel=e.get("own_practical_selection") or {}
            if (e.get("own_action")!="WORK" or e.get("status")!="PERFORMED"
                    or e.get("participated") is not True or sel.get("actor")!=a
                    or sel.get("status")!="ACTOR_POLICY_PRACTICAL_ATTEMPT"
                    or type(sel.get("selected_project_refs")) is not list or len(sel["selected_project_refs"])!=1
                    or sel.get("possible_end_trial") is not None
                    or witness!=b.get("work_care_reopening_receipt")
                    or witness.get("source_form_ref")!=b.get("source_form_ref")
                    or witness.get("target_form_ref")!=b.get("target_form_ref")
                    or witness.get("current_event_ref")!=event or witness.get("current_experience_ref")!=e["ref"]
                    or witness.get("not_compulsory_reconciliation_or_new_permission") is not True
                    or not all(text(witness.get(k),512) for k in ("prior_obstruction_source_ref","prior_obstruction_event_ref",
                            "current_episode_ref","current_sign_ref","current_course_digest"))
                    or witness["prior_obstruction_event_ref"]==event
                    or type(objective) is not dict or not text(objective.get("id"),512)
                    or not (objective.get("audit_only_details_withheld") is True
                            or objective.get("not_actor_knowledge_of_hidden_cause") is True)
                    or type(receipt.get("received_signs")) is not list
                    or sum(type(c) is dict and c.get("ref")==witness["current_sign_ref"]
                           and c.get("kind")=="performed_work" and c.get("source_actor")==a
                           for c in receipt["received_signs"])!=1
                    or sum(type(c) is dict and c.get("id")==witness["current_sign_ref"]
                           and c.get("kind")=="performed_work" and c.get("source_actor")==a
                           for c in e.get("perceived_cues",[]))!=1):return None
        elif witness.get("kind")=="PRIVATE_RELATION_OBJECT":
            rec=packet.get("actual_private_rehearsal_analyst_only") or {}
            if (not text(witness.get("comparison_ref"),512) or rec.get("id")!=witness["comparison_ref"]
                    or receipt.get("private_comparison_ref")!=rec["id"] or rec.get("event_ref")!=event
                    or rec.get("actor")!=a or rec.get("experience_ref")!=e["ref"]):return None
        elif witness.get("kind")=="RENEWED_NONDECLARATIVE_FORMATIVE_SOURCES":
            current=current_nondeclarative_sources(packet)
            if current is None:return None
            rec,pairs=current;w=b.get("current_witness",{})
            if (len(pairs)!=2 or receipt.get("nondeclarative_representation_ref")!=rec["id"]
                    or witness.get("representation_ref")!=rec["id"] or w.get("representation_ref")!=rec["id"]
                    or witness.get("origin_representation_ref")==rec["id"]
                    or w.get("kind")!="NONDECLARATIVE_REPRESENTATION" or w.get("representation_digest")!=digest(rec)
                    or witness.get("not_conscious_relation_object") is not True
                    or witness.get("source_form_ref")!=b.get("source_form_ref")
                    or witness.get("target_form_ref")!=b.get("target_form_ref")
                    or witness.get("source_forms")!=[f for f,_ in pairs]
                    or witness.get("source_events")!=[ev for _,ev in pairs]
                    or w.get("source_forms")!=witness["source_forms"] or w.get("source_events")!=witness["source_events"]):
                return None
        elif (witness.get("kind") not in ("OPERATIVE_RELATION","INDIRECT_INHIBITED_RELATION")
                or witness.get("source_directly_recruited") is not True
                or type(receipt.get("received_signs")) is not list or not receipt["received_signs"]
                or not all(type(q) is dict and text(q.get("ref"),512) and
                           any(c.get("id")==q["ref"] for c in e.get("perceived_cues",[]) if type(c) is dict)
                           for q in receipt["received_signs"])):return None
        return {"kind":"REVALUE_RELATION","relation_id":b["relation_ref"],
                "reconstitution_basis_ref":q["basis_ref"],"new_relation":v["new_relation"]}
    if (type(b) is not dict or not text(a) or e.get("actor")!=a or b.get("actor")!=a
            or type(e.get("clock")) is not int or b.get("clock")!=e["clock"]
            or b.get("location")!=e.get("location") or not text(e.get("ref"),512)):
        return None
    event=packet.get("evidence_path",{}).get("event")
    if not text(event,512):return None
    if kind=="LIVED_FORM_AFFECT":
        if (b.get("formation_source")!="LIVED_FORM_AFFECT"
                or b.get("current_event_ref")!=event or b.get("current_experience_ref")!=e["ref"]
                or b.get("not_conscious_reason_or_world_fact") is not True):
            return None
        if b.get("source_kind")=="RECEIVED_SIGN":
            if not any(type(c) is dict and c.get("id")==b.get("current_cue_ref")
                       and c.get("kind") not in ("coactor_present","material_object_present","public_notice_visible","visitor_vocal_partner")
                       for c in e.get("perceived_cues",[])):return None
        elif b.get("source_kind")=="PRIVATE_COMPARISON":
            if not _current_actual_comparison(packet,b.get("private_comparison_ref")):return None
        elif b.get("source_kind")=="EXERCISED_PREPROJECT_RECOVERY":
            if not current_exercised_recovery_basis(packet,b):return None
        else:return None
        return {"kind":"ACQUIRE_ACTIVITY_AFFECT","basis":detached(b),**detached(v)}
    expected="ACQUIRE_RELATIONAL_MOTIF" if kind in ("AFFECTIVE_MOTIF","PRIVATE_MOTIF_MEMORY") else "REORGANIZE_RELATIONAL_MOTIF"
    if (q.get("kind")!=expected or not text(q.get("basis_ref"),512)
            or b.get("event_ref")!=event or b.get("experience_ref")!=e["ref"]
            or b.get("not_self_known_motive_or_permission" if kind=="AFFECTIVE_MOTIF_REVISION"
                     else "not_conscious_reason_or_permission") is not True):return None
    if kind=="AFFECTIVE_MOTIF_REVISION":
        if not text(b.get("motif_ref"),512) or not _current_actual_comparison(packet,b.get("comparison_ref")):return None
        old=b.get("previous_effect",{})
        if old.get("relation")==v["new_relation"] and old.get("polarity")==v["new_polarity"]:return None
        return {"kind":expected,"motif_id":b["motif_ref"],
                "affective_motif_revision_basis_ref":q["basis_ref"],**detached(v)}
    refs=b.get("source_forms")
    if (type(refs) is not list or len(refs)!=2 or not all(text(x,512) for x in refs)
            or refs[0]==refs[1] or not text(b.get("mediated_action"),120)):return None
    if b.get("source_kind")=="NONDECLARATIVE_REPRESENTATION":
        if not current_nondeclarative_motif_basis(packet,b):return None
        if kind=="PRIVATE_MOTIF_MEMORY":
            # The native owner checks that this exact motif has actually
            # been admitted EARLIER in the ordered development dispatch.
            return {"kind":"MEMORY","content":v["content"],"cue_terms":[],
                    "private_motif_memory_basis_ref":q["basis_ref"]}
    else:
        if kind=="PRIVATE_MOTIF_MEMORY" or not any(
                type(c) is dict and c.get("id")==b.get("received_sign_ref")
                for c in e.get("perceived_cues",[])):return None
    return {"kind":expected,"affective_motif_basis_ref":q["basis_ref"],
            "motif":{"source_forms":detached(refs),"locations":[b["location"]],"cue_terms":[],
                     "effects":[{"kind":"RELATION_MEDIATION","source":refs[0],"target":refs[1],
                                 "mediated_action":b["mediated_action"],**detached(v)}]}}

CARE_CONSTRUCTS=frozenset(("CARE_ORIENTATION","CARE_REVISION","CARE_REOPENING"))


def care_candidate(kind,q,packet):
    """Use a particular selected current native care offer, never rank persons."""
    from um_sorok_organism.co_regulation_history import sourcefree_co_regulation_proposal,sourcefree_revision_proposal
    from um_sorok_organism.plural_care_paths import choose_one_grounded_plural_acquisition,propose_one_reopening
    if not isinstance(packet,dict) or not isinstance(q,dict):return None
    aid=packet.get("actor",{}).get("id");e=packet.get("experience",{})
    if not aid or e.get("actor")!=aid or type(e.get("clock")) is not int:return None
    cues=e.get("perceived_cues",[])
    if kind=="CARE_ORIENTATION":
        partner=q.get("caregiver_ref");cue=q.get("current_perceived_cue_ref",q.get("perceived_cue_ref"))
        if (not text(partner,512) or partner==aid or not text(cue,512)
                or sum(c.get("id")==cue and c.get("source_actor")==partner and c.get("kind")=="coactor_present" for c in cues if isinstance(c,dict))!=1):return None
        if q.get("kind")=="POSSIBLE_ACQUIRED_CO_REGULATION" and q.get("source_care_period_refs"):
            rows=sourcefree_co_regulation_proposal([q])
        elif q.get("high_resolution_care_refs") or q.get("aggregate_care_refs"):
            rows=choose_one_grounded_plural_acquisition([q])
        else:return None
    elif kind=="CARE_REOPENING":
        if q.get("kind")!="POSSIBLE_REOPEN_AFTER_MATERIAL_CARE" or not text(q.get("orientation_ref"),512):return None
        cue=q.get("received_source_cue_ref");partner=q.get("caregiver_ref")
        if sum(c.get("id")==cue and ((c.get("source_actor")==partner and c.get("kind") in ("performed_care","performed_feed")) or (c.get("kind")=="performed_signal" and c.get("actor_accessible_care_responder_ref")==partner and c.get("actual_independent_care_response_not_a_motive") is True)) for c in cues if isinstance(c,dict))!=1:return None
        rows=propose_one_reopening([q])
    else:
        if (q.get("kind")!="POSSIBLE_REORGANIZATION_OF_CO_REGULATION"
                or not text(q.get("orientation_ref"),512) or e.get("own_action")!="SIGNAL"
                or e.get("status")!="PARTIAL" or not any(c.get("kind")=="performed_signal" and c.get("source_actor")==aid for c in cues if isinstance(c,dict))):return None
        rows=sourcefree_revision_proposal([q])
    return rows[0] if len(rows)==1 else None


def care_exploration_meaning_check(v):
    require(exact_keys(v,("form",)),"GEN_CARE_EXPLORATION_AUGMENT")
    f=v["form"]
    require(exact_keys(f,("id","content","tendencies"),("strength",))
            and text(f["id"],120) and text(f["content"],1024)
            and type(f["tendencies"]) is list and 1<=len(f["tendencies"])<=2
            and all(exact_keys(t,("action","polarity"),("cue_terms",))
                    and t["action"]=="PRACTICE" and t["polarity"] in ("APPROACH","WITHHOLD")
                    and t.get("cue_terms",[])==[] for t in f["tendencies"])
            and len({t["polarity"] for t in f["tendencies"]})==len(f["tendencies"])
            and ("strength" not in f or type(f["strength"]) in (float,int)
                 and isfinite(f["strength"]) and 0<=f["strength"]<=1),
            "GEN_CARE_EXPLORATION_FORM")


def care_exploration_candidate(q,v,packet):
    # The world owner independently qualifies the actual two care events and
    # current bodily practice. This lowering uses only its child-local offer.
    if type(q) is not dict or type(packet) is not dict:return None
    if not exact_keys(q,("id","affect_form_ref","giver_ref","location","prior_episode_refs",
                         "current_sign_ref","presence_ref","not_automatic_attachment_or_formation")):return None
    e=packet.get("experience",{});a=packet.get("actor",{}).get("id")
    sel=e.get("own_practical_selection") or {};prior=q["prior_episode_refs"]
    if (not text(a,512) or e.get("actor")!=a or e.get("own_action")!="PRACTICE"
            or e.get("status")!="PERFORMED" or e.get("participated") is not True
            or not text(e.get("ref"),512) or type(e.get("clock")) is not int
            or not text(packet.get("evidence_path",{}).get("event"),512)
            or sel.get("status")!="ACTOR_POLICY_PRACTICAL_ATTEMPT"
            or sel.get("selected_project_refs")!=[] or sel.get("possible_end_trial")
            or not all(text(q[k],512) for k in ("id","affect_form_ref","giver_ref","location","current_sign_ref","presence_ref"))
            or q["location"]!=e.get("location") or q["giver_ref"]==a
            or q["not_automatic_attachment_or_formation"] is not True
            or q["current_sign_ref"]==q["presence_ref"]
            or type(prior) is not list or len(prior)!=2 or not all(text(x,512) for x in prior)
            or len(set(prior))!=2):return None
    offers=packet.get("historically_possible_care_explorations",[])
    if sum(type(o) is dict and o.get("id")==q["id"] for o in offers)!=1:return None
    cues=e.get("perceived_cues",[])
    for ref,kind,source in ((q["current_sign_ref"],"performed_practice",a),
                            (q["presence_ref"],"coactor_present",q["giver_ref"])):
        rows=[c for c in cues if type(c) is dict and c.get("id")==ref]
        if len(rows)!=1 or rows[0].get("kind")!=kind or rows[0].get("source_actor")!=source:return None
    f={**detached(v["form"]),"kind":"TENSION","access":"tacit","cues":["practice"],
       "enables":["PRACTICE"],"scope":{"locations":[q["location"]],"counterpart":q["giver_ref"]}}
    return {"kind":"ADD_FORM","care_exploration_basis_ref":q["id"],"form":f,
            "formation_basis":{"experience_ref":e["ref"],"cue_refs":[q["current_sign_ref"],q["presence_ref"]],
                "prior_episode_refs":detached(prior),"source_form_refs":[q["affect_form_ref"]],
                "retain_named_prior_episode_witnesses":True,"retain_current_receipt_witness":True}}


def plural_care_configuration_meaning_check(v):
    from um_sorok_organism.historical_formation import RECONSTITUTIVE_RELATIONS
    require(exact_keys(v,("form","relations")),"GEN_PLURAL_CARE_AUGMENT")
    f=v["form"];rs=v["relations"]
    require(exact_keys(f,("id","content"),("strength",))
            and text(f["id"],120) and text(f["content"],1024)
            and ("strength" not in f or type(f["strength"]) in (int,float)
                 and isfinite(f["strength"]) and 0<=f["strength"]<=1)
            and type(rs) is list and len(rs)==2
            and all(exact_keys(x,("form_ref","relation")) and text(x["form_ref"],512)
                    and type(x["relation"]) is str and x["relation"] in RECONSTITUTIVE_RELATIONS for x in rs)
            and len({x["form_ref"] for x in rs})==2,"GEN_PLURAL_CARE_FORM")


def plural_care_configuration_candidate(q,v,packet):
    # No unissued historical reconstruction: the native owner supplies both
    # particular roots and independently verifies their actual world receipts.
    if type(q) is not dict or type(packet) is not dict:return None
    if not exact_keys(q,("id","location","current_sign_ref","source_form_refs","prior_episode_refs",
                         "presence_refs","giver_refs","not_compulsory_reconstitution")):return None
    e=packet.get("experience",{});a=packet.get("actor",{}).get("id")
    sel=e.get("own_practical_selection") or {}
    if (not text(a,512) or e.get("actor")!=a or e.get("own_action")!="PRACTICE"
            or e.get("status")!="PERFORMED" or e.get("participated") is not True
            or not text(e.get("ref"),512) or type(e.get("clock")) is not int
            or not text(packet.get("evidence_path",{}).get("event"),512)
            or sel.get("status")!="ACTOR_POLICY_PRACTICAL_ATTEMPT"
            or sel.get("selected_project_refs")!=[] or sel.get("possible_end_trial")
            or not all(text(q[k],512) for k in ("id","location","current_sign_ref"))
            or q["location"]!=e.get("location") or q["not_compulsory_reconstitution"] is not True):return None
    for k in ("source_form_refs","prior_episode_refs","presence_refs","giver_refs"):
        xs=q[k]
        if type(xs) is not list or len(xs)!=2 or not all(text(x,512) for x in xs) or len(set(xs))!=2:return None
    if a in q["giver_refs"] or q["current_sign_ref"] in q["presence_refs"]:return None
    rel={x["form_ref"]:x["relation"] for x in v["relations"]}
    if set(rel)!=set(q["source_form_refs"]):return None
    offers=packet.get("historically_possible_plural_care_configurations",[])
    if sum(type(o) is dict and o.get("id")==q["id"] for o in offers)!=1:return None
    cues=e.get("perceived_cues",[])
    for ref,kind,source in [(q["current_sign_ref"],"performed_practice",a)]+[
            (ref,"coactor_present",giver) for ref,giver in zip(q["presence_refs"],q["giver_refs"])]:
        rows=[c for c in cues if type(c) is dict and c.get("id")==ref]
        if len(rows)!=1 or rows[0].get("kind")!=kind or rows[0].get("source_actor")!=source:return None
    f={**detached(v["form"]),"kind":"MEDIATOR","access":"tacit","cues":["practice"],
       "enables":[],"scope":{"locations":[q["location"]]}}
    return {"kind":"ADD_FORM","plural_care_configuration_basis_ref":q["id"],"form":f,
            "formation_basis":{"experience_ref":e["ref"],"cue_refs":[q["current_sign_ref"]]+detached(q["presence_refs"]),
                "prior_episode_refs":detached(q["prior_episode_refs"]),"source_form_refs":detached(q["source_form_refs"]),
                "retain_named_prior_episode_witnesses":True,"retain_current_receipt_witness":True},
            "source_links":[{"source_form_ref":ref,"relation":rel[ref],"direction":"FROM_NEW_FORM"}
                            for ref in q["source_form_refs"]]}


def care_practice_revision_candidate(q,v,packet):
    """Exact native care revision and independent optional meaning, not a new admission."""
    if type(packet) is not dict or type(q) is not dict:return None
    a=packet.get("actor",{}).get("id");e=packet.get("experience",{})
    path=packet.get("evidence_path",{});event=path.get("event");basis=q.get("basis")
    mode=q.get("revision_mode");ref=q.get("practice_ref")
    if (set(q)!={"kind","practice_ref","revision_mode","basis"} or
            q.get("kind")!="REVISE_COSTLY_CARE_PRACTICE" or not text(ref,512) or
            type(basis) is not dict or not text(a,512) or e.get("actor")!=a or
            basis.get("actor")!=a or not text(basis.get("recipient_ref"),512) or
            basis["recipient_ref"]==a or basis.get("location")!=e.get("location") or
            not text(event,512) or path.get("experience_ref")!=e.get("ref") or
            type(e.get("clock")) is not int or
            sum(x==q for x in packet.get("historically_possible_care_practice_revisions",[]))!=1):
        return None
    def distinct_pair(xs):
        return type(xs) is list and len(xs)==2 and all(text(x,512) for x in xs) and xs[0]!=xs[1]
    family=basis.get("formation_source")
    if family=="WITNESSED_POWER_OF_CARE_RECIPIENT":
        sign=basis.get("received_power_sign",{})
        cue=sign.get("received_cue_ref")
        op=sign.get("operation")
        if (mode not in ("KEEP_CONTRADICTORY_RECRUITMENT","SUSPEND_PARTICULAR_RECRUITMENT") or
                basis.get("practice_ref")!=ref or basis.get("clock")!=e["clock"] or
                basis.get("power_event_ref")!=event or basis.get("power_experience_ref")!=e.get("ref") or
                not distinct_pair(basis.get("earlier_contribution_refs")) or
                not distinct_pair(basis.get("earlier_care_event_refs")) or
                basis.get("care_not_proof_of_assent_causation_or_other_motive") is not True or
                sign.get("source_actor_ref")!=basis["recipient_ref"] or
                op not in ("IMPOSE","SANCTION_PANTRY_ACCESS") or not text(cue,512) or
                cue not in path.get("received_cue_refs",[]) or
                sum(c.get("id")==cue and c.get("kind")=="performed_"+op.lower()
                    and c.get("source_actor")==basis["recipient_ref"] and c.get("clock")==e["clock"]
                    and c.get("location")==e["location"] for c in e.get("perceived_cues",[])
                    if type(c) is dict)!=1):
            return None
    elif family=="RENEWED_ACTUAL_CARE_COURSES":
        if (mode!="REOPEN_PARTICULAR_RECRUITMENT" or basis.get("practice_ref")!=ref or
                basis.get("clock")!=e["clock"] or e.get("status")!="PERFORMED" or
                e.get("own_action") not in ("CARE","FEED") or
                not text(basis.get("suspension_event_ref"),512) or
                not distinct_pair(basis.get("renewed_contribution_refs")) or
                not distinct_pair(basis.get("renewed_event_refs")) or
                basis["renewed_event_refs"][-1]!=event or
                basis.get("not_proof_of_safety_reconciliation_or_love") is not True):
            return None
    elif family is None:
        from um_sorok_organism.attention_field import personally_received_directed_act
        received=personally_received_directed_act(e)
        if (mode!="SUSPEND_PARTICULAR_RECRUITMENT" or not received or
                received.get("operation")!="IMPOSE" or received.get("counterpart_ref")!=basis["recipient_ref"] or
                basis.get("imposition_event_ref")!=event or basis.get("imposition_experience_ref")!=e.get("ref") or
                basis.get("received_directed_act")!=received or path.get("directed_encounter")!=received or
                received.get("cue_ref") not in path.get("received_cue_refs",[]) or
                not distinct_pair(basis.get("earlier_contribution_refs")) or
                basis.get("not_care_as_consent_or_proof_of_motive") is not True):
            return None
    else:return None
    return {**detached(q),**detached(v)}


def rich_meaning_check(kind,v):
    if kind in CARE_CONSTRUCTS:require(v=={},"GEN_CARE_SOURCE_ONLY")
    elif kind=="COSTLY_CARE_PRACTICE_REVISION":
        require(exact_keys(v,("interpretive_hypothesis",)) and text(v["interpretive_hypothesis"],512),
                "GEN_COSTLY_CARE_REVISION_MEANING")
    elif kind=="CARE_EXPLORATION":care_exploration_meaning_check(v)
    elif kind=="PLURAL_CARE_CONFIGURATION":plural_care_configuration_meaning_check(v)
    elif kind in _LIVED_RELATIONAL_CONSTRUCTS:lived_relational_meaning_check(kind,v)
    elif kind in EXERCISED_POWER_SOURCE_FIELDS:exercised_power_meaning_check(kind,v)
    elif kind in RECURRENT_SYMBOLIC_CONSTRUCTS:recurrent_symbolic_meaning_check(kind,v)
    elif kind=="SYMBOLIC_PARTICIPATION":symbolic_participation_meaning_check(v)
    elif kind=="WORK_CARE_OBSTRUCTION":work_care_obstruction_meaning_check(v)
    elif kind in MATERIAL_CULTURAL_CONSTRUCTS:material_cultural_meaning_check(kind,v)
    elif kind=="MATERIAL_CULTURAL_INTERACTIVITY":require(exact_keys(v,("personal_sense",)) and text(v["personal_sense"],400),"GEN_MATERIAL_CULTURAL_INTERACTIVITY_MEANING")
    elif kind=="RETROSPECTIVE_REVALUATION":
        require(exact_keys(v,("interpretive_hypothesis",)) and text(v["interpretive_hypothesis"]),
                "GEN_RETROSPECTIVE_MEANING")
    elif kind in DEPENDENT_FORMATION_OFFERS:
        dependent_formation_meaning_check(kind,v)
    elif kind in HISTORICAL_CONCERN_MEANS:
        historical_concern_meaning_check(kind,v)
    elif kind=="DELAYED_APPRAISAL":
        require(exact_keys(v,("appraisal",)) and text(v["appraisal"],100),"GEN_APPRAISAL")
    elif kind=="ACTIVITY_AFFECT":
        require(exact_keys(v,("affect_name","personal_sense","course_orientation")) and
                text(v["affect_name"],120) and text(v["personal_sense"]) and
                v["course_orientation"] in ("APPROACH","WITHHOLD","NO_DIRECT_TENDENCY"),"GEN_ACTIVITY_AFFECT")
    elif kind=="ORDINARY_AFFECT_MEMORY":
        require(exact_keys(v,("content","cue_terms")) and text(v["content"])
                and isinstance(v["cue_terms"],list) and 1<=len(v["cue_terms"])<=12
                and all(text(k,80) for k in v["cue_terms"]),"GEN_ORDINARY_AFFECT_MEMORY_MEANING")
    elif kind=="EXPRESSIVE_PRACTICE":
        require(exact_keys(v,("cadence",)) and text(v["cadence"],40),"GEN_EXPRESSIVE_PRACTICE")
    elif kind=="RECURRENT_WORK_ORIENTATION":
        require(exact_keys(v,("orientation_mode",)) and
                v["orientation_mode"] in ("APPROACH","WITHHOLD"),"GEN_RECURRENT_ORIENTATION")
    elif kind=="LIVED_CROSS_CONTEXT_REVALUATION":
        require(exact_keys(v,("new_relation","new_polarity"),("interpretive_hypothesis",)) and
                text(v["new_relation"],80) and v["new_relation"] in RELATIONS and
                text(v["new_polarity"],80) and v["new_polarity"] in POLARITIES and
                ("interpretive_hypothesis" not in v or text(v["interpretive_hypothesis"])),
                "GEN_CROSS_CONTEXT_MEANING")
    elif kind=="WITNESSED_OTHER_RELATION":
        require(exact_keys(v,("hypothesis",)) and text(v["hypothesis"]),"GEN_OTHER_RELATION_HYPOTHESIS")
    elif kind=="ORDINARY_OBJECT_INVESTMENT":
        require(exact_keys(v,("orientation",),("received_variation",)) and
                ("received_variation" not in v or v["received_variation"] is True) and
                v["orientation"] in ("SUSTAIN","WITHHOLD","UNRESOLVED"),
                "GEN_ORDINARY_OBJECT_ORIENTATION")
    elif kind=="INCIDENTAL_OBJECT_END":
        require(exact_keys(v,("possible_object","possible_means")) and
                text(v["possible_object"]) and type(v["possible_means"]) is list and
                1<=len(v["possible_means"])<=3 and
                all(type(x) is str and x in ("INSPECT","REPAIR","ORIENT") for x in v["possible_means"]) and
                len(set(v["possible_means"]))==len(v["possible_means"]),
                "GEN_INCIDENTAL_OBJECT_MEANING")
    elif kind in ("RECIPROCAL_MATERIAL_MEANING","OPEN_MATERIAL_MEANING","MATERIAL_CONCERN_REVISION"):
        require(exact_keys(v,("orientation","personal_meaning")) and
                v["orientation"] in ("SUSTAIN","WITHHOLD","UNRESOLVED") and
                text(v["personal_meaning"],1000),"GEN_RECIPROCAL_MATERIAL_MEANING")
    elif kind=="REGULATORY_METHOD":
        require(exact_keys(v,("future_operation","recruitment_polarity","method_meaning")) and
                text(v["future_operation"],80) and v["recruitment_polarity"] in ("APPROACH","WITHHOLD") and
                text(v["method_meaning"],512),"GEN_REGULATORY_METHOD_MEANING")
    elif kind in ("AGGREGATE_PRACTICE_FORMATION","COENACTMENT_FORMATION"):
        receiving_formation_meaning_check(kind,v)
    elif kind in ("COACTIVATION_MOTIF","COACTIVATION_REVISION"):
        coactivation_meaning_check(kind,v)
    elif kind=="ORDINARY_COURSE_END":
        require(exact_keys(v,("possible_object",),("cue_terms",)) and text(v["possible_object"])
                and type(v.get("cue_terms",[])) is list and len(v.get("cue_terms",[]))<=12
                and all(text(k,80) for k in v.get("cue_terms",[])),"GEN_ORDINARY_COURSE_END_MEANING")
    elif kind=="ORDINARY_COURSE_TAKEUP":
        require(v=={},"GEN_ORDINARY_COURSE_TAKEUP_NO_AUGMENT")
    elif kind=="RECURRENT_ROUTINE":
        require(exact_keys(v,("window_days","hours_per_active_day","provisional_exposure_fraction"),
                           ("food_units_per_active_day",)) and
                type(v["window_days"]) is int and 1<=v["window_days"]<=90 and
                all(type(v[k]) in (int,float) and isfinite(v[k]) and 0<v[k]<=limit
                    for k,limit in (("hours_per_active_day",4),("provisional_exposure_fraction",1))) and
                ("food_units_per_active_day" not in v or
                 type(v["food_units_per_active_day"]) in (int,float) and
                 isfinite(v["food_units_per_active_day"]) and 0<v["food_units_per_active_day"]<=1 and
                 round(v["food_units_per_active_day"],5)==v["food_units_per_active_day"]),
                "GEN_ROUTINE_DOSE")
    elif kind in ("RECURRENT_ROUTINE_REVISION","ROUTINE_REVISION"):
        require(exact_keys(v,("mode","interpretive_hypothesis"),("dose","use_available_method")) and
                ("use_available_method" not in v or v["use_available_method"] is True) and
                v["mode"] in ("PAUSE","RESUME","RETIRE","RESIZE") and
                text(v["interpretive_hypothesis"],512) and
                (("dose" in v)==(v["mode"]=="RESIZE")),"GEN_ROUTINE_REVISION_MODE")
        if v["mode"]=="RESIZE":
            dose=v["dose"]
            require(exact_keys(dose,("hours_per_active_day","provisional_exposure_fraction"),
                               ("food_units_per_active_day",)) and
                    all(type(x) in (int,float) and isfinite(x) and x>0 for x in dose.values()),
                    "GEN_ROUTINE_REVISION_DOSE")

def receiving_formation_meaning_check(kind,v):
    agg=kind=="AGGREGATE_PRACTICE_FORMATION"
    optional=("aggregate_recruitment_mode","recruitment_mode") if agg else ()
    require(exact_keys(v,("form",),optional) and not {"aggregate_recruitment_mode","recruitment_mode"}<=set(v),"GEN_RECEIVING_FORM_AUGMENT")
    f=v["form"]
    require(exact_keys(f,("id","kind","content") if agg else ("id","kind","content","cues"),
                       ("cues","access","strength") if agg else ("access","strength"))
            and text(f["id"],120) and f["kind"] in (("PRACTICE","MEDIATOR","TENSION","RELATIONAL_INVESTMENT","DISCRIMINATION","EXPECTATION") if agg else ("PRACTICE","MEDIATOR","TENSION","RELATIONAL_INVESTMENT"))
            and text(f["content"],1024) and ("cues" not in f or type(f["cues"]) is list and 1<=len(f["cues"])<=12
            and all(text(x,120) for x in f["cues"]))
            and f.get("access","tacit") in ("tacit","articulated","controlled")
            and ("strength" not in f or type(f["strength"]) in (float,int) and isfinite(f["strength"]) and 0<=f["strength"]<=1),
            "GEN_RECEIVING_FORM_MEANING")
    if agg:
        require(v.get("aggregate_recruitment_mode",v.get("recruitment_mode","SITUATED_SIGN")) in ("INHABITED_LOCAL_CONTEXT","SITUATED_SIGN"),
                "GEN_AGGREGATE_RECRUITMENT_MODE")

def receiving_formation_candidate(kind,q,v,packet):
    from um_sorok_organism.types import stable_id
    from um_sorok_organism.historical_formation import terms
    if type(packet) is not dict or type(q) is not dict:return None
    e=packet.get("experience",{});path=packet.get("evidence_path",{})
    aid=packet.get("actor",{}).get("id");event=path.get("event")
    op=q.get("receiving_operation");loc=e.get("location");ref=e.get("ref")
    agg=kind=="AGGREGATE_PRACTICE_FORMATION"
    prefix="aggregate_formation_source" if agg else "coenactment_formation_source"
    flag="aggregate_not_microepisode_or_conscious_recollection" if agg else "not_fused_motive_or_imported_means"
    if (not text(aid) or e.get("actor")!=aid or q.get("actor")!=aid
            or not text(event,512) or not text(ref,512) or path.get("experience_ref")!=ref
            or e.get("status")!="PERFORMED" or e.get("participated") is not True
            or not text(op,80) or op!=e.get("own_action") or not text(loc,512) or q.get("location")!=loc
            or q.get(flag) is not True or q.get("id")!=stable_id(prefix,{k:x for k,x in q.items() if k!="id"})
            or q.get("receiving_episode_ref")!=stable_id("personally_lived_genesis_episode",{"actor":aid,"event":event,"experience":ref})
            or not text(q.get("prior_episode_ref"),512)):
        return None
    signs=[c for c in e.get("perceived_cues",[]) if type(c) is dict and c.get("id")==q.get("current_sign_ref")]
    if len(signs)!=1 or not text(signs[0].get("id"),512) or signs[0]["id"] not in path.get("received_cue_refs",[]):
        return None
    cues=v["form"].get("cues",[signs[0].get("kind")])
    if (signs[0].get("source_actor")!=aid or signs[0].get("kind")!="performed_"+op.lower()
            or any(not text(x,120) for x in cues) or not set(x.casefold() for x in cues)<=terms(signs[0])
            or v["form"]["id"] in packet.get("actor_forms",{})):return None
    if agg and (not text(q.get("practice_ref"),512) or not text(q.get("supported_period_practice_ref"),512)
                or type(q.get("supported_hours")) not in (int,float) or not isfinite(q["supported_hours"]) or q["supported_hours"]<=0):
        return None
    if not agg and (not text(q.get("coenactment_ref"),512) or not text(q.get("motif_ref"),512)
                    or not text(q.get("joint_operation"),80) or q["joint_operation"]==op):return None
    basis={"experience_ref":ref,"cue_refs":[signs[0]["id"]],"prior_episode_refs":[q["prior_episode_ref"]],
           "source_form_refs":[],("aggregate_practice_basis_ref" if agg else "coenactment_formation_basis_ref"):q["id"]}
    mode=v.get("aggregate_recruitment_mode",v.get("recruitment_mode"))
    if mode is not None:basis["aggregate_recruitment_mode"]=mode
    return {"kind":"ADD_FORM","form":{**detached(v["form"]),"cues":detached(cues),"enables":[op],"scope":{"locations":[loc]}},"formation_basis":basis}

def coactivation_meaning_check(kind,v):
    if kind=="COACTIVATION_REVISION":
        require(exact_keys(v,("new_relation","new_polarity")) and v["new_relation"] in RELATIONS
                and v["new_polarity"] in POLARITIES,"GEN_COACTIVATION_REVISION_MEANING")
        return
    require(exact_keys(v,("source_forms","effect")) and type(v["source_forms"]) is list
            and 2<=len(v["source_forms"])<=4 and all(text(r,512) for r in v["source_forms"])
            and len(set(v["source_forms"]))==len(v["source_forms"]),"GEN_COACTIVATION_MEANING")
    sources=v["source_forms"];e=v["effect"]
    if exact_keys(e,("kind","target_form")):
        require(e["kind"]=="RECRUIT_FORM" and text(e["target_form"],512) and e["target_form"] not in sources,
                "GEN_COACTIVATION_EFFECT")
    else:
        require(exact_keys(e,("kind","source","target","relation","mediated_action","polarity"))
                and e["kind"]=="RELATION_MEDIATION" and e["source"] in sources and e["target"] in sources
                and e["source"]!=e["target"] and e["relation"] in RELATIONS and e["polarity"] in POLARITIES
                and text(e["mediated_action"],80),"GEN_COACTIVATION_EFFECT")

def coactivation_candidate(kind,q,v,packet):
    from um_sorok_organism.types import stable_id,digest as native_digest
    if type(packet) is not dict or type(q) is not dict:return None
    e=packet.get("experience",{});path=packet.get("evidence_path",{})
    aid=packet.get("actor",{}).get("id");rec=path.get("situated_coactivation_analytic_only") or {}
    event=path.get("event");clock=e.get("clock");location=e.get("location")
    if (not text(aid) or e.get("actor")!=aid or rec.get("actor")!=aid
            or not text(event,512) or rec.get("event_ref")!=event
            or rec.get("experience_ref")!=e.get("ref") or path.get("experience_ref")!=e.get("ref")
            or type(clock) is not int or rec.get("receipt_clock")!=clock or rec.get("location")!=location
            or rec.get("id")!=stable_id("situated_coactivation",{k:x for k,x in rec.items() if k!="id"})):
        return None
    if kind=="COACTIVATION_REVISION":
        b=q.get("basis",{});prev=b.get("previous_effect",{})
        if (b.get("actor")!=aid or b.get("receipt_ref")!=rec["id"] or b.get("receipt_digest")!=native_digest(rec)
                or b.get("event_ref")!=event or b.get("experience_ref")!=e.get("ref") or b.get("clock")!=clock
                or e.get("status")!="PERFORMED" or e.get("participated") is not True
                or b.get("actual_different_performed_operation")!=e.get("own_action")
                or not text(b.get("motif_ref"),512)
                or prev.get("kind")!="RELATION_MEDIATION"
                or q.get("basis_ref")!=stable_id("coactivation_revision_basis",b)
                or (prev.get("relation"),prev.get("polarity"))==(v["new_relation"],v["new_polarity"])):
            return None
        return {"kind":"REORGANIZE_RELATIONAL_MOTIF","motif_id":b["motif_ref"],
                "coactivation_revision_basis_ref":q["basis_ref"],**detached(v)}
    if (q.get("actor")!=aid or q.get("location")!=location
            or q.get("current_receipt_ref")!=rec["id"] or q.get("current_digest")!=native_digest(rec)
            or not text(q.get("earlier_receipt_ref"),512) or q["earlier_receipt_ref"]==rec["id"]
            or q.get("id")!=stable_id("coactivation_motif_basis",{k:x for k,x in q.items() if k!="id"})
            or q.get("not_automatic_association_or_causal_proof") is not True
            or not set(v["source_forms"])<=set(q.get("source_form_refs",[]))):return None
    effect=v["effect"];means=q.get("direct_target_means",{})
    if effect["kind"]=="RECRUIT_FORM":
        if effect["target_form"] not in q.get("earlier_direct_associative_targets",[]) or not set(v["source_forms"])&set(means):return None
    elif effect["mediated_action"] not in means.get(effect["target"],[]):return None
    return {"kind":"ACQUIRE_RELATIONAL_MOTIF","coactivation_basis_ref":q["id"],
            "motif":{"source_forms":detached(v["source_forms"]),"locations":[location],"cue_terms":[],
                     "effects":[detached(effect)]}}

def ordinary_course_candidate(kind,q,v,packet):
    """Receive C77 issued aggregate/cultural history, never invent a microevent."""
    from um_sorok_organism.types import stable_id
    if type(packet) is not dict or type(q) is not dict:return None
    e=packet.get("experience",{});aid=packet.get("actor",{}).get("id")
    event=packet.get("evidence_path",{}).get("event");clock=e.get("clock")
    sel=e.get("own_practical_selection") or {}
    if (not text(aid) or e.get("actor")!=aid or e.get("status")!="PERFORMED"
            or e.get("participated") is not True or not text(event,512)
            or type(clock) is not int or clock!=packet.get("clock")
            or sel.get("actor")!=aid or sel.get("status")!="ACTOR_POLICY_PRACTICAL_ATTEMPT"
            or sel.get("selected_project_refs")!=[] or sel.get("possible_end_trial") is not None):return None
    b=q if kind=="ORDINARY_COURSE_END" else q.get("ordinary_course_takeup_basis",{})
    if type(b) is not dict:return None
    prefix="ordinary_course_possible_end_basis" if kind=="ORDINARY_COURSE_END" else "ordinary_course_takeup_basis"
    op=b.get("operation")
    if (b.get("actor")!=aid or op not in ("PRACTICE","SING") or op!=e.get("own_action")
            or b.get("location")!=e.get("location") or b.get("id")!=stable_id(prefix,{k:x for k,x in b.items() if k!="id"})):return None
    if kind=="ORDINARY_COURSE_END":
        cue=b.get("perceived_cue_ref");source=b.get("source",{})
        if (b.get("origin_event")!=event or b.get("origin_experience_ref")!=e.get("ref")
                or b.get("origin_clock")!=clock or type(source) is not dict
                or type(source.get("end_clock")) is not int or source["end_clock"]>=clock
                or source.get("operation")!=op or source.get("location")!=e.get("location")):return None
    else:
        cue=b.get("later_perceived_cue_ref")
        if (q.get("kind")!="TAKE_UP_POSSIBLE_END" or q.get("possible_end_ref")!=b.get("possible_end_ref")
                or not text(b.get("possible_end_ref"),512) or not text(b.get("prior_trial_ref"),512)
                or b.get("later_event_ref")!=event or b.get("later_experience_ref")!=e.get("ref")
                or q.get("later_perceived_cue_ref")!=cue or q.get("means")!=[op]):return None
    if not text(cue,512) or len([c for c in e.get("perceived_cues",[]) if type(c) is dict
            and c.get("id")==cue and c.get("kind")=="performed_"+op.lower() and c.get("source_actor")==aid])!=1:return None
    if kind=="ORDINARY_COURSE_TAKEUP":return detached(q)
    return {"kind":"NOTICE_POSSIBLE_END","ordinary_course_end_basis":detached(b),
            "perceived_cue_ref":cue,"possible_means":[op],"cue_terms":[],**detached(v)}

def open_material_candidate(kind,q,v,packet):
    """Fresh owner offer after own inspection, not a general object label.
    Keep incompatible orientations separate, and let the existing native
    source owner requalify the complete earlier exercise/receipt chain.
    """
    if type(packet) is not dict or type(q) is not dict:return None
    e=packet.get("experience",{});path=packet.get("evidence_path",{});aid=packet.get("actor",{}).get("id")
    obj=q.get("material_object_ref");rev=kind=="MATERIAL_CONCERN_REVISION"
    if (not text(aid) or e.get("actor")!=aid or e.get("status")!="PERFORMED"
            or e.get("participated") is not True or e.get("own_action")!="INSPECT"
            or not text(obj,512) or not text(q.get("basis_ref"),512)
            or path.get("experience_ref")!=e.get("ref")
            or v["orientation"] not in q.get("possible_orientations",[])):return None
    received=[c for c in e.get("perceived_cues",[]) if type(c) is dict
              and c.get("kind")=="performed_inspect" and c.get("source_actor")==aid
              and c.get("material_object_ref")==obj and c.get("id") in path.get("received_cue_refs",[])]
    if len(received)!=1:return None
    if rev:
        if (q.get("not_required_change_or_erasure") is not True
                or not text(q.get("prior_investment_ref"),512)):return None
    elif (q.get("not_automatic_interest_or_material_right") is not True
            or q.get("current_inspection_sign_ref")!=received[0]["id"]
            or not text(q.get("earlier_explored_object_ref"),512)):return None
    key="material_revision_basis_ref" if rev else "open_material_basis_ref"
    return {"kind":"INVEST_MATERIAL_OBJECT","material_object_ref":obj,key:q["basis_ref"],**detached(v)}

def posted_occasion_selector(row):
    """Exact current option; historical memory identity is not a future option ID."""
    m={"occasion_notice_ref":row["occasion_notice_ref"],"occasion_basis":row["occasion_basis"],
       "request_ref":row["world_request"]["material_object_ref"]}
    if row.get("operation")=="MARK_OBJECT":
        m["activity_mark_form"]=row.get("occasion_terms",{}).get("activity_mark_form")
    if "received_singing_memory_choice" in row:
        ch=row["received_singing_memory_choice"]
        require(type(ch) is dict and type(ch.get("source")) is dict
                and text(ch.get("memory_ref"),512) and text(ch["source"].get("received_sign_ref"),512),
                "GEN_SINGING_MEMORY_SELECTOR")
        m.update(received_singing_memory_ref=ch["memory_ref"],
                 received_singing_sign_ref=ch["source"]["received_sign_ref"])
    return m


def current_posted_occasion_options(packet,aid,op,match):
    """Own visible notice or own previously inspected terms, not a calendar.
    Settlement/availability and the physical operation stay with native owner.
    """
    from um_sorok_organism.types import stable_id
    out=[];notice=match["occasion_notice_ref"];basis=match["occasion_basis"]
    named="received_singing_memory_ref" in match
    if named!=("received_singing_sign_ref" in match) or (named and
            (op!="SING" or basis!="OWN_INSPECTED_PUBLIC_TERMS")):return out
    if op not in ("INSPECT","TURN_OBJECT","MARK_OBJECT","ERASE_OBJECT_MARK","PRACTICE","SING","REST"):return out
    candidates=[q for q in packet.get("practical_options",[]) if type(q) is dict
                and q.get("operation")==op and q.get("project_id") is None
                and q.get("grounds_status")=="ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION"
                and q.get("binding_status")=="PERSONAL_SOURCE_NOT_ASSENT_OR_SUCCESS"
                and q.get("occasion_notice_ref")==notice and q.get("occasion_basis")==basis]
    # Unlike an ordinary composed course, a posted occasion is issued by
    # runtime._actor_plan AFTER copying situated.candidate_actions.
    # Retain actual situated operation eligibility, not a nonexistent prior row.
    access=packet.get("accessible",{});clock=access.get("world_clock")
    situated=packet.get("situated",{})
    if (packet.get("requesting_actor") is not None or packet.get("actor",{}).get("id")!=aid
            or access.get("actor")!=aid or situated.get("actor")!=aid
            or type(clock) is not int or situated.get("clock")!=clock
            or not text(access.get("location"),512)):return out
    eligible=[o for o in situated.get("candidate_actions",[]) if type(o) is dict and o.get("action")==op]
    if len(eligible)!=1:return out
    flat=packet.get("practical_options",[])
    nested=[(o.get("action"),v) for o in packet.get("options",[]) if type(o) is dict
            for v in o.get("practical_alternatives",[]) if type(v) is dict]
    for q in candidates:
        ident=q.get("option_id")
        if (not text(ident,512) or q.get("actor")!=aid or q.get("as_of_clock")!=clock
                or [v for v in flat if type(v) is dict and v.get("option_id")==ident]!=[q]
                or [(action,v) for action,v in nested if v.get("option_id")==ident]!=[(op,q)]):continue
        req=q.get("world_request",{});ref=req.get("material_object_ref")
        if (not text(ref,512) or req!={"operation":op,"addressed_party_ref":None,"material_object_ref":ref}
                or q.get("not_actor_self_account") is not True or q.get("not_world_outcome") is not True
                or "request_ref" in match and ref!=match["request_ref"]):continue
        base_id=stable_id("posted_occasion_option",{"actor":aid,"clock":clock,
                      "operation":op,"notice":notice,"request":ref,"other":None})
        has_choice="received_singing_memory_choice" in q
        if has_choice!=named:continue
        if not has_choice:
            if ident!=base_id:continue
        else:
            ch=q["received_singing_memory_choice"]
            if (not exact_keys(ch,("memory_ref","memory_content_as_constructed","source",
                                   "not_fact_about_other_or_required_orientation"))
                    or ch["memory_ref"]!=match["received_singing_memory_ref"]
                    or not text(ch["memory_content_as_constructed"],512)
                    or ch["not_fact_about_other_or_required_orientation"] is not True):continue
            src=ch["source"];contexts=q.get("personally_received_singing_contexts")
            if (type(src) is not dict or type(contexts) is not list or sum(x==src for x in contexts)!=1
                    or src.get("received_sign_ref")!=match["received_singing_sign_ref"]
                    or src.get("heard_at_site")!=access["location"]
                    or type(src.get("heard_at_clock")) is not int or not 0<=src["heard_at_clock"]<clock
                    or src.get("not_present_recall_interest_or_other_willingness") is not True
                    or not all(text(src.get(k),512) for k in ("other_as_received","own_experience_ref",
                        "own_sensory_receipt_ref","own_received_event_ref","present_coactor_cue_ref"))
                    or src["other_as_received"]==aid
                    or q.get("not_required_to_recruit_or_repeat_or_address_other") is not True
                    or sum(type(v) is dict and v.get("id")==src["present_coactor_cue_ref"]
                           and v.get("kind")=="coactor_present" and v.get("source_actor")==src["other_as_received"]
                           and v.get("clock")==clock and v.get("location")==access["location"]
                           for v in access.get("cues",[]))!=1):continue
            if ident!=stable_id("received_singing_memory_course",{"base":base_id,
                    "memory_ref":ch["memory_ref"],"source_sign":src["received_sign_ref"]}):continue
            base={k:v for k,v in q.items() if k!="received_singing_memory_choice"}
            base["option_id"]=base_id
            if ([v for v in flat if type(v) is dict and v.get("option_id")==base_id]!=[base]
                    or [(action,v) for action,v in nested if v.get("option_id")==base_id]!=[(op,base)]):continue
        if basis=="VISIBLE_PUBLIC_NOTICE_NOT_YET_READ":
            if (op!="INSPECT" or ref!=notice or "occasion_terms" in q
                    or sum(subset(c,{"kind":"public_notice_visible","public_notice_ref":notice})
                           for c in access.get("cues",[]))!=1):continue
        elif basis=="OWN_INSPECTED_PUBLIC_TERMS":
            terms=q.get("occasion_terms",{})
            if (type(terms) is not dict or terms.get("activity")!=op
                    or terms.get("attendance_policy")!="INDEPENDENT_DROP_IN"
                    or type(terms.get("start")) is not int or type(terms.get("end")) is not int
                    or not terms["start"]<=clock<terms["end"]
                    or q.get("prior_own_participation_not_future_willingness") is not True
                    or type(q.get("prior_own_lived_occasion_refs")) is not list
                    or "activity_object_ref" in match and terms.get("activity_object_ref")!=match["activity_object_ref"]
                    or op in ("TURN_OBJECT","MARK_OBJECT","ERASE_OBJECT_MARK") and not text(terms.get("activity_object_ref"),512)
                    or op=="MARK_OBJECT" and not text(terms.get("activity_mark_form"),512)
                    or op!="MARK_OBJECT" and "activity_mark_form" in terms
                    or "activity_mark_form" in match and terms.get("activity_mark_form")!=match["activity_mark_form"]):continue
        else:continue
        out.append(q)
    return out

def current_open_correspondence_trials(packet,aid,op,match):
    """A new particular, already issued possible binding; no similarity law."""
    from um_sorok_organism.types import stable_id
    access=packet.get("accessible",{});s=packet.get("situated",{})
    clock=access.get("world_clock");loc=access.get("location")
    if (packet.get("requesting_actor") is not None or packet.get("actor",{}).get("id")!=aid
            or access.get("actor")!=aid or s.get("actor")!=aid or type(clock) is not int
            or s.get("clock")!=clock or not text(loc,512)):return []
    flat=packet.get("possible_end_trials",[])
    def nested(options):
        return [t for o in options if type(o) is dict for t in o.get("possible_end_trials",[])]
    out=[]
    for q in flat:
        b=q.get("open_situated_correspondence_basis") if type(q) is dict else None
        if (type(b) is not dict or not subset(b,match) or b.get("actor")!=aid
                or b.get("as_of_clock")!=clock or b.get("location")!=loc
                or b.get("operation")!=op or q.get("actor")!=aid
                or q.get("as_of_clock")!=clock or q.get("operation")!=op
                or q.get("actor_project_ref") is not None or q.get("not_acquired_durable_motive") is not True
                or q.get("optional_model_selected_open_binding_not_automatic") is not True
                or not text(b.get("possible_end_ref"),512) or b["possible_end_ref"]!=q.get("possible_end_ref")
                or b.get("id")!=stable_id("open_situated_correspondence",{k:v for k,v in b.items() if k!="id"})):continue
        origin=b.get("origin_occurrence",{})
        if type(origin.get("clock")) is not int or origin["clock"]>=clock:continue
        base=stable_id("end_trial",{"actor":aid,"clock":clock,"possible_end":q["possible_end_ref"],
                                    "operation":op,"functional_bridge":q.get("functional_bridge_ref")})
        if q.get("trial_id")!=stable_id("open_end_trial",{"trial":base,"basis":b["id"]}):continue
        if any([t for t in roster if type(t) is dict and t.get("trial_id")==q["trial_id"]]!=[q]
               for roster in (flat,nested(packet.get("options",[])),nested(s.get("candidate_actions",[])))):continue
        if op=="INSPECT":
            obj=b.get("current_material_object_ref");other=None
            if (not text(obj,512) or obj==origin.get("material_object_ref") or "current_other_ref" in b
                    or b.get("not_similarity_or_rights_or_motive") is not True):continue
            ground="PRESENT_MATERIAL_OBJECT_NOT_ASSUMED_MOTIVE";binding="OBJECT_CURRENTLY_VISIBLE_NOT_EVIDENCE_OF_RIGHTS"
            sign={"kind":"material_object_present","material_object_ref":obj,"id":b.get("current_cue_ref")}
        else:
            other=b.get("current_other_ref");obj=None
            if (not text(other,512) or other in (aid,origin.get("other_ref")) or "current_material_object_ref" in b
                    or b.get("not_similarity_or_consent_or_motive") is not True
                    or not text(b.get("current_ordinary_basis_ref"),512)):continue
            ground="PREPROJECT_ORDINARY_VOCAL_EXPLORATION";binding="QUALIFIED_AS_PRESENT"
            sign={"kind":"coactor_present","source_actor":other,"id":b.get("current_cue_ref")}
        if not text(sign["id"],512) or sum(subset(c,sign) for c in access.get("cues",[]))!=1:continue
        alts=[a for a in packet.get("practical_options",[]) if type(a) is dict
              and a.get("option_id")==b.get("current_option_ref") and a.get("project_id") is None
              and a.get("operation")==op and a.get("grounds_status")==ground and a.get("binding_status")==binding
              and a.get("world_request")=={"operation":op,"addressed_party_ref":other,"material_object_ref":obj}
              and (op!="SIGNAL" or a.get("source_aggregate_ref")==b["current_ordinary_basis_ref"])]
        if len(fresh_own_courses(packet,aid,alts))!=1:continue
        out.append(q)
    return out

def received_course_selector(row):
    """Lower an actual native course alternative, not its entire past."""
    b=row.get("received_course_continuation")
    if type(b) is not dict:return None
    kinds=[kind for field,kind in (("received_course","ORDINARY"),("interrupted_response_basis","INTERRUPTION"),
                                   ("reentry_basis","REENTRY")) if type(b.get(field)) is dict and b[field]]
    if len(kinds)!=1 or not text(b.get("expectation_ref"),512):return None
    return {"course_kind":kinds[0],"expectation_ref":b["expectation_ref"],"object_ref":b.get("object_ref")}


def current_received_course_options(packet,aid,op,match):
    """Exact current native alternative and its actual historical recruitment.
    Neither standing alone nor a restored material object proves availability.
    """
    from um_sorok_organism.types import stable_id
    a=packet.get("accessible",{});rows=packet.get("practical_options",[])
    if type(rows) is not list or op not in ("WAIT","TURN_OBJECT"):return []
    obj=match["object_ref"]
    choices=[q for q in rows if type(q) is dict and q.get("operation")==op
             and q.get("project_id") is None and q.get("grounds_status")=="ACQUIRED_RECEIVED_COURSE_CONTINUATION"
             and q.get("world_request")=={"operation":op,"addressed_party_ref":None,"material_object_ref":obj}
             and received_course_selector(q)==match]
    result=[]
    for q in fresh_own_courses(packet,aid,choices):
        b=q["received_course_continuation"]
        if (b.get("actor")!=aid or b.get("location")!=a.get("location")
                or b.get("as_of_clock")!=a.get("world_clock") or b.get("operation")!=op
                or b.get("object_ref")!=obj or b.get("not_a_conscious_reason_or_current_permission") is not True
                or q["option_id"]!=stable_id("received_course_practical_option",b)):continue
        kind=("HISTORICALLY_ACQUIRED_INTERRUPTED_COURSE_CURRENT" if match["course_kind"]=="INTERRUPTION"
              else "HISTORICALLY_ACQUIRED_RECEIVED_COURSE_CURRENT")
        currents=[c for c in packet["situated"]["currents"] if type(c) is dict
                  and c.get("kind") in ("HISTORICALLY_ACQUIRED_INTERRUPTED_COURSE_CURRENT",
                                       "HISTORICALLY_ACQUIRED_RECEIVED_COURSE_CURRENT")
                  and c.get("option_ref")==q["option_id"]]
        if len(currents)!=1 or not subset(currents[0],{"kind":kind,"expectation_ref":b["expectation_ref"],
               "operation":op,"possible_not_necessary_action":True}):continue
        result.append(q)
    return result


def current_care_orientations(packet,aid,op,match):
    """One present own historical solicitation; no promise of the Other's care."""
    from um_sorok_organism.types import stable_id
    if op!="SIGNAL" or match.get("caregiver_ref")==aid:return []
    partner=match["caregiver_ref"]
    a=packet.get("accessible",{})
    if not any(type(c) is dict and c.get("kind")=="coactor_present" and c.get("source_actor")==partner
               for c in a.get("cues",[])):return []
    rows=[q for q in packet.get("practical_options",[]) if type(q) is dict
          and q.get("operation")==op and q.get("project_id") is None
          and q.get("grounds_status")=="HISTORICALLY_ACQUIRED_CO_REGULATION"
          and q.get("binding_status")=="HISTORICALLY_ADDRESSED_PARTNER_PRESENT"
          and q.get("world_request")=={"operation":op,"addressed_party_ref":partner,"material_object_ref":None}]
    out=[]
    for q in fresh_own_courses(packet,aid,rows):
        ref=q.get("origin_orientation_ref")
        if (not text(ref,512) or ("orientation_ref" in match and match["orientation_ref"]!=ref)
                or q.get("caregiver_participation_not_required_or_assumed") is not True
                or q.get("not_a_conscious_reason_or_love_claim") is not True
                or type(q.get("reopened_after_actual_contradiction")) is not bool
                or ("reopened_after_actual_contradiction" in match and
                    q["reopened_after_actual_contradiction"]!=match["reopened_after_actual_contradiction"])
                or q["option_id"]!=stable_id("historically_addressed_signal",{
                    "actor":aid,"clock":a["world_clock"],"partner":partner,"orientation":ref})):continue
        out.append(q)
    return out


def current_material_concerns(packet,aid,op,match):
    """Select one existing positive practical possibility and its distinct concern.
    The native freeze/settlement owner independently qualifies the investment.
    An opposed concern remains standing; selection does not adjudicate it.
    """
    if op not in ("REPAIR","INSPECT"):return []
    obj=match["material_object_ref"]
    rows=[q for q in packet.get("practical_options",[]) if type(q) is dict
          and q.get("operation")==op and q.get("project_id") is None
          and q.get("grounds_status")=="PRESENT_MATERIAL_OBJECT_NOT_ASSUMED_MOTIVE"
          and q.get("binding_status")=="OBJECT_CURRENTLY_VISIBLE_NOT_EVIDENCE_OF_RIGHTS"
          and q.get("world_request")=={"operation":op,"addressed_party_ref":None,"material_object_ref":obj}]
    out=[]
    for q in fresh_own_courses(packet,aid,rows):
        choices=q.get("material_exercise_choices")
        if type(choices) is not list or any(type(c) is not dict for c in choices):continue
        directions=("SUSTAIN",) if op=="REPAIR" else ("WITHHOLD","UNRESOLVED")
        m={k:v for k,v in match.items() if k!="material_object_ref"}
        for c in choices:
            ref=c.get("investment_ref")
            if (not text(ref,512) or not text(c.get("investment_digest"),128)
                    or c.get("not_resolution_of_other_investments") is not True
                    or c.get("orientation") not in directions
                    or ref not in q.get("source_investment_refs",[])
                    or c["orientation"] not in q.get("acquired_object_orientations",[])
                    or sum(x.get("investment_ref")==ref for x in choices)!=1 or not subset(c,m)):continue
            out.append((q["option_id"],ref))
    return out

def current_relational_coenactments(packet,aid,op,match):
    """Consume the existing positive joint course, not two generic currents.
    Native owner still decides eligibility, actual selection receipt and world
    settlement. A candidate is not a universal criterion of determination.
    """
    from um_sorok_organism.types import stable_id
    if op not in ("SING","REST") or packet.get("requesting_actor") is not None:return []
    access=packet.get("accessible",{});s=packet.get("situated",{})
    clock=access.get("world_clock")
    if (packet.get("actor",{}).get("id")!=aid or access.get("actor")!=aid
            or s.get("actor")!=aid or type(clock) is not int or s.get("clock")!=clock):return []
    def rows(roster):
        return [q for o in roster if type(o) is dict for q in o.get("relational_coenactments",[]) if type(q) is dict]
    options=packet.get("options",[]);situated=s.get("candidate_actions",[])
    out=[]
    for row in rows(options):
        if (row.get("actor")!=aid or row.get("as_of_clock")!=clock or row.get("location")!=access.get("location")
                or row.get("operation")!=op or not subset(row,match)
                or row.get("not_fused_motive_or_resolution_of_other_contradictions") is not True
                or row.get("id")!=stable_id("relational_coenactment",{k:v for k,v in row.items() if k!="id"})):continue
        ident=row["id"]
        if any([q for q in roster if q.get("id")==ident]!=[row] for roster in (rows(options),rows(situated))):continue
        owning=[o for o in options if o.get("action")==op and row in o.get("relational_coenactments",[])]
        if len(owning)!=1:continue
        owner=owning[0];alts=owner.get("practical_alternatives",[])
        if (owner.get("project_courses") or owner.get("possible_end_trials") or len(alts)!=1
                or owner.get("psychodynamic_status")!="ACQUIRED_APPROACH_WITHOUT_RECORDED_COUNTERCURRENT"
                or set(owner.get("support_currents",[]))!=set(row.get("support_refs",[]))):continue
        alt=alts[0]
        if (alt.get("option_id")!=row.get("option_ref") or alt.get("project_id") is not None
                or alt.get("binding_status")!="UNATTRIBUTED_OPERATION"
                or alt.get("world_request")!={"operation":op,"addressed_party_ref":None,"material_object_ref":None}
                or fresh_own_courses(packet,aid,[alt])!=[alt]):continue
        mediated=row.get("mediated_current",{});currents=s.get("currents",[])
        direct=[c for c in currents if subset(c,{"kind":"ACQUIRED_ACTION_CURRENT","action":op,
                                               "polarity":"APPROACH","form_ref":row.get("direct_form_ref")})]
        if (len(direct)!=1 or currents.count(mediated)!=1
                or not subset(mediated,{"kind":"RELATIONALLY_MEDIATED_ACTION_CURRENT","action":op,
                                        "polarity":"APPROACH","motif_ref":row.get("motif_ref")})
                or set(row.get("support_refs",[]))!={row.get("direct_form_ref"),"motif:"+str(row.get("motif_ref"))}):continue
        out.append(row)
    return out

def current_ordinary_course_trials(packet,actor,rows):
    """Qualify one currently issued unaddressed ordinary-course trial.

    A future policy can name its hypothesized difference, not invent the end
    or trial identity. Native world-backed standing and the actual trial
    admission remain the owner of those identities and their effects.
    """
    from um_sorok_organism.types import stable_id
    a=packet.get("accessible",{});s=packet.get("situated",{});clock=a.get("world_clock")
    if (packet.get("actor",{}).get("id")!=actor or a.get("actor")!=actor or s.get("actor")!=actor
            or type(clock) is not int or s.get("clock")!=clock or packet.get("requesting_actor") is not None):return []
    flat=packet.get("possible_end_trials",[])
    nested=[t for o in packet.get("options",[]) if type(o) is dict for t in o.get("possible_end_trials",[]) if type(t) is dict]
    rows=list(rows);many=len(rows)>1
    issued_reads=[_current_roster_unique_reader(roster,"trial_id",indexed=many) for roster in (flat,nested)]
    out=[]
    for q in rows:
        if (type(q) is not dict or q.get("actor")!=actor or q.get("as_of_clock")!=clock
                or q.get("operation") not in ("PRACTICE","SING") or not text(q.get("ordinary_course_basis_ref"),512)
                or not text(q.get("possible_end_ref"),512) or not text(q.get("origin_event"),512)
                or not text(q.get("origin_experience_ref"),512) or q.get("functional_bridge_ref") is not None
                or q.get("actor_project_ref") is not None or q.get("source_qualified_addressee_ref") is not None
                or q.get("source_material_object_ref") is not None or q.get("not_acquired_durable_motive") is not True):continue
        ident=stable_id("end_trial",{"actor":actor,"clock":clock,"possible_end":q["possible_end_ref"],
                                   "operation":q["operation"],"functional_bridge":None})
        if q.get("trial_id")!=ident:continue
        if all(read(ident)==[q] for read in issued_reads):out.append(q)
    return out


def rich_candidate(kind,q,v,packet=None):
    if kind in CARE_CONSTRUCTS:return care_candidate(kind,q,packet)
    if kind in ("AGGREGATE_PRACTICE_FORMATION","COENACTMENT_FORMATION"):
        return receiving_formation_candidate(kind,q,v,packet)
    if kind=="COSTLY_CARE_PRACTICE_REVISION":return care_practice_revision_candidate(q,v,packet)
    if kind=="CARE_EXPLORATION":return care_exploration_candidate(q,v,packet)
    if kind=="PLURAL_CARE_CONFIGURATION":return plural_care_configuration_candidate(q,v,packet)
    if kind in _LIVED_RELATIONAL_CONSTRUCTS:return lived_relational_candidate(kind,q,v,packet)
    if kind in EXERCISED_POWER_SOURCE_FIELDS:return exercised_power_candidate(kind,q,v,packet)
    if kind in RECURRENT_SYMBOLIC_CONSTRUCTS:return recurrent_symbolic_candidate(kind,q,v,packet)
    if kind=="SYMBOLIC_PARTICIPATION":return symbolic_participation_candidate(q,v,packet)
    if kind=="WORK_CARE_OBSTRUCTION":return work_care_obstruction_candidate(q,v,packet)
    if kind in MATERIAL_CULTURAL_CONSTRUCTS:return material_cultural_candidate(kind,q,v,packet)
    if kind=="MATERIAL_CULTURAL_INTERACTIVITY":return material_cultural_interactivity_candidate(q,v,packet)
    if kind=="RETROSPECTIVE_REVALUATION":
        # An analyst read, past memory, or imagined rehearsal is insufficient.
        # Native R61 owner must have issued the fresh candidate AFTER actual
        # selected private activity and later acquired/exercised repair means.
        rec=packet.get("actual_private_rehearsal_analyst_only") or {}
        e=packet.get("experience",{});basis=q.get("retrospective_repair_revaluation_basis",{})
        if (not rec or rec.get("actor")!=packet.get("actor",{}).get("id") or
                e.get("actor")!=rec.get("actor") or e.get("own_action")!="WAIT" or
                e.get("status")!="PERFORMED" or not e.get("participated") or
                rec.get("experience_ref")!=e.get("ref") or
                q.get("kind")!="REVISE_HISTORICAL_ORIENTATION" or q.get("revision_mode")!="INHIBIT" or
                not text(q.get("orientation_ref"),512) or
                any(basis.get(k)!=rec.get(j) or not text(rec.get(j),512) for k,j in
                    (("rehearsal_ref","id"),("rehearsal_event_ref","event_ref"),
                     ("rehearsal_experience_ref","experience_ref"),("memory_ref","memory_ref"),
                     ("earlier_event_ref","memory_event_ref"))) or
                "interpretive_hypothesis" in q):
            return None
        return {**detached(q),**detached(v)}
    if kind in DEPENDENT_FORMATION_OFFERS:
        return dependent_formation_candidate(kind,q,v,packet)
    if kind in HISTORICAL_CONCERN_MEANS:
        return historical_concern_candidate(kind,q,v,packet)
    if kind=="DELAYED_APPRAISAL":
        return {"kind":"APPRAISE_EXPECTED_DIFFERENCE","expectation_ref":q["expectation_ref"],
                "perceived_cue_ref":q["source_perceived_cue_ref"],**v}
    if kind=="ACTIVITY_AFFECT":
        return {"kind":"ACQUIRE_ACTIVITY_AFFECT","basis":q,**v}
    if kind=="EXPRESSIVE_PRACTICE":
        return {"kind":"ACQUIRE_EXPRESSIVE_PRACTICE","basis":q["basis"],**v}
    if kind=="RECURRENT_WORK_ORIENTATION":
        return {"kind":"ACQUIRE_HISTORICAL_ORIENTATION","operation":"WORK",
                "perceived_cue_ref":q["current_received_work_sign_ref"],
                "recurrent_work_practice":{k:q[k] for k in (
                    "prior_exercised_work_refs","current_received_work_sign_ref","current_world_event_ref")},**v}
    if kind=="LIVED_CROSS_CONTEXT_REVALUATION":
        choices=q["semantic_choice_required"]
        require(v["new_relation"] in choices["new_relation"] and
                v["new_polarity"] in choices["new_polarity"],"GEN_CROSS_CONTEXT_UNOFFERED_MEANING")
        return {"kind":"REORGANIZE_RELATIONAL_MOTIF","motif_id":q["motif_id"],
                "lived_cross_context_basis":q["lived_cross_context_basis"],**v}
    if kind=="WITNESSED_OTHER_RELATION":
        return {"kind":"CHANGE_OTHER_MODEL","other_ref":q["source_actor_ref"],
                "about_relation_with_ref":q["target_actor_ref"],
                "witnessed_cue_ref":q["witnessed_cue_ref"],**v}
    if kind in ("ORDINARY_OBJECT_INVESTMENT","INCIDENTAL_OBJECT_END"):
        # These are the existing ordinary owner operations, not weaker
        # substitutes for reciprocal material meaning or rich direction.
        # Bind a fresh personally received material sign; never let the
        # model supply a source, a foreign actor, or a stronger basis.
        if type(packet) is not dict or type(q) is not dict:return None
        e=packet.get("experience",{});a=packet.get("actor",{}).get("id")
        if not text(a) or e.get("actor")!=a or not text(e.get("ref"),512):return None
        if kind=="ORDINARY_OBJECT_INVESTMENT":
            obj=q.get("material_object_ref")
            if (not text(obj,512) or not q.get("first_person_source_refs")
                    or v["orientation"] not in q.get("candidate_meanings",[])
                    or not any(c.get("material_object_ref")==obj and text(c.get("id"),512)
                               for c in e.get("perceived_cues",[]) if type(c) is dict)):
                return None
            out={"kind":"INVEST_MATERIAL_OBJECT","material_object_ref":obj,"orientation":v["orientation"]}
            if v.get("received_variation") is True:
                # Native owner independently requalifies actual visual receipts.
                # Select the offered bounded course, not invented encounters or today's surface.
                course=q.get("own_received_material_variation_course")
                event=packet.get("evidence_path",{}).get("event")
                if type(course) is not list or not 2<=len(course)<=12 or not text(event,512):return None
                if any(type(x) is not dict or not all(text(x.get(k),512) for k in
                        ("encounter_ref","encounter_digest","event_ref","experience_ref"))
                        or type(x.get("received_material_variation")) is not dict for x in course):return None
                variations=[x["received_material_variation"] for x in course]
                if any(vv.get("modality")!="visual" or not text(vv.get("act_ref"),512)
                       or type(vv.get("surface")) is not dict
                       or vv.get("not_own_act_or_other_motive_inferred") is not True
                       for vv in variations):return None
                refs=[x["encounter_ref"] for x in course]
                if (len(set(refs))!=len(refs) or len({x["event_ref"] for x in course})<2
                        or len({digest(vv["surface"]) for vv in variations})<2
                        or course[-1]["event_ref"]!=event or course[-1]["experience_ref"]!=e["ref"]):return None
                last=variations[-1]
                if not any(type(c) is dict and c.get("material_object_ref")==obj
                           and c.get("modality")=="visual" and c.get("ordinary_object_act_ref")==last["act_ref"]
                           and c.get("material_surface_features")==last["surface"]
                           and c.get("source_actor")==last.get("source_actor_as_received")
                           for c in e.get("perceived_cues",[])):return None
                out["material_variation_basis"]=refs
            return out
        obj=q.get("world_material_object_ref");cue=q.get("source_cue_ref")
        if (not text(obj,512) or not text(cue,512) or not e.get("participated")
                or not text(q.get("origin_event_ref"),512)
                or q["origin_event_ref"]!=packet.get("evidence_path",{}).get("event")
                or not any(c.get("material_object_ref")==obj and c.get("id")==cue
                           for c in e.get("perceived_cues",[]) if type(c) is dict)
                or not set(v["possible_means"])<=set(q.get("candidate_future_activities",[]))):
            return None
        basis=q.get("incidental_object_end_basis")
        if basis is not None:
            if (type(basis) is not dict or not basis or
                    any(x not in ("INSPECT","REPAIR") for x in v["possible_means"])):
                return None
        return {"kind":"NOTICE_POSSIBLE_END","perceived_cue_ref":cue,
                "origin_material_object_ref":obj,**detached(v),
                "cue_terms":["material_object"],
                **({"incidental_object_end_basis":detached(basis)} if basis is not None else {})}
    if kind in ("OPEN_MATERIAL_MEANING","MATERIAL_CONCERN_REVISION"):
        return open_material_candidate(kind,q,v,packet)
    if kind=="RECIPROCAL_MATERIAL_MEANING":
        if v["orientation"] not in q["possible_orientations"]:return None
        return {"kind":"INVEST_MATERIAL_OBJECT","material_object_ref":q["material_object_ref"],
                "reciprocal_material_basis_ref":q["basis_ref"],**v}
    if kind=="REGULATORY_METHOD":
        if v["future_operation"] not in q["possible_operations"]:return None
        return {"kind":"ACQUIRE_REFLECTIVE_REGULATION","routine_reorganization_basis_ref":q["basis_ref"],
                "historical_source_ref":q["historical_source_ref"],"perceived_cue_ref":q["perceived_cue_ref"],**v}
    if kind in ("COACTIVATION_MOTIF","COACTIVATION_REVISION"):
        return coactivation_candidate(kind,q,v,packet)
    if kind in ("ORDINARY_COURSE_END","ORDINARY_COURSE_TAKEUP"):
        return ordinary_course_candidate(kind,q,v,packet)
    if kind=="RECURRENT_ROUTINE":
        require(q.get("kind")=="ACQUIRE_RECURRENT_ROUTINE","GEN_ROUTINE_BAD_OFFER")
        food=q["basis"]["operation"] in ("FEED","EAT","BUY_FOOD")
        if (food!=("food_units_per_active_day" in v) or
                v["window_days"]>q["maximum_window_days"] or
                v["hours_per_active_day"]>q["maximum_hours_per_active_day"] or
                (food and v["food_units_per_active_day"]>q["maximum_food_units_per_active_day"])):
            return None
        return {"kind":"ACQUIRE_RECURRENT_ROUTINE","basis":q["basis"],**v}
    if kind in ("RECURRENT_ROUTINE_REVISION","ROUTINE_REVISION"):
        require(q.get("kind")=="REVISE_RECURRENT_ROUTINE","GEN_ROUTINE_BAD_REVISION_OFFER")
        if not qualified_statement_revision_offer(packet or {},q):return None
        if v["mode"] not in q["allowed_modes"]:return None
        if v["mode"]=="RESIZE":
            ceiling={k:x for k,x in q["original_ceiling"].items() if k!="state"}
            d=v["dose"]
            if (set(d)!=set(ceiling) or any(d[k]>ceiling[k] for k in d)
                    or ("food_units_per_active_day" in d and round(d["food_units_per_active_day"],5)!=d["food_units_per_active_day"])
                    or d=={k:x for k,x in q["basis"]["prior_effective_dose"].items() if k!="state"}):
                return None
        v=detached(v)
        if v.pop("use_available_method",False):
            methods=q.get("historically_available_regulatory_methods",[])
            if len(methods)!=1:return None
            v["regulatory_method_ref"]=methods[0]["method_ref"]
        return {"kind":"REVISE_RECURRENT_ROUTINE","basis":q["basis"],**v}
    raise RecursionRefusal("GEN_UNKNOWN_RICH_CONSTRUCTION")

class ConditionalPolicy:
    """Compile checkpoint-supplied hypotheses against fresh owner offers.

    Existing local heuristic supplies unplanned/failed-to-bind paths. No
    actor policy can select a second person's action on its behalf. Rules
    see only that actor's actual packet, never another's private packet.
    """
    grade=GRADE
    def __init__(self, policies, rehearsal=None, family_choice=None):
        self.policies=detached(policies)
        self.rehearsal=detached(rehearsal)
        self.family_choice=detached(family_choice)
        self.local=HeuristicSemanticProvider()
        self.counts=Counter()
        self.actor_task_counts={}
        self.unattributed_task_counts=Counter()
        self.routes=Counter()
        self.packet_bytes=0
    def propose(self,task,packet):
        self.counts[task]+=1
        self.packet_bytes+=len(canonical(packet).encode("utf-8"))
        actor=packet.get("actor",{}).get("id") or packet.get("actor_id")
        if type(actor) is str and actor:
            self.actor_task_counts.setdefault(actor,Counter())[task]+=1
        else:self.unattributed_task_counts[task]+=1
        policy=self.policies.get(actor,{})
        retro=self.rehearsal if self.rehearsal and self.rehearsal["actor"]==actor else None
        if task=="prospective_course_election":
            require("course_election" in policy,"GEN_UNPLANNED_COURSE_ELECTION")
            chosen=bind_course_election(actor,packet,policy["course_election"])
            self.routes["checkpoint_course_election_selected"]+=len(chosen)
            self.routes["checkpoint_course_election_unbound"]+=len(policy["course_election"])-len(chosen)
            if not policy["course_election"]:self.routes["checkpoint_course_election_explicit_abstention"]+=1
            return {"task":task,"selected_option_ids":chosen}
        if task=="family_pathway_selection":
            require(self.family_choice is not None,"GEN_UNPLANNED_FAMILY_SELECTION")
            chosen=self.family_choice["pathway_id"]
            eligible={x["id"] for x in packet["eligible_pathways"]}
            self.routes["checkpoint_family_selection"]+=1
            return {"task":task,"pathway_id":chosen if chosen in eligible else None}
        if task=="actor_attempt":
            historical_destination_unmet=False
            procurement_inquiry_unmet=False
            singing_memory_unmet=False
            if retro and packet.get("requesting_actor") is None:
                rows=[o for o in packet.get("private_rehearsal_options",[])
                      if o.get("memory_event_ref")==retro["objective_ref"] and o.get("affect_ref") is None]
                if len(rows)==1:
                    self.routes["retrospective_rehearsal_selected"]+=1
                    return {"task":task,"action":"WAIT","private_rehearsal_id":rows[0]["rehearsal_id"],
                            "private_rehearsal_content":retro["meaning"]}
                self.routes["retrospective_rehearsal_not_currently_eligible"]+=1
            nondeclarative=policy.get("nondeclarative_representation")
            if nondeclarative is not None and retro is None:
                chosen=select_nondeclarative_representation(nondeclarative,packet)
                if chosen is not None:
                    self.routes["nondeclarative_representation_selected"]+=1
                    return chosen
                self.routes["nondeclarative_representation_absent_or_ambiguous"]+=1
            comparison=policy.get("private_comparison")
            if comparison is not None and retro is None:
                chosen=private_comparison_selection(comparison,packet)
                if chosen is not None:
                    self.routes["private_comparison_selected"]+=1
                    return chosen
                self.routes["private_comparison_absent_or_ambiguous"]+=1
            r=policy.get("private_rehearsal")
            if r and packet.get("requesting_actor") is None:
                rows=[q for q in packet.get("private_rehearsal_options",[])
                      if (q.get("affect_ref") is not None)==(r["affect"]=="REQUIRED")
                      and all(q.get(k)==r[k] for k in ("memory_event_ref","memory_ref","affect_ref") if k in r)]
                if len(rows)==1:
                    self.routes["private_rehearsal_selected"]+=1
                    return {"task":task,"action":"WAIT","private_rehearsal_id":rows[0]["rehearsal_id"],
                            "private_rehearsal_content":r["meaning"]}
                self.routes["private_rehearsal_absent_or_ambiguous"]+=1
            for rule in policy.get("actions",[]):
                action=rule["action"]
                if (action=="MOVE" and rule.get("pool","practical_options")=="practical_options"
                        and rule.get("option_match",{}).get("grounds_status") in HISTORICAL_DESTINATION_GROUNDS):
                    # An unbound explicit source is not permission to replace
                    # it with an implicitly chosen different history.
                    historical_destination_unmet=True
                if (action=="INSPECT" and rule.get("pool","practical_options")=="practical_options"
                        and rule.get("option_match",{}).get("grounds_status")==PROCUREMENT_INQUIRY_GROUND):
                    procurement_inquiry_unmet=True
                if "received_course_match" in rule:
                    rows=current_received_course_options(packet,actor,action,rule["received_course_match"])
                    self.routes["checkpoint_received_course_"+("matched" if len(rows)==1 else "unmet")]+=1
                    if len(rows)==1:return {"task":task,"practical_option_id":rows[0]["option_id"]}
                    continue
                if "care_orientation_match" in rule:
                    rows=current_care_orientations(packet,actor,action,rule["care_orientation_match"])
                    self.routes["checkpoint_care_orientation_"+("matched" if len(rows)==1 else "unmet")]+=1
                    if len(rows)==1:return {"task":task,"practical_option_id":rows[0]["option_id"]}
                    continue
                if "posted_occasion_match" in rule:
                    if action=="SING":singing_memory_unmet=True
                    rows=current_posted_occasion_options(packet,actor,action,rule["posted_occasion_match"])
                    self.routes["checkpoint_posted_occasion_"+("matched" if len(rows)==1 else "unmet")]+=1
                    if len(rows)==1:return {"task":task,"practical_option_id":rows[0]["option_id"]}
                    continue
                if "open_correspondence_match" in rule:
                    rows=current_open_correspondence_trials(packet,actor,action,rule["open_correspondence_match"])
                    self.routes["checkpoint_open_correspondence_"+("matched" if len(rows)==1 else "unmet")]+=1
                    if len(rows)==1:return {"task":task,"possible_end_trial_id":rows[0]["trial_id"]}
                    continue
                if "material_concern_match" in rule:
                    rows=current_material_concerns(packet,actor,action,rule["material_concern_match"])
                    self.routes["checkpoint_material_concern_"+("matched" if len(rows)==1 else "unmet")]+=1
                    if len(rows)==1:
                        option,investment=rows[0]
                        return {"task":task,"practical_option_id":option,"material_exercise_investment_ref":investment}
                    continue
                if "relational_coenactment_match" in rule:
                    rows=current_relational_coenactments(packet,actor,action,rule["relational_coenactment_match"])
                    self.routes["checkpoint_relational_coenactment_"+("matched" if len(rows)==1 else "unmet")]+=1
                    if len(rows)==1:
                        q=rows[0]
                        return {"task":task,"action":action,"relational_coenactment_ref":q["id"],"practical_option_id":q["option_ref"]}
                    continue
                if "recruited_form_ref" in rule:
                    forms=packet.get("situated",{}).get("recruited",[])
                    matches=[f for f in forms if type(f) is dict
                             and f.get("id")==rule["recruited_form_ref"]
                             and f.get("actor",actor)==actor] if type(forms) is list else []
                    # Qualification belongs to the actual current situated
                    # owner. Inventory membership, old receipt or an analyst
                    # read alone cannot satisfy the recruitment condition.
                    if packet.get("requesting_actor") is not None or len(matches)!=1:
                        self.routes["checkpoint_recruited_form_guard_unmet"]+=1
                        continue
                    self.routes["checkpoint_recruited_form_guard_met"]+=1
                if "current_match" in rule and not relational_current_selector(rule["current_match"]):
                    if not any(subset(c,rule["current_match"]) for c in packet.get("situated",{}).get("currents",[])):
                        self.routes["checkpoint_current_guard_unmet"]+=1
                        continue
                if action=="SELECT_HIGHEST_CURRENT_PROJECT_COURSE":
                    courses=[(c["priority"],o["action"],c["project_id"])
                             for o in packet.get("options",[]) if o["action"] in rule["project_course_actions"]
                             for c in o.get("project_courses",[])
                             if type(c.get("priority")) in (int,float) and c.get("project_id")]
                    best=[x for x in courses if x[0]==max(v[0] for v in courses)] if courses else []
                    if len(best)==1:
                        self.routes["checkpoint_current_project_rank"]+=1
                        return {"task":task,"action":best[0][1],"project_id":best[0][2]}
                    self.routes["checkpoint_project_rank_tie_or_absent"]+=1
                    continue
                if not any(o.get("action")==action for o in packet.get("options",[])):
                    continue
                if "option_match" in rule:
                    pool=rule.get("pool","practical_options")
                    if pool in ATTENTION_POLICY_POOLS:
                        if packet.get("requesting_actor") is not None:continue
                        native,_=ATTENTION_POLICY_POOLS[pool]
                        issued=packet.get(pool,[])
                        rows=[o for o in issued if type(o) is dict and o.get("actor")==actor
                              and o.get("operation")=="ORIENT" and subset(o,rule["option_match"])]
                        if len(rows)!=1 or not text(rows[0].get("attention_id"),512) or sum(
                                type(o) is dict and o.get("attention_id")==rows[0]["attention_id"] for o in issued)!=1:
                            self.routes["attention_not_unique_or_absent"]+=1
                            continue
                        self.routes["checkpoint_attention_selected"]+=1
                        return {"task":task,"action":"ORIENT",native:rows[0]["attention_id"]}
                    rows=[o for o in packet.get(pool,[])
                          if o.get("operation")==action and subset(o,rule["option_match"])]
                    if action=="INSPECT" and pool=="practical_options":
                        procurement=[q for q in rows if q.get("grounds_status")==PROCUREMENT_INQUIRY_GROUND]
                        if procurement:
                            valid={q["option_id"] for q in current_procurement_inquiry_options(packet,actor,procurement)}
                            rows=[q for q in rows if q.get("grounds_status")!=PROCUREMENT_INQUIRY_GROUND or q.get("option_id") in valid]
                    if action=="MOVE" and pool=="practical_options":
                        historic=[q for q in rows if q.get("grounds_status") in HISTORICAL_DESTINATION_GROUNDS]
                        if historic:
                            qualified={q["option_id"] for q in current_historical_destination_options(packet,actor,historic)}
                            rows=[q for q in rows if q.get("grounds_status") not in HISTORICAL_DESTINATION_GROUNDS
                                  or q.get("option_id") in qualified]
                    if pool=="possible_end_trials":
                        rows=[q for q in rows if "ordinary_course_basis_ref" not in q
                              or current_ordinary_course_trials(packet,actor,[q])==[q]]
                        if rule.get("ordinary_course_trial") is True:
                            rows=current_ordinary_course_trials(packet,actor,rows)
                            self.routes["checkpoint_ordinary_course_trial_"+("matched" if len(rows)==1 else "unmet")]+=1
                    matches=relational_current_selectors(rule)
                    if matches:
                        for m in matches:check_relational_current(rule,m)
                        rows=current_relational_courses(packet,actor,rows,matches)
                        self.routes["checkpoint_relational_current_"+("matched" if len(rows)==1 else "unmet")]+=1
                    if action in TITLE_OPERATIONS:
                        rows=current_title_options(packet,rule,actor,rows)
                        self.routes["checkpoint_title_option_"+("matched" if len(rows)==1 else "unmet")]+=1
                    if {"selected_self_meal_source","selected_feeding_source"}&set(rule["option_match"]):
                        rows=current_food_source_options(packet,actor,rows)
                        self.routes["checkpoint_food_source_"+("matched" if len(rows)==1 else "unmet")]+=1
                    if "practice_ref" in rule["option_match"]:
                        rows=current_particular_care_options(packet,actor,rows)
                        self.routes["checkpoint_particular_care_"+("matched" if len(rows)==1 else "unmet")]+=1
                    if action=="USE_BODILY_SUPPORT":
                        rows=current_bodily_support_options(packet,actor,rows)
                        self.routes["checkpoint_bodily_support_"+("matched" if len(rows)==1 else "unmet")]+=1
                    if rule["option_match"].get("grounds_status")==COURSE_DESK_GROUNDS:
                        rows=current_course_statement_options(packet,actor,rows)
                        self.routes["checkpoint_course_desk_"+("matched" if len(rows)==1 else "unmet")]+=1
                    if "received_care_offer" in rule:
                        rows=current_received_care_offer(packet,rule,actor,rows)
                        self.routes["checkpoint_received_care_offer_"+("matched" if len(rows)==1 else "unmet")]+=1
                    if "course_affect_matches" in rule:
                        rows=current_course_affects(packet,actor,rows,rule["course_affect_matches"])
                        self.routes["checkpoint_course_affects_"+("matched" if len(rows)==1 else "unmet")]+=1
                    if "exclude_affect" in rule:
                        rows=[o for o in rows if not any(subset(a,rule["exclude_affect"])
                            for a in o.get("course_affective_organizations",[]))]
                    if rule.get("rank_by")=="LATEST_PERSONALLY_SENSED_REGULATION":
                        # A declared conditional selection, not a universal
                        # psychological preference law. Actual personal relief
                        # is the only eligible rank; ties leave it unresolved.
                        ranked=[]
                        for o in rows:
                            clocks=[x["event_clock"] for x in o.get("personally_sensed_support_history",[])
                                    if x.get("bodily_regulation_sensed") is True and
                                    type(x.get("event_clock")) is int]
                            if clocks:ranked.append((max(clocks),o))
                        rows=([o for clock,o in ranked if clock==max(v for v,_ in ranked)]
                              if ranked else [])
                    if "material_cultural_pair_match" in rule:
                        # Same exact selection compiler as indexed live use.
                        # Absence is unmet, never an attributed ordinary action.
                        from um_sorok_organism.inference_handoffs import current_material_cultural_selection
                        chosen=current_material_cultural_selection(packet,rows,rule["material_cultural_pair_match"])
                        if chosen is None:
                            self.routes["checkpoint_material_cultural_pair_unmet"]+=1
                            continue
                        self.routes["checkpoint_material_cultural_pair_selected"]+=1
                        return chosen
                    if len(rows)!=1:
                        self.routes["option_not_unique_or_absent"]+=1
                        continue
                    out=({"task":task,"possible_end_trial_id":rows[0]["trial_id"]}
                         if pool=="possible_end_trials" else {"task":task,"practical_option_id":rows[0]["option_id"]})
                else:
                    out={"task":task,"action":action}
                    if "project_id" in rule:
                        pid=rule["project_id"]
                        if pid is not None and not any(
                            any(c.get("project_id")==pid for c in o.get("project_courses",[]))
                            for o in packet.get("options",[]) if o.get("action")==action):
                            self.routes["project_not_currently_offered"]+=1
                            continue
                        if pid is not None:out["project_id"]=pid
                if "speech_intent" in rule and packet.get("requesting_actor") is None:
                    out["speech_intent"]=rule["speech_intent"]
                self.routes["checkpoint_actor_selection"]+=1
                return out
        if task=="development":
            form=policy.get("formation",{"base":"LOCAL","rules":[]})
            candidates=(self.local.propose(task,packet)["candidates"] if form["base"]=="LOCAL" else [])
            if retro:
                rows=[c for c in packet.get("historically_possible_retrospective_orientation_revisions",[])
                      if c.get("retrospective_repair_revaluation_basis",{}).get("earlier_event_ref")
                         ==retro["objective_ref"]]
                if len(rows)==1:
                    c=detached(rows[0]);c["interpretive_hypothesis"]=retro["meaning"]
                    candidates.append(c)
                    self.routes["retrospective_revision_nominated"]+=1
                elif packet.get("actual_private_rehearsal_analyst_only"):
                    self.routes["retrospective_no_qualified_revision"]+=1
            for rule in form["rules"]:
                if "receipt_construct" in rule:
                    candidate=receipt_construct_candidate(rule,packet)
                    if candidate is not None:
                        candidates.append(candidate)
                        self.routes["receipt_"+rule["receipt_construct"].lower()]+=1
                    else:self.routes["receipt_construct_unmet"]+=1
                elif "private_construct" in rule:
                    kind=rule["private_construct"];v=rule["augment"];m=rule.get("match",{})
                    if kind in ("RECONSTITUTE_RELATION","RECONSTITUTE_NONDECLARATIVE"):
                        c=(private_reconstitution_candidate(packet,v,m) if kind=="RECONSTITUTE_RELATION"
                           else nondeclarative_reconstitution_candidate(packet,v,m))
                        if c is not None:
                            candidates.append(c);self.routes["private_reconstitution_nominated"]+=1
                        else:self.routes["private_reconstitution_unmet"]+=1
                        continue
                    experience=packet.get("experience",{});sel=experience.get("own_practical_selection") or {}
                    rec=packet.get("actual_private_rehearsal_analyst_only")
                    if kind=="NOTICE_END":
                        if (rec and rec.get("actor")==actor and set(v["means"])<=set(rec.get("possible_means",[]))
                                and subset({"private_affect_ref":rec.get("affect_ref")},m)):
                            candidates.append({"kind":"NOTICE_PRIVATE_POSSIBLE_END","rehearsal_ref":rec["id"],
                                "possible_object":v["possible_object"],"possible_means":v["means"]})
                            self.routes["private_end_nominated"]+=1
                    else:
                        # Derive only from retained actual ends and a later own
                        # performed course. Native admission rechecks all grounds.
                        rows=[e for e in packet.get("actor_possible_ends",[])
                              if e.get("genesis_family")=="ACTUAL_PRIVATE_REHEARSAL"
                              and e.get("status")=="POSSIBLE_NOT_ACQUIRED_MOTIVE"
                              and subset({**e,"possible_end_ref":e.get("id")},m)
                              and e.get("private_location")==experience.get("location")
                              and type(e.get("origin_clock")) is int and e["origin_clock"]<experience.get("clock",-1)
                              and set(v["means"])<=set(e.get("possible_means",[]))
                              and (e.get("private_ordinary_affect_memory") is None
                                   or v["means"]==[experience.get("own_action")])
                              and any(t.get("actor_experienced_status")=="PERFORMED"
                                  and t.get("private_rehearsal_ref")==e.get("private_rehearsal_ref")
                                  and t.get("operation")==experience.get("own_action")
                                  and t.get("event_ref")!=packet.get("evidence_path",{}).get("event")
                                  for t in e.get("trial_history",[]))]
                        if (len(rows)==1 and experience.get("status")=="PERFORMED"
                                and experience.get("perceived_cues") and sel.get("status")=="ACTOR_POLICY_PRACTICAL_ATTEMPT"
                                and sel.get("selected_project_refs")==[] and sel.get("possible_end_trial") is None):
                            candidates.append({"kind":"TAKE_UP_POSSIBLE_END","possible_end_ref":rows[0]["id"],
                                               "means":v["means"]})
                            self.routes["private_end_takeup_nominated"]+=1
                elif "candidate" in rule:
                    if subset(packet.get("experience",{}),rule.get("when",{})):
                        candidates.append(detached(rule["candidate"]))
                        self.routes["checkpoint_direct_candidate"]+=1
                else:
                    rows=[c for c in packet.get(rule["offer"],[]) if subset(c,rule.get("match",{}))]
                    if rule.get("resolver")=="EXISTING_PLURAL_CARE_SOURCE_RESOLUTION":
                        proposals=choose_one_grounded_plural_acquisition(rows)
                        candidates.extend(proposals)
                        self.routes["existing_plural_care_resolution"]+=len(proposals)
                        continue
                    if len(rows)!=1:
                        self.routes["nomination_not_unique_or_absent"]+=1
                        continue
                    q=detached(rows[0]);extra=rule.get("augment",{})
                    construct=rule.get("construct")
                    if construct=="ORDINARY_AFFECT_MEMORY":
                        # Never let a generic memory borrow a coincident affect.
                        # Only the exact fresh owner offer AND an earlier same
                        # dispatch affect nomination can supply this memory.
                        # Native development still checks actual admission,
                        # expressive capacity, source, actor and chronology.
                        prior=[c for c in candidates if c.get("kind")=="ACQUIRE_ACTIVITY_AFFECT"
                               and c.get("basis")==q]
                        if q.get("formation_source")!="OWN_ORDINARY_PROJECT_EXERCISE" or len(prior)!=1:
                            self.routes["ordinary_affect_memory_unqualified"]+=1
                            continue
                        c={"kind":"MEMORY","ordinary_affect_memory_basis":q,**detached(extra)}
                    elif construct in TYPED_FORMATION_OFFERS:
                        c=rich_candidate(construct,q,detached(extra),packet)
                        if c is None:
                            self.routes["typed_conditional_offer_unmet"]+=1
                            continue
                    elif construct=="LEXICAL_PROJECT_REVALUATION":
                        c={"kind":"REORGANIZE_PROJECT","project_id":q["project_id"],
                           "lexical_revaluation_basis":q["lexical_revaluation_basis"],**detached(extra)}
                    elif construct in ("CROSS_OBJECT_POSSIBLE_END","INDEPENDENT_DIRECTION_POSSIBLE_END"):
                        c={"kind":"NOTICE_POSSIBLE_END","perceived_cue_ref":q["source_cue_ref"],
                           "origin_material_object_ref":q["world_material_object_ref"],
                           "incidental_object_end_basis":q["incidental_object_end_basis"],**detached(extra)}
                    elif construct in ("INCIDENTAL_END_TAKEUP","INDEPENDENT_DIRECTION_TAKEUP"):
                        if ("historical_direction_basis_ref" in q)!=(construct=="INDEPENDENT_DIRECTION_TAKEUP"):
                            self.routes["typed_conditional_offer_unmet"]+=1
                            continue
                        c={"kind":"TAKE_UP_POSSIBLE_END","possible_end_ref":q["possible_end_ref"],
                           "later_perceived_cue_ref":q["later_perceived_cue_ref"],
                           "incidental_takeup_basis":q,**detached(extra)}
                    elif rule["offer"] in MEMORY_ACCESS_OFFERS:
                        c=exact_memory_access_candidate(rule["offer"],q,packet)
                        if c is None:
                            self.routes["memory_access_offer_unmet"]+=1
                            continue
                        self.routes["memory_access_"+("decrease" if c["kind"]=="ACCESS_DECREASE" else "restore")+"_nominated"]+=1
                    else:c=q
                    if construct:
                        candidates.append(c);self.routes["typed_"+construct.lower()]+=1;continue
                    if set(extra)&set(c):
                        self.routes["nomination_augmentation_conflict"]+=1
                        continue
                    c.update(detached(extra));candidates.append(c)
                    self.routes["checkpoint_exact_offer_nomination"]+=1
            # De-duplicate identical local/model proposals without reordering.
            unique=[];seen=set()
            for c in candidates:
                key=canonical(c)
                if key not in seen:unique.append(c);seen.add(key)
            self.routes["development_"+form["base"].lower()]+=1
            return {"task":task,"candidates":unique}
        if task=="expression":
            expr=policy.get("expression",{})
            if packet.get("expression_phase")=="LEXICAL_REALIZATION_BEFORE_EXPERIENCE":
                if "speech" in expr:
                    self.routes["checkpoint_lexical"]+=1
                    return {"task":task,"speech":expr["speech"]}
                # No fake spoken words: let the owner reject the unavailable
                # local lexical response, not invent a narrative occurrence.
            elif "surface" in expr:
                self.routes["checkpoint_surface"]+=1
                return {"task":task,"surface":expr["surface"]}
        if task=="actor_attempt" and (historical_destination_unmet or procurement_inquiry_unmet or singing_memory_unmet):
            # Keep fallback for unrelated issued actions. This is a local
            # policy view, not a change to the actor's native possibilities.
            # A later explicit rule could already have chosen another source.
            fallback=historical_destination_fallback_view(packet,destinations=historical_destination_unmet,
                                                         procurement=procurement_inquiry_unmet,singing_memory=singing_memory_unmet)
            if fallback is not packet:
                if historical_destination_unmet:self.routes["checkpoint_historical_destination_fallback_restricted"]+=1
                if procurement_inquiry_unmet:self.routes["checkpoint_procurement_inquiry_fallback_restricted"]+=1
                if singing_memory_unmet:self.routes["checkpoint_singing_memory_fallback_restricted"]+=1
                require(bool(fallback["options"]),"GEN_HISTORICAL_DESTINATION_UNBOUND" if historical_destination_unmet
                        else "GEN_PROCUREMENT_INQUIRY_UNBOUND" if procurement_inquiry_unmet else "GEN_SINGING_MEMORY_UNBOUND")
                self.routes["existing_local_"+task]+=1
                return self.local.propose(task,fallback)
        self.routes["existing_local_"+task]+=1
        return self.local.propose(task,packet)

def separate_dynamic_election_sources(world,actors,days,active,explicit_refs,electors):
    """Keep the existing continuity cut, but do not spend the same acquired
    source as both its dynamically included routine and an elected course.
    Native election remains the authority for the actual offered choices.
    Explicit authored baseline is never silently removed.
    """
    from um_sorok_organism.release_course_election import (
        release_course_options,company_course_options,ordinary_own_course_options)
    domain=set()
    for aid in electors:
        for reader in (release_course_options,company_course_options,ordinary_own_course_options):
            domain.update((aid,q["source_ref"]) for q in reader(world,actors[aid],days))
    return [p for p in active if p["source_ref"] in explicit_refs
            or (p["actor"],p["source_ref"]) not in domain]


def project_actual_course_period(world,receipt,event):
    """Analyst-only, compact projection of native election and settlement.
    No retrospective actor receipt, psychological interpretation or new writer.
    The existing native material-delivery reader distinguishes time allocated
    from the actual delivery of food, wages and purchases.
    """
    from um_sorok_organism.prospective_course_selection import settle_policy_elections
    from um_sorok_organism.prospective_course_statement import own_material_delivery
    period=receipt["period"];elections=receipt["prospective_course_policy_elections"]
    settled=receipt["prospective_course_material_settlements"]
    payload=event["envelope"]["payload"]
    require(event["kind"]=="COMPRESSED_ORDINARY_LIFE" and event["id"]==receipt["receipt"]
            and event["clock"]==period["end"] and payload["period"]==period
            and payload["prospective_course_policy_elections"]==elections
            and payload["prospective_course_material_settlements"]==settled,
            "GEN_COURSE_PERIOD_RECEIPT_DIVERGENCE")
    require(settle_policy_elections(world,period,elections)==settled,
            "GEN_COURSE_PERIOD_SETTLEMENT_DIVERGENCE")
    by_actor={}
    for e,q in zip(elections,settled):
        aid=e["actor"]
        require(aid==q["actor"] and aid not in by_actor
                and q["policy_election_ref"]==e["id"],"GEN_COURSE_PERIOD_ACTOR_DIVERGENCE")
        offers={row["option"]["option_id"]:row["option"] for row in e["issued_options"]}
        rows=[]
        for outcome in q["outcomes"]:
            option=offers[outcome["option_id"]]
            row={k:outcome[k] for k in ("option_id","source_ref","operation","scope","status",
                  "effective_modeled_hours","withheld_family","release_time_use_ref",
                  "supported_practice_ref","supported_practice_hours") if k in outcome}
            row.update(project_ref=option["project_ref"],location=option["location"])
            if outcome["status"]=="ELECTED_AND_ALLOCATED":
                delivery=own_material_delivery(world,period,aid,outcome,option,ordinary=True)
                if delivery is not None:row["actual_own_material_delivery"]=delivery
            rows.append(row)
        by_actor[aid]={"election_ref":e["id"],"settlement_ref":q["id"],
                       "no_issued_courses":q["no_issued_courses"],"outcomes":rows}
    return detached({"native_receipt":event["id"],"chain_hash":event["chain_hash"],
        "period_ref":period["id"],"allocation_ref":period["qualified_material_time_allocation_ref"],
        "start":period["start"],"end":period["end"],"by_actor":by_actor,
        "analyst_only_not_experienced_occurrence":True})


def checkpoint_course_afterlives(history):
    """Derived from the exact preceding P2 journal, never actor-accessible."""
    require(digest(history["records"])==history["history_hash"],"GEN_COURSE_HISTORY_DIVERGENCE")
    events=[]
    for record in history["records"]:
        rows=record["objective"].get("interval_course_results_analyst_only",[])
        if not rows:continue
        require(all(q["chain_hash"] in record["readset"] for q in rows),
                "GEN_COURSE_HISTORY_UNBOUND")
        events.append({"event_id":record["event_id"],"periods":rows})
    if not events:return None
    return detached({"batch_id":history["batch_id"],"history_hash":history["history_hash"],
        "events":events,"not_actor_access_or_observed_daily_occurrences":True})


class ModernDevelopmentOwner:
    """Adapter to the existing modern runtime, not an independent state writer.

    The extra SQLite table is operation-id receipt custody, as in P2Owner.
    Pending/ambiguous operations are never blindly replayed. The native owner
    DB remains the only world/psyche writer. A failure after a compressed
    interval may have committed that interval; the operation is held.
    """
    grade=GRADE
    def __init__(self,runtime,actor,receipt_path,*,sourcefree_attested=False,period_catalog=None,
                 family_sources=(),qualified_interval_cuts=False,continuity_link=None,selective_memory_context=False):
        require(sourcefree_attested is True,"GEN_SOURCEFREE_ATTESTATION_REQUIRED")
        self.rt=runtime;self.actor=actor
        self.rt.ledger.actor(actor)
        genesis=self.rt.ledger.events(limit=1)
        require(len(genesis)==1 and genesis[0]["kind"]=="INITIALIZATION","GEN_NO_GENESIS")
        self.root=genesis[0]["chain_hash"];self.branch="modern:"+runtime.world_id
        self.source_ref="SOURCEFREE_MODERN_ROOT:"+self.root
        self.period_catalog=detached(period_catalog or {})
        self.qualified_interval_cuts=qualified_interval_cuts
        require(type(selective_memory_context) is bool,"GEN_MEMORY_PROFILE")
        self.selective_memory_context=selective_memory_context
        self.continuity_link=detached(continuity_link)
        if self.continuity_link:
            require(self.continuity_link["root"]==self.root,"GEN_CONTINUITY_ROOT")
            require(self.continuity_link["actor"]==actor,"GEN_CONTINUITY_ACTOR")
            validate_actual_live_link(runtime,self.continuity_link)
        self.family_sources=tuple(sorted(set(family_sources)))
        for sid in self.family_sources:
            row=self.rt.ledger.source(sid)
            require(row and row["category"]==FAMILY_SOURCE,"GEN_FAMILY_SOURCE_UNSEALED")
            require(all(x["prior_shared_effects"]=="RETAIN_EXISTING_ACTUAL_HISTORY"
                        for x in row["content"]["candidates"]),"GEN_FAMILY_REGENERATION_NOT_AUTHORIZED")
        self.path=Path(receipt_path)
        self.db=sqlite3.connect(self.path)
        self.db.execute("CREATE TABLE IF NOT EXISTS binding (id INTEGER PRIMARY KEY,value TEXT)")
        self.db.execute("CREATE TABLE IF NOT EXISTS operations "
                        "(id TEXT PRIMARY KEY, proposal TEXT NOT NULL, before_state TEXT NOT NULL, result TEXT)")
        self.db.execute("CREATE TABLE IF NOT EXISTS checkpoint_attempts (id INTEGER PRIMARY KEY, receipt TEXT NOT NULL)")
        binding=canonical({"root":self.root,"branch":self.branch,"actor":actor,
                           "catalog":self.period_catalog,"family_sources":self.family_sources,"qualified_interval_cuts":self.qualified_interval_cuts,
                           "continuity_link":self.continuity_link,"grade":GRADE,
                           **({"selective_memory_context":True} if self.selective_memory_context else {})})
        row=self.db.execute("SELECT value FROM binding WHERE id=1").fetchone()
        if row is None:self.db.execute("INSERT INTO binding VALUES (1,?)",(binding,))
        else:require(row[0]==binding,"GEN_RECEIPT_BINDING")
        self.db.commit()

    def record_checkpoint_start(self,receipt):
        cur=self.db.execute("INSERT INTO checkpoint_attempts(receipt) VALUES (?)",(canonical(receipt),))
        self.db.commit()
        return cur.lastrowid

    def record_checkpoint_update(self,attempt_id,**fields):
        row=self.db.execute("SELECT receipt FROM checkpoint_attempts WHERE id=?",(attempt_id,)).fetchone()
        require(row is not None,"GEN_CHECKPOINT_RECEIPT_MISSING")
        rec=json.loads(row[0]);rec.update(detached(fields))
        self.db.execute("UPDATE checkpoint_attempts SET receipt=? WHERE id=?",(canonical(rec),attempt_id))
        self.db.commit()

    def checkpoint_receipts(self):
        return [{"id":i,**json.loads(r)} for i,r in self.db.execute(
            "SELECT id,receipt FROM checkpoint_attempts ORDER BY id")]

    def snapshot(self):
        # Native verification binds current actors, world and entire ancestry.
        verified=self.rt.verify()
        require(verified.get("valid") is True,"GEN_NATIVE_CHAIN_INVALID")
        _,w=self.rt.ledger.world(self.rt.world_id)
        return StateIdentity(self.root,self.actor,self.branch,w["clock"],verified["last_hash"])

    def resolve_analytic_reads(self,reads,*,now=None,people=None,world=None):
        require(isinstance(reads,list) and len(reads)<=MAX_ANALYTIC_READS,"GEN_ANALYTIC_READ_LIMIT")
        out=[];seen=set();people=self.rt.ledger.actors() if people is None else people;events=None
        domain_digests={}
        now=now or self.snapshot()
        for read in reads:
            require(isinstance(read,dict) and read.get("actor") in people,"GEN_ANALYTIC_READ_ACTOR")
            aid=read["actor"];kind=read.get("kind")
            if kind in ("ACTOR_DOMAIN","ACTOR_DOMAIN_PAGE","ACTOR_ROW","ACTOR_DOMAIN_SELECT"):
                extra={"ACTOR_DOMAIN":(),"ACTOR_DOMAIN_PAGE":("offset","limit"),"ACTOR_ROW":("row_ref",),
                       "ACTOR_DOMAIN_SELECT":("equals","contains","offset","limit")}[kind]
                require(exact_keys(read,("kind","actor","domain",*extra)) and read["domain"] in ANALYTIC_DOMAINS,
                        "GEN_ANALYTIC_READ_DOMAIN")
                require(read["domain"] in people[aid],"GEN_ANALYTIC_READ_DOMAIN_ABSENT")
                value=people[aid][read["domain"]]
                key=(aid,read["domain"])
                if key not in domain_digests:domain_digests[key]=digest(value)
                identity={"current_state":now.state_hash,"domain":read["domain"],
                          "domain_digest":domain_digests[key]}
                if kind=="ACTOR_DOMAIN_SELECT":
                    value=exact_selected_domain_rows(value,read["domain"],read["equals"],read["contains"],read["offset"],read["limit"])
                elif kind!="ACTOR_DOMAIN":
                    rows=exact_domain_rows(value)
                    if kind=="ACTOR_DOMAIN_PAGE":
                        offset,limit=read["offset"],read["limit"]
                        require(type(offset) is int and 0<=offset<=len(rows) and
                                type(limit) is int and 1<=limit<=MAX_DOMAIN_PAGE,"GEN_ROW_PAGE_BOUNDS")
                        counts=Counter(k for k,_ in rows)
                        value={"count":len(rows),"offset":offset,"limit":limit,
                               "next_offset":offset+limit if offset+limit<len(rows) else None,
                               "rows":[analytic_row_metadata(k,v,counts[k]==1)
                                       for k,v in rows[offset:offset+limit]]}
                    else:
                        require(text(read["row_ref"],1024),"GEN_ROW_REF")
                        matches=[v for k,v in rows if k==read["row_ref"]]
                        require(len(matches)==1,"GEN_ROW_ABSENT_OR_AMBIGUOUS")
                        identity["row_ref"]=read["row_ref"]
                        value=matches[0]
            elif kind in ("ACTOR_LIVED_COURSE","ACTOR_CULTURAL_CONTACTS"):
                require(exact_keys(read,("kind","actor","start_clock","end_clock","maximum_segments"))
                        and type(read["start_clock"]) is int and type(read["end_clock"]) is int
                        and 0<=read["start_clock"]<read["end_clock"]<=now.clock
                        and type(read["maximum_segments"]) is int and 1<=read["maximum_segments"]<=256,
                        "GEN_LIVED_COURSE_READ_BOUNDS")
                try:
                    if kind=="ACTOR_LIVED_COURSE":
                        from um_sorok_organism.ordinary_life import read_actor_lived_course as reader
                    else:
                        from um_sorok_organism.ordinary_occasions import read_personally_received_cultural_contacts as reader
                except ImportError as e:raise RecursionRefusal("GEN_NATIVE_LIVED_COURSE_UNAVAILABLE") from e
                try:
                    value=reader(self.rt.ledger,aid,read["start_clock"],read["end_clock"],
                                 world_id=self.rt.world_id,maximum_segments=read["maximum_segments"])
                except ValueError as e:raise RecursionRefusal("GEN_NATIVE_LIVED_COURSE_READ:"+str(e)) from e
                require(value.get("ledger_cut")==now.state_hash and value.get("actor")==aid
                        and value.get("start_clock")==read["start_clock"] and value.get("end_clock")==read["end_clock"],
                        "GEN_LIVED_COURSE_READ_DIVERGENCE")
                identity={"current_state":now.state_hash,"native_ledger_cut":value["ledger_cut"],
                          "reader":kind,"world_id":self.rt.world_id,
                          "maximum_segments":read["maximum_segments"]}
            elif kind=="ACTOR_COURSE_HISTORY":
                require(exact_keys(read,("kind","actor","source_ref","as_of_clock"))
                        and text(read["source_ref"],512) and type(read["as_of_clock"]) is int
                        and 0<=read["as_of_clock"]<=now.clock,"GEN_COURSE_ANALYTIC_READ")
                require(supports_course_election(self.rt),"GEN_NATIVE_COURSE_ELECTION_UNAVAILABLE")
                if world is None:_,world=self.rt.ledger.world(self.rt.world_id)
                require(world["clock"]==now.clock,"GEN_READ_STATE_MOVED")
                actor=people[aid];ref=read["source_ref"];cut=read["as_of_clock"]
                project,row,src=qualified_course_source(actor,world,ref)
                from um_sorok_organism.prospective_course_statement import received_course_history
                rows=received_course_history(world,actor,src["location"],ref,at=cut)
                for domain in ("projects","evidence_paths","participation_history"):
                    key=(aid,domain)
                    if key not in domain_digests:domain_digests[key]=digest(actor[domain])
                identity={"current_state":now.state_hash,"domain":"projects",
                          "domain_digest":domain_digests[(aid,"projects")],
                          "source_ref":ref,"source_row_digest":digest(row),"native_registry_digest":digest(src),
                          "evidence_paths_digest":domain_digests[(aid,"evidence_paths")],
                          "participation_history_digest":domain_digests[(aid,"participation_history")]}
                value={"source_ref":ref,"project_ref":project["id"],"location":src["location"],
                       "as_of_clock":cut,"lookback_ticks":30,"max_rows":8,"rows":rows,
                       "bounded_native_received_history_not_current_access_or_complete_history":True}
            elif kind=="ACTUAL_EXPERIENCE":
                require(exact_keys(read,("kind","actor","objective_ref")) and text(read["objective_ref"]),
                        "GEN_ANALYTIC_READ_SOURCE")
                if events is None:events=self.rt.ledger.events()
                matches=[e for e in events if e["envelope"].get("payload",{}).get("objective_ref")==read["objective_ref"]
                         and aid in e["envelope"].get("payload",{}).get("private_actor_experience_receipts",{})]
                require(len(matches)==1,"GEN_ANALYTIC_READ_UNRECEIVED_OR_AMBIGUOUS")
                e=matches[0];value=e["envelope"]["payload"]["private_actor_experience_receipts"][aid]
                identity={"native_receipt":e["id"],"chain_hash":e["chain_hash"]}
            else:raise RecursionRefusal("GEN_ANALYTIC_READ_KIND")
            key=canonical(read);require(key not in seen,"GEN_ANALYTIC_READ_DUPLICATE");seen.add(key)
            out.append({"request":detached(read),"source":identity,"value":detached(value),
                        "value_digest":digest(value),"analyst_only_not_actor_self_knowledge":True})
        require(len(canonical(out).encode("utf-8"))<=MAX_ANALYTIC_BYTES,
                "GEN_ANALYTIC_EXPANSION_BUDGET_HOLD")
        require(latest_native_event(self.rt)["chain_hash"]==now.state_hash,"GEN_READ_STATE_MOVED")
        return out

    def context(self,analytic_reads=None):
        """Analyst-only, actor-separated working set; not a first-person account.
        Prior actual experience comes separately from inherited RecursionCycle.
        """
        now=self.snapshot()
        result={};people=self.rt.ledger.actors()
        _,world=self.rt.ledger.world(self.rt.world_id)
        require(world["clock"]==now.clock,"GEN_READ_STATE_MOVED")
        # Same three native operations as ConstitutiveRuntime.situated;
        # each actor still gets its own perception and composition. Reuse
        # only this verified-cut world and its already read actor rows.
        # Nothing is retained across the checkpoint or a native transition.
        from um_sorok_organism.constitution import materialize,actor_access,compose
        for aid,a in people.items():
            situated=asdict(compose(materialize(a,world),actor_access(a,world)))
            memories=[m for m in a.get("memories",[]) if m.get("status")=="ACTOR_ACCESSIBLE"]
            working=memories
            if self.selective_memory_context and len(memories)>RECENT_ACCESSIBLE_MEMORY:
                # Keep recent accessible memory and all whose exact identity
                # or origin appears in the current actual tip; other accessible
                # rows remain canonically conserved and explicitly retrievable.
                tip=canonical(situated)
                def relevant(m):
                    refs=[m.get("id"),*(m.get("origin",[]) if isinstance(m.get("origin"),list) else [])]
                    return any(isinstance(ref,str) and len(ref)>0 and canonical(ref) in tip for ref in refs)
                working=[m for i,m in enumerate(memories)
                         if i>=len(memories)-RECENT_ACCESSIBLE_MEMORY or relevant(m)]
            result[aid]={"role":a["role"],"age_days":a["age_days"],"body":a["body"],
                         "location":a["location"],"projects":a.get("projects",[]),
                         "accessible_memories":working,
                         **({"accessible_memory_projection":{"profile":"RECENT_AND_CURRENT_TIP_REFERENCED",
                              "full_accessible_count":len(memories),"included_count":len(working),
                              "full_accessible_digest":digest(memories),
                              "exact_dormant_access_via_domain_page_and_row":True,
                              "not_a_change_of_actor_accessibility":True}} if self.selective_memory_context else {}),
                         "analyst_only_historical_orientations":a.get("historical_orientations",[]),
                         "current_situated":situated,
                         "exact_analytic_domain_index":{k:analytic_domain_metadata(a[k])
                             for k in ANALYTIC_DOMAINS if k in a},
                         "possible_ends":a.get("possible_ends",[]),
                         "recent_lived_source_refs":[{"objective_ref":x["event"],"experience_ref":x.get("experience_ref")}
                             for x in a.get("evidence_paths",[])[-12:] if x.get("event")]}
        # Genealogy source is an analyst-only conditional premise. Do not
        # expose counterpart private source packets to an actor policy.
        family={}
        for sid in self.family_sources:
            source=self.rt.ledger.source(sid)["content"]
            family[sid]={"mother":source["mother"],"paths":[
                {k:x[k] for k in ("id","source_ref","intersection_clock","intersection_site",
                                  "conception_clock","birth_clock","counterpart_id","child_id")}
                for x in source["candidates"]]}
        return detached({"grade":GRADE,"source_ref":self.source_ref,"clock":now.clock,
                         "conditional_family_sources_analyst_only":family,
                         "family_stage_analyst_only":world.get("family_genesis",{}).get("stage"),
                         "actor_contexts":result,"period_refs":sorted(self.period_catalog),
                         **({"native_course_election_max_span":30} if supports_course_election(self.rt) else {}),
                         "qualified_routine_windows":{key:[{
                            "source_ref":p["source_ref"],
                            "kind":p["kind"],"actor":p["actor"],
                            "from_clock":world["routine_source_registry"][p["source_ref"]]["from_clock"],
                            "through_clock":world["routine_source_registry"][p["source_ref"]]["through_clock"]}
                            for p in rows] for key,rows in self.period_catalog.items()},
                         **({"prior_generation_and_live_ancestry":self.continuity_link}
                            if self.continuity_link else {}),
                         "selected_exact_analytic_reads":self.resolve_analytic_reads(analytic_reads or [],now=now,people=people,world=world),
                         "actor_contexts_are_separate_analyst_only_not_actor_self_report":True})

    def validate_proposal(self,p):
        require(p.operation in ("CONTINUE_ACTOR_LIFE","REALIZE_FAMILY_BIRTH"),"GEN_OPERATION")
        require(p.source_refs==(self.source_ref,),"GEN_SOURCE")
        roster=set(self.rt.ledger.actors())
        require(len(p.participants)==1 and p.participants[0] in roster,"GEN_PRINCIPAL")
        require(type(p.event_time) is int and p.event_time>self.snapshot().clock,"GEN_CLOCK")
        c=p.circumstances
        require(exact_keys(c,("policies",),("retrospective_event_id","rehearsal","period_ref","family","next_analytic_reads")),
                "GEN_CIRCUMSTANCES")
        require(isinstance(c["policies"],dict) and set(c["policies"])<=roster,"GEN_POLICY_ACTOR")
        for policy in c["policies"].values():policy_check(policy)
        if p.interval is not None:
            require(exact_keys(p.interval,("mode","span")) and p.interval["mode"]=="ACTUAL" and
                    type(p.interval["span"]) is int and 1<=p.interval["span"]<=3650,"GEN_INTERVAL")
        electors=[aid for aid,policy in c["policies"].items() if "course_election" in policy]
        if electors:
            require(p.interval is not None and p.interval["span"]<=30,"GEN_COURSE_ELECTION_INTERVAL")
            require(supports_course_election(self.rt),"GEN_NATIVE_COURSE_ELECTION_UNAVAILABLE")
        if "period_ref" in c:
            require(p.interval is not None and c["period_ref"] in self.period_catalog,"GEN_PERIOD_REF")
        if "next_analytic_reads" in c:
            self.resolve_analytic_reads(c["next_analytic_reads"])
        family=c.get("family")
        if family is not None:
            require(exact_keys(family,("kind","source_seal_id"),("pathway_id",)) and
                    family["source_seal_id"] in self.family_sources and
                    family["kind"] in ("INTERSECTION","CONCEPTION","BIRTH"),"GEN_FAMILY_AUTHORITY")
            src=self.rt.ledger.source(family["source_seal_id"])["content"]
            if family["kind"]=="INTERSECTION":
                require("pathway_id" in family and (family["pathway_id"] is None or
                        any(x["id"]==family["pathway_id"] for x in src["candidates"])),
                        "GEN_FAMILY_PATHWAY_UNISSUED")
                require(p.participants==(src["mother"],),"GEN_MATERNAL_SELECTION_PRINCIPAL")
            else:
                require("pathway_id" not in family,"GEN_FAMILY_FORGED_SELECTION")
            clock_field={"INTERSECTION":"intersection_clock","CONCEPTION":"conception_clock",
                         "BIRTH":"birth_clock"}[family["kind"]]
            require(any(x[clock_field]==p.event_time for x in src["candidates"]),
                    "GEN_FAMILY_SOURCE_CLOCK")
        if p.operation=="REALIZE_FAMILY_BIRTH":
            require(family and family["kind"]=="BIRTH" and p.interval is not None and
                    not c["policies"] and "rehearsal" not in c and
                    p.participants==(self.rt.ledger.source(family["source_seal_id"])["content"]["mother"],),
                    "GEN_BIRTH_SURFACE")
        else:
            require(not family or family["kind"]!="BIRTH","GEN_BIRTH_WRONG_OPERATION")
        if "rehearsal" in c:
            r=c["rehearsal"]
            require(exact_keys(r,("actor","objective_ref","meaning")) and
                    r["actor"]==p.participants[0] and text(r["meaning"]) and text(r["objective_ref"]),
                    "GEN_REHEARSAL_SCHEMA")
            # The reference must resolve an actual actor-local experience in
            # the native chain. The current private rehearsal owner rechecks
            # memory access and acquired means during realization.
            matches=[e for e in self.rt.ledger.events() if
                     e["envelope"].get("payload",{}).get("objective_ref")==r["objective_ref"] and
                     r["actor"] in e["envelope"].get("payload",{}).get("private_actor_experience_receipts",{})]
            require(len(matches)==1,"GEN_REHEARSAL_SOURCE_NOT_ACTUAL")
        require(("retrospective_event_id" in c)==("rehearsal" in c),"GEN_RETRO_BINDING")

    def family_transition(self, family):
        """Recheck native stage/clock/encounter; conditional nonoccurrence is real."""
        if family is None:return None
        sid=family["source_seal_id"];kind=family["kind"]
        source=self.rt.ledger.source(sid)["content"]
        _,world=self.rt.ledger.world(self.rt.world_id)
        current=world.get("family_genesis",{})
        if kind=="INTERSECTION":
            mother=self.rt.ledger.actor(source["mother"])[1]
            offers=situated_family_pathways(world,mother,source,self.rt.ledger.actors())
            if not offers:return {"kind":kind,"status":"NOT_REALIZED_NO_SITUATED_PATHWAY"}
            out=self.rt.select_family_intersection(sid)
            return {"kind":kind,"status":out.get("status","BOUND"),"native":out}
        if current.get("source_seal_id")!=sid:
            return {"kind":kind,"status":"NOT_REALIZED_NO_MATCHING_BOUND_PATH"}
        path=current["selected_pathway"]
        if kind=="CONCEPTION":
            if (current.get("stage")!="COUNTERPART_ADMITTED" or
                    world["clock"]!=path["conception_clock"] or
                    not all(world["positions"].get(a)==path["intersection_site"]
                            for a in (path["mother"],path["counterpart"])) or
                    not family_encounter_evidence(world,path)):
                return {"kind":kind,"status":"NOT_REALIZED_CONDITIONS_UNMET"}
            return {"kind":kind,"status":"CONDITIONAL_CONCEPTION_ADMITTED",
                    "native":self.rt.admit_family_conception()}
        if (current.get("stage")!="CONCEPTION_ADMITTED" or
                world["clock"]!=path["birth_clock"]):
            return {"kind":kind,"status":"NOT_REALIZED_CONDITIONS_UNMET"}
        return {"kind":kind,"status":"CHILD_BORN","native":self.rt.realize_family_birth()}

    def advance_interval(self,span,processes,*,birth_surface=False,principal=None,electing_actor_ids=None):
        """Reuse the joined owner's source windows and discontinuity reader.

        No independent calendar or invented event. Passive boundaries are
        reached in actual native periods. A due actor turn or unplanned birth
        is held rather than silently erased by a speculative time budget.
        A planned birth is settled by the existing family operation.
        """
        election_kw={} if electing_actor_ids is None else {"electing_actor_ids":electing_actor_ids}
        if election_kw:
            require(supports_course_election(self.rt) and 1<=span<=30,"GEN_NATIVE_COURSE_ELECTION_UNAVAILABLE")
        if not self.qualified_interval_cuts:
            out=self.rt.background(span,processes=processes,**election_kw)
            return [out],[latest_native_event(self.rt)]
        from um_sorok_organism.continuity_clock import (
            qualify_mixed_history_schedule,qualified_recurrent_interval,next_discontinuity,MAX_HORIZON)
        world=self.rt.ledger.world(self.rt.world_id)[1];target=world["clock"]+span
        require(not any(x.get("present") is True for x in world.get("neighbor_users",{}).values()),
                "GEN_PRESENT_VISITOR_REQUIRES_LIVE_OWNER")
        schedule=qualify_mixed_history_schedule(world,processes)
        explicit_refs={row["source_ref"] for _,_,row in schedule}
        receipts=[];events=[]
        while world["clock"]<target:
            clock=world["clock"]
            end,active=qualified_recurrent_interval(world,schedule,clock,min(target,clock+MAX_HORIZON))
            people=self.rt.ledger.actors()
            boundary=next_discontinuity(world,people,end-clock)
            if boundary:
                kind=boundary["kind"];at=boundary["at"]
                if kind=="CONDITIONAL_FAMILY_BIRTH":
                    require(birth_surface and at==target,"GEN_UNPLANNED_CONDITIONAL_BIRTH")
                if kind=="OBLIGATION_DUE":
                    require(at==target and not birth_surface and boundary["actor"]==principal,
                            "GEN_DUE_OCCASION_REQUIRES_EXPLICIT_SURFACE")
                end=at
            require(end>clock,"GEN_ZERO_INTERVAL")
            if election_kw:
                active=separate_dynamic_election_sources(world,people,end-clock,active,explicit_refs,electing_actor_ids)
            out=self.rt.background(end-clock,processes=active,**election_kw)
            evt=latest_native_event(self.rt)
            require(evt["id"]==out["receipt"] and evt["clock"]==end,"GEN_NATIVE_INTERVAL_RECEIPT")
            receipts.append(out);events.append(evt);world=self.rt.ledger.world(self.rt.world_id)[1]
        return receipts,events

    def realize(self,operation_id,p,expected):
        with self.path.with_suffix(self.path.suffix+".lock").open("a") as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            ph=digest(p.document());before=canonical(expected.document())
            row=self.db.execute("SELECT proposal,before_state,result FROM operations WHERE id=?",
                                (operation_id,)).fetchone()
            if row:
                require(row[:2]==(ph,before),"GEN_OPERATION_REUSE")
                require(row[2] is not None,"GEN_AMBIGUOUS_PRIOR_OPERATION_HOLD")
                d=json.loads(row[2]);d["before"]=StateIdentity(**d["before"])
                d["after"]=StateIdentity(**d["after"]);d["readset"]=tuple(d["readset"])
                result=RealizedEvent(**d)
                require(self.snapshot()==result.after,"GEN_REPLAY_STATE_MOVED")
                return result
            require(self.snapshot()==expected,"GEN_STALE_OWNER")
            self.validate_proposal(p)
            span=p.interval["span"] if p.interval else 0
            require(p.event_time==expected.clock+span+(p.operation=="CONTINUE_ACTOR_LIFE"),
                    "GEN_EVENT_CLOCK_NOT_SEQUENTIAL")
            if self.qualified_interval_cuts:
                # The interval cutter is not the authority for a detail beat:
                # span=0 bypasses it, and a span+one detail beat could land on
                # a pending birth after the last compressed cut. Check the
                # entire proposed event against actual current owner state
                # BEFORE any native write or pending operation receipt.
                world=self.rt.ledger.world(self.rt.world_id)[1]
                require(not any(v.get("present") is True for v in world.get("neighbor_users",{}).values()),
                        "GEN_PRESENT_VISITOR_REQUIRES_LIVE_OWNER")
                current=world.get("family_genesis",{})
                if current.get("stage")=="CONCEPTION_ADMITTED":
                    birth=current["selected_pathway"]["birth_clock"]
                    if p.operation=="REALIZE_FAMILY_BIRTH":
                        require(p.event_time==birth and
                                p.circumstances["family"]["source_seal_id"]==current["source_seal_id"],
                                "GEN_UNPLANNED_CONDITIONAL_BIRTH")
                    else:
                        require(p.event_time<birth,"GEN_UNPLANNED_CONDITIONAL_BIRTH")
                if not span:
                    from um_sorok_organism.continuity_clock import next_discontinuity
                    boundary=next_discontinuity(world,self.rt.ledger.actors(),1)
                    if (boundary and boundary["kind"]=="OBLIGATION_DUE"
                            and boundary["at"]==world["clock"]):
                        require(boundary["actor"]==p.participants[0],
                                "GEN_DUE_OCCASION_REQUIRES_EXPLICIT_SURFACE")
            self.db.execute("INSERT INTO operations VALUES (?,?,?,NULL)",(operation_id,ph,before))
            self.db.commit()
            interval=None;interval_events=[];course_results=[]
            c=p.circumstances
            policy=ConditionalPolicy(c["policies"],c.get("rehearsal"),c.get("family"))
            old=self.rt.semantic
            step_event=None;out=None;family_result=None
            electors=sorted(aid for aid,pol in c["policies"].items() if "course_election" in pol)
            try:
                if electors:self.rt.semantic=ValidatingSemanticService(policy)
                if span:
                    intervals,interval_events=self.advance_interval(span,detached(self.period_catalog.get(c.get("period_ref"),[])),
                        birth_surface=p.operation=="REALIZE_FAMILY_BIRTH",principal=p.participants[0],
                        **({"electing_actor_ids":electors} if electors else {}))
                    interval=intervals[0] if len(intervals)==1 else {"segments":intervals}
                    require(interval_events[-1]["clock"]==expected.clock+span,"GEN_INTERVAL_RECEIPT_CLOCK")
                    elected=[(receipt,event) for receipt,event in zip(intervals,interval_events)
                             if "prospective_course_policy_elections" in receipt]
                    if elected:
                        world=self.rt.ledger.world(self.rt.world_id)[1]
                        course_results=[project_actual_course_period(world,receipt,event)
                                        for receipt,event in elected]
                self.rt.semantic=ValidatingSemanticService(policy)
                if p.operation=="CONTINUE_ACTOR_LIFE":
                    out=self.rt.step(p.participants[0]) # no injected action, target or coactor
                    step_event=latest_native_event(self.rt)
                    require(step_event["id"]==out["receipt"] and step_event["kind"]=="ACTOR_LIFE_TRANSITION",
                            "GEN_NATIVE_RECEIPT")
                family_result=self.family_transition(c.get("family"))
            finally:self.rt.semantic=old
            event=latest_native_event(self.rt)
            after=self.snapshot()
            require(after.clock==p.event_time,"GEN_NATIVE_CLOCK")
            payload=step_event["envelope"]["payload"] if step_event else {}
            accessible={"objective_ref":payload.get("objective_ref",event["id"]),
                        "by_actor":detached(payload.get("private_actor_experience_receipts",{})),
                        "receipt_grade":GRADE}
            # A birth or genealogy binding is not an invented lived receipt.
            # Preserve the actual step separately from a same-clock family op.
            readset=tuple(dict.fromkeys([self.source_ref,
                       *[e["chain_hash"] for e in interval_events],
                       *([step_event["chain_hash"]] if step_event else []),event["chain_hash"]]))
            result=RealizedEvent(operation_id,ph,expected,after,"REALIZED",
                {"native_receipt":event["id"],"step_receipt":step_event["id"] if step_event else None,
                 "actual":detached(payload.get("actual")),"interval":detached(interval),
                 **({"interval_course_results_analyst_only":course_results} if course_results else {}),
                 "attempt":out["attempt"] if out else None,
                 "status":out["status"] if out else None,
                 "selection_grade":out["selection_grade"] if out else None,
                 "family":detached(family_result)},
                accessible,
                {"grade":GRADE,"developmental_effects":detached(payload.get("developmental_effects",{})),
                 "local_semantic_tasks":dict(policy.counts),"conditional_routes":dict(policy.routes),
                 "local_packet_bytes":policy.packet_bytes,
                 "remote_calls_during_event":0,"native_chain_hash":after.state_hash,
                 "next_analytic_reads":detached(c.get("next_analytic_reads",[]))},
                readset,event["id"])
            self.db.execute("UPDATE operations SET result=? WHERE id=?",
                            (canonical(result.document()),operation_id));self.db.commit()
            return result
    def close(self):self.db.close()

def bind_checkpoint_material_cultural_pairs(request,response,owner,actor_cache=None):
    """Qualify named historical courses/relations once at issuance.

    This is NOT an option roster: the later own situated read determines
    actual co-availability and whether the explicitly elected relation is
    currently operative. No predicted source IDs or inherited permission.
    """
    needs={}
    for event in response.get("prospective") or []:
        for aid,policy in event["circumstances"].get("policies",{}).items():
            rules=[q for q in policy.get("actions",[]) if "material_cultural_pair_match" in q]
            if not rules:continue
            policy_check(policy)
            for q in rules:
                m=q["material_cultural_pair_match"];op=q["action"]
                selected=q["option_match"]["project_id"];other=m["other_project_ref"]
                # The same existing pair can later be exercised in either direction.
                pairs=((selected,op),(other,"SING" if op=="WORK" else "WORK"))
                needs.setdefault(aid,set()).add((tuple(sorted(pairs)),m.get("relation_ref")))
    if not needs:return 0
    from um_sorok_organism.historical_vocal_livelihood import (
        material_cultural_interactivity_standing,world_material_cultural_interactivity_standing,
        MATERIAL_CULTURAL_INTERACTIVITY)
    from um_sorok_organism.types import stable_id
    actor_cache={} if actor_cache is None else actor_cache
    context=request["context"];contexts=context.get("actor_contexts",{})
    world=None;qualified=0
    for aid,selectors in needs.items():
        require(aid in contexts,"GEN_CHECKPOINT_MATERIAL_CULTURAL_ACTOR")
        if aid not in actor_cache:actor_cache[aid]=owner.rt.ledger.actor(aid)[1]
        actor=actor_cache[aid];projects=actor.get("projects",[])
        index=contexts[aid].get("exact_analytic_domain_index",{}).get("projects",{})
        require(actor.get("id")==aid and type(projects) is list
                and index.get("count")==len(projects) and index.get("digest")==digest(projects),
                "GEN_CHECKPOINT_MATERIAL_CULTURAL_PROJECTS_MOVED")
        by_id={};relations={}
        for p in projects:
            by_id.setdefault(p.get("id"),[]).append(p)
            for rec in p.get("interactivity_relations",[]):
                relations.setdefault(rec.get("id"),[]).append((p,rec))
        for pairs,ref in sorted(selectors,key=canonical):
            for pid,op in pairs:
                rows=by_id.get(pid,[])
                require(len(rows)==1 and op in rows[0].get("means",[]),
                        "GEN_CHECKPOINT_MATERIAL_CULTURAL_PROJECT_NOT_ISSUED")
            if ref is not None:
                hits=relations.get(ref,[])
                require(len(hits)==1,"GEN_CHECKPOINT_MATERIAL_CULTURAL_RELATION_NOT_ISSUED")
                p,rec=hits[0];basis=rec.get("basis") or {}
                require(rec.get("status")=="ACTIVE" and basis.get("course_relation_kind")==MATERIAL_CULTURAL_INTERACTIVITY
                        and basis.get("actor")==aid and basis.get("selected_project")==p.get("id")
                        and set(pairs)=={(basis.get("selected_project"),basis.get("selected_operation")),
                                          (basis.get("deferred_project"),basis.get("deferred_operation"))}
                        and ref==stable_id("interactivity_relation",basis),
                        "GEN_CHECKPOINT_MATERIAL_CULTURAL_RELATION_NOT_ISSUED")
                if world is None:
                    world=owner.rt.ledger.world(owner.rt.world_id)[1]
                    require(world.get("clock")==context.get("clock"),"GEN_CHECKPOINT_MATERIAL_CULTURAL_WORLD_MOVED")
                require(material_cultural_interactivity_standing(actor,basis)
                        and world_material_cultural_interactivity_standing(world,actor,basis),
                        "GEN_CHECKPOINT_MATERIAL_CULTURAL_RELATION_NOT_STANDING")
            qualified+=1
    return qualified

def bind_checkpoint_symbolic_recognition_targets(request,response,owner,actor_cache=None):
    """Qualify named existing own recurrent powers, never future positions."""
    needs={}
    for event in response.get("prospective") or []:
        for aid,policy in event["circumstances"].get("policies",{}).items():
            rules=[q for q in policy.get("formation",{}).get("rules",[])
                   if q.get("construct")=="SYMBOLIC_RECOGNITION"]
            if not rules:continue
            policy_check(policy)
            for rule in rules:
                for q in rule["augment"]["targets"]:
                    require("form_ref" in q,"GEN_CHECKPOINT_SYMBOLIC_TARGET_NEEDS_NAMED_SOURCE")
                    needs.setdefault(aid,set()).add((q["form_ref"],q["origin_episode_ref"]))
    if not needs:return 0
    from um_sorok_organism.historical_formation import historical_form_standing_reader,world_qualified_formation_view
    actor_cache={} if actor_cache is None else actor_cache
    ctx=request["context"];contexts=ctx.get("actor_contexts",{})
    world=owner.rt.ledger.world(owner.rt.world_id)[1]
    require(world.get("clock")==ctx.get("clock"),"GEN_CHECKPOINT_SYMBOLIC_WORLD_MOVED")
    for aid,selectors in needs.items():
        require(aid in contexts,"GEN_CHECKPOINT_SYMBOLIC_ACTOR")
        if aid not in actor_cache:actor_cache[aid]=owner.rt.ledger.actor(aid)[1]
        actor=actor_cache[aid];forms=actor.get("forms",{});episodes=actor.get("lived_genesis_episodes",[])
        indexes=contexts[aid].get("exact_analytic_domain_index",{})
        require(actor.get("id")==aid and type(forms) is dict and type(episodes) is list
                and all(indexes.get(k,{}).get("count")==len(value)
                        and indexes[k].get("digest")==digest(value)
                        for k,value in (("forms",forms),("lived_genesis_episodes",episodes))),
                "GEN_CHECKPOINT_SYMBOLIC_DOMAIN_MOVED")
        by_episode={}
        for ep in episodes:
            if type(ep) is dict:by_episode.setdefault(ep.get("id"),[]).append(ep)
        view=world_qualified_formation_view(world,actor)
        stands=historical_form_standing_reader(view)
        for ref,origin in sorted(selectors):
            form=forms.get(ref);formation=(form or {}).get("historical_formation") or {}
            basis=formation.get("recurrent_configuration_basis");hits=by_episode.get(origin,[])
            require(type(form) is dict and form.get("id")==ref and form.get("actor")==aid
                    and type(basis) is dict and basis.get("current_episode_ref")==origin
                    and form.get("origin")==[basis.get("event_ref")]
                    and formation.get("event")==basis.get("event_ref")
                    and formation.get("experience_ref")==basis.get("experience_ref")
                    and type(basis.get("clock")) is int and basis["clock"]<=ctx["clock"]
                    and len(hits)==1 and hits[0].get("actor")==aid
                    and hits[0].get("event_ref")==basis.get("event_ref")
                    and hits[0].get("experience_ref")==basis.get("experience_ref")
                    and hits[0].get("clock")==basis["clock"] and stands(form),
                    "GEN_CHECKPOINT_SYMBOLIC_TARGET_NOT_STANDING")
    return sum(len(refs) for refs in needs.values())


def bind_checkpoint_plural_care_targets(request,response,owner,actor_cache=None):
    """Bind pairs of already constituted particular powers, never forecast roots."""
    needs={}
    for event in response.get("prospective") or []:
        for aid,policy in event["circumstances"].get("policies",{}).items():
            rules=[q for q in policy.get("formation",{}).get("rules",[])
                   if q.get("construct")=="PLURAL_CARE_CONFIGURATION"]
            if not rules:continue
            policy_check(policy)
            for rule in rules:
                refs=tuple(sorted(q["form_ref"] for q in rule["augment"]["relations"]))
                needs.setdefault(aid,set()).add(refs)
    if not needs:return 0
    from um_sorok_organism.historical_formation import historical_form_standing_reader,world_qualified_formation_view
    actor_cache={} if actor_cache is None else actor_cache
    ctx=request["context"];contexts=ctx.get("actor_contexts",{})
    world=owner.rt.ledger.world(owner.rt.world_id)[1]
    require(world.get("clock")==ctx.get("clock"),"GEN_CHECKPOINT_PLURAL_CARE_WORLD_MOVED")
    for aid,pairs in needs.items():
        require(aid in contexts,"GEN_CHECKPOINT_PLURAL_CARE_ACTOR")
        if aid not in actor_cache:actor_cache[aid]=owner.rt.ledger.actor(aid)[1]
        actor=actor_cache[aid];forms=actor.get("forms",{});episodes=actor.get("lived_genesis_episodes",[])
        indexes=contexts[aid].get("exact_analytic_domain_index",{})
        require(actor.get("id")==aid and actor.get("role")=="child" and type(forms) is dict and type(episodes) is list
                and all(indexes.get(k,{}).get("count")==len(value)
                        and indexes[k].get("digest")==digest(value)
                        for k,value in (("forms",forms),("lived_genesis_episodes",episodes))),
                "GEN_CHECKPOINT_PLURAL_CARE_DOMAIN_MOVED")
        by_episode={}
        for ep in episodes:
            if type(ep) is dict:by_episode.setdefault(ep.get("id"),[]).append(ep)
        view=world_qualified_formation_view(world,actor);stands=historical_form_standing_reader(view)
        roots={}
        for ref in sorted({ref for pair in pairs for ref in pair}):
            form=forms.get(ref);formation=(form or {}).get("historical_formation") or {}
            basis=formation.get("care_exploration_basis")
            require(type(basis) is dict,"GEN_CHECKPOINT_PLURAL_CARE_ROOT_NOT_ISSUED")
            origin=basis.get("current_episode_ref");hits=by_episode.get(origin,[])
            require(type(form) is dict and form.get("id")==ref and form.get("actor")==aid
                    and basis.get("actor")==aid and text(basis.get("giver_ref"),512)
                    and basis["giver_ref"]!=aid and text(basis.get("location"),512)
                    and form.get("origin")==[basis.get("event_ref")]
                    and formation.get("event")==basis.get("event_ref")
                    and formation.get("experience_ref")==basis.get("experience_ref")
                    and type(basis.get("clock")) is int and basis["clock"]<=ctx["clock"]
                    and len(hits)==1 and hits[0].get("actor")==aid
                    and hits[0].get("event_ref")==basis.get("event_ref")
                    and hits[0].get("experience_ref")==basis.get("experience_ref")
                    and hits[0].get("clock")==basis["clock"] and stands(form),
                    "GEN_CHECKPOINT_PLURAL_CARE_ROOT_NOT_STANDING")
            roots[ref]=basis
        for x,y in pairs:
            a,b=roots[x],roots[y]
            require(a["giver_ref"]!=b["giver_ref"] and a["current_episode_ref"]!=b["current_episode_ref"]
                    and a["clock"]!=b["clock"] and a["location"]==b["location"],
                    "GEN_CHECKPOINT_PLURAL_CARE_ROOTS_NOT_DISTINCT_LOCAL")
    return sum(len(pairs) for pairs in needs.values())


def bind_checkpoint_costly_care_sources(request,response,owner,actor_cache=None):
    """Bind named prior own care sources, not present or future permission to care."""
    needs={}
    for event in response.get("prospective") or []:
        for aid,policy in event["circumstances"].get("policies",{}).items():
            for rule in policy.get("actions",[]):
                m=rule.get("option_match",{})
                if "practice_ref" not in m:continue
                policy_check(policy)
                needs.setdefault(aid,set()).add((m["practice_ref"],rule["action"],
                    m["world_request"]["addressed_party_ref"]))
            for rule in policy.get("formation",{}).get("rules",[]):
                m=rule.get("match",{})
                if rule.get("construct")!="COSTLY_CARE_PRACTICE_REVISION" or "practice_ref" not in m:continue
                policy_check(policy)
                require(text(m["practice_ref"],512),"GEN_CHECKPOINT_CARE_SOURCE_REF")
                needs.setdefault(aid,set()).add((m["practice_ref"],None,None))
    if not needs:return 0
    from um_sorok_organism.types import stable_id
    from um_sorok_organism.care_commitment_genesis import ACTS,CHOSEN
    ctx=request["context"];contexts=ctx.get("actor_contexts",{})
    world=owner.rt.ledger.world(owner.rt.world_id)[1]
    require(world.get("clock")==ctx.get("clock"),"GEN_CHECKPOINT_CARE_WORLD_MOVED")
    actor_cache={} if actor_cache is None else actor_cache
    total=0
    for aid,selectors in needs.items():
        require(aid in contexts,"GEN_CHECKPOINT_CARE_ACTOR")
        if aid not in actor_cache:actor_cache[aid]=owner.rt.ledger.actor(aid)[1]
        a=actor_cache[aid];index=contexts[aid].get("exact_analytic_domain_index",{})
        domains=("care_practical_commitments","care_contribution_episodes","evidence_paths")
        require(a.get("id")==aid and all(type(a.get(k)) is list and
                 index.get(k,{}).get("count")==len(a[k]) and
                 index[k].get("digest")==digest(a[k]) for k in domains),
                "GEN_CHECKPOINT_CARE_DOMAIN_MOVED")
        rows,episodes,paths=(a[k] for k in domains)
        refs={x[0] for x in selectors}
        # The exact domain digest above still authenticates every row. Build
        # only the requested historical working set; never flatten, rewrite
        # or cache a semantic choice. Duplicate selected IDs remain adverse.
        selected_rows={ref:[] for ref in refs}
        for row in rows:
            rid=row.get("id")
            if isinstance(rid,str) and rid in selected_rows:
                selected_rows[rid].append(row)
        source_refs=set()
        for hits in selected_rows.values():
            if len(hits)==1 and type(hits[0].get("source_contribution_refs")) is list:
                source_refs.update(x for x in hits[0]["source_contribution_refs"] if isinstance(x,str))
        selected_episodes={ref:[] for ref in source_refs}
        for episode in episodes:
            eid=episode.get("id")
            if isinstance(eid,str) and eid in selected_episodes:
                selected_episodes[eid].append(episode)
        event_refs={x.get("event_ref") for hits in selected_episodes.values()
                    for x in hits if isinstance(x.get("event_ref"),str)}
        selected_paths={ref:[] for ref in event_refs}
        for path in paths:
            eid=path.get("event")
            if isinstance(eid,str) and eid in selected_paths:
                selected_paths[eid].append(path)
        qualified={}
        for ref in refs:
            hits=selected_rows[ref]
            require(len(hits)==1,"GEN_CHECKPOINT_CARE_NOT_ISSUED")
            row=hits[0];other=row.get("recipient_ref");sources=row.get("source_contribution_refs")
            require(row.get("actor")==aid and text(other,512) and other!=aid
                    and row.get("operation") in ACTS and
                    row.get("status")=="HISTORICALLY_PRACTICED_CONTINGENT_CARE" and
                    type(sources) is list and len(sources)==2 and
                    all(text(x,512) for x in sources) and sources[0]!=sources[1],
                    "GEN_CHECKPOINT_CARE_NOT_ISSUED")
            es=[]
            for source in sources:
                matches=selected_episodes[source]
                require(len(matches)==1,"GEN_CHECKPOINT_CARE_CONTRIBUTION")
                x=matches[0];clock=x.get("clock");event=x.get("event_ref");op=x.get("operation")
                require(x.get("actor")==aid and x.get("recipient_ref")==other and
                        op in ACTS and text(event,512) and type(clock) is int and clock<=ctx["clock"] and
                        x.get("selection_source")==CHOSEN and x.get("bodily_cost_rest_delta",0)>0 and
                        x.get("actually_received_attempt_sign") is True and
                        x.get("world_performed_success_analyst_only") is True and
                        source==stable_id("costly_personally_offered_care",
                            {"actor":aid,"target":other,"event":event,"operation":op}) and
                        any(p.get("event")==event and p.get("experience_ref")==x.get("experience_ref")
                            and p.get("own_action")==op for p in selected_paths.get(event,())),
                        "GEN_CHECKPOINT_CARE_CONTRIBUTION")
                es.append(x)
            require(es[0]["clock"]<es[1]["clock"] and es[0]["event_ref"]!=es[1]["event_ref"]
                    and row["operation"]==es[1]["operation"] and
                    row.get("source_event_refs")==[x["event_ref"] for x in es] and
                    row.get("source_clock_interval")==[x["clock"] for x in es] and
                    ref==stable_id("practiced_particular_care",{"actor":aid,"prior":sources[0],
                        "later":sources[1],"recipient":other}),
                    "GEN_CHECKPOINT_CARE_HISTORY")
            qualified[ref]=row
        for ref,op,other in selectors:
            row=qualified[ref]
            require(op is None or (row["operation"]==op and row["recipient_ref"]==other),
                    "GEN_CHECKPOINT_CARE_SELECTOR_MISMATCH")
        total+=len(qualified)
    return total


def bind_checkpoint_expectation_sources(request,response,owner,actor_cache=None):
    """Bind future-affect selectors to expectations already constituted at issuance.

    Reuse the native expectation domain and the exact index in the existing
    checkpoint context. No extra actor-facing contents, prediction of affect
    identity, or standing/availability decision. The actual event still
    qualifies each recruited affect independently. Read each used actor once.
    """
    refs={};objects={};courses={}
    for event in response.get("prospective") or []:
        policies=event["circumstances"].get("policies",{})
        if not isinstance(policies,dict):continue
        for aid,policy in policies.items():
            if not isinstance(policy,dict) or not isinstance(policy.get("actions",[]),list):continue
            for rule in policy.get("actions",[]):
                if not isinstance(rule,dict):continue
                if "received_course_match" in rule:
                    policy_check(policy)
                    match=rule["received_course_match"];ref=match["expectation_ref"]
                    refs.setdefault(aid,set()).add(ref)
                    courses.setdefault(aid,set()).add((ref,match["course_kind"]))
                if "course_affect_matches" not in rule:continue
                policy_check(policy)
                for match in rule["course_affect_matches"]:
                    if "expectation_ref" in match:
                        refs.setdefault(aid,set()).add(match["expectation_ref"])
                        if match.get("object_affect_ref") is not None:
                            objects.setdefault(aid,set()).add((match["expectation_ref"],match["object_affect_ref"]))
    if not refs:return 0
    actor_cache={} if actor_cache is None else actor_cache
    contexts=request["context"].get("actor_contexts",{})
    for aid,needed in refs.items():
        require(aid in contexts,"GEN_CHECKPOINT_EXPECTATION_ACTOR")
        index=contexts[aid].get("exact_analytic_domain_index",{}).get("expectations",{})
        if aid not in actor_cache:actor_cache[aid]=owner.rt.ledger.actor(aid)[1]
        actor=actor_cache[aid]
        rows=actor.get("expectations",[])
        require(type(rows) is list and index.get("digest")==digest(rows)
                and index.get("count")==len(rows),"GEN_CHECKPOINT_EXPECTATION_DOMAIN_MOVED")
        counts=Counter(row.get("id") for row in rows if isinstance(row,dict))
        own={row.get("id") for row in rows if isinstance(row,dict) and row.get("actor")==aid}
        require(all(counts[ref]==1 and ref in own for ref in needed),
                "GEN_CHECKPOINT_EXPECTATION_NOT_ISSUED")
        for ref,kind in courses.get(aid,set()):
            row=next(q for q in rows if q.get("id")==ref)
            expected=("PREPROJECT_RECEIVED_INTERRUPTION_RESPONSE" if kind=="INTERRUPTION"
                      else "PREPROJECT_RECEIVED_ACTION_EFFECT_COURSE")
            require(row.get("acquisition")==expected,"GEN_CHECKPOINT_RECEIVED_COURSE_NOT_ISSUED")
        for expectation_ref,object_ref in objects.get(aid,set()):
            target=next(row for row in rows if row.get("id")==expectation_ref)
            hits=[(row,aff) for row in rows if isinstance(row,dict)
                  for aff in row.get("affective_organizations",[]) if isinstance(aff,dict)
                  and aff.get("id")==object_ref]
            require(len(hits)==1,"GEN_CHECKPOINT_AFFECT_OBJECT_NOT_ISSUED")
            row,aff=hits[0]
            shared=(target.get("shared_selected_operation_ref") is not None and
                    target["shared_selected_operation_ref"]==row.get("shared_selected_operation_ref") and
                    target.get("origin_event")==row.get("origin_event"))
            require(row.get("actor")==aid and aff.get("actor")==aid and aff.get("depth")==1 and
                    aff.get("expectation_ref")==row.get("id") and
                    aff.get("project_ref")==row.get("project_id") and
                    (row.get("id")==expectation_ref or shared),"GEN_CHECKPOINT_AFFECT_OBJECT_NOT_ISSUED")
    return sum(len(needed) for needed in refs.values())


def bind_checkpoint_relational_sources(request,response,owner,actor_cache=None):
    """Qualify already constituted native relation identities at issuance.
    Standing is not recruitment: future matching uses the fresh situated owner.
    Named objects of comparison, affect and revision share this same read.
    """
    needs={}
    for event in response.get("prospective") or []:
        for aid,policy in event["circumstances"].get("policies",{}).items():
            for rule in policy.get("actions",[]):
                for m in relational_current_selectors(rule):
                    check_relational_current(rule,m)
                    needs.setdefault(aid,[]).append(m)
            for m in historical_relational_selectors(policy):
                needs.setdefault(aid,[]).append(m)
    if not needs:return 0
    actor_cache={} if actor_cache is None else actor_cache
    contexts=request["context"].get("actor_contexts",{})
    qualified=set()
    for aid,selectors in needs.items():
        require(aid in contexts,"GEN_CHECKPOINT_RELATIONAL_ACTOR")
        if aid not in actor_cache:actor_cache[aid]=owner.rt.ledger.actor(aid)[1]
        actor=actor_cache[aid];forms=actor.get("forms",{})
        indexes=contexts[aid].get("exact_analytic_domain_index",{})
        domains={}
        for m in selectors:
            domain="links" if "relation_ref" in m else "relational_motifs"
            if domain not in domains:
                rows=actor.get(domain,[]);index=indexes.get(domain,{})
                require(type(rows) is list and index.get("digest")==digest(rows)
                        and index.get("count")==len(rows),"GEN_CHECKPOINT_RELATIONAL_DOMAIN_MOVED")
                grouped={}
                for row in rows:
                    ref=link_ref(row) if domain=="links" else row["id"]
                    grouped.setdefault(ref,[]).append(row)
                domains[domain]=grouped
            ref=m.get("relation_ref",m.get("motif_ref"))
            hits=domains[domain].get(ref,[])
            require(len(hits)==1,"GEN_CHECKPOINT_RELATIONAL_NOT_ISSUED")
            row=hits[0]
            if domain=="links":
                require(("source_form_ref" not in m or row["source"]==m["source_form_ref"])
                        and ("target_form_ref" not in m or row["target"]==m["target_form_ref"])
                        and row["source"] in forms and row["target"] in forms,
                        "GEN_CHECKPOINT_RELATIONAL_NOT_ISSUED")
            else:
                require(all(x in forms for x in row["source_forms"]),"GEN_CHECKPOINT_RELATIONAL_NOT_ISSUED")
            qualified.add((aid,domain,ref))
    return len(qualified)


def bind_checkpoint_open_end_sources(request,response,owner,actor_cache=None):
    needs={}
    for event in response.get("prospective") or []:
        for aid,policy in event["circumstances"].get("policies",{}).items():
            for rule in policy.get("actions",[]):
                m=rule.get("open_correspondence_match",{})
                if "possible_end_ref" in m:needs.setdefault(aid,set()).add(m["possible_end_ref"])
    actor_cache={} if actor_cache is None else actor_cache
    contexts=request["context"].get("actor_contexts",{});qualified=set()
    for aid,refs in needs.items():
        require(aid in contexts,"GEN_CHECKPOINT_OPEN_END_ACTOR")
        if aid not in actor_cache:actor_cache[aid]=owner.rt.ledger.actor(aid)[1]
        rows=actor_cache[aid].get("possible_ends",[])
        index=contexts[aid].get("exact_analytic_domain_index",{}).get("possible_ends",{})
        require(type(rows) is list and index.get("digest")==digest(rows)
                and index.get("count")==len(rows),"GEN_CHECKPOINT_OPEN_END_DOMAIN_MOVED")
        for ref in refs:
            require(sum(q.get("id")==ref for q in rows)==1,"GEN_CHECKPOINT_OPEN_END_NOT_ISSUED")
            qualified.add((aid,ref))
    return len(qualified)

def bind_checkpoint_care_sources(request,response,owner,actor_cache=None):
    """Exact already-issued orientation, even if future recruitment is suspended."""
    needs={}
    for event in response.get("prospective") or []:
        for aid,pol in event["circumstances"].get("policies",{}).items():
            for rule in pol.get("actions",[]):
                m=rule.get("care_orientation_match",{})
                if "orientation_ref" in m:needs.setdefault(aid,[]).append(m)
            for rule in pol.get("formation",{}).get("rules",[]):
                if rule.get("construct") not in ("CARE_REVISION","CARE_REOPENING"):continue
                m=rule.get("match",{})
                if "orientation_ref" in m:needs.setdefault(aid,[]).append(m)
    if not needs:return 0
    actor_cache={} if actor_cache is None else actor_cache
    contexts=request["context"].get("actor_contexts",{});qualified=set()
    for aid,selectors in needs.items():
        require(aid in contexts,"GEN_CHECKPOINT_CARE_ACTOR")
        if aid not in actor_cache:actor_cache[aid]=owner.rt.ledger.actor(aid)[1]
        rows=actor_cache[aid].get("co_regulation_orientations",[])
        index=contexts[aid].get("exact_analytic_domain_index",{}).get("co_regulation_orientations",{})
        require(type(rows) is list and index.get("digest")==digest(rows)
                and index.get("count")==len(rows),"GEN_CHECKPOINT_CARE_DOMAIN_MOVED")
        for m in selectors:
            ref=m["orientation_ref"]
            hits=[q for q in rows if type(q) is dict and q.get("id")==ref]
            require(text(ref,512) and len(hits)==1 and hits[0].get("actor")==aid
                    and ("caregiver_ref" not in m or hits[0].get("caregiver_ref")==m["caregiver_ref"]),
                    "GEN_CHECKPOINT_CARE_NOT_ISSUED")
            qualified.add((aid,ref))
    return len(qualified)


def bind_checkpoint_material_sources(request,response,owner,actor_cache=None):
    """Named own historical identities at issuance, not predicted future options."""
    needs={}
    for event in response.get("prospective") or []:
        for aid,policy in event["circumstances"].get("policies",{}).items():
            for rule in policy.get("actions",[]):
                m=rule.get("material_concern_match",{})
                if "investment_ref" in m:needs.setdefault(aid,[]).append(m)
            for rule in policy.get("formation",{}).get("rules",[]):
                if rule.get("construct")!="MATERIAL_CONCERN_REVISION":continue
                m=rule.get("match",{})
                if "prior_investment_ref" in m:
                    require(text(m["prior_investment_ref"],512)
                            and text(m.get("material_object_ref"),512),"GEN_MATERIAL_REVISION_NAMED_SOURCE")
                    needs.setdefault(aid,[]).append({"investment_ref":m["prior_investment_ref"],
                                                     "material_object_ref":m["material_object_ref"]})
    actor_cache={} if actor_cache is None else actor_cache
    contexts=request["context"].get("actor_contexts",{});qualified=set()
    for aid,selectors in needs.items():
        require(aid in contexts,"GEN_CHECKPOINT_MATERIAL_ACTOR")
        if aid not in actor_cache:actor_cache[aid]=owner.rt.ledger.actor(aid)[1]
        actor=actor_cache[aid];rows=actor.get("material_investments",[])
        index=contexts[aid].get("exact_analytic_domain_index",{}).get("material_investments",{})
        require(type(rows) is list and index.get("digest")==digest(rows)
                and index.get("count")==len(rows),"GEN_CHECKPOINT_MATERIAL_DOMAIN_MOVED")
        for m in selectors:
            ref=m["investment_ref"];hits=[x for x in rows if x.get("id")==ref]
            require(len(hits)==1 and hits[0].get("actor")==aid
                    and hits[0].get("material_object_ref")==m["material_object_ref"]
                    and ("orientation" not in m or hits[0].get("orientation")==m["orientation"]),
                    "GEN_CHECKPOINT_MATERIAL_NOT_ISSUED")
            qualified.add((aid,ref))
    return len(qualified)

def qualified_course_source(actor,world,ref):
    """Exact native own standing source, not current availability."""
    from um_sorok_organism.routine_sources import LIVED_CLASS
    aid=actor["id"];src=world.get("routine_source_registry",{}).get(ref,{})
    hits=[(p,row) for p in actor.get("projects",[]) for row in p.get("recurrent_routines",[]) if row.get("id")==ref]
    require(len(hits)==1 and src.get("id")==ref and src.get("actor")==aid
            and src.get("evidence_class")==LIVED_CLASS,"GEN_COURSE_SOURCE_NOT_ISSUED")
    project,row=hits[0];process=src.get("process",{})
    require(project["id"]==row.get("project_ref")==process.get("routine_project_ref")
            and row.get("actor")==aid and row.get("operation")==src.get("operation")
            and row.get("location")==src.get("location")==process.get("location")
            and row.get("through_clock")==src.get("through_clock")
            and row.get("basis",{}).get("admission_event_ref")==src.get("admission_event_ref")
            and row.get("revisions",[])==src.get("revisions",[]),
            "GEN_COURSE_SOURCE_NOT_ISSUED")
    return project,row,src

def bind_checkpoint_course_sources(request,response,owner,actor_cache=None):
    """Exact named acquired source at issuance; future election remains conditional.
    Reuse the full existing actor project domain and the native world registry,
    rather than another indexed schedule or a speculative future option ID.
    """
    needs={}
    for event in response.get("prospective") or []:
        for aid,pol in event["circumstances"].get("policies",{}).items():
            for m in pol.get("course_election",[]):
                receipt=m.get("received_course_match",{})
                named=bool({"statement_event_ref","elected_course_ref"}&set(receipt))
                require(not named or "source_ref" in m,"GEN_COURSE_RECEIPT_SOURCE_REQUIRED")
                if "source_ref" in m:needs.setdefault(aid,[]).append(m)
    if not needs:return 0
    contexts=request["context"]["actor_contexts"]
    actor_cache={} if actor_cache is None else actor_cache
    _,world=owner.rt.ledger.world(owner.rt.world_id)
    require(world["clock"]==request["context"]["clock"],"GEN_COURSE_SOURCE_CUT_MOVED")
    qualified=set();history_cache={}
    for aid,selectors in needs.items():
        require(aid in contexts,"GEN_COURSE_SOURCE_ACTOR")
        if aid not in actor_cache:actor_cache[aid]=owner.rt.ledger.actor(aid)[1]
        projects=actor_cache[aid].get("projects",[])
        index=contexts[aid]["exact_analytic_domain_index"]["projects"]
        require(index["count"]==len(projects) and index["digest"]==digest(projects)
                and contexts[aid]["projects"]==projects,"GEN_COURSE_SOURCE_PROJECT_DOMAIN_MOVED")
        for m in selectors:
            ref=m["source_ref"];project,row,src=qualified_course_source(actor_cache[aid],world,ref)
            require(project["id"]==m["project_ref"] and row["operation"]==m["operation"]
                    and ("location" not in m or m["location"]==src.get("location"))
                    and ("kind" not in m or m["kind"]==src.get("kind")),
                    "GEN_COURSE_SOURCE_NOT_ISSUED")
            receipt=m.get("received_course_match",{})
            if {"statement_event_ref","elected_course_ref"}&set(receipt):
                # Explicit IDs describe already personally received historical
                # products. Future unnamed conditions remain open; recency is
                # only evaluated at fresh execution, not frozen here.
                actor=actor_cache[aid];clock=world["clock"]
                from um_sorok_organism.prospective_course_statement import received_course_history
                def at(cut):
                    key=(aid,ref,cut)
                    if key not in history_cache:
                        history_cache[key]=qualified_received_course_rows(
                            received_course_history(world,actor,src["location"],ref,at=cut),
                            ref,row["operation"],cut)
                    return history_cache[key]
                histories=list(at(clock))
                for read in request["context"].get("selected_exact_analytic_reads",[]):
                    asked=read.get("request",{})
                    if (asked.get("kind"),asked.get("actor"),asked.get("source_ref"))!=("ACTOR_COURSE_HISTORY",aid,ref):continue
                    cut=asked.get("as_of_clock");value=read.get("value",{});identity=read.get("source",{})
                    require(type(cut) is int and 0<=cut<=clock
                            and identity.get("domain_digest")==index["digest"]
                            and identity.get("source_row_digest")==digest(row)
                            and identity.get("native_registry_digest")==digest(src)
                            and identity.get("evidence_paths_digest")==digest(actor["evidence_paths"])
                            and identity.get("participation_history_digest")==digest(actor["participation_history"])
                            and value.get("source_ref")==ref and value.get("as_of_clock")==cut
                            and read.get("value_digest")==digest(value),
                            "GEN_COURSE_RECEIPT_READ_DIVERGENCE")
                    actual=at(cut)
                    require(value.get("rows")==actual,"GEN_COURSE_RECEIPT_READ_DIVERGENCE")
                    histories.extend(actual)
                # Reinspection of one period can return a different evidence
                # path but not another settled course. Exact statement event,
                # when specified, must also have actually matched.
                matches={canonical(v["course"]) for v in histories if received_course_matches(v,receipt)}
                require(len(matches)==1,"GEN_COURSE_RECEIPT_NOT_ISSUED")
            qualified.add((aid,ref))
    return len(qualified)


def bind_checkpoint_singing_memory_sources(request,response,owner,actor_cache=None):
    """Bind named future selectors to existing actor-local memory sources at issuance.
    Standing is not present recall or future availability. Native requalification
    and the current issued roster remain authoritative at execution.
    """
    needed={}
    for event in response.get("prospective") or []:
        for aid,policy in event["circumstances"].get("policies",{}).items():
            for rule in policy.get("actions",[]):
                m=rule.get("posted_occasion_match",{})
                if "received_singing_memory_ref" not in m:continue
                policy_check(policy)
                needed.setdefault(aid,set()).add((m["received_singing_memory_ref"],m["received_singing_sign_ref"]))
    if not needed:return 0
    from um_sorok_organism.reflective_regulation import received_event_memory_standing
    actor_cache={} if actor_cache is None else actor_cache
    contexts=request["context"].get("actor_contexts",{})
    for aid,refs in needed.items():
        require(aid in contexts,"GEN_CHECKPOINT_SINGING_MEMORY_ACTOR")
        index=contexts[aid].get("exact_analytic_domain_index",{}).get("memories",{})
        if aid not in actor_cache:actor_cache[aid]=owner.rt.ledger.actor(aid)[1]
        actor=actor_cache[aid];rows=actor.get("memories",[])
        require(actor.get("id")==aid and type(rows) is list and index.get("digest")==digest(rows)
                and index.get("count")==len(rows),"GEN_CHECKPOINT_SINGING_MEMORY_DOMAIN_MOVED")
        for ref,sign in refs:
            hits=[row for row in rows if type(row) is dict and row.get("id")==ref]
            require(len(hits)==1,"GEN_CHECKPOINT_SINGING_MEMORY_NOT_ISSUED")
            row=hits[0];src=row.get("received_event_memory",{})
            require(type(src) is dict and src.get("actor")==aid and src.get("sign_ref")==sign
                    and src.get("sign_kind")=="performed_sing" and received_event_memory_standing(actor,aid,row),
                    "GEN_CHECKPOINT_SINGING_MEMORY_NOT_ISSUED")
    return sum(len(refs) for refs in needed.values())


class CheckpointProvider:
    """One provider call per inherited checkpoint; bind impressions to actuality.

    The provider is an explicit CallProvider, not a network default. The
    provider may emit one retrospective disposition per actually received
    event/actor. REHEARSE must bind a next prospective surface; it is a
    hypothesis to be tested through an actual owner-selected private activity.
    Interpret-only content is conserved, never called admitted psychology.
    """
    def __init__(self,provider,*,owner,max_request_bytes=1024*1024):
        require(hasattr(provider,"call"),"GEN_EXPLICIT_CALL_PROVIDER")
        self.provider=provider;self.owner=owner;self.max_request_bytes=max_request_bytes
        self.attempts=[];self.current_attempt_id=None
    def call(self,request):
        raw_bytes=len(canonical(request).encode("utf-8"))
        rec={"mode":request["mode"],"request_bytes":raw_bytes,"request_digest":digest(request),
             "outcome":"STARTED","provider_called":False,"cycle_disposition":"PENDING"}
        aid=self.owner.record_checkpoint_start(rec);self.current_attempt_id=aid
        self.attempts.append(rec);start=perf_counter_ns()
        usage=getattr(self.provider,"usage_snapshot",None)
        before=usage()["total"] if usage else None
        try:
            if raw_bytes>self.max_request_bytes:
                rec["outcome"]="PREFLIGHT_REJECTED"
                raise RecursionRefusal("GEN_CHECKPOINT_CONTEXT_LIMIT")
            rec["provider_called"]=True
            self.owner.record_checkpoint_update(aid,provider_called=True)
            raw=detached(self.provider.call(detached(request)))
            rec["response_bytes"]=len(canonical(raw).encode("utf-8"))
            rec["outcome"]="RESPONSE_REJECTED"
            response=self.bind(request,raw)
            actor_cache={}
            count=bind_checkpoint_symbolic_recognition_targets(request,response,self.owner,actor_cache)
            if count:rec["prospective_symbolic_recognition_target_count"]=count
            count=bind_checkpoint_plural_care_targets(request,response,self.owner,actor_cache)
            if count:rec["prospective_plural_care_pair_count"]=count
            count=bind_checkpoint_costly_care_sources(request,response,self.owner,actor_cache)
            if count:rec["prospective_costly_care_source_count"]=count
            rec["prospective_expectation_source_count"]=bind_checkpoint_expectation_sources(request,response,self.owner,actor_cache)
            pair_count=bind_checkpoint_material_cultural_pairs(request,response,self.owner,actor_cache)
            if pair_count:rec["prospective_material_cultural_pair_count"]=pair_count
            count=bind_checkpoint_singing_memory_sources(request,response,self.owner,actor_cache)
            if count:rec["prospective_singing_memory_source_count"]=count
            count=bind_checkpoint_relational_sources(request,response,self.owner,actor_cache)
            if count:rec["prospective_relational_source_count"]=count
            open_count=bind_checkpoint_open_end_sources(request,response,self.owner,actor_cache)
            if open_count:rec["prospective_open_end_source_count"]=open_count
            care_count=bind_checkpoint_care_sources(request,response,self.owner,actor_cache)
            if care_count:rec["prospective_care_source_count"]=care_count
            material_count=bind_checkpoint_material_sources(request,response,self.owner,actor_cache)
            if material_count:rec["prospective_material_source_count"]=material_count
            count=bind_checkpoint_course_sources(request,response,self.owner,actor_cache)
            if count:rec["prospective_course_source_count"]=count
            rec["outcome"]="RETURNED"
            return response
        except BaseException as exc:
            if rec["outcome"]=="STARTED":rec["outcome"]="PROVIDER_FAILED_OR_AMBIGUOUS"
            rec["exception_type"]=type(exc).__name__
            raise
        finally:
            rec["elapsed_ns"]=perf_counter_ns()-start
            if usage:
                snap=usage();after=snap["receipts"]
                if snap["total"]==before+1 and after:
                    rec["transport_receipt"]={k:detached(v) for k,v in after[-1].items()
                        if k in ("task","transport","attempts","outcome","request_bytes","response_bytes",
                                 "instruction_bytes","packet_bytes","response_content_bytes","usage","elapsed_ns",
                                 "budget_attempt","budget_disposition","budget_profile","allocation_profile",
                                 "allocation_basis","allocation_owner_head","allocation_qualification_digest",
                                 "allocation_identity","budget_identity","budget_request_sha256","envelope_decision","envelope_qualification_digest",
                                 "wire_packet_bytes","packet_variant",
                                 "alias_count","structured_field_count","handoff_ids","inference_profile_sha256","prompt_sha256",
                                 "checkpoint_semantic_response_sha256","checkpoint_native_response_sha256","checkpoint_response_abi",
                                 "request_sha256","wire_attribution","checkpoint_mode","prompt_variant","situated_reference_count","situated_bank_bytes",
                                 "checkpoint_semantic_response_bytes","checkpoint_native_response_bytes")}
            self.owner.record_checkpoint_update(aid,**rec)
    @staticmethod
    def bind(request,response):
        require(exact_keys(response,("retrospective","prospective")),"GEN_CHECKPOINT_RESPONSE")
        mode=request["mode"];previous=request["previous"]
        ret=response["retrospective"];pros=response["prospective"]
        plans={}
        if mode=="BOOTSTRAP":
            require(ret is None and previous is None,"GEN_BOOTSTRAP_HISTORY")
        else:
            require(exact_keys(ret,("batch_id","history_hash","event_ids","impressions")) and
                    ret["batch_id"]==previous["batch_id"] and ret["history_hash"]==previous["history_hash"],
                    "GEN_RETRO_SOURCE")
            events=previous["events"];ids=[e["event_id"] for e in events]
            require(ret["event_ids"]==ids and isinstance(ret["impressions"],list) and
                    len(ret["impressions"])==len(ids),"GEN_RETRO_ORDER")
            for item,prior in zip(ret["impressions"],events):
                require(exact_keys(item,("event_id","interpretations")) and
                        item["event_id"]==prior["event_id"] and isinstance(item["interpretations"],list),
                        "GEN_RETRO_EVENT")
                seen=set();access=prior["accessible"]
                for meaning in item["interpretations"]:
                    require(exact_keys(meaning,("actor","meaning","disposition")) and
                            meaning["actor"] in access["by_actor"] and meaning["actor"] not in seen and
                            text(meaning["meaning"]) and meaning["disposition"] in
                            ("INTERPRET_ONLY","REHEARSE","ABSTAIN"),"GEN_RETRO_ACTOR_ACCESS")
                    seen.add(meaning["actor"])
                    if meaning["disposition"]=="REHEARSE":
                        require(mode=="ORDINARY","GEN_TERMINAL_NO_ACTUAL_CARRIER")
                        key=(item["event_id"],meaning["actor"])
                        plans[key]={"actor":meaning["actor"],"objective_ref":access["objective_ref"],
                                    "meaning":meaning["meaning"]}
        if mode=="TERMINAL":
            require(pros is None and not plans,"GEN_TERMINAL_PROSPECTIVE")
            return response
        require(isinstance(pros,list) and 3<=len(pros)<=5,"GEN_PROSPECTIVE_COUNT")
        prior_clock=request["context"].get("clock")
        for ordinal,p in enumerate(pros):
            require(isinstance(p,dict) and isinstance(p.get("circumstances"),dict) and
                    isinstance(p.get("participants"),list) and len(p["participants"])==1,
                    "GEN_PROSPECTIVE_SURFACE")
            c=p["circumstances"]
            policies=c.get("policies",{})
            if type(policies) is dict:
                electors=[pol for pol in policies.values() if type(pol) is dict and "course_election" in pol]
                if electors:
                    # Refuse the complete prospective response before the
                    # first event, not after an earlier interval has mutated
                    # the organism. The actual owner rechecks at realization.
                    span=p.get("interval")
                    require(request["context"].get("native_course_election_max_span")==30,
                            "GEN_NATIVE_COURSE_ELECTION_UNAVAILABLE")
                    require(p.get("operation")=="CONTINUE_ACTOR_LIFE"
                            and exact_keys(span,("mode","span")) and span["mode"]=="ACTUAL"
                            and type(span["span"]) is int and 1<=span["span"]<=30,
                            "GEN_COURSE_ELECTION_INTERVAL")
                    for pol in electors:course_election_check(pol["course_election"])
            if "next_analytic_reads" in c:
                require(ordinal==len(pros)-1,"GEN_ANALYTIC_READS_ON_FINAL_SURFACE_ONLY")
            if prior_clock is not None:
                interval=p.get("interval")
                require(interval is None or (exact_keys(interval,("mode","span")) and
                    interval["mode"]=="ACTUAL" and type(interval["span"]) is int and
                    1<=interval["span"]<=3650),"GEN_INTERVAL")
                op=p.get("operation")
                require(op in ("CONTINUE_ACTOR_LIFE","REALIZE_FAMILY_BIRTH"),"GEN_OPERATION")
                expected=prior_clock+(interval["span"] if interval else 0)+(op=="CONTINUE_ACTOR_LIFE")
                require(type(p.get("event_time")) is int and p["event_time"]==expected and
                        expected>prior_clock,"GEN_EVENT_CLOCK_NOT_SEQUENTIAL")
                prior_clock=expected
            require("rehearsal" not in c,"GEN_PROVIDER_INVENTED_REHEARSAL_BASIS")
            if "retrospective_event_id" in c:
                key=(c["retrospective_event_id"],p["participants"][0])
                require(key in plans,"GEN_UNBOUND_RETROSPECTIVE_CARRIER")
                c["rehearsal"]=plans.pop(key)
        require(not plans,"GEN_RETROSPECTIVE_CARRIER_DROPPED")
        return response

class ModernGeneration:
    """Existing durable P2 cycle with a modern owner, not a new scheduler."""
    def __init__(self,owner,provider,journal_path,cycle_path):
        self.owner=owner;self.provider=CheckpointProvider(provider,owner=owner)
        self.engine=BatchEngine(owner,journal_path)
        self.cycle=RecursionCycle(self.engine,self.provider,cycle_path)
    def _run(self,method):
        self.provider.current_attempt_id=None
        try:
            reads=[];course_afterlives=None
            if method.__name__ in ("advance","finish"):
                store=self.cycle._load()
                if store.get("phase")=="PENDING_BATCH":
                    pending=store["pending"];history=self.engine.history(pending["batch_id"])
                    require(history==pending,"GEN_ANALYTIC_READ_HISTORY_CHANGED")
                    reads=history["records"][-1]["consequences"].get("next_analytic_reads",[])
                    course_afterlives=checkpoint_course_afterlives(history)
            context=self.owner.context(reads)
            if course_afterlives is not None:context["prior_course_results_analyst_only"]=course_afterlives
            if self.owner.continuity_link and method.__name__!="bootstrap":
                link=context["prior_generation_and_live_ancestry"]
                context["prior_generation_and_live_ancestry"]={
                    "root":link["root"],"actor":link["actor"],"resumption_chain_hash":link["resumption_chain_hash"],
                    "exact_link_digest":digest(link),"event_count":len(link["events"]),
                    "grade":"CANONICAL_ACTUAL_ANCESTRY_LINK_NOT_ACTOR_RECOLLECTION",
                    "retained_full_actual_link_in_owner_receipt_binding":True}
            result=method(context)
        except BaseException:
            if self.provider.current_attempt_id is not None:
                self.owner.record_checkpoint_update(self.provider.current_attempt_id,cycle_disposition="HELD_OR_FAILED")
            raise
        if self.provider.current_attempt_id is not None:
            self.owner.record_checkpoint_update(self.provider.current_attempt_id,cycle_disposition="CYCLE_RETURNED")
        return result
    def bootstrap(self):
        link=self.owner.continuity_link
        if link:require(self.owner.snapshot().state_hash==link["resumption_chain_hash"],
                        "GEN_LIVE_LINK_STALE_RESUMPTION")
        return self._run(self.cycle.bootstrap)
    def advance(self):return self._run(self.cycle.advance)
    def finish(self):return self._run(self.cycle.finish)
    def terminal_handoff(self):
        """Only an actually completed P2 cycle can yield a mode boundary."""
        store=self.cycle._load()
        require(store["phase"]=="COMPLETE" and store["pending"] is None and
                store["model_call"] is None,"GEN_HANDOFF_REQUIRES_TERMINAL")
        require(self.engine.verify(),"GEN_HANDOFF_JOURNAL_INVALID")
        state=self.owner.snapshot().document()
        require(state==store["expected_owner_state"],"GEN_HANDOFF_STATE_MOVED")
        return {"state":state,"cycle_digest":digest(store),
                "retrospectives_digest":digest(store["retrospectives"]),
                "grade":"SOURCEFREE_TERMINAL_GENERATION_MODE_BOUNDARY"}

    def close(self):self.engine.close();self.owner.close()


def _native_link_rows(tail):
    return [{"native_ref":e["id"],"chain_hash":e["chain_hash"],"clock":e["clock"],
             "kind":e["kind"],"actor":e["actor_id"],
             "actor_accessible":e["envelope"].get("payload",{}).get("private_actor_experience_receipts",{})}
            for e in tail]

def actual_live_course_results(world,tail):
    """Recover the same analyst projection from immutable native live tail.
    Actor-accessible ancestry remains exactly the inherited projection.
    """
    rows=[]
    for event in tail:
        p=event["envelope"].get("payload",{})
        if "prospective_course_policy_elections" not in p:continue
        receipt={"receipt":event["id"],"period":p["period"],
                 "prospective_course_policy_elections":p["prospective_course_policy_elections"],
                 "prospective_course_material_settlements":p["prospective_course_material_settlements"]}
        rows.append(project_actual_course_period(world,receipt,event))
    return rows

def validate_actual_live_link(runtime,link):
    require(runtime.verify()["valid"],"GEN_LIVE_LINK_NATIVE_CHAIN")
    events=runtime.ledger.events()
    require(events[0]["chain_hash"]==link["root"],"GEN_LIVE_LINK_ROOT")
    state=link["prior_terminal"]["state"]
    require(state["root"]==link["root"] and state["actor"]==link["actor"],"GEN_LIVE_LINK_PRIOR_IDENTITY")
    a=[i for i,e in enumerate(events) if e["chain_hash"]==state["state_hash"]]
    b=[i for i,e in enumerate(events) if e["chain_hash"]==link["resumption_chain_hash"]]
    require(len(a)==len(b)==1 and a[0]<b[0],"GEN_LIVE_LINK_ANCESTRY")
    tail=events[a[0]+1:b[0]+1]
    require(link["events"]==_native_link_rows(tail),"GEN_LIVE_LINK_FABRICATED_RECEIPT")
    if "course_results_analyst_only" in link or any("prospective_course_policy_elections" in e["envelope"].get("payload",{}) for e in tail):
        world=runtime.ledger.world(runtime.world_id)[1]
        require(link.get("course_results_analyst_only",[])==actual_live_course_results(world,tail),
                "GEN_LIVE_LINK_COURSE_RESULT_DIVERGENCE")
    return True

def link_actual_live_interval(runtime,handoff,prior_cycle_path,*,max_events=128):
    """Bind later generation to the same actual ledger after an explicit live mode.

    No human action is selected by the generation model. No prior-cycle
    event is rewritten. The native ledger is the durable ancestry; the
    caller retains the completed cycle/journal and separate live receipts.
    """
    store=json.loads(Path(prior_cycle_path).read_text())
    state=handoff["state"]
    require(handoff["cycle_digest"]==digest(store) and store["phase"]=="COMPLETE" and
            store["expected_owner_state"]==state and store["pending"] is None and
            store["model_call"] is None,"GEN_LIVE_LINK_PRIOR_CYCLE")
    require(runtime.verify()["valid"],"GEN_LIVE_LINK_NATIVE_CHAIN")
    events=runtime.ledger.events()
    require(events[0]["chain_hash"]==state["root"],"GEN_LIVE_LINK_ROOT")
    anchors=[i for i,e in enumerate(events) if e["chain_hash"]==state["state_hash"]]
    require(len(anchors)==1,"GEN_LIVE_LINK_MISSING_ANCESTOR")
    tail=events[anchors[0]+1:]
    require(0<len(tail)<=max_events,"GEN_LIVE_LINK_BOUNDED_ACTUAL_HISTORY")
    world=runtime.ledger.world(runtime.world_id)[1]
    require(not any(x.get("present") is True for x in world.get("neighbor_users",{}).values()),
            "GEN_LIVE_LINK_PRESENT_VISITOR")
    course_results=actual_live_course_results(world,tail)
    return detached({"root":state["root"],"actor":state["actor"],
        "prior_terminal":handoff,"resumption_chain_hash":events[-1]["chain_hash"],
        "events":_native_link_rows(tail),
        **({"course_results_analyst_only":course_results} if course_results else {}),
        "grade":"ACTUAL_LEDGER_LINK_NOT_ACTOR_RECOLLECTION_OR_HUMAN_AUTHORITY"})
