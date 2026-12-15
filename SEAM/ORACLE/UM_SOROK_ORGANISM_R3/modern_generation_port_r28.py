"""P2 recursion -> modern continuing organism, provisional sourcefree owner port.

The inherited RecursionCycle/BatchEngine still own call custody, order and
interruption holds. ConstitutiveRuntime still owns every actual world/actor
transition. A checkpoint proposes conditional actor-local policies, never
world outcomes or pre-issued future references. No remote call inside a step.
"""
from collections import Counter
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
                                               "grounds_status","operation","received_destination_source","procurement_form_source","source_material_object_ref","genesis_family","productive_witness_attention","cross_object_attention_analytic_only","acquired_object_orientations","possible_end_ref","private_rehearsal_ref","counter_due_clock","offered_price","own_care_source_ref","selected_self_meal_source","selected_feeding_source","ordinary_course_basis_ref","hypothesized_difference"})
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
    "MATERIAL_INVESTMENT":"material_investment_object","OPERATIVE_SELF":"operative_self_object",
}
_COMPARISON_OBJECT_KEYS={"RELATION":("source_form_ref","relation_ref","target_form_ref"),
                         "LIVED_AFFECT":("form_ref",),"AFFECTIVE_MOTIF":("motif_ref",),
                         "MATERIAL_INVESTMENT":("investment_ref","material_object_ref"),"OPERATIVE_SELF":("self_ref",)}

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

def contextual_meaning_candidate(packet,v,m):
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
    matches=[]
    for row in issued:
        if row["source_family"]!=family:continue
        b=row["formation_basis"]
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
    require(exact_keys(rule,("primary",),("companion","mature_companion","carrier_operation"))
            and ("carrier_operation" not in rule or rule["carrier_operation"]=="REST" and not ({"companion","mature_companion"}&set(rule)))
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
    if rule.get("carrier_operation")=="REST":
        from um_sorok_organism.private_activity_carrier import conditional_rest_choice
        return conditional_rest_choice(rule,packet)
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
RECOVERY_OPERATION="RECYCLE_OBJECT"

def title_price(v):
    return type(v) in (int,float) and isfinite(v) and v>=0

def current_course_affects(packet,actor,rows,matches):
    """Match actual co-recruited affective organizations on ONE own course.

    This is conditional nomination, not a law of affective determination.
    Neither inventory membership nor a current on another option suffices.
    Require the owner's fresh flat, nested and situated projections to agree.
    """
    if packet.get("requesting_actor") is not None or packet.get("actor",{}).get("id")!=actor:return []
    access=packet.get("accessible",{});situated=packet.get("situated",{})
    clock=access.get("world_clock");location=access.get("location")
    if (type(clock) is not int or access.get("actor")!=actor or situated.get("actor")!=actor
            or situated.get("clock")!=clock or not text(location,512)):return []
    flat=packet.get("practical_options",[]);currents=situated.get("currents",[])
    if not isinstance(flat,list) or not isinstance(currents,list):return []
    def exact_row(roster,q):
        found=[a for o in roster if isinstance(o,dict) for a in o.get("practical_alternatives",[])
               if isinstance(a,dict) and a.get("option_id")==q["option_id"]]
        return len(found)==1 and found[0]==q
    out=[]
    for q in rows:
        if (q.get("actor")!=actor or q.get("as_of_clock")!=clock or not text(q.get("project_id"),512)
                or not text(q.get("option_id"),512) or not text(q.get("operation"),80)):continue
        same=[a for a in flat if isinstance(a,dict) and a.get("option_id")==q["option_id"]]
        if (len(same)!=1 or same[0]!=q or not exact_row(packet.get("options",[]),q)
                or not exact_row(situated.get("candidate_actions",[]),q)):continue
        affects=q.get("course_affective_organizations",[])
        if not isinstance(affects,list):continue
        used=set()
        for m in matches:
            owned=[a for a in affects if isinstance(a,dict) and
                   (a.get("id")==m["ref"] if "ref" in m else
                    a.get("expectation_ref")==m["expectation_ref"] and
                    a.get("course_orientation")==m["orientation"])]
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


def current_recovery_options(packet,actor,rows):
    if packet.get("requesting_actor") is not None:return []
    access=packet.get("accessible",{});clock=access.get("world_clock");loc=access.get("location")
    if type(clock) is not int or not text(loc,512):return []
    out=[]
    for q in rows:
        w=q.get("world_request",{});ref=w.get("material_object_ref")
        if (q.get("actor")!=actor or q.get("as_of_clock")!=clock
                or q.get("operation")!=RECOVERY_OPERATION or w.get("operation")!=RECOVERY_OPERATION
                or not text(ref,512) or w.get("addressed_party_ref") is not None
                or q.get("project_id") is not None or q.get("not_world_outcome") is not True
                or q.get("grounds_status")!="ACTOR_ACCESSIBLE_OBJECT_RECOVERY_COURSE"
                or q.get("binding_status")!="PRESENT_QUALIFIED_RECOVERY_NOT_ASSENT"
                or not text(q.get("option_id"),512) or not text(q.get("opportunity_ref"),512)):
            continue
        signs=[c for c in access.get("cues",[]) if type(c) is dict and c.get("id")==q["opportunity_ref"]]
        if len(signs)!=1:continue
        sign=signs[0]
        if (sign.get("kind")!="actor_object_recovery_opportunity" or sign.get("clock")!=clock
                or sign.get("location")!=loc or sign.get("operation")!=RECOVERY_OPERATION
                or sign.get("material_object_ref")!=ref or sign.get("binding_status")!=q["binding_status"]):continue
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
    # H66 project-free terms and the inherited named course are distinct
    # actual local alternatives; neither establishes payment or performance.
    from um_sorok_organism.types import stable_id
    out=[]
    for o in rows:
        if (o.get("grounds_status")!="ACTOR_LOCAL_DEPENDENT_CARE_COURSE"
                or o.get("world_request",{}).get("material_object_ref")!=cue["dependent_care_offer_ref"]
                or o.get("world_request",{}).get("addressed_party_ref")!=cue["source_actor"]):
            continue
        if o.get("binding_status")=="OWN_CARE_COURSE_NOT_ASSENT_OR_SUCCESS":
            out.append(o)
            continue
        if o.get("binding_status")!="RECEIVED_CARE_TERMS_NOT_ASSENT_OR_FUNDING":continue
        access=packet.get("accessible",{});clock=access.get("world_clock");op=rule["action"]
        terms=cue.get("care_offer_terms");issued=packet.get("practical_options",[])
        if (packet.get("actor",{}).get("id")!=actor or access.get("actor")!=actor
                or type(clock) is not int or o.get("actor")!=actor or o.get("as_of_clock")!=clock
                or type(cue.get("clock")) is not int or cue["clock"]>clock
                or cue.get("location")!=access.get("location") or type(terms) is not dict
                or type(terms.get("offer_until")) is not int or clock>=terms["offer_until"]
                or terms.get("funding_or_future_care_not_guaranteed") is not True
                or o.get("operation")!=op or o.get("project_id") is not None
                or o.get("not_actor_self_account") is not True or o.get("not_world_outcome") is not True
                or o.get("care_offer_terms")!=terms or o.get("care_offer_cue_ref")!=cue.get("id")
                or o.get("care_child_ref")!=cue.get("care_child_ref") or not text(cue.get("id"),512)
                or o.get("world_request")!={"operation":op,"addressed_party_ref":cue["source_actor"],
                                          "material_object_ref":cue["dependent_care_offer_ref"]}
                or o.get("option_id")!=stable_id("received_care_option",{"actor":actor,"clock":clock,
                                             "operation":op,"cue":cue["id"]})
                or type(issued) is not list
                or sum(type(q) is dict and q.get("option_id")==o.get("option_id") for q in issued)!=1):
            continue
        out.append(o)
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


FOOD_SOURCE_ALTERNATIVES={
    "EAT":("selected_self_meal_source","PRESENT_SELF_MEAL_SOURCE_ALTERNATIVE","self_meal_source"),
    "FEED":("selected_feeding_source","PRESENT_FEEDING_SOURCE_ALTERNATIVE","feeding_source_option"),
}
FOOD_SOURCE_VALUES={"GIVER_HELD_FOOD","MUTUAL_AID_FOOD","SHARED_SITE_FOOD"}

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
    out=[]
    for q in rows:
        spec=FOOD_SOURCE_ALTERNATIVES.get(q.get("operation"))
        if spec is None:continue
        field,grounds,prefix=spec;source=q.get(field);ref=q.get("source_base_option_ref")
        if (source not in FOOD_SOURCE_VALUES or q.get("grounds_status")!=grounds
                or q.get("actor")!=actor or q.get("as_of_clock")!=clock or not text(ref,512)):continue
        originals=[x for x in base if x.get("option_id")==ref]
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
        if all([x for x in roster if type(x) is dict and x.get("option_id")==ident]==[q] for roster in (flat,nested)):out.append(q)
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
        if all([x for x in roster if type(x) is dict and x.get("trial_id")==ident]==[q] for roster in (flat,nested)):out.append(q)
    return out


def fresh_own_courses(packet,actor,rows,*,project_required=False):
    """Same exact current roster agreement; local linear read for many rows.

    A duplicate in ANY owner roster remains disqualifying. No retained
    index, actor state, previous-call reuse or new practical alternative.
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
    if len(needed)==1:
        # Single candidate: preserve the inexpensive direct equality path.
        ident=candidates[0]["option_id"]
        matches=[[a for a in roster if isinstance(a,dict) and a.get("option_id")==ident]
                 for roster in (flat,nested_rows(issued),nested_rows(wider))]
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
    indexes=[index(flat),index(nested_rows(issued)),index(nested_rows(wider))]
    return [q for q in candidates if all(m.get(q["option_id"])==q for m in indexes)]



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
    from um_sorok_organism.types import stable_id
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
        presence="public_notice_visible:"+ref+":"+str(clock)
        visible=[c for c in access.get("cues",[]) if type(c) is dict and c.get("id")==presence
                 and c.get("kind")=="public_notice_visible" and c.get("public_notice_ref")==ref
                 and c.get("clock")==clock and c.get("location")==here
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


def current_historical_form_exercises(packet,actor,rows,source_form_ref):
    """Bind the exact fresh native choice, not an inferred receipt."""
    from um_sorok_organism.types import stable_id, digest as native_digest
    from um_sorok_organism.historical_formation import project_free_exercise_binding,_formed_course_semantic_witness
    access=packet.get("accessible",{});situated=packet.get("situated",{});clock=access.get("world_clock")
    location=access.get("location")
    if (not text(actor,512) or not text(source_form_ref,512) or type(clock) is not int
            or not text(location,512) or packet.get("requesting_actor") is not None
            or packet.get("actor",{}).get("id")!=actor or access.get("actor")!=actor
            or situated.get("actor")!=actor or situated.get("clock")!=clock):return []
    forms=[f for f in situated.get("recruited",[]) if type(f) is dict and f.get("id")==source_form_ref]
    if len(forms)!=1 or forms[0].get("actor",actor)!=actor:return []
    form=forms[0];basis=form.get("historical_formation")
    if not isinstance(basis,dict) or not basis:return []
    basis_digest=native_digest(basis)
    projection=form.get("historical_formation_projection_witness")
    if projection is not None:
        if (type(projection) is not dict or set(projection)!={"native_digest","projected_digest"}
                or projection["projected_digest"]!=basis_digest or type(projection["native_digest"]) is not str
                or len(projection["native_digest"])!=64 or any(c not in "0123456789abcdef" for c in projection["native_digest"])):return []
        basis_digest=projection["native_digest"]
    flat=packet.get("practical_options",[]);options=packet.get("options",[])
    if type(flat) is not list or type(options) is not list:return []
    out=[]
    for alt in rows:
        if type(alt) is not dict:continue
        op=alt.get("operation");ident=alt.get("option_id")
        binding=project_free_exercise_binding(alt,actor,clock,op)
        if (not text(op,80) or op=="WAIT" or not text(ident,512) or binding is None
                or op not in form.get("enables",[]) or op not in basis.get("qualified_operations",[])):continue
        chosen=[o for o in options if type(o) is dict and o.get("action")==op]
        if len(chosen)!=1 or source_form_ref not in chosen[0].get("basis",[]):continue
        nested=[q for o in options if type(o) is dict for q in o.get("practical_alternatives",[]) if type(q) is dict]
        if any([q for q in roster if type(q) is dict and q.get("option_id")==ident]!=[alt] for roster in (flat,nested)):continue
        exercises=alt.get("historical_form_exercise_choices",[])
        if type(exercises) is not list:continue
        matches=[q for q in exercises if type(q) is dict and q.get("source_form_ref")==source_form_ref]
        if len(matches)!=1:continue
        expected={"actor":actor,"as_of_clock":clock,"location":location,"operation":op,
                  "option_ref":ident,"source_form_ref":source_form_ref,
                  "source_form_origin":form.get("origin",[]),"formation_digest":basis_digest,
                  "not_a_causal_self_explanation":True,**binding}
        if "semantic_substance_at_choice" in matches[0]:
            meaning=_formed_course_semantic_witness(form)
            if meaning is None:continue
            expected["semantic_substance_at_choice"]=meaning
        expected={"id":stable_id("project_free_formation_exercise",expected),**expected}
        if matches[0]!=expected or sum(type(q) is dict and q.get("id")==expected["id"] for q in exercises)!=1:continue
        out.append((alt,matches[0]))
    return out


def historical_destination_fallback_view(packet,*,destinations=True,procurement=False):
    """Exclude implicit historical MOVE substitution, not native possibilities.

    The local actor heuristic reads the issued options. Scope the exclusion
    by exact issued IDs as well as the typed basis on either issued roster;
    no new WAIT, route, permission, or world effect is constructed.
    """
    issued=packet.get("options",[])
    flat=packet.get("practical_options",[])
    def historical(q):
        return ((destinations and q.get("operation")=="MOVE" and q.get("grounds_status") in HISTORICAL_DESTINATION_GROUNDS)
                or (procurement and q.get("operation")=="INSPECT" and q.get("grounds_status")==PROCUREMENT_INQUIRY_GROUND))
    blocked={q.get("option_id") for q in flat if historical(q)}
    blocked.update(q.get("option_id") for row in issued if row.get("action") in ("MOVE","INSPECT")
                   for q in row.get("practical_alternatives",[]) if historical(q))
    if not blocked:return packet
    def eligible(q):
        return not historical(q) and q.get("option_id") not in blocked
    options=[]
    for row in issued:
        if row.get("action") not in ("MOVE","INSPECT") or not row.get("practical_alternatives"):
            options.append(row);continue
        alternatives=[q for q in row["practical_alternatives"] if eligible(q)]
        if alternatives:options.append({**row,"practical_alternatives":alternatives})
    result=detached(packet)
    result["options"]=detached(options)
    if "practical_options" in packet:
        result["practical_options"]=detached([q for q in flat if eligible(q)])
    return result


def valid_course_affect_matches(matches):
    return (isinstance(matches,list) and 1<=len(matches)<=4
                    and all((exact_keys(m,("ref","orientation")) and text(m["ref"],512) or
                             exact_keys(m,("expectation_ref","orientation")) and text(m["expectation_ref"],512))
                        and m["orientation"] in ("APPROACH","WITHHOLD","NO_DIRECT_TENDENCY") for m in matches)
                    and len({canonical(m) for m in matches})==len(matches)
                    and len({m["ref"] for m in matches if "ref" in m})==sum("ref" in m for m in matches))


def prospective_policy_check(rules):
    """Conditional policy over native current offers, not a schedule."""
    require(type(rules) is list and len(rules)<=8,"GEN_PROSPECTIVE_RULES")
    for rule in rules:
        require(exact_keys(rule,("scope","operation","course"),("source_ref","project_ref","location","recipient_ref","material_food_source","course_affect_matches","received_provision","received_payment"))
                and rule["scope"] in ("RELEASE","ORDINARY_COMPANY","ORDINARY_OWN")
                and text(rule["operation"],80) and rule["course"] in ("REMUNERATED_CULTURAL","OTHER")
                and all(text(rule[k]) for k in ("source_ref","project_ref","location") if k in rule),"GEN_PROSPECTIVE_RULE")
        if rule["course"]=="REMUNERATED_CULTURAL":
            require(rule["scope"]=="ORDINARY_OWN" and rule["operation"]=="SING","GEN_PROSPECTIVE_PAID_SCOPE")
        if "recipient_ref" in rule:
            require(rule["course"]=="OTHER" and rule["scope"] in ("ORDINARY_OWN","RELEASE")
                    and rule["operation"] in ("CARE","FEED") and text(rule["recipient_ref"]),"GEN_PROSPECTIVE_PARTICULAR_CARE")
        if "material_food_source" in rule:
            require("recipient_ref" in rule and rule["operation"]=="FEED" and rule["material_food_source"] in FOOD_SOURCE_VALUES,"GEN_PROSPECTIVE_FOOD_SOURCE")
        if "received_provision" in rule:
            require("recipient_ref" in rule and rule["operation"]=="FEED" and exact_keys(rule["received_provision"],("result",))
                    and rule["received_provision"]["result"] in ("SHORTFALL","FULL_DELIVERY"),"GEN_PROSPECTIVE_PROVISION_GUARD")
        if "received_payment" in rule:
            guard=rule["received_payment"]
            require(rule["course"]=="REMUNERATED_CULTURAL" and exact_keys(guard,("relation","result"))
                    and guard["relation"] in ("CURRENT","PREDECESSOR","EITHER")
                    and guard["result"] in ("SHORTFALL","FULL_PAYMENT"),"GEN_PROSPECTIVE_PAYMENT_GUARD")
        if "course_affect_matches" in rule:
            # Same selector grammar as native detailed practical policy.
            require(valid_course_affect_matches(rule["course_affect_matches"]),"GEN_PROSPECTIVE_AFFECT_MATCH")


def _prospective_affects_match(packet,row,matches):
    """Match different own affects on ONE freshly qualified course alternative."""
    q=row["option"];aid=packet["actor"]["id"];pid=q.get("project_ref");site=q.get("location")
    if not text(pid) or q.get("actor")!=aid or q.get("start_clock")!=packet["clock"]:return False
    alternatives=[x.get("course_affective_organizations",[]) for x in row.get("situated_course_alternatives",[])]
    if q.get("remunerated_period_basis"):
        alternatives=[q.get("course_affective_organizations",[])]
    def qualifies(affects):
        if not isinstance(affects,list):return False
        used=set()
        for m in matches:
            rows=[a for a in affects if isinstance(a,dict) and
                  (a.get("id")==m["ref"] if "ref" in m else a.get("expectation_ref")==m["expectation_ref"] and a.get("course_orientation")==m["orientation"])]
            if len(rows)!=1:return False
            a=rows[0];b=a.get("basis",{});ref=a.get("id")
            if (not isinstance(b,dict) or not text(ref) or not text(a.get("expectation_ref")) or ref in used or sum(isinstance(v,dict) and v.get("id")==ref for v in affects)!=1
                    or a.get("actor")!=aid or a.get("project_ref")!=pid or a.get("course_orientation")!=m["orientation"]
                    or b.get("project_ref")!=pid or b.get("location")!=site or b.get("expectation_ref")!=a.get("expectation_ref")):return False
            used.add(ref)
        return True
    return sum(qualifies(a) for a in alternatives)==1


def _received_provision_matches(row,recipient,guard):
    # The existing native receipt reader verifies actual own inspection and
    # the exact source's historical settlement, including recipient and means.
    # The source identity is conserved across the report and present offer.
    if row.get("particular_care_recipient_ref")!=recipient:return False
    for receipt in row.get("own_received_course_history",[]):
        course=receipt.get("course",{});delivery=course.get("own_material_delivery",{})
        if (course.get("status")!="ELECTED_AND_ALLOCATED" or course.get("operation")!="FEED"
                or course.get("source_ref")!=row["option"]["source_ref"]
                or not exact_keys(delivery,("requested_food_units","consumed_food_units"))):continue
        requested=delivery["requested_food_units"];consumed=delivery["consumed_food_units"]
        if (any(type(v) not in (int,float) or not isfinite(v) for v in (requested,consumed))
                or not 0<=consumed<=requested or requested<=0):continue
        if (guard["result"]=="SHORTFALL" and consumed<requested) or (guard["result"]=="FULL_DELIVERY" and consumed==requested):return True
    return False


def _received_payment_matches(row,guard):
    q=row["option"];receipts=[]
    if guard["relation"] in ("CURRENT","EITHER"):
        receipts.extend(r for r in row.get("own_received_course_history",[]) if r.get("course",{}).get("source_ref")==q["source_ref"])
    if guard["relation"] in ("PREDECESSOR","EITHER"):
        receipts.extend(r["received_predecessor_course"] for r in row.get("own_received_related_remunerated_history",[])
            if r.get("relation")=="DISTINCT_WINDOW_SAME_ACCEPTED_CULTURAL_UNDERTAKING" and r.get("current_window_ref")==q["source_ref"])
    for receipt in receipts:
        course=receipt.get("course",{});delivery=course.get("own_material_delivery",{})
        if (course.get("status")!="ELECTED_AND_ALLOCATED" or course.get("operation")!="SING"
                or not exact_keys(delivery,("wage_due_sourcefree_model","actual_paid_model","wage_arrears"))):continue
        due,paid,arrears=(delivery[k] for k in ("wage_due_sourcefree_model","actual_paid_model","wage_arrears"))
        if (any(type(v) not in (int,float) or not isfinite(v) or v<0 for v in (due,paid,arrears))
                or due<=0 or abs(due-paid-arrears)>1e-8):continue
        if (guard["result"]=="SHORTFALL" and arrears>0) or (guard["result"]=="FULL_PAYMENT" and arrears==0):return True
    return False


def bind_prospective_policy(rules,packet):
    prospective_policy_check(rules)
    selected=[]
    for rule in rules:
        matches=[]
        for row in packet.get("options",[]):
            q=row["option"]
            if (row["scope"]!=rule["scope"] or q["actor"]!=packet["actor"]["id"] or q["operation"]!=rule["operation"]
                    or q["start_clock"]!=packet["clock"] or q["days"]!=packet["days"]):continue
            if bool(q.get("remunerated_period_basis"))!=(rule["course"]=="REMUNERATED_CULTURAL"):continue
            if any(q.get(k)!=rule[k] for k in ("source_ref","project_ref","location") if k in rule):continue
            if "recipient_ref" in rule and row.get("particular_care_recipient_ref")!=rule["recipient_ref"]:continue
            if "material_food_source" in rule and row.get("particular_feeding_means",{}).get("material_food_source")!=rule["material_food_source"]:continue
            if "course_affect_matches" in rule and not _prospective_affects_match(packet,row,rule["course_affect_matches"]):continue
            if "received_provision" in rule and not _received_provision_matches(row,rule["recipient_ref"],rule["received_provision"]):continue
            if "received_payment" in rule and not _received_payment_matches(row,rule["received_payment"]):continue
            matches.append(q["option_id"])
        if len(matches)==1 and matches[0] not in selected:selected.append(matches[0])
    return selected


def policy_check(policy):
    require(exact_keys(policy,(),("actions","formation","expression","private_rehearsal","private_comparison","nondeclarative_representation","prospective_courses")),"GEN_POLICY_SHAPE")
    if "prospective_courses" in policy:prospective_policy_check(policy["prospective_courses"])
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
        require(exact_keys(rule,("action",),("option_match","project_id","speech_intent","rank_by","pool","project_course_actions","current_match","exclude_affect","course_affect_matches","recruited_form_ref","received_care_offer","title_price_ceiling","ordinary_course_trial","received_course_match","historical_form_exercise_source_ref")) and
                text(rule["action"],80),"GEN_ACTION_RULE")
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
        if "own_care_source_ref" in rule.get("option_match",{}):
            o=rule["option_match"]
            require(rule["action"]=="USE_BODILY_SUPPORT" and text(o["own_care_source_ref"],512)
                    and text(o.get("world_request",{}).get("addressed_party_ref"),512),
                    "GEN_BODILY_SUPPORT_CARE_SOURCE")
        if rule["action"]==RECOVERY_OPERATION:
            o=rule.get("option_match",{})
            require(rule.get("pool","practical_options")=="practical_options"
                    and type(o) is dict and o.get("grounds_status")=="ACTOR_ACCESSIBLE_OBJECT_RECOVERY_COURSE"
                    and type(o.get("world_request")) is dict and text(o["world_request"].get("material_object_ref"),512)
                    and "project_id" not in rule and "speech_intent" not in rule,
                    "GEN_RECOVERY_EXACT_OPTION_REQUIRED")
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
        trial_fields={"ordinary_course_basis_ref","hypothesized_difference"}&set(rule.get("option_match",{}))
        if "ordinary_course_trial" in rule or trial_fields:
            m=rule.get("option_match",{})
            require(rule.get("ordinary_course_trial") is True and rule.get("pool")=="possible_end_trials"
                    and rule["action"] in ("PRACTICE","SING") and type(m) is dict and bool(m)
                    and set(m)<={"operation","possible_end_ref","ordinary_course_basis_ref","hypothesized_difference"}
                    and m.get("operation",rule["action"])==rule["action"]
                    and all(text(v,512) for v in m.values())
                    and not ({"project_id","speech_intent","rank_by","course_affect_matches","exclude_affect","recruited_form_ref"}&set(rule)),
                    "GEN_ORDINARY_COURSE_TRIAL_SELECTOR")
        if "historical_form_exercise_source_ref" in rule:
            require(text(rule["historical_form_exercise_source_ref"],512) and rule["action"]!="WAIT"
                    and type(rule.get("option_match")) is dict and bool(rule["option_match"])
                    and rule.get("pool","practical_options")=="practical_options"
                    and set(rule)<={"action","pool","option_match","historical_form_exercise_source_ref"},
                    "GEN_HISTORICAL_FORM_EXERCISE_SELECTOR")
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
            if "counter_due_clock" in rule["option_match"]:
                require(rule["action"]=="COUNTER_MEETING" and
                        type(rule["option_match"]["counter_due_clock"]) is int and
                        rule["option_match"]["counter_due_clock"]>=0 and
                        rule.get("pool","practical_options")=="practical_options",
                        "GEN_COUNTER_MEETING_MATCH")
        if "current_match" in rule:
            m=rule["current_match"]
            require(isinstance(m,dict) and bool(m) and set(m)<={"action","kind","ref"} and
                    all(text(v,120) for v in m.values()),"GEN_CURRENT_MATCH")
        if "course_affect_matches" in rule:
            matches=rule["course_affect_matches"]
            require("option_match" in rule and rule.get("pool","practical_options")=="practical_options"
                    and valid_course_affect_matches(matches),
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
    "EXERCISED_MATERIAL_CONCERN_FORMATION":("historically_exercised_material_concern_sources","exercised_material_concern_ref"),
}


# M1 JOB23, reconciled with the C65 exact-world and intervening-receipt grammar.
COMPOUND_EXERCISED_POWER_KINDS=frozenset(("EXERCISED_AFFECT_FORMATION",
    "EXERCISED_COREGULATION_FORMATION","EXERCISED_CULTURAL_INQUIRY_FORMATION"))

def compound_exercised_power_sources(v,packet,e,actor,current):
    """Bind separately owned already-issued receipts, not new capacities."""
    if "additional_power_matches" not in v:return {}
    matches=v["additional_power_matches"]
    if type(matches) is not list or not 1<=len(matches)<=3:return None
    result={}
    for m in matches:
        if (not exact_keys(m,("kind","source_ref","prior_episode_ref"))
                or m["kind"] not in COMPOUND_EXERCISED_POWER_KINDS
                or not text(m["source_ref"],512) or not text(m["prior_episode_ref"],512)):return None
        packet_field,basis_field=EXERCISED_POWER_SOURCE_FIELDS[m["kind"]]
        if basis_field in result:return None
        rows=[q for q in packet.get(packet_field,[]) if type(q) is dict
              and q.get("id")==m["source_ref"] and q.get("episode_ref")==m["prior_episode_ref"]]
        if len(rows)!=1:return None
        q=rows[0]
        if (q.get("actor")!=actor or q.get("as_of_clock")!=e["clock"]
                or q.get("location")!=e.get("location") or not text(q.get("event_ref"),512)
                or q["event_ref"]==current):return None
        # Portable affect remains a distinct local-receiving contract.
        if "cross_setting_exercised_symbolic_affect" in q:return None
        if basis_field=="exercised_coregulation_source_ref":
            from um_sorok_organism.co_regulation_history import compound_coregulation_dependencies
            if compound_coregulation_dependencies(q) is None:return None
        elif any(k in q for k in ("joined_particular_affect","contrasted_particular_call_sources","particular_unfinished_call")):return None
        result[basis_field]=q
    return result


def exact_material_concern_source(v,packet,e,refs):
    """One already issued material-concern exercise, not acquired skill."""
    m=v.get("additional_material_concern_match")
    if (not exact_keys(m,("source_ref","prior_episode_ref"))
            or not all(text(x,512) for x in m.values()) or "new_undertaking" in v):return None
    rows=[q for q in packet.get("historically_exercised_material_concern_sources",[])
          if isinstance(q,dict) and q.get("id")==m["source_ref"] and q.get("prior_episode_ref")==m["prior_episode_ref"]]
    if len(rows)!=1:return None
    q=rows[0]
    if (q.get("receiving_operation")!=e.get("own_action") or q.get("source_operation")==e.get("own_action")
            or q.get("receiving_location")!=e.get("location")
            or (e.get("own_practical_selection") or {}).get("selected_project_refs")!=[]
            or q.get("not_transferred_skill_or_inferred_motive") is not True
            or not all(text(q.get(k),512) for k in ("id","source_investment_ref","source_material_object_ref","orientation","prior_episode_ref","source_operation","source_location"))
            or type(q.get("current_sign_refs")) is not list or not all(text(x,512) for x in q["current_sign_refs"])
            or not set(q["current_sign_refs"])&set(refs)):return None
    return q

TYPED_FORMATION_OFFERS = {
    "PROJECT_REFUNCTIONING": ("historically_possible_project_refunctionings",),
    **{kind:(fields[0],) for kind,fields in EXERCISED_POWER_SOURCE_FIELDS.items()},
    "CARE_ORIENTATION": ("historically_possible_co_regulation","historically_possible_plural_care"),
    "CARE_REVISION": ("historically_possible_co_regulation_revision",),
    "CARE_REOPENING": ("historically_possible_reopened_care",),
    "ORDINARY_COURSE_END": ("historically_possible_ordinary_course_ends",),
    "ORDINARY_COURSE_TAKEUP": ("historically_possible_ordinary_course_takeups",),
    "AGGREGATE_PRACTICE_FORMATION": ("historically_possible_aggregate_practice_formations",),
    "DELAYED_APPRAISAL": ("historically_possible_delayed_appraisals",),
    "COURSE_AFFECT_REVISION": ("historically_possible_course_affect_revisions",),
    "ACTIVITY_AFFECT": ("historically_possible_activity_affects",
                        "historically_possible_self_expression_affects"),
    "LIVED_FORM_AFFECT": ("historically_possible_lived_affects",),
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
    "AFFECT_PLAY_MEANING": ("historically_possible_affect_play_meanings",),
    "INCIDENTAL_OBJECT_END": ("historically_possible_incidental_goods",),
    "RECURRENT_ROUTINE": ("historically_possible_recurrent_routines",),
    "RECURRENT_ROUTINE_REVISION": ("historically_possible_routine_revisions",),
    "ROUTINE_REVISION": ("historically_possible_routine_revisions",),
    "WORK_CARE_CONCERN": ("historically_possible_work_care_concerns",),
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
            and (kind!="WORK_CARE_CONCERN" or bool(tendencies)),"GEN_CONCERN_TENDENCIES")
    if project:
        u=v["undertaking"]
        require(exact_keys(u,("id","object","motive"),("priority",)) and
                text(u["id"],120) and text(u["object"]) and text(u["motive"]),
                "GEN_CONCERN_UNDERTAKING")
        if "priority" in u:
            x=u["priority"]
            require(type(x) in (int,float) and isfinite(x) and 0<=x<=1,"GEN_CONCERN_PRIORITY")

def historical_concern_candidate(kind,q,v,packet):
    # Unique fresh actor-local offer only; no invented receipt or scope.
    e=packet.get("experience",{})
    if not text(e.get("ref"),512) or e.get("actor")!=packet.get("actor",{}).get("id"):
        return None
    form=detached(v["form"]);means=list(HISTORICAL_CONCERN_MEANS[kind])
    activity=None;project=detached(v.get("undertaking"))
    if kind=="WORK_CARE_CONCERN":
        key="work_care_basis_ref";target=q["recipient_ref"]
        cues=[q["care_sign_ref"],q["recipient_presence_ref"]]
        prior=[q["work_episode_ref"]];activity=q["project_refs"]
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
    if activity is not None:c["activity_refs"]=activity
    if project is not None:c["new_undertaking"]={**project,"means":means}
    return detached(c)


def exercised_power_meaning_check(kind,v):
    # Optional native ADD_FORM and distinct undertaking. The owner, not
    # this carrier, qualifies actual exercised means and enduring standing.
    optional=("new_undertaking","source_relation","additional_ingredient_matches","intervening_other_activity_ref","intervening_block_ref","intervening_partial_ref","additional_power_matches","additional_material_concern_match","activity_refs") if kind=="EXERCISED_FORM_CONTINUATION" else (() if kind=="EXERCISED_MATERIAL_CONCERN_FORMATION" else ("new_undertaking",))
    require(exact_keys(v,("form","receiving_signs"),optional),"GEN_EXERCISED_POWER_AUGMENT")
    if "source_relation" in v:
        require(v["source_relation"]=="DERIVED_FROM","GEN_EXERCISED_FORM_RELATION")
    if "activity_refs" in v:
        a=v["activity_refs"]
        require(kind=="EXERCISED_FORM_CONTINUATION" and type(a) is list and 1<=len(a)<=8
                and all(text(x,512) for x in a) and len(set(a))==len(a),
                "GEN_EXERCISED_POWER_ACTIVITY_REFS")
    if "additional_ingredient_matches" in v:
        m=v["additional_ingredient_matches"]
        require(kind=="EXERCISED_FORM_CONTINUATION" and type(m) is list and 0<=len(m)<=7
                and all(exact_keys(x,("source_form_ref","actual_use_ref")) and all(text(y,512) for y in x.values()) for x in m)
                and len({x["source_form_ref"] for x in m})==len(m),"GEN_EXACT_EXERCISED_INGREDIENTS")
    if "additional_power_matches" in v:
        m=v["additional_power_matches"]
        require(kind=="EXERCISED_FORM_CONTINUATION" and type(m) is list and 1<=len(m)<=3
            and all(exact_keys(x,("kind","source_ref","prior_episode_ref"))
                and x["kind"] in COMPOUND_EXERCISED_POWER_KINDS
                and text(x["source_ref"],512) and text(x["prior_episode_ref"],512) for x in m)
            and len({x["kind"] for x in m})==len(m),"GEN_COMPOUND_POWER_MATCHES")
    if "additional_material_concern_match" in v:
        m=v["additional_material_concern_match"]
        require(kind=="EXERCISED_FORM_CONTINUATION" and "new_undertaking" not in v
                and exact_keys(m,("source_ref","prior_episode_ref"))
                and all(text(x,512) for x in m.values()),"GEN_EXACT_MATERIAL_CONCERN_MATCH")
    if "intervening_other_activity_ref" in v:
        require("additional_ingredient_matches" in v and text(v["intervening_other_activity_ref"],512),"GEN_EXACT_INTERVENING_OTHER")
    if "intervening_block_ref" in v:
        require("additional_ingredient_matches" in v and text(v["intervening_block_ref"],512),"GEN_EXACT_INTERVENING_BLOCK")
    if "intervening_partial_ref" in v:
        require("additional_ingredient_matches" in v and text(v["intervening_partial_ref"],512),"GEN_EXACT_INTERVENING_PARTIAL")
    f=v["form"]
    require(exact_keys(f,("id","kind","content","cues","enables","scope"),
                       ("access","strength","tendencies")) and text(f["id"],120)
            and f["kind"] in (("MEDIATOR","TENSION","RELATIONAL_INVESTMENT","PRACTICE") if kind in ("EXERCISED_FORM_CONTINUATION","EXERCISED_MATERIAL_CONCERN_FORMATION") else ("MEDIATOR","TENSION","RELATIONAL_INVESTMENT"))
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

def _intervening_other_activity_receipt_valid(row):
    if not isinstance(row,dict):return False
    pr=row.get("personal_receipt")
    if not isinstance(pr,dict):return False
    r=pr.get("receipt")
    if not isinstance(r,dict) or type(r.get("clock")) is not int:return False
    if not all(text(r.get(k),512) for k in ("actor","source_actor","sign_kind","sign_ref","event_ref","experience_ref","location")):
        return False
    kind=r["sign_kind"]
    if not kind.startswith("performed_"):return False
    if kind=="performed_make_object":
        return text(pr.get("received_object_ref"),512)
    from um_sorok_organism.material_objects import ORDINARY_OBJECT_ACTIONS
    if kind[10:].upper() in ORDINARY_OBJECT_ACTIONS:
        v=pr.get("received_ordinary_act")
        return (text(pr.get("received_object_ref"),512) and isinstance(v,dict)
            and text(v.get("act_ref"),512) and isinstance(v.get("surface"),dict) and bool(v["surface"])
            and text(v.get("source_actor_as_received"),512)
            and v.get("source_actor_as_received")==r["source_actor"]
            and v.get("modality")==pr.get("modality")
            and v.get("not_own_act_or_other_motive_inferred") is True)
    return True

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
    elif kind=="EXERCISED_MATERIAL_CONCERN_FORMATION":
        if (not text(q.get("id"),512) or not text(q.get("prior_episode_ref"),512)
                or not text(q.get("source_investment_ref"),512) or not text(q.get("source_operation"),80)
                or q.get("receiving_operation")!=e.get("own_action") or q.get("source_operation")==q.get("receiving_operation")
                or q.get("receiving_location")!=e.get("location")
                or (e.get("own_practical_selection") or {}).get("selected_project_refs")!=[]
                or type(q.get("current_sign_refs")) is not list or not q["current_sign_refs"]
                or not all(text(x,512) for x in q["current_sign_refs"])
                or "new_undertaking" in v or v["form"]["enables"]!=[q["receiving_operation"]]
                or v["form"]["scope"]!={"locations":[e.get("location")]}):return None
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
    if kind=="EXERCISED_MATERIAL_CONCERN_FORMATION" and not set(refs)&set(q["current_sign_refs"]):return None
    if kind=="EXERCISED_FORM_CONTINUATION" and q.get("actual_use_kind")=="EXPLICIT_PROJECT_FREE_FORM_EXERCISE":
        if ("new_undertaking" in v or q.get("exercised_operation")==e.get("own_action")
                or not set(v["form"]["enables"])<={e.get("own_action")}
                or v["form"]["scope"].get("locations")!=[e.get("location")]):return None
    field=EXERCISED_POWER_SOURCE_FIELDS[kind][1]
    basis={"experience_ref":e["ref"],"cue_refs":refs,"source_form_refs":[]}
    c={"kind":"ADD_FORM","form":detached(v["form"]),"formation_basis":basis,
       **({"new_undertaking":detached(v["new_undertaking"])} if "new_undertaking" in v else {})}
    if kind=="EXERCISED_FORM_CONTINUATION":
        fid=q["source_form_ref"]
        basis.update(prior_episode_refs=[q["prior_episode_ref"]],source_form_refs=[fid],
                     exercised_form_source_refs=[fid])
        exact=any(k in v for k in ("additional_ingredient_matches","additional_power_matches","additional_material_concern_match"))
        if q.get("requires_exact_circulation_binding") is True and not exact:return None
        if exact:
            roster=packet.get("historically_exercised_formation_sources",[]);rows=[q]
            for match in v.get("additional_ingredient_matches",[]):
                hits=[x for x in roster if isinstance(x,dict) and all(x.get(k)==y for k,y in match.items())]
                if len(hits)!=1:return None
                rows.append(hits[0])
            if (any(not all(text(x.get(k),512) for k in ("source_form_ref","actual_use_ref","actual_use_occurrence_ref","actual_receiving_occurrence_ref","prior_episode_ref")) for x in rows)
                    or any(x["actual_receiving_occurrence_ref"]!=q["actual_receiving_occurrence_ref"] for x in rows)
                    or any(len({x[k] for x in rows})!=len(rows) for k in ("source_form_ref","actual_use_ref","actual_use_occurrence_ref","prior_episode_ref"))
                    or c["form"]["scope"]!={"locations":[e.get("location")]}
                    or set(c["form"]["enables"])|{t["action"] for t in c["form"].get("tendencies",[])}!={e.get("own_action")}):return None
            selected_projects=(e.get("own_practical_selection") or {}).get("selected_project_refs")
            if "new_undertaking" in v and (not selected_projects or any(x.get("actual_use_kind")=="EXPLICIT_PROJECT_FREE_FORM_EXERCISE" for x in rows)):return None
            refs=[x["source_form_ref"] for x in rows]
            basis.update(prior_episode_refs=[x["prior_episode_ref"] for x in rows],source_form_refs=refs,
                exercised_form_source_refs=refs,exercised_formation_use_refs=[x["actual_use_ref"] for x in rows],
                exact_exercised_world_occurrence_refs={x["source_form_ref"]:x["actual_use_occurrence_ref"] for x in rows},
                exact_receiving_world_occurrence_ref=q["actual_receiving_occurrence_ref"],
                retain_named_prior_episode_witnesses=True,retain_current_receipt_witness=True)
            powers=compound_exercised_power_sources(v,packet,e,a,current)
            if powers is None or len(rows)+len(powers)>8:return None
            for key,power in powers.items():
                eps,fs=[power["episode_ref"]],[]
                if key=="exercised_coregulation_source_ref":
                    from um_sorok_organism.co_regulation_history import compound_coregulation_dependencies
                    eps,fs=compound_coregulation_dependencies(power)
                if set(eps)&set(basis["prior_episode_refs"]) or set(fs)&set(basis["source_form_refs"]):return None
                basis["prior_episode_refs"].extend(eps)
                # Do not label the call-affect constituents as independently exercised forms.
                basis["source_form_refs"]=basis["source_form_refs"]+fs
                basis[key]=power["id"]
            if "additional_material_concern_match" in v:
                mat=exact_material_concern_source(v,packet,e,basis["cue_refs"])
                if mat is None or mat["prior_episode_ref"] in basis["prior_episode_refs"] or len(rows)+len(powers)+1>8:return None
                basis["prior_episode_refs"].append(mat["prior_episode_ref"])
                basis["exercised_material_concern_ref"]=mat["id"]
            if len(basis["prior_episode_refs"])>16 or len(basis["source_form_refs"])>16:return None
            if "intervening_other_activity_ref" in v:
                ref=v["intervening_other_activity_ref"]
                hits=[[x for x in row.get("available_intervening_other_activities",[]) if isinstance(x,dict) and x.get("id")==ref] for row in rows]
                if not all(len(h)==1 and _intervening_other_activity_receipt_valid(h[0]) for h in hits):return None
                basis["exact_intervening_other_activity_ref"]=ref
            if "intervening_block_ref" in v:
                ref=v["intervening_block_ref"]
                hits=[[x for x in row.get("available_intervening_blocks",[]) if isinstance(x,dict) and x.get("id")==ref] for row in rows]
                if not all(len(h)==1 for h in hits):return None
                pr=hits[0][0].get("personal_receipt")
                if not isinstance(pr,dict):return None
                ep=pr.get("episode_ref")
                if (not text(ep,512) or ep in basis["prior_episode_refs"]
                        or any(h[0]!=hits[0][0] for h in hits)
                        or type(pr.get("clock")) is not int
                        or pr.get("own_status")!="BLOCKED"
                        or not all(text(pr.get(k),512) for k in ("actor","event_ref","experience_ref","location","operation","own_sign_ref"))):
                    return None
                basis["prior_episode_refs"].append(ep)
                basis["exact_intervening_block_ref"]=ref
            if "intervening_partial_ref" in v:
                ref=v["intervening_partial_ref"]
                hits=[x for row in rows for x in row.get("available_intervening_partials",[]) if x.get("id")==ref]
                if len(hits)!=1:return None
                ep=hits[0].get("personal_receipt",{}).get("episode_ref")
                if not text(ep,512) or ep in basis["prior_episode_refs"]:return None
                basis["prior_episode_refs"].append(ep)
                basis["exact_intervening_partial_ref"]=ref
        if "source_relation" in v:
            c["source_links"]=[{"source_form_ref":fid,"relation":v["source_relation"]}]
        if "activity_refs" in v:
            activity=v["activity_refs"]
            selected=(e.get("own_practical_selection") or {}).get("selected_project_refs")
            current_selected_required=(exact or
                q.get("actual_use_kind")=="EXPLICIT_PROJECT_FREE_FORM_EXERCISE" or
                (any(k in q for k in ("source_location","receiving_location")) and
                 q.get("source_location")!=q.get("receiving_location")))
            if (type(activity) is not list or not 1<=len(activity)<=8
                    or any(not text(x,512) for x in activity) or len(set(activity))!=len(activity)
                    or (current_selected_required and
                        (type(selected) is not list or not set(activity)<=set(selected)))):
                return None
            c["activity_refs"]=list(activity)
    else:
        basis.update(prior_episode_refs=[q["prior_episode_ref"] if kind=="EXERCISED_MATERIAL_CONCERN_FORMATION" else q["episode_ref"]],**{field:q["id"]})
        if kind=="EXERCISED_COREGULATION_FORMATION" and "joined_particular_affect" in q:
            join=q["joined_particular_affect"]
            if (not isinstance(join,dict) or not text(join.get("form_ref"),512)
                    or join.get("origin_event_ref")!=q.get("event_ref")
                    or join.get("origin_experience_ref")!=q.get("experience_ref")):return None
            basis["source_form_refs"]=[join["form_ref"]]
        if kind=="EXERCISED_COREGULATION_FORMATION" and "contrasted_particular_call_sources" in q:
            parts=q["contrasted_particular_call_sources"]
            if (type(parts) is not list or len(parts)!=2 or any(not isinstance(x,dict) or not text(x.get("episode_ref"),512)
                    or not isinstance(x.get("joined_particular_affect"),dict) or not text(x["joined_particular_affect"].get("form_ref"),512) for x in parts)):
                return None
            basis["prior_episode_refs"]=[x["episode_ref"] for x in parts]
            basis["source_form_refs"]=[x["joined_particular_affect"]["form_ref"] for x in parts]
            if len(set(basis["prior_episode_refs"]))!=2 or len(set(basis["source_form_refs"]))!=2:return None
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

def native_material_comparison_digest(record):
    from um_sorok_organism.types import digest as native_digest
    return native_digest(record)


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
    from um_sorok_organism.private_activity_carrier import rest_packet
    if (not text(a) or not text(event,512) or e.get("actor")!=a
            or (e.get("own_action")!="WAIT" and not rest_packet(packet,rec))
            or (e.get("own_action")=="WAIT" and rec.get("concurrent_carrier_operation") is not None) or e.get("status")!="PERFORMED" or e.get("participated") is not True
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
        if witness.get("kind")=="PRIVATE_RELATION_OBJECT":
            rec=packet.get("actual_private_rehearsal_analyst_only") or {}
            if (not text(witness.get("comparison_ref"),512) or rec.get("id")!=witness["comparison_ref"]
                    or receipt.get("private_comparison_ref")!=rec["id"] or rec.get("event_ref")!=event
                    or rec.get("actor")!=a or rec.get("experience_ref")!=e["ref"]):return None
        elif witness.get("kind")=="RENEWED_NONDECLARATIVE_FORMATIVE_SOURCES":
            # Bind the fresh owner receipt; leave historical standing and
            # the original two-source comparison to native admission.
            if current_nondeclarative_sources(packet) is None:return None
            rec=packet.get("actual_private_rehearsal_analyst_only") or {}
            fresh=b.get("current_witness",{})
            ref=witness.get("representation_ref")
            origin=witness.get("origin_representation_ref")
            if (not text(ref,512) or not text(origin,512) or origin==ref
                    or rec.get("id")!=ref or receipt.get("nondeclarative_representation_ref")!=ref
                    or rec.get("actor")!=a or rec.get("event_ref")!=event
                    or rec.get("experience_ref")!=e["ref"] or rec.get("clock")!=e.get("clock")
                    or rec.get("location")!=e["location"] or e.get("own_action")!="WAIT"
                    or e.get("status")!="PERFORMED" or e.get("participated") is not True
                    or rec.get("private_activity_not_new_world_event") is not True
                    or rec.get("no_inner_speech_or_verified_memory") is not True
                    or witness.get("not_conscious_relation_object") is not True
                    or receipt.get("received_signs")!=[] or "private_comparison_ref" in receipt
                    or fresh.get("kind")!="NONDECLARATIVE_REPRESENTATION"
                    or fresh.get("representation_ref")!=ref or fresh.get("representation_digest")!=digest(rec)
                    or fresh.get("location")!=e["location"]
                    or fresh.get("not_declarative_memory_or_new_world_sign") is not True
                    or witness.get("source_form_ref")!=b.get("source_form_ref")
                    or witness.get("target_form_ref")!=b.get("target_form_ref")):return None
            rows=rec.get("representation_sources")
            companion=rec.get("mature_memory_companion")
            if (type(rows) is not list or len(rows) not in (1,2)
                    or any(type(row) is not dict or row.get("actor")!=a
                           or type(row.get("source")) is not dict
                           or row["source"].get("actor")!=a for row in rows)):return None
            forms=[row["source"].get("form_ref") for row in rows]
            events=[row["source"].get("event_ref") for row in rows]
            if companion is not None:
                if (type(companion) is not dict or companion.get("actor")!=a or len(rows)!=1
                        or companion.get("later_memory_not_early_trace_recollection") is not True
                        or type(companion.get("memory_option")) is not dict):return None
                forms.append(companion.get("form_ref"))
                events.append(companion["memory_option"].get("memory_event_ref"))
            if (len(forms)!=2 or not all(text(x,512) for x in forms+events)
                    or len(set(forms))!=2 or len(set(events))!=2
                    or b.get("target_form_ref") not in forms
                    or forms!=witness.get("source_forms") or forms!=fresh.get("source_forms")
                    or events!=witness.get("source_events") or events!=fresh.get("source_events")):return None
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
        elif b.get("source_kind")=="RECEIVED_PARTICULAR_CARE":
            src=b.get("received_care_affect_source");scope=b.get("received_care_affect_scope")
            if type(src) is not dict or type(scope) is not dict:return None
            op=e.get("own_action");sign=b.get("current_cue_ref")
            expected={"RECEIVED_CARE":"performed_care","RECEIVED_FEEDING":"performed_feed"}.get(op)
            if (expected is None or e.get("participated") is not True or e.get("felt_effect")!="SOMATIC_CARE_CANDIDATE"
                    or b.get("private_comparison_ref") is not None or b.get("object_affect_ref") is not None
                    or src.get("received_sign_ref")!=sign or src.get("location")!=e.get("location")
                    or scope!={"giver_ref":src.get("giver_ref"),"location":src.get("location")}
                    or not text(src.get("giver_ref"),512) or src["giver_ref"]==a
                    or src.get("not_cause_love_consent_or_future_availability") is not True
                    or not any(type(c) is dict and c.get("id")==sign and c.get("kind")==expected
                        and c.get("source_actor")==src["giver_ref"] for c in e.get("perceived_cues",[]))):return None
        elif b.get("source_kind")=="ADDRESSED_SELF_ENCOUNTER":
            src=b.get("addressed_self_encounter");scope=b.get("addressed_self_affect_scope")
            path=packet.get("evidence_path",{})
            if type(src) is not dict or type(scope) is not dict:return None
            prior=src.get("own_address");current=src.get("received_later_address")
            if (type(prior) is not dict or type(current) is not dict
                    or src.get("actor")!=a or prior.get("actor")!=a or current.get("actor")!=a
                    or current.get("event_ref")!=event or current.get("experience_ref")!=e["ref"]
                    or current.get("clock")!=e["clock"] or current.get("location")!=e["location"]
                    or type(prior.get("clock")) is not int or prior["clock"]>=current["clock"]
                    or current.get("kind")!="RECEIVED_ADDRESS_FROM_OTHER"
                    or prior.get("kind")!="OWN_SELECTED_PRIVATE_PRODUCT_ADDRESS"
                    or prior.get("other_ref")!=current.get("other_ref")
                    or prior.get("location")!=current.get("location")
                    or scope.get("self_ref")!=src.get("self_ref") or scope.get("other_ref")!=current.get("other_ref")
                    or scope.get("location")!=current.get("location")
                    or current not in path.get("addressed_self_expression_analytic_only",[])
                    or src.get("received_address_path_digest")!=native_material_comparison_digest(path)
                    or b.get("current_cue_ref")!=current.get("sign_ref")
                    or b.get("private_comparison_ref") is not None or b.get("object_affect_ref") is not None
                    or e.get("own_action") is not None or e.get("status")!="OBSERVED"
                    or b.get("not_automatic_self_revision_or_relational_permission") is not True
                    or not any(type(c) is dict and c.get("id")==current.get("sign_ref")
                        and c.get("kind")=="performed_speak" and c.get("source_actor")==current.get("other_ref")
                        and c.get("lexical_acquisition_route")=="VOLUNTARILY_ADDRESSED_TO_SELF"
                        for c in e.get("perceived_cues",[]))):return None
        elif b.get("source_kind")=="PRIVATE_SELF_COMPARISON":
            if not _current_actual_comparison(packet,b.get("private_comparison_ref")):return None
            rec=packet["actual_private_rehearsal_analyst_only"]
            opts=[s.get("option") for s in rec["comparison_sources"] if type(s) is dict]
            src=b.get("private_self_comparison_basis");scope=b.get("self_affect_scope")
            if len(opts)!=2 or any(type(o) is not dict for o in opts) or type(src) is not dict or type(scope) is not dict:return None
            targets=[o["operative_self_object"] for o in opts if "operative_self_object" in o]
            if (len(targets)!=1 or type(targets[0]) is not dict or targets[0]!=b.get("operative_self_object")
                    or src.get("operative_self_object")!=targets[0] or src.get("comparison_ref")!=rec.get("id")
                    or src.get("comparison_digest")!=native_material_comparison_digest(rec)
                    or src.get("event_ref")!=event or src.get("experience_ref")!=e["ref"]
                    or src.get("actor")!=a or src.get("self_ref")!=targets[0].get("self_ref")
                    or scope.get("self_ref")!=targets[0].get("self_ref")
                    or scope.get("location")!=targets[0].get("origin_location")
                    or scope.get("operation")!=targets[0].get("operation")
                    or b.get("not_automatic_self_revision_or_conscious_knowledge") is not True
                    or rec.get("realization_mode")!="ACTOR_LIMITED_SELF_LANGUAGE"
                    or b.get("object_affect_ref") is not None or b.get("current_cue_ref") is not None
                    or e.get("own_action")!="WAIT" or e.get("status")!="PERFORMED" or e.get("participated") is not True):return None
        elif b.get("source_kind")=="PRIVATE_COMPARISON":
            if not _current_actual_comparison(packet,b.get("private_comparison_ref")):return None
            rec=packet["actual_private_rehearsal_analyst_only"]
            opts=[s.get("option") for s in rec["comparison_sources"] if type(s) is dict]
            if len(opts)!=2 or any(type(o) is not dict for o in opts):return None
            addressed=[o for o in opts if "received_event_memory" in o and "lived_affect_object" in o]
            if addressed or "remembered_addressed_affect_source" in b:
                src=b.get("remembered_addressed_affect_source");scope=b.get("remembered_addressed_affect_scope")
                if (len(addressed)!=1 or type(src) is not dict or type(scope) is not dict
                        or rec.get("realization_mode")!="ACTOR_LIMITED_SELF_LANGUAGE"
                        or src.get("comparison_ref")!=rec.get("id") or src.get("comparison_digest")!=native_material_comparison_digest(rec)
                        or b.get("comparison_digest")!=native_material_comparison_digest(rec)
                        or b.get("not_generalized_presence_or_relational_permission") is not True
                        or b.get("current_cue_ref") is not None or e.get("own_action")!="WAIT"
                        or e.get("status")!="PERFORMED" or e.get("participated") is not True):return None
                target=addressed[0];other=next(o for o in opts if o is not target)
                obj=target["lived_affect_object"];mem=target["received_event_memory"];field=src.get("received_social_field")
                if (type(obj) is not dict or type(mem) is not dict or type(field) is not dict
                        or b.get("private_affect_object")!=obj or b.get("object_affect_ref")!=obj.get("form_ref")
                        or scope.get("parent_affect_ref")!=obj.get("form_ref") or scope.get("other_ref")!=mem.get("source_actor")
                        or scope.get("location")!=e.get("location") or scope.get("not_objective_absence_or_a_new_encounter") is not True
                        or src.get("address_memory_ref")!=target.get("memory_ref") or src.get("address_memory_witness")!=mem
                        or src.get("companion_memory_ref")!=other.get("memory_ref")
                        or any(c.get("kind")=="coactor_present" and c.get("source_actor")==scope.get("other_ref")
                               for c in e.get("perceived_cues",[]) if type(c) is dict)
                        or scope.get("other_ref") in field.get("perceived_other_refs",[])
                        or "addressed_self_affect_scope" in b):return None
            material=[o["material_investment_object"] for o in opts if "material_investment_object" in o]
            if material or "material_investment_object" in b or "material_investment_objects" in b:
                if (len(material) not in (1,2) or any(type(o) is not dict for o in material)
                        or rec.get("realization_mode")!="ACTOR_LIMITED_SELF_LANGUAGE"
                        or b.get("comparison_digest")!=native_material_comparison_digest(rec)
                        or b.get("not_automatic_material_revision_or_end") is not True
                        or b.get("object_affect_ref") is not None or b.get("current_cue_ref") is not None
                        or e.get("own_action")!="WAIT" or e.get("status")!="PERFORMED" or e.get("participated") is not True
                        or any(o.get("affect_ref") is not None or any(k in o for k in ("relation_object","lived_affect_object","affective_motif_object")) for o in opts)):return None
                if len(material)==1:
                    if material[0]!=b.get("material_investment_object") or "material_investment_objects" in b:return None
                else:
                    ids=[o.get("investment_ref") for o in material]
                    objects=[o.get("material_object_ref") for o in material]
                    scope=b.get("material_affect_scope")
                    if (not all(type(x) is str and x for x in ids+objects) or ids[0]==ids[1]
                            or material!=b.get("material_investment_objects") or "material_investment_object" in b
                            or type(scope) is not dict or scope.get("paired_investment_refs")!=ids
                            or b.get("not_resolution_of_material_orientations") is not True):return None
                    if objects[0]==objects[1]:
                        if scope!={"material_object_ref":objects[0],"paired_investment_refs":ids}:return None
                    else:
                        matches=[]
                        for i,j in ((0,1),(1,0)):
                            ancestry=material[i].get("cross_object_play_source")
                            if (type(ancestry) is dict and ancestry.get("prior_investment_ref")==ids[j]
                                    and ancestry.get("prior_investment_digest")==material[j].get("investment_digest")
                                    and ancestry.get("source_material_object_ref")==objects[j]):
                                matches.append((i,ancestry))
                        if len(matches)!=1:return None
                        i,ancestry=matches[0]
                        if (scope!={"material_object_ref":objects[i],"paired_investment_refs":ids,"cross_object_ancestry":ancestry}
                                or b.get("not_equivalence_or_transferred_value") is not True):return None
        elif b.get("source_kind")=="NONDECLARATIVE_REPRESENTATION":
            # A separately optional valuation of an actual represented
            # earlier affect. No new sign, recalled proposition or project.
            rec=packet.get("actual_private_rehearsal_analyst_only") or {}
            if (not text(rec.get("id"),512) or b.get("private_comparison_ref")!=rec["id"]
                    or rec.get("actor")!=a or rec.get("event_ref")!=event
                    or rec.get("experience_ref")!=e["ref"] or rec.get("clock")!=e["clock"]
                    or rec.get("location")!=e["location"]
                    or e.get("own_action")!="WAIT" or e.get("status")!="PERFORMED"
                    or e.get("participated") is not True
                    or rec.get("private_activity_not_new_world_event") is not True
                    or rec.get("no_inner_speech_or_verified_memory") is not True
                    or b.get("representation_digest")!=digest(rec)
                    or b.get("no_new_world_sign_or_proposition") is not True
                    or b.get("current_cue_ref") is not None):return None
            rows=rec.get("representation_sources")
            if (type(rows) is not list or len(rows) not in (1,2)
                    or any(type(row) is not dict or row.get("actor")!=a
                           or type(row.get("source")) is not dict
                           or row["source"].get("actor")!=a for row in rows)):return None
            objects=[row["source"] for row in rows if row["source"].get("source_kind")=="TYPED_AFFECT"]
            if (len(objects)!=1 or not text(objects[0].get("form_ref"),512)
                    or b.get("object_affect_ref")!=objects[0]["form_ref"]
                    or not b.get("cue_terms")
                    or b["cue_terms"]!=objects[0].get("analyst_source_terms_not_actor_words")):return None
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

ORDINARY_HISTORICAL_CONSTRUCTS=frozenset(("ORDINARY_COURSE_END","ORDINARY_COURSE_TAKEUP","AGGREGATE_PRACTICE_FORMATION"))


def ordinary_historical_meaning_check(kind,v):
    # Only semantic augmentation. All source identity, operation, sign and
    # local scope are lowered from the one fresh native owner offer.
    if kind=="ORDINARY_COURSE_END":
        require(exact_keys(v,("possible_object",),("cue_terms",)) and text(v["possible_object"])
                and type(v.get("cue_terms",[])) is list and len(v.get("cue_terms",[]))<=12
                and all(text(k,80) for k in v.get("cue_terms",[])),"GEN_ORDINARY_END_MEANING")
    elif kind=="ORDINARY_COURSE_TAKEUP":
        require(v=={},"GEN_ORDINARY_TAKEUP_EXACT")
    else:
        require(exact_keys(v,("form",),("recruitment_mode","aggregate_recruitment_mode")) and
                not {"recruitment_mode","aggregate_recruitment_mode"}<=set(v) and
                v.get("aggregate_recruitment_mode",v.get("recruitment_mode","SITUATED_SIGN")) in ("SITUATED_SIGN","INHABITED_LOCAL_CONTEXT"),"GEN_AGGREGATE_FORMATION_MODE")
        f=v["form"]
        require(exact_keys(f,("id","kind","content"),("cues","access","strength")) and
                ("cues" not in f or type(f["cues"]) is list and 1<=len(f["cues"])<=12 and all(text(k,120) for k in f["cues"])) and
                text(f["id"],120) and f["kind"] in ("PRACTICE","MEDIATOR","DISCRIMINATION","RELATIONAL_INVESTMENT","EXPECTATION","TENSION") and
                text(f["content"],1024) and f.get("access","tacit") in ("tacit","articulated","controlled") and
                ("strength" not in f or type(f["strength"]) in (int,float) and isfinite(f["strength"]) and 0<=f["strength"]<=1),"GEN_AGGREGATE_FORMATION_MEANING")


def ordinary_historical_candidate(kind,q,v,packet):
    if type(q) is not dict or type(packet) is not dict:return None
    e=packet.get("experience",{});a=packet.get("actor",{}).get("id");event=packet.get("evidence_path",{}).get("event")
    sel=e.get("own_practical_selection") or {}
    if (not text(a,512) or e.get("actor")!=a or not text(e.get("ref"),512) or not text(event,512)
            or e.get("status")!="PERFORMED" or e.get("participated") is not True
            or sel.get("status")!="ACTOR_POLICY_PRACTICAL_ATTEMPT" or sel.get("possible_end_trial") is not None):return None
    if kind=="ORDINARY_COURSE_TAKEUP":
        b=q.get("ordinary_course_takeup_basis") or {};op=b.get("operation");sign=q.get("later_perceived_cue_ref")
        if (q.get("kind")!="TAKE_UP_POSSIBLE_END" or b.get("actor")!=a or b.get("later_event_ref")!=event
                or b.get("later_experience_ref")!=e["ref"] or b.get("possible_end_ref")!=q.get("possible_end_ref")
                or not text(b.get("prior_trial_ref"),512) or b.get("later_perceived_cue_ref")!=sign
                or q.get("means")!=[op]):return None
    else:
        b=q;op=b.get("operation") if kind=="ORDINARY_COURSE_END" else b.get("receiving_operation")
        sign=b.get("perceived_cue_ref") if kind=="ORDINARY_COURSE_END" else b.get("current_sign_ref")
        if kind=="ORDINARY_COURSE_END" and (b.get("origin_event")!=event or b.get("origin_experience_ref")!=e["ref"]
                or b.get("origin_clock")!=e.get("clock")):return None
    if (b.get("actor")!=a or b.get("location")!=e.get("location") or not text(b.get("id"),512)
            or not text(sign,512) or op!=e.get("own_action") or not text(op,80)):return None
    if kind!="AGGREGATE_PRACTICE_FORMATION" and (op not in ("PRACTICE","SING") or sel.get("selected_project_refs")!=[]):return None
    signs=[c for c in e.get("perceived_cues",[]) if type(c) is dict and c.get("id")==sign
           and c.get("source_actor")==a and c.get("kind")=="performed_"+op.lower()]
    if len(signs)!=1:return None
    from um_sorok_organism.types import stable_id
    prefix={"ORDINARY_COURSE_END":"ordinary_course_possible_end_basis","ORDINARY_COURSE_TAKEUP":"ordinary_course_takeup_basis","AGGREGATE_PRACTICE_FORMATION":"aggregate_formation_source"}[kind]
    if b["id"]!=stable_id(prefix,{k:x for k,x in b.items() if k!="id"}):return None
    if kind=="ORDINARY_COURSE_TAKEUP":return detached(q)
    if kind=="ORDINARY_COURSE_END":return {"kind":"NOTICE_POSSIBLE_END","possible_object":v["possible_object"],
        "possible_means":[op],"cue_terms":detached(v.get("cue_terms",[])),"perceived_cue_ref":sign,"ordinary_course_end_basis":detached(q)}
    if (not text(b.get("prior_episode_ref"),512) or not text(b.get("practice_ref"),512)
            or v["form"]["id"] in packet.get("actor_forms",{})):return None
    from um_sorok_organism.historical_formation import terms
    cues=v["form"].get("cues",[signs[0]["kind"]])
    if not {k.casefold() for k in cues}<=terms(signs[0]):return None
    mode=v.get("aggregate_recruitment_mode",v.get("recruitment_mode"))
    return {"kind":"ADD_FORM","form":{**detached(v["form"]),"cues":detached(cues),"enables":[op],
            "scope":{"locations":[b["location"]]}},"formation_basis":{"experience_ref":e["ref"],"cue_refs":[sign],
            "prior_episode_refs":[b["prior_episode_ref"]],"source_form_refs":[],"aggregate_practice_basis_ref":b["id"],
            **({"aggregate_recruitment_mode":mode} if mode is not None else {})}}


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


def rich_meaning_check(kind,v):
    if kind=="PROJECT_REFUNCTIONING":
        require(exact_keys(v,("object","motive")) and text(v["object"],512) and text(v["motive"],512),"GEN_PROJECT_REFUNCTIONING_MEANING")
    elif kind in CARE_CONSTRUCTS:require(v=={},"GEN_CARE_SOURCE_ONLY")
    elif kind in ORDINARY_HISTORICAL_CONSTRUCTS:ordinary_historical_meaning_check(kind,v)
    elif kind in _LIVED_RELATIONAL_CONSTRUCTS:lived_relational_meaning_check(kind,v)
    elif kind in EXERCISED_POWER_SOURCE_FIELDS:exercised_power_meaning_check(kind,v)
    elif kind=="RETROSPECTIVE_REVALUATION":
        require(exact_keys(v,("interpretive_hypothesis",)) and text(v["interpretive_hypothesis"]),
                "GEN_RETROSPECTIVE_MEANING")
    elif kind in DEPENDENT_FORMATION_OFFERS:
        dependent_formation_meaning_check(kind,v)
    elif kind in HISTORICAL_CONCERN_MEANS:
        historical_concern_meaning_check(kind,v)
    elif kind=="DELAYED_APPRAISAL":
        require(exact_keys(v,("appraisal",)) and text(v["appraisal"],100),"GEN_APPRAISAL")
    elif kind=="COURSE_AFFECT_REVISION":
        require(exact_keys(v,("affect_name","personal_sense","course_orientation")) and
                text(v["affect_name"],80) and text(v["personal_sense"],400) and
                v["course_orientation"] in ("APPROACH","WITHHOLD","NO_DIRECT_TENDENCY"),"GEN_COURSE_AFFECT_REVISION")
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
    elif kind=="AFFECT_PLAY_MEANING":
        require(exact_keys(v,("orientation","affect_play_meaning")) and
                v["orientation"] in ("SUSTAIN","WITHHOLD","UNRESOLVED") and
                text(v["affect_play_meaning"],512),"GEN_AFFECT_PLAY_MEANING")
    elif kind=="ORDINARY_OBJECT_INVESTMENT":
        require(exact_keys(v,("orientation",),("received_variation",)) and
                v["orientation"] in ("SUSTAIN","WITHHOLD","UNRESOLVED") and
                ("received_variation" not in v or v["received_variation"] is True),
                "GEN_ORDINARY_OBJECT_ORIENTATION")
    elif kind=="INCIDENTAL_OBJECT_END":
        require(exact_keys(v,("possible_object","possible_means")) and
                text(v["possible_object"]) and type(v["possible_means"]) is list and
                1<=len(v["possible_means"])<=3 and
                all(type(x) is str and x in ("INSPECT","REPAIR","ORIENT") for x in v["possible_means"]) and
                len(set(v["possible_means"]))==len(v["possible_means"]),
                "GEN_INCIDENTAL_OBJECT_MEANING")
    elif kind=="RECIPROCAL_MATERIAL_MEANING":
        require(exact_keys(v,("orientation","personal_meaning")) and
                v["orientation"] in ("SUSTAIN","WITHHOLD","UNRESOLVED") and
                text(v["personal_meaning"],1000),"GEN_RECIPROCAL_MATERIAL_MEANING")
    elif kind=="REGULATORY_METHOD":
        require(exact_keys(v,("future_operation","recruitment_polarity","method_meaning"),("prior_method_disposition",)) and
                ("prior_method_disposition" not in v or v["prior_method_disposition"] in ("RETAIN","SUPERSEDE")) and
                text(v["future_operation"],80) and v["recruitment_polarity"] in ("APPROACH","WITHHOLD") and
                text(v["method_meaning"],512),"GEN_REGULATORY_METHOD_MEANING")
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
        if "reuse_application_ref" in v:
            require(exact_keys(v,("regulatory_method_ref","reuse_application_ref")) and
                    all(text(v[k],512) for k in v),"GEN_ROUTINE_RETAINED_APPLICATION")
            return
        if "reuse_available_application" in v:
            require(v=={"reuse_available_application":True} and
                    v["reuse_available_application"] is True,"GEN_ROUTINE_RETAINED_APPLICATION")
            return
        require(exact_keys(v,("mode",),("dose","use_available_method","regulatory_method_ref","interpretive_hypothesis")) and
                ("use_available_method" not in v or v["use_available_method"] is True) and
                ("regulatory_method_ref" not in v or text(v["regulatory_method_ref"],512)) and
                not ("regulatory_method_ref" in v and "use_available_method" in v) and
                v["mode"] in ("PAUSE","RESUME","RETIRE","RESIZE") and
                (text(v["interpretive_hypothesis"],512) if "interpretive_hypothesis" in v
                    else "regulatory_method_ref" in v or v.get("use_available_method") is True) and
                (("dose" in v)==(v["mode"]=="RESIZE")),"GEN_ROUTINE_REVISION_MODE")
        if v["mode"]=="RESIZE":
            dose=v["dose"]
            require(exact_keys(dose,("hours_per_active_day","provisional_exposure_fraction"),
                               ("food_units_per_active_day",)) and
                    all(type(x) in (int,float) and isfinite(x) and x>0 for x in dose.values()),
                    "GEN_ROUTINE_REVISION_DOSE")

def rich_candidate(kind,q,v,packet=None):
    if kind=="PROJECT_REFUNCTIONING":
        rich_meaning_check(kind,v)
        if type(packet) is not dict or type(q) is not dict:return None
        e=packet.get("experience",{});actor=packet.get("actor",{}).get("id")
        if (q.get("kind")!="REORGANIZE_PROJECT" or q.get("actor")!=actor or e.get("actor")!=actor
                or q.get("receiving_experience_ref")!=e.get("ref") or e.get("status")!="PERFORMED"
                or e.get("participated") is not True or q.get("location")!=e.get("location")
                or q.get("performed_local_new_operation")!=e.get("own_action")
                or q.get("performed_local_new_operation")==q.get("previous_operation")
                or q.get("previous_object")==v["object"] or q.get("not_new_permission_or_compulsory_change") is not True
                or (q.get("revision_mode")=="RENEW" and q.get("renewed_object")!=v["object"])
                or not all(text(q.get(k),512) for k in ("project_id","historical_refunctioning_basis_ref","source_form_ref"))):return None
        if [x for x in packet.get("historically_possible_project_refunctionings",[])
                if x.get("historical_refunctioning_basis_ref")==q["historical_refunctioning_basis_ref"]]!=[q]:return None
        return {"kind":"REORGANIZE_PROJECT","project_id":q["project_id"],
            "historical_refunctioning_basis_ref":q["historical_refunctioning_basis_ref"],**detached(v)}
    if kind in CARE_CONSTRUCTS:return care_candidate(kind,q,packet)
    if kind in ORDINARY_HISTORICAL_CONSTRUCTS:return ordinary_historical_candidate(kind,q,v,packet)
    if kind in _LIVED_RELATIONAL_CONSTRUCTS:return lived_relational_candidate(kind,q,v,packet)
    if kind in EXERCISED_POWER_SOURCE_FIELDS:return exercised_power_candidate(kind,q,v,packet)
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
    if kind=="COURSE_AFFECT_REVISION":
        e=packet.get("experience",{})
        if (q.get("actor")!=packet.get("actor",{}).get("id") or q.get("experience_ref")!=e.get("ref")
                or q.get("clock")!=e.get("clock") or q.get("location")!=e.get("location")
                or e.get("own_action")!="INSPECT" or e.get("status")!="PERFORMED" or e.get("participated") is not True
                or q.get("previous_orientation")==v["course_orientation"]
                or not all(text(q.get(k)) for k in ("target_affect_ref","related_affect_ref","notice_exposure_ref","received_cue_ref"))
                or q["target_affect_ref"]==q["related_affect_ref"]
                or {q.get("target_singing_course_context",{}).get("kind"),q.get("related_singing_course_context",{}).get("kind")}!={"REMUNERATED_SINGING","UNPAID_SINGING"}
                or q.get("not_subject_identity_or_hidden_cause_or_actor_comprehension") is not True
                or not any(c.get("id")==q["received_cue_ref"] and c.get("kind")=="performed_inspect" and c.get("private_to")==q["actor"] for c in e.get("perceived_cues",[]))):return None
        return {"kind":"REVISE_ACTIVITY_AFFECT","basis":detached(q),**detached(v)}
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
    if kind=="AFFECT_PLAY_MEANING":
        if type(packet) is not dict or type(q) is not dict:return None
        from um_sorok_organism.types import stable_id, digest as native_digest
        e=packet.get("experience",{});path=packet.get("evidence_path",{})
        actor=packet.get("actor",{}).get("id");obj=q.get("material_object_ref")
        course=q.get("later_independent_course");scope=q.get("material_affect_scope")
        if (not text(actor,512) or q.get("actor")!=actor or e.get("actor")!=actor
                or not text(obj,512) or q.get("origin_event")!=path.get("event")
                or q.get("origin_experience_ref")!=e.get("ref") or e.get("status")!="PERFORMED"
                or e.get("participated") is not True or type(course) is not dict
                or type(scope) is not dict or scope.get("material_object_ref")!=obj
                or type(scope.get("cross_object_ancestry")) is not dict
                or q.get("location")!=e.get("location") or course.get("clock")!=e.get("clock")
                or q.get("affect_ref") not in path.get("pre_event_affective_recruitment_analytic_only",[])
                or q.get("receiving_path_digest")!=native_digest(path)
                or q.get("not_necessary_causal_use_or_revision") is not True
                or q.get("id")!=stable_id("material_affect_play_basis",{k:x for k,x in q.items() if k!="id"})
                or not any(type(c) is dict and c.get("id")==course.get("cue_ref")
                    and c.get("material_object_ref")==obj and c.get("source_actor")==actor
                    and c.get("kind")=="performed_"+str(e.get("own_action")).lower()
                    for c in e.get("perceived_cues",[]))):return None
        return {"kind":"INVEST_MATERIAL_OBJECT","material_object_ref":obj,
                "orientation":v["orientation"],"affect_play_meaning":v["affect_play_meaning"],
                "material_affect_play_basis":detached(q)}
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
            candidate={"kind":"INVEST_MATERIAL_OBJECT","material_object_ref":obj,
                       "orientation":v["orientation"]}
            if v.get("received_variation") is True:
                # Select the bounded current owner-issued course, not model-supplied
                # event/actor identities or a reconstruction from today's surface.
                from um_sorok_organism.types import stable_id
                course=q.get("own_received_material_variation_course")
                event=packet.get("evidence_path",{}).get("event")
                if (type(course) is not list or not 2<=len(course)<=12 or not text(event,512)
                        or not all(type(r) is dict and text(r.get("encounter_ref"),512)
                            and text(r.get("event_ref"),512) and text(r.get("experience_ref"),512)
                            and text(r.get("encounter_digest"),512)
                            and type(r.get("received_material_variation")) is dict
                            for r in course)):return None
                refs=[r["encounter_ref"] for r in course]
                variations=[r["received_material_variation"] for r in course]
                if (len(set(refs))!=len(refs) or len({r["event_ref"] for r in course})<2
                        or not all(vr.get("modality")=="visual" and text(vr.get("act_ref"),512)
                                   and type(vr.get("surface")) is dict
                                   and vr.get("not_own_act_or_other_motive_inferred") is True for vr in variations)
                        or len({digest(vr["surface"]) for vr in variations})<2
                        or course[-1]["event_ref"]!=event or course[-1]["experience_ref"]!=e["ref"]):return None
                last=variations[-1]
                matches=[c for c in e.get("perceived_cues",[]) if type(c) is dict
                         and text(c.get("id"),512) and c.get("material_object_ref")==obj
                         and c.get("modality")=="visual" and c.get("ordinary_object_act_ref")==last["act_ref"]
                         and c.get("material_surface_features")==last["surface"]
                         and c.get("source_actor")==last.get("source_actor_as_received")
                         and c["id"] in packet.get("evidence_path",{}).get("received_cue_refs",[])
                         and stable_id("object_experience",{"actor":a,"event":event,"cue":c["id"],"object":obj})==refs[-1]]
                if len(matches)!=1:return None
                candidate["material_variation_basis"]=refs
            return candidate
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
    if kind=="RECIPROCAL_MATERIAL_MEANING":
        if v["orientation"] not in q["possible_orientations"]:return None
        return {"kind":"INVEST_MATERIAL_OBJECT","material_object_ref":q["material_object_ref"],
                "reciprocal_material_basis_ref":q["basis_ref"],**v}
    if kind=="REGULATORY_METHOD":
        if v["future_operation"] not in q["possible_operations"]:return None
        if "prior_method_disposition" in v and not q.get("prior_method_ref"):return None
        return {"kind":"ACQUIRE_REFLECTIVE_REGULATION","routine_reorganization_basis_ref":q["basis_ref"],
                "historical_source_ref":q["historical_source_ref"],"perceived_cue_ref":q["perceived_cue_ref"],**v}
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
        methods=q.get("historically_available_regulatory_methods",[])
        if "reuse_application_ref" in v or v.get("reuse_available_application") is True:
            # Only a current issued application can be lowered. A conditional
            # singleton rule explicitly chooses that course, never a first row
            # from competing methods or parameterizations. Native owner still
            # qualifies ancestry, fresh basis, actual dose and settlement.
            if v.get("reuse_available_application") is True:
                if len(methods)!=1:return None
                method=methods[0];apps=method.get("reusable_applications",[])
                if len(apps)!=1:return None
                v={"regulatory_method_ref":method["method_ref"],
                   "reuse_application_ref":apps[0]["application_ref"]}
            selected=[m for m in methods if m["method_ref"]==v["regulatory_method_ref"]]
            if len(selected)!=1:return None
            apps=[a for a in selected[0].get("reusable_applications",[])
                  if a["application_ref"]==v["reuse_application_ref"]]
            if len(apps)!=1 or apps[0].get("mode") not in q["allowed_modes"]:return None
            return {"kind":"REVISE_RECURRENT_ROUTINE","basis":q["basis"],**detached(v)}
        if "regulatory_method_ref" in v and sum(m["method_ref"]==v["regulatory_method_ref"] for m in methods)!=1:return None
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
            selected=bind_prospective_policy(policy.get("prospective_courses",[]),packet)
            self.routes["checkpoint_prospective_selected" if selected else "checkpoint_prospective_abstained"]+=1
            return {"task":task,"selected_option_ids":selected}
        if task=="family_pathway_selection":
            require(self.family_choice is not None,"GEN_UNPLANNED_FAMILY_SELECTION")
            chosen=self.family_choice["pathway_id"]
            eligible={x["id"] for x in packet["eligible_pathways"]}
            self.routes["checkpoint_family_selection"]+=1
            return {"task":task,"pathway_id":chosen if chosen in eligible else None}
        if task=="actor_attempt":
            historical_destination_unmet=False
            procurement_inquiry_unmet=False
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
                if "current_match" in rule and not any(subset(c,rule["current_match"]) for c in packet.get("situated",{}).get("currents",[])):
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
                        # Typed ordinary trials must retain exact current owner
                        # identity even for ordinary legacy exact selectors.
                        rows=[q for q in rows if "ordinary_course_basis_ref" not in q
                              or current_ordinary_course_trials(packet,actor,[q])==[q]]
                        if "ordinary_course_trial" in rule:
                            rows=current_ordinary_course_trials(packet,actor,rows)
                            self.routes["checkpoint_ordinary_course_trial_"+("matched" if len(rows)==1 else "unmet")]+=1
                    if action in TITLE_OPERATIONS:
                        rows=current_title_options(packet,rule,actor,rows)
                        self.routes["checkpoint_title_option_"+("matched" if len(rows)==1 else "unmet")]+=1
                    if {"selected_self_meal_source","selected_feeding_source"}&set(rule["option_match"]):
                        rows=current_food_source_options(packet,actor,rows)
                        self.routes["checkpoint_food_source_"+("matched" if len(rows)==1 else "unmet")]+=1
                    if action=="USE_BODILY_SUPPORT":
                        rows=current_bodily_support_options(packet,actor,rows)
                        self.routes["checkpoint_bodily_support_"+("matched" if len(rows)==1 else "unmet")]+=1
                    if action==RECOVERY_OPERATION:
                        rows=current_recovery_options(packet,actor,rows)
                        self.routes["checkpoint_recovery_option_"+("matched" if len(rows)==1 else "unmet")]+=1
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
                    if "historical_form_exercise_source_ref" in rule:
                        selected=current_historical_form_exercises(packet,actor,rows,rule["historical_form_exercise_source_ref"])
                        if len(selected)!=1:
                            self.routes["checkpoint_historical_form_exercise_unmet"]+=1
                            continue
                        alt,exercise=selected[0]
                        self.routes["checkpoint_historical_form_exercise_selected"]+=1
                        return {"task":task,"practical_option_id":alt["option_id"],"historical_form_exercise_ref":exercise["id"]}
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
        if task=="actor_attempt" and (historical_destination_unmet or procurement_inquiry_unmet):
            # Keep fallback for unrelated issued actions. This is a local
            # policy view, not a change to the actor's native possibilities.
            # A later explicit rule could already have chosen another source.
            fallback=historical_destination_fallback_view(packet,destinations=historical_destination_unmet,
                                                         procurement=procurement_inquiry_unmet)
            if fallback is not packet:
                if historical_destination_unmet:self.routes["checkpoint_historical_destination_fallback_restricted"]+=1
                if procurement_inquiry_unmet:self.routes["checkpoint_procurement_inquiry_fallback_restricted"]+=1
                require(bool(fallback["options"]),"GEN_HISTORICAL_DESTINATION_UNBOUND" if historical_destination_unmet
                        else "GEN_PROCUREMENT_INQUIRY_UNBOUND")
                self.routes["existing_local_"+task]+=1
                return self.local.propose(task,fallback)
        self.routes["existing_local_"+task]+=1
        return self.local.propose(task,packet)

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

    def resolve_analytic_reads(self,reads,*,now=None,people=None):
        require(isinstance(reads,list) and len(reads)<=MAX_ANALYTIC_READS,"GEN_ANALYTIC_READ_LIMIT")
        out=[];seen=set();people=self.rt.ledger.actors() if people is None else people;events=None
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
                identity={"current_state":now.state_hash,"domain":read["domain"],
                          "domain_digest":digest(value)}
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
                               "rows":[{"row_ref":k,"row_digest":digest(v),"bytes":len(canonical(v).encode("utf-8")),
                                       "unique":counts[k]==1} for k,v in rows[offset:offset+limit]]}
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
            elif kind=="ACTOR_PROSPECTIVE_COURSES":
                require(exact_keys(read,("kind","actor","days")) and type(read["days"]) is int
                        and 1<=read["days"]<=30,"GEN_PROSPECTIVE_READ_BOUNDS")
                from um_sorok_organism.prospective_course_selection import prospective_course_packet
                world=self.rt.ledger.world(self.rt.world_id)[1]
                value=prospective_course_packet(world,people[aid],read["days"])
                require(value.get("actor",{}).get("id")==aid and value.get("clock")==now.clock
                        and value.get("days")==read["days"],"GEN_PROSPECTIVE_READ_DIVERGENCE")
                identity={"current_state":now.state_hash,"reader":kind,"world_id":self.rt.world_id,
                          "not_an_election_or_future_option_authority":True}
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
        for aid,a in people.items():
            situated=self.rt.situated(aid)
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
                         "exact_analytic_domain_index":{k:{"count":len(a[k]) if isinstance(a[k],(dict,list)) else None,
                             "digest":digest(a[k]),"bytes":len(canonical(a[k]).encode("utf-8"))}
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
        _,world=self.rt.ledger.world(self.rt.world_id)
        return detached({"grade":GRADE,"source_ref":self.source_ref,"clock":now.clock,
                         "conditional_family_sources_analyst_only":family,
                         "family_stage_analyst_only":world.get("family_genesis",{}).get("stage"),
                         "actor_contexts":result,"period_refs":sorted(self.period_catalog),
                         "prospective_course_policy_contract":{
                             "actor_policy_field":"prospective_courses","maximum_rules":8,"read_kind":"ACTOR_PROSPECTIVE_COURSES",
                             "read_days_bounds":[1,30],"scopes":["RELEASE","ORDINARY_COMPANY","ORDINARY_OWN"],
                             "course_classes":["REMUNERATED_CULTURAL","OTHER"],
                             "required_selector_fields":["scope","operation","course"],
                             "optional_selector_fields":["source_ref","project_ref","location","recipient_ref","material_food_source","course_affect_matches","received_provision","received_payment"],
                             "course_affect_matches":{"minimum":1,"maximum":4,"same_course":True,"expectation_ref_requires_existing_own_expectation":True},
                             "received_provision":{"operation":"FEED","requires":"recipient_ref","results":["SHORTFALL","FULL_DELIVERY"]},
                             "received_payment":{"relations":["CURRENT","PREDECESSOR","EITHER"],"results":["SHORTFALL","FULL_PAYMENT"]},
                             "empty_rules_mean_abstention":True,"not_preissued_future_option_ids":True},
                         "qualified_routine_windows":{key:[{
                            "source_ref":p["source_ref"],
                            "kind":p["kind"],"actor":p["actor"],
                            "from_clock":world["routine_source_registry"][p["source_ref"]]["from_clock"],
                            "through_clock":world["routine_source_registry"][p["source_ref"]]["through_clock"]}
                            for p in rows] for key,rows in self.period_catalog.items()},
                         **({"prior_generation_and_live_ancestry":self.continuity_link}
                            if self.continuity_link else {}),
                         "selected_exact_analytic_reads":self.resolve_analytic_reads(analytic_reads or [],now=now,people=people),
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
        electing=[a for a,policy in c["policies"].items() if "prospective_courses" in policy]
        if electing:
            require(len(electing)<=16 and p.operation=="CONTINUE_ACTOR_LIFE" and p.interval is not None
                    and (self.qualified_interval_cuts or p.interval["span"]<=30),"GEN_PROSPECTIVE_INTERVAL")
            from um_sorok_organism.routine_sources import LIVED_CLASS
            registry=self.rt.ledger.world(self.rt.world_id)[1].get("routine_source_registry",{})
            require(not any(q.get("actor") in electing and registry.get(q.get("source_ref"),{}).get("evidence_class")==LIVED_CLASS
                            for q in self.period_catalog.get(c.get("period_ref"),[])),"GEN_EXPLICIT_ACQUIRED_ELECTION_DOMAIN")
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

    def advance_interval(self,span,processes,*,birth_surface=False,principal=None,electing_actor_ids=()):
        """Reuse the joined owner's source windows and discontinuity reader.

        No independent calendar or invented event. Passive boundaries are
        reached in actual native periods. A due actor turn or unplanned birth
        is held rather than silently erased by a speculative time budget.
        A planned birth is settled by the existing family operation.
        """
        election_kw={"electing_actor_ids":list(electing_actor_ids)} if electing_actor_ids else {}
        if not self.qualified_interval_cuts:
            out=self.rt.background(span,processes=processes,**election_kw)
            return [out],[latest_native_event(self.rt)]
        from um_sorok_organism.continuity_clock import (
            qualify_mixed_history_schedule,qualified_recurrent_interval,next_discontinuity,MAX_HORIZON,
            _elected_history_baseline,_elected_history_limit)
        world=self.rt.ledger.world(self.rt.world_id)[1];target=world["clock"]+span
        require(not any(x.get("present") is True for x in world.get("neighbor_users",{}).values()),
                "GEN_PRESENT_VISITOR_REQUIRES_LIVE_OWNER")
        schedule=qualify_mixed_history_schedule(world,processes)
        receipts=[];events=[]
        while world["clock"]<target:
            clock=world["clock"]
            end,active=qualified_recurrent_interval(world,schedule,clock,min(target,clock+MAX_HORIZON))
            if electing_actor_ids:
                end=_elected_history_limit(world,self.rt.ledger.actors(),electing_actor_ids,clock,end)
                active,_=_elected_history_baseline(world,active,electing_actor_ids)
            boundary=next_discontinuity(world,self.rt.ledger.actors(),end-clock)
            if boundary:
                kind=boundary["kind"];at=boundary["at"]
                if kind=="CONDITIONAL_FAMILY_BIRTH":
                    require(birth_surface and at==target,"GEN_UNPLANNED_CONDITIONAL_BIRTH")
                if kind=="OBLIGATION_DUE":
                    require(at==target and not birth_surface and boundary["actor"]==principal,
                            "GEN_DUE_OCCASION_REQUIRES_EXPLICIT_SURFACE")
                end=at
            require(end>clock,"GEN_ZERO_INTERVAL")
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
            interval=None;interval_events=[]
            c=p.circumstances
            policy=ConditionalPolicy(c["policies"],c.get("rehearsal"),c.get("family"))
            old=self.rt.semantic
            step_event=None;out=None;family_result=None
            electing=sorted(a for a,v in c["policies"].items() if "prospective_courses" in v)
            try:
                if electing:self.rt.semantic=ValidatingSemanticService(policy)
                if span:
                    intervals,interval_events=self.advance_interval(span,detached(self.period_catalog.get(c.get("period_ref"),[])),
                        birth_surface=p.operation=="REALIZE_FAMILY_BIRTH",principal=p.participants[0],electing_actor_ids=electing)
                    interval=intervals[0] if len(intervals)==1 else {"segments":intervals}
                    require(interval_events[-1]["clock"]==expected.clock+span,"GEN_INTERVAL_RECEIPT_CLOCK")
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

def bind_checkpoint_expectation_sources(request,response,owner):
    """Bind future-affect selectors to expectations already constituted at issuance.

    Reuse the native expectation domain and the exact index in the existing
    checkpoint context. No extra actor-facing contents, prediction of affect
    identity, or standing/availability decision. The actual event still
    qualifies each recruited affect independently. Read each used actor once.
    """
    refs={};courses={}
    for event in response.get("prospective") or []:
        policies=event["circumstances"].get("policies",{})
        if not isinstance(policies,dict):continue
        for aid,policy in policies.items():
            if not isinstance(policy,dict) or not isinstance(policy.get("actions",[]),list):continue
            for rule in policy.get("prospective_courses",[]):
                if not isinstance(rule,dict) or "course_affect_matches" not in rule:continue
                policy_check(policy)
                for match in rule["course_affect_matches"]:
                    if "expectation_ref" in match:refs.setdefault(aid,set()).add(match["expectation_ref"])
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
    if not refs:return 0
    contexts=request["context"].get("actor_contexts",{})
    for aid,needed in refs.items():
        require(aid in contexts,"GEN_CHECKPOINT_EXPECTATION_ACTOR")
        index=contexts[aid].get("exact_analytic_domain_index",{}).get("expectations",{})
        actor=owner.rt.ledger.actor(aid)[1]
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
    return sum(len(needed) for needed in refs.values())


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
            rec["prospective_expectation_source_count"]=bind_checkpoint_expectation_sources(request,response,self.owner)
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
            reads=[]
            if method.__name__ in ("advance","finish"):
                store=self.cycle._load()
                if store.get("phase")=="PENDING_BATCH":
                    pending=store["pending"];history=self.engine.history(pending["batch_id"])
                    require(history==pending,"GEN_ANALYTIC_READ_HISTORY_CHANGED")
                    reads=history["records"][-1]["consequences"].get("next_analytic_reads",[])
            context=self.owner.context(reads)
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

def validate_actual_live_link(runtime,link):
    require(runtime.verify()["valid"],"GEN_LIVE_LINK_NATIVE_CHAIN")
    events=runtime.ledger.events()
    require(events[0]["chain_hash"]==link["root"],"GEN_LIVE_LINK_ROOT")
    state=link["prior_terminal"]["state"]
    require(state["root"]==link["root"] and state["actor"]==link["actor"],"GEN_LIVE_LINK_PRIOR_IDENTITY")
    a=[i for i,e in enumerate(events) if e["chain_hash"]==state["state_hash"]]
    b=[i for i,e in enumerate(events) if e["chain_hash"]==link["resumption_chain_hash"]]
    require(len(a)==len(b)==1 and a[0]<b[0],"GEN_LIVE_LINK_ANCESTRY")
    require(link["events"]==_native_link_rows(events[a[0]+1:b[0]+1]),"GEN_LIVE_LINK_FABRICATED_RECEIPT")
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
    return detached({"root":state["root"],"actor":state["actor"],
        "prior_terminal":handoff,"resumption_chain_hash":events[-1]["chain_hash"],
        "events":_native_link_rows(tail),
        "grade":"ACTUAL_LEDGER_LINK_NOT_ACTOR_RECOLLECTION_OR_HUMAN_AUTHORITY"})
