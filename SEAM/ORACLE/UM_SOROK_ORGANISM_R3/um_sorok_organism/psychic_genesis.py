"""SORACLE P004/P011/P023 — a concrete, falsifiable history-to-new-end organ.

A failed *felt* activity and later *personally received* bodily relief can make
a future relationship to that relief prospectable. They are not proof of a
stable motive, unconscious trauma, infant verbal belief, or a universal
developmental law. The sources are in this actor's historical constitution,
not an analyst's unrestricted world archive. Only the existing development
owner may admit the proposed possible end, and only a later independent
episode can take it up as an operative project.

This is constructive sourcefree psychological abduction. Neither a single
episode nor an LLM's invented noun can create the end by itself.
"""
from .types import stable_id, copy, GRADE
from .organism import ACTIONS, eligible
from .social_vocal_development import qualified_ordinary_vocal_ancestry, ordinary_vocal_basis_still_qualified
import math

RELIEF_AXES=("comfort","nutrition","regulation","rest")
MIN_RELIEF=.025


def _delta(before,after):
    if type(before) is not dict or type(after) is not dict:
        raise ValueError("GENESIS_MISSING_BODILY_TRANSITION")
    observed={}
    for name in RELIEF_AXES:
        b=before.get(name);a=after.get(name)
        if (type(b) not in (int,float) or type(a) not in (int,float)
                or not math.isfinite(b) or not math.isfinite(a)
                or not 0<=b<=1 or not 0<=a<=1):
            raise ValueError("GENESIS_UNQUALIFIED_BODY")
        if a-b>=MIN_RELIEF:
            observed[name]=round(a-b,5)
    return observed


def _adverse_body_course(before,after):
    """Personally measurable cost, NOT proof an attempted act caused harm.

    Bounded sourcefree axes only; never infer another person's intentions,
    happiness, trauma, or whether the actor ought to avoid the operation.
    """
    if type(before) is not dict or type(after) is not dict:
        raise ValueError("GENESIS_MISSING_BODILY_TRANSITION")
    observed={}
    for name,op in (("pain","rises"),("comfort","falls")):
        b=before.get(name);a=after.get(name)
        if (type(b) not in (int,float) or type(a) not in (int,float)
                or not math.isfinite(b) or not math.isfinite(a)
                or not 0<=b<=1 or not 0<=a<=1):
            raise ValueError("GENESIS_UNQUALIFIED_BODY")
        delta=a-b if op=="rises" else b-a
        if delta>=MIN_RELIEF:
            observed[name]=round(delta,5)
    return observed


def qualified_observed_address_receipts(actor,path,event_ref,experience_ref,clock,location):
    """Actual own receipt of another's address, without own action or relief.

    Reuse the existing personally received lexical/event-source owner. Do
    not extend this witness to mere co-presence, unheard words or an inferred
    response to an earlier utterance.
    """
    from .historical_private_self import _addressed_expression_standing
    from .types import digest
    if (not isinstance(path,dict) or path.get('event')!=event_ref
            or path.get('experience_ref')!=experience_ref or path.get('own_action') is not None
            or path.get('purpose_status')!='NO_ACTOR_AUTHORED_ATTEMPT'
            or path.get('practical_option_ref') is not None):return []
    records=[]
    for row in path.get('addressed_self_expression_analytic_only',[]):
        if (not isinstance(row,dict) or row.get('kind')!='RECEIVED_ADDRESS_FROM_OTHER'
                or row.get('clock')!=clock or row.get('location')!=location
                or not _addressed_expression_standing(actor,path,row)):continue
        records.append({'receipt_ref':row['id'],'sign_ref':row['sign_ref'],
                        'other_ref':row['other_ref'],'receipt_digest':digest(row)})
    if (len({r['receipt_ref'] for r in records})!=len(records)
            or len({r['sign_ref'] for r in records})!=len(records)):return []
    return sorted(records,key=lambda r:r['receipt_ref'])


def conserve_lived_episode(actor,experience,event_ref,before,after,
                           source_selection=None):
    """Distinct written subjective/felt witness, never an objective cause."""
    if (experience.get("actor")!=actor.get("id") or
            type(event_ref) is not str or not event_ref or
            type(experience.get("clock")) is not int or
            type(experience.get("ref")) is not str):
        raise ValueError("GENESIS_FOREIGN_OR_UNCLOCKED_EXPERIENCE")
    cues=experience.get("perceived_cues")
    if type(cues) is not list or any(type(c) is not dict for c in cues):
        raise ValueError("GENESIS_INVALID_ACTOR_RECEIVED_CUES")
    refs=[c.get("id") for c in cues if type(c.get("id")) is str]
    if len(refs)!=len(set(refs)):
        raise ValueError("GENESIS_DUPLICATED_EXPOSURE")
    relief=_delta(before,after)
    adverse=_adverse_body_course(before,after)
    own=experience.get("own_action")
    felt=experience.get("felt_enactment") or {}
    attempted=(type(own) is str and own in ACTIONS
               and experience.get("participated") is True
               and felt.get("attempted_operation")==own
               and felt.get("objective_result_not_inferred") is True)
    incomplete=(attempted and experience.get("status") in (
                "BLOCKED","PARTIAL"))
    # A material/relational event can be beneficial without being grasped as
    # "care" by a preverbal infant. Require actual sensory/bodily receipt.
    received=bool(refs) and bool(relief) and experience.get(
        "participated") is True
    # A personally received address can constitute an actual experiential
    # occasion without an attempted act, bodily relief or inferred assent.
    observed=[]
    if not attempted and not received:
        if own is None and experience.get('status')=='OBSERVED':
            paths=[p for p in actor.get('evidence_paths',[]) if p.get('event')==event_ref
                   and p.get('experience_ref')==experience['ref']]
            if len(paths)==1:
                observed=qualified_observed_address_receipts(actor,paths[0],event_ref,
                    experience['ref'],experience['clock'],experience.get('location'))
                if not {r['sign_ref'] for r in observed}<=set(refs):observed=[]
        if not observed:return None
    ref=stable_id("personally_lived_genesis_episode",{
        "actor":actor["id"],"event":event_ref,
        "experience":experience["ref"]})
    if any(x.get("id")==ref for x in actor.get(
            "lived_genesis_episodes",[])):
        raise ValueError("GENESIS_DUPLICATE_ACTOR_EVENT")
    witness={
        "id":ref,"actor":actor["id"],"event_ref":event_ref,
        "experience_ref":experience["ref"],"clock":experience["clock"],
        "location":experience.get("location"),
        "actor_felt_attempt":own if attempted else None,
        "unfinished_own_activity":bool(incomplete),
        "received_relief":copy(relief) if received else {},
        **({"observed_address_receipts":observed,
            "received_address_not_own_attempt_or_bodily_relief":True} if observed else {}),
        "personally_lived_adverse_course":copy(adverse) if attempted else {},
        "adverse_course_not_objective_causation":True,
        "received_sign_refs":refs,
        "personally_perceived_sign_sources":[
            {"cue_ref":c["id"],"kind":c.get("kind"),
             "source_actor":c.get("source_actor")}
            for c in cues if type(c.get("id")) is str],
        "received_sign_tags":sorted({str(t).lower()
            for c in cues for t in c.get("tags",[])
            if type(t) is str and t}),
        "selection_source":source_selection or "NO_OWN_SELECTED_ATTEMPT",
        "selected_addressed_party_ref":(
            ((experience.get("own_practical_selection") or {}).get("world_request") or {})
            .get("addressed_party_ref")),
        "selected_practical_option_ref":(
            (experience.get("own_practical_selection") or {}).get("option_id")),
        "selected_project_refs":copy(
            (experience.get("own_practical_selection") or {}).get("selected_project_refs")),
        "selected_possible_end_trial_ref":(
            ((experience.get("own_practical_selection") or {}).get("possible_end_trial") or {})
            .get("trial_id")),
        "does_not_prove_original_willingness":True,
        "actor_does_not_know_objective_cause":True,
        "not_a_retrospectively_invented_episode":True,
        "grade":GRADE}
    actor.setdefault("lived_genesis_episodes",[]).append(witness)
    return witness


def _dependency_contrast(actor, experience, event_ref, current):
    """An actual conditional joint practice, later failed addressed use,
    and a distinct independently enacted means of bodily relief.

    This does not equate nourishment with love, prove permanent loss of
    the Other, or transfer their material power to the actor.
    """
    if (experience.get("status")!="PERFORMED"
            or experience.get("reciprocated_partner") is not None
            or current.get("actor_felt_attempt")!="EAT"
            or not current.get("received_relief",{}).get("nutrition")
            or current.get("unfinished_own_activity")):
        return None
    signs=[s for s in current.get("personally_perceived_sign_sources",[])
           if s.get("kind")=="performed_eat" and s.get("source_actor")==actor["id"]]
    if len(signs)!=1 or not current.get("received_sign_tags"):return None
    rows=actor.get("lived_genesis_episodes",[])
    participation=actor.get("participation_history",[])
    eligible_practices=[]
    for practice in actor.get("joint_practices",[])[-64:]:
        if (practice.get("actor")!=actor["id"]
                or practice.get("operation")!="SIGNAL"
                or practice.get("location")!=current.get("location")
                or practice.get("status")!="ACQUIRED_CONDITIONAL_COORDINATION_NOT_DYAD_MASTERY"):
            continue
        origin=practice.get("origin_event_refs",[])
        refs=practice.get("source_participation_refs",[])
        if len(origin)!=2 or len(refs)!=2:continue
        other=practice.get("coactor_ref")
        supported=[x for x in participation if x.get("id")==refs[1]
                   and x.get("actor")==actor["id"]
                   and x.get("event_ref")==origin[1]
                   and x.get("own_attempted_operation")=="SIGNAL"
                   and x.get("own_status")=="PERFORMED"
                   and x.get("joint_participation_perceived")
                   and x.get("reciprocated_partner_actor_visible")==other]
        if len(supported)!=1:continue
        success=[x for x in rows if x.get("actor")==actor["id"]
                 and x.get("event_ref")==origin[1]
                 and x.get("experience_ref")==supported[0].get("experience_ref")
                 and x.get("actor_felt_attempt")=="SIGNAL"
                 and x.get("received_relief",{}).get("nutrition")
                 and not x.get("unfinished_own_activity")]
        if len(success)!=1:continue
        success=success[0]
        losses=[x for x in rows if x.get("actor")==actor["id"]
                and success["clock"]<x["clock"]<current["clock"]
                and x.get("location")==current.get("location")
                and x.get("actor_felt_attempt")=="SIGNAL"
                and x.get("selected_addressed_party_ref")==other
                and x.get("unfinished_own_activity")
                and not x.get("received_relief",{}).get("nutrition")]
        if not losses:continue
        loss=losses[-1]
        witness=[x for x in participation if x.get("actor")==actor["id"]
                 and x.get("event_ref")==loss["event_ref"]
                 and x.get("experience_ref")==loss["experience_ref"]
                 and x.get("own_status") in ("PARTIAL","BLOCKED")
                 and not x.get("joint_participation_perceived")]
        if len(witness)!=1:continue
        if any(e.get("dependency_loss_basis",{}).get("failed_episode_ref")==loss["id"]
               and e.get("dependency_loss_basis",{}).get("practice_ref")==practice["id"]
               for e in actor.get("possible_ends",[])):continue
        eligible_practices.append((practice,success,loss,witness[0]))
    # Multiple distinct histories remain competing, not pooled into one.
    if len(eligible_practices)!=1:return None
    practice,success,loss,failed=eligible_practices[0]
    basis={"practice_ref":practice["id"],"supported_episode_ref":success["id"],
           "failed_episode_ref":loss["id"],"failed_participation_ref":failed["id"],
           "independent_episode_ref":current["id"],"historical_counterpart_ref":practice["coactor_ref"],
           "supported_event_ref":success["event_ref"],"failed_event_ref":loss["event_ref"],
           "independent_event_ref":event_ref,
           "loss_of_successful_coordination_not_permanent_absence":True}
    witness=stable_id("dependency_contrast",{"actor":actor["id"],"basis":basis})
    reading={"mode":"TRY_INDEPENDENT_MEANS_AFTER_INTERRUPTED_SUPPORT",
             "candidate_ref":stable_id("genetic_end_reading",{"witness":witness}),
             "object":"explore independent nourishment after an unfinished learned coordination",
             "means":["EAT"],"addressed_party_ref":None,
             "source_received_sign_ref":signs[0]["cue_ref"]}
    return {"kind":"ACQUIRE_GENETIC_POSSIBLE_END",
            "genesis_witness_ref":witness,
            "prior_unfinished_episode_ref":loss["id"],
            "later_relief_episode_ref":current["id"],
            "later_perceived_cue_ref":signs[0]["cue_ref"],
            "possible_object":reading["object"],"licensed_end_constructions":[reading],
            "chosen_end_mode":reading["mode"],"chosen_end_candidate_ref":reading["candidate_ref"],
            "relieved_bodily_axis":"nutrition",
            "genesis_family":"INTERRUPTED_ACQUIRED_SUPPORT_THEN_INDEPENDENT_RELIEF",
            "possible_means":["EAT"],"cue_terms":current["received_sign_tags"][:12],
            "dependency_loss_basis":basis,
            "sourcefree_genesis_not_an_empirical_motive_law":True,
            "actor_conscious_explanation_not_imputed":True,"grade":GRADE}



PRODUCTIVE_VOCAL_FAMILY = "JOINT_VOCAL_PARTICIPATION_THEN_OWN_EXERCISE"


def _own_vocal_episode(actor, experience, event_ref):
    """A performed, self-selected, unaddressed, nontrial vocal exercise.
    Its audible product is not a claim about joy, ability, or caregiver intent.
    """
    aid=actor["id"]
    sel=experience.get("own_practical_selection") or {}
    request=sel.get("world_request") or {}
    if (experience.get("actor")!=aid or experience.get("own_action")!="SING"
            or experience.get("status")!="PERFORMED"
            or experience.get("participated") is not True
            or experience.get("reciprocated_partner") is not None
            or sel.get("actor")!=aid
            or sel.get("status")!="ACTOR_POLICY_PRACTICAL_ATTEMPT"
            or sel.get("selected_project_refs")!=[]
            or sel.get("possible_end_trial") is not None
            or type(sel.get("option_id")) is not str
            or request.get("operation")!="SING"
            or request.get("addressed_party_ref") is not None
            or request.get("material_object_ref") is not None):
        return None
    rows=[x for x in actor.get("lived_genesis_episodes",[])
          if x.get("actor")==aid and x.get("event_ref")==event_ref
          and x.get("experience_ref")==experience.get("ref")
          and type(x.get("clock")) is int and x["clock"]==experience.get("clock")
          and x.get("actor_felt_attempt")=="SING"
          and x.get("selected_practical_option_ref")==sel["option_id"]
          and not x.get("unfinished_own_activity")]
    if len(rows)!=1:return None
    current=rows[0]
    signs=[c for c in experience.get("perceived_cues",[])
           if c.get("kind")=="performed_sing" and c.get("source_actor")==aid
           and c.get("id") in current["received_sign_refs"]]
    if len(signs)!=1 or "sing" not in signs[0].get("tags",[]):return None
    return current,signs[0]


def _productive_vocal_contrast(actor, experience, event_ref):
    """Social production of a new possible object without prior privation.
    Joint participation and later exercise are separate witnessed acts.
    The Other need not disappear, fail or become a privately known motive.
    """
    own=_own_vocal_episode(actor,experience,event_ref)
    if own is None:return None
    cur,sign=own
    aid=actor["id"]
    qualified=[]
    for row in actor.get("participation_history",[]):
        other=row.get("reciprocated_partner_actor_visible")
        if (row.get("actor")!=aid or row.get("own_attempted_operation")!="SING"
                or row.get("own_status")!="PERFORMED"
                or row.get("joint_participation_perceived") is not True
                or type(other) is not str or other==aid
                or type(row.get("experienced_clock")) is not int
                or row["experienced_clock"]>=cur["clock"]
                or row.get("event_ref")==event_ref):continue
        prior=[x for x in actor.get("lived_genesis_episodes",[])
               if x.get("actor")==aid and x.get("event_ref")==row.get("event_ref")
               and x.get("experience_ref")==row.get("experience_ref")
               and x.get("clock")==row["experienced_clock"]
               and x.get("location")==cur.get("location")
               and x.get("actor_felt_attempt")=="SING"
               and not x.get("unfinished_own_activity")
               and any(z.get("kind")=="performed_sing"
                       and z.get("source_actor") in (aid,other)
                       and z.get("cue_ref") in row.get("received_cue_refs",[])
                       for z in x.get("personally_perceived_sign_sources",[]))]
        if len(prior)==1:qualified.append((row,prior[0],other))
    # Do not arbitrarily collapse competing social origins.
    if len({x[2] for x in qualified})!=1:return None
    row,earlier,other=max(qualified,key=lambda x:(x[1]["clock"],x[1]["id"]))
    if any(e.get("productive_vocal_basis",{}).get("counterpart_ref")==other
           and e.get("productive_vocal_basis",{}).get("location")==cur.get("location")
           for e in actor.get("possible_ends",[])):return None
    basis={"joint_participation_ref":row["id"],"joint_episode_ref":earlier["id"],
           "own_episode_ref":cur["id"],"counterpart_ref":other,
           "location":cur["location"],"own_selected_option_ref":cur["selected_practical_option_ref"],
           "joint_event_ref":earlier["event_ref"],"own_event_ref":event_ref,
           "no_prior_failure_required":True,"no_pleasure_or_mastery_inferred":True}
    witness=stable_id("productive_vocal_contrast",{"actor":aid,"basis":basis})
    reading={"mode":"EXPLORE_OWN_VOCAL_ACTIVITY_AFTER_SHARED_ACTIVITY",
             "candidate_ref":stable_id("genetic_end_reading",{"witness":witness}),
             "object":"explore making sound oneself after shared vocal activity",
             "means":["SING"],"addressed_party_ref":None,
             "source_received_sign_ref":sign["id"]}
    return {"kind":"ACQUIRE_GENETIC_POSSIBLE_END","genesis_witness_ref":witness,
            "prior_joint_episode_ref":earlier["id"],"later_independent_episode_ref":cur["id"],
            "later_perceived_cue_ref":sign["id"],"possible_object":reading["object"],
            "licensed_end_constructions":[reading],"chosen_end_mode":reading["mode"],
            "chosen_end_candidate_ref":reading["candidate_ref"],"relieved_bodily_axis":None,
            "genesis_family":PRODUCTIVE_VOCAL_FAMILY,"possible_means":["SING"],
            "cue_terms":["sing"],"productive_vocal_basis":basis,
            "sourcefree_genesis_not_an_empirical_motive_law":True,
            "actor_conscious_explanation_not_imputed":True,"grade":GRADE}


def _ordinary_productive_vocal_contrast(actor,experience,event_ref):
    """A distinct entrance into the existing positive end/trial/takeup owner."""
    own=_own_vocal_episode(actor,experience,event_ref)
    if own is None:return None
    cur,sign=own
    rows=qualified_ordinary_vocal_ancestry(actor,cur['location'],cur['clock'])
    if not rows or any(e.get('productive_vocal_basis',{}).get('source_route')==
            'ORDINARY_RESPONSIVE_COORDINATION_THEN_OWN_EXERCISE'
            and e.get('productive_vocal_basis',{}).get('location')==cur['location']
            for e in actor.get('possible_ends',[])):return None
    r=rows[-1];a=r['earlier_turn'];b=r['later_turn']
    lives=[x for x in actor.get('lived_genesis_episodes',[])
           if x.get('actor')==actor['id'] and x.get('event_ref')==b['event_ref']
           and x.get('experience_ref')==b['experience_ref'] and x.get('clock')==b['clock']
           and x.get('actor_felt_attempt')=='SIGNAL' and not x.get('unfinished_own_activity')
           and b['personally_received_response_sign_ref'] in x.get('received_sign_refs',[])]
    if len(lives)!=1:return None
    earlier=lives[0]
    basis={'source_route':'ORDINARY_RESPONSIVE_COORDINATION_THEN_OWN_EXERCISE',
           'vocal_coordination_practice_ref':r['practice_ref'],
           'earlier_response_turn_ref':a['id'],'later_response_turn_ref':b['id'],
           'earlier_response_event_ref':a['event_ref'],
           'source_other_refs':[a['independently_responding_other_ref'],b['independently_responding_other_ref']],
           'ordinary_basis_refs':copy(r['ordinary_basis_refs']),
           'joint_episode_ref':earlier['id'],'joint_event_ref':earlier['event_ref'],
           'own_episode_ref':cur['id'],'own_event_ref':event_ref,
           'own_selected_option_ref':cur['selected_practical_option_ref'],'location':cur['location'],
           'no_joint_sing_or_prior_failure_required':True,'no_pleasure_or_mastery_inferred':True}
    witness=stable_id('ordinary_productive_vocal_contrast',{'actor':actor['id'],'basis':basis})
    reading={'mode':'EXPLORE_OWN_SOUND_AFTER_RESPONSIVE_SOCIAL_ACTIVITY',
             'candidate_ref':stable_id('genetic_end_reading',{'witness':witness}),
             'object':'explore making sound oneself after responsive vocal activity',
             'means':['SING'],'addressed_party_ref':None,'source_received_sign_ref':sign['id']}
    return {'kind':'ACQUIRE_GENETIC_POSSIBLE_END','genesis_witness_ref':witness,
            'prior_joint_episode_ref':earlier['id'],'later_independent_episode_ref':cur['id'],
            'later_perceived_cue_ref':sign['id'],'possible_object':reading['object'],
            'licensed_end_constructions':[reading],'chosen_end_mode':reading['mode'],
            'chosen_end_candidate_ref':reading['candidate_ref'],'relieved_bodily_axis':None,
            'genesis_family':PRODUCTIVE_VOCAL_FAMILY,'possible_means':['SING'],
            'cue_terms':['sing'],'productive_vocal_basis':basis,
            'sourcefree_genesis_not_an_empirical_motive_law':True,
            'actor_conscious_explanation_not_imputed':True,'grade':GRADE}


def _qualified_solo_vocal_occurrence(actor, ref, trial_ref=None):
    """Reconstruct an own selected, independently performed vocal course."""
    from .historical_symbolic_means import performed_episode
    rows=[e for e in actor.get('lived_genesis_episodes',[]) if e.get('id')==ref]
    if len(rows)!=1:return None
    e=rows[0];aid=actor['id']
    if (e.get('actor')!=aid or type(e.get('clock')) is not int
            or e.get('id')!=stable_id('personally_lived_genesis_episode',{
                'actor':aid,'event':e.get('event_ref'),'experience':e.get('experience_ref')})
            or e.get('actor_felt_attempt')!='SING'
            or e.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            or e.get('selected_project_refs')!=[] or e.get('selected_addressed_party_ref') is not None
            or e.get('selected_possible_end_trial_ref')!=trial_ref
            or not isinstance(e.get('selected_practical_option_ref'),str)
            or not performed_episode(actor,e)):return None
    paths=[p for p in actor.get('evidence_paths',[]) if p.get('event')==e['event_ref']
           and p.get('experience_ref')==e['experience_ref']]
    if len(paths)!=1:return None
    p=paths[0]
    if (p.get('practical_option_ref')!=e['selected_practical_option_ref']
            or p.get('provisional_end_trial_ref_analytic_only')!=trial_ref
            or p.get('selected_project_refs')!=[]):return None
    signs=[s['ref'] for s in p.get('lived_affect_signs_analytic_only',[])
           if s.get('kind')=='performed_sing' and s.get('source_actor')==aid
           and 'sing' in s.get('tags',[]) and s.get('ref') in p.get('received_cue_refs',[])
           and s.get('ref') in e.get('received_sign_refs',[])
           and {'cue_ref':s['ref'],'kind':'performed_sing','source_actor':aid} in e.get('personally_perceived_sign_sources',[])]
    return (e,signs[0]) if len(signs)==1 else None


def ordinary_productive_vocal_end_standing(actor,end,clock):
    """A possible end retains the own exercise as well as its social genesis."""
    b=end.get('productive_vocal_basis',{});aid=actor['id']
    if (b.get('source_route')!='ORDINARY_RESPONSIVE_COORDINATION_THEN_OWN_EXERCISE'
            or end.get('genesis_family')!=PRODUCTIVE_VOCAL_FAMILY
            or end.get('genesis_witness_ref')!=stable_id('ordinary_productive_vocal_contrast',{'actor':aid,'basis':b})):return False
    seed=_qualified_solo_vocal_occurrence(actor,b.get('own_episode_ref'))
    if not seed:return False
    e,sign=seed
    if (not e['clock']<clock or e['clock']!=end.get('origin_clock') or e['location']!=b.get('location')
            or e['event_ref']!=b.get('own_event_ref') or e['event_ref']!=end.get('origin_event')
            or e['experience_ref']!=end.get('experience_ref') or sign!=end.get('actor_perceived_cue_ref')
            or e['selected_practical_option_ref']!=b.get('own_selected_option_ref')):return False
    rows=[r for r in qualified_ordinary_vocal_ancestry(actor,e['location'],e['clock'])
          if r['practice_ref']==b.get('vocal_coordination_practice_ref')
          and r['earlier_turn']['id']==b.get('earlier_response_turn_ref')
          and r['later_turn']['id']==b.get('later_response_turn_ref')
          and r['ordinary_basis_refs']==b.get('ordinary_basis_refs')]
    if len(rows)!=1:return False
    a=rows[0]['earlier_turn'];t=rows[0]['later_turn']
    joint=[j for j in actor.get('lived_genesis_episodes',[]) if j.get('id')==b.get('joint_episode_ref')]
    if len(joint)!=1:return False
    j=joint[0]
    from .historical_symbolic_means import performed_episode
    return (j.get('actor')==aid and j.get('actor_felt_attempt')=='SIGNAL'
            and j.get('event_ref')==t['event_ref']==b.get('joint_event_ref')
            and j.get('experience_ref')==t['experience_ref'] and j.get('clock')==t['clock']
            and j.get('location')==e['location'] and performed_episode(actor,j)
            and t['personally_received_response_sign_ref'] in j.get('received_sign_refs',[])
            and b.get('earlier_response_event_ref')==a['event_ref']
            and b.get('source_other_refs')==[a['independently_responding_other_ref'],t['independently_responding_other_ref']]
            and end.get('actual_contrasted_episode_refs')==[j['id'],e['id']]
            and end.get('source_event_refs')==[a['event_ref'],j['event_ref'],e['event_ref']])


def _ordinary_productive_trial_standing(actor,end,t,episode_ref,clock):
    if (t.get('id')!=stable_id('lived_end_trial',{'actor':actor['id'],'possible_end':end['id'],
                'event':t.get('event_ref'),'option':t.get('original_situated_trial_ref')})
            or t.get('eliciting_possible_end_ref')!=end['id'] or t.get('original_end_origin_event')!=end['origin_event']
            or t.get('operation')!='SING' or t.get('actor_experienced_status')!='PERFORMED'
            or not isinstance(t.get('original_situated_trial_ref'),str)):return False
    lived=_qualified_solo_vocal_occurrence(actor,episode_ref,t['original_situated_trial_ref'])
    if not lived:return False
    e,sign=lived
    return (e['event_ref']==t.get('event_ref') and e['experience_ref']==t.get('experience_ref')
            and e['location']==end['productive_vocal_basis']['location']
            and end['origin_clock']<e['clock']<clock and sign in t.get('received_sign_refs',[]))


def ordinary_productive_vocal_project_standing(actor,project,clock):
    """Derived project availability requires its actual whole formative course."""
    rows=[e for e in actor.get('possible_ends',[]) if e.get('id')==project.get('possible_end_ref')]
    if len(rows)!=1:return False
    end=rows[0];b=project.get('ordinary_vocal_genesis_basis');evidence=project.get('takeup_evidence',{})
    t=evidence.get('productive_vocal_takeup_basis',{})
    if (end.get('status')!='TAKEN_UP_AS_PRACTICAL_PROJECT' or end.get('productive_vocal_basis')!=b
            or t.get('ordinary_vocal_genesis_basis')!=b or t.get('genesis_witness_ref')!=end.get('genesis_witness_ref')
            or not ordinary_productive_vocal_end_standing(actor,end,clock)):return False
    later=_qualified_solo_vocal_occurrence(actor,t.get('later_own_episode_ref'))
    if not later:return False
    e,sign=later
    if (not e['clock']<=clock or e['location']!=b['location']
            or e['event_ref']!=evidence.get('later_event') or e['experience_ref']!=evidence.get('later_experience_ref')
            or sign!=evidence.get('later_received_sign_ref') or sign not in evidence.get('actual_received_sign_refs',[])
            or e['selected_practical_option_ref']!=t.get('later_selected_option_ref')
            or project.get('id')!=stable_id('emergent_project',{'actor':actor['id'],'candidate':end['id'],'event':e['event_ref']})):return False
    trials=[q for q in end.get('trial_history',[]) if q.get('id')==t.get('trial_ref')]
    if len(trials)!=1 or not _ordinary_productive_trial_standing(actor,end,trials[0],t.get('trial_episode_ref'),e['clock']):return False
    receipts=[q for q in end.get('subsequent_takeup',[]) if q.get('project_ref')==project['id']
              and q.get('event')==e['event_ref'] and q.get('experience_ref')==e['experience_ref']
              and q.get('takeup_evidence')==evidence]
    return (len(receipts)==1 and t.get('source_event_refs')==end['source_event_refs']+[trials[0]['event_ref'],e['event_ref']])


def possible_productive_vocal_takeups(actor,experience,event_ref):
    """A distinct independent course after an actually performed issued trial."""
    own=_own_vocal_episode(actor,experience,event_ref)
    if own is None:return []
    cur,sign=own
    candidates=[]
    for end in actor.get("possible_ends",[]):
        if (end.get("genesis_family")!=PRODUCTIVE_VOCAL_FAMILY
                or end.get("status")!="POSSIBLE_NOT_ACQUIRED_MOTIVE"
                or end.get("possible_means")!=["SING"]):continue
        basis=end.get("productive_vocal_basis",{})
        if basis.get("location")!=cur.get("location"):continue
        if basis.get('source_route')=='ORDINARY_RESPONSIVE_COORDINATION_THEN_OWN_EXERCISE' and not ordinary_productive_vocal_end_standing(actor,end,cur['clock']):continue
        seeds=[x for x in actor.get("lived_genesis_episodes",[])
               if x.get("id")==basis.get("own_episode_ref")
               and x.get("event_ref")==end.get("origin_event")
               and x.get("actor")==actor["id"]]
        if len(seeds)!=1:continue
        trials=[]
        for t in end.get("trial_history",[]):
            if (t.get("operation")!="SING" or t.get("actor_experienced_status")!="PERFORMED"
                    or t.get("eliciting_possible_end_ref")!=end["id"]
                    or t.get("event_ref")==event_ref):continue
            lives=[x for x in actor.get("lived_genesis_episodes",[])
                   if x.get("actor")==actor["id"] and x.get("event_ref")==t.get("event_ref")
                   and x.get("experience_ref")==t.get("experience_ref")
                   and x.get("selected_possible_end_trial_ref")==t.get("original_situated_trial_ref")
                   and x.get("actor_felt_attempt")=="SING"
                   and x.get("selected_addressed_party_ref") is None
                   and x.get("location")==cur.get("location")
                   and not x.get("unfinished_own_activity")
                   and seeds[0]["clock"]<x["clock"]<cur["clock"]
                   and any(z.get("kind")=="performed_sing"
                           and z.get("source_actor")==actor["id"]
                           and z.get("cue_ref") in t.get("received_sign_refs",[])
                           for z in x.get("personally_perceived_sign_sources",[]))]
            if len(lives)==1:
                if basis.get('source_route')=='ORDINARY_RESPONSIVE_COORDINATION_THEN_OWN_EXERCISE' and not _ordinary_productive_trial_standing(actor,end,t,lives[0]['id'],cur['clock']):continue
                trials.append((t,lives[0]))
        if not trials:continue
        trial,lived=max(trials,key=lambda x:(x[1]["clock"],x[1]["id"]))
        takeup={"genesis_witness_ref":end["genesis_witness_ref"],
                "trial_ref":trial["id"],"trial_episode_ref":lived["id"],
                "later_own_episode_ref":cur["id"],
                "later_selected_option_ref":cur["selected_practical_option_ref"],
                "source_event_refs":[basis["joint_event_ref"],seeds[0]["event_ref"],
                                     lived["event_ref"],event_ref],
                "no_motive_fulfillment_or_mastery_inferred":True}
        if basis.get('source_route')=='ORDINARY_RESPONSIVE_COORDINATION_THEN_OWN_EXERCISE':
            takeup['source_event_refs'].insert(0,basis['earlier_response_event_ref'])
            takeup['ordinary_vocal_genesis_basis']=copy(basis)
        candidates.append({"kind":"TAKE_UP_POSSIBLE_END","possible_end_ref":end["id"],
                           "later_perceived_cue_ref":sign["id"],"means":["SING"],
                           "priority":.32,"productive_vocal_takeup_basis":takeup})
    return candidates[:3]


def possible_contrast_end(actor,experience,event_ref):
    """A fresh developmental candidate requiring different prior episodes.

    A previously lived unsuccessful activity and an *independent* later
    positive bodily receipt jointly make an otherwise absent end possible.
    An LLM may choose a richer phenomenological meaning, but it may only
    reference this actual pair, these offered means and these received signs.
    """
    if experience.get("actor")!=actor.get("id"):return []
    rows=actor.get("lived_genesis_episodes",[])
    current=[x for x in rows if x.get("event_ref")==event_ref
             and x.get("experience_ref")==experience.get("ref")]
    if len(current)!=1:return []
    cur=current[0]
    productive=_productive_vocal_contrast(actor,experience,event_ref)
    if productive is None:productive=_ordinary_productive_vocal_contrast(actor,experience,event_ref)
    if productive is not None:return [productive]
    if not cur.get("received_relief"):return []
    dependency=_dependency_contrast(actor,experience,event_ref,cur)
    if dependency is not None:return [dependency]
    prior=[x for x in rows if x.get("actor")==actor["id"]
           and type(x.get("clock")) is int
           and x["clock"]<cur["clock"]
           and x.get("unfinished_own_activity")
           and x.get("event_ref")!=event_ref
           and type(x.get("actor_felt_attempt")) is str]
    if not prior:return []
    earlier=max(prior,key=lambda x:(x["clock"],x["id"]))
    # The new good is not an automatic attempt to repeat identical behavior.
    # It may be addressed through some operation which actually exists
    # for the actor's present developmental body; never an invented faculty.
    means=[op for op in (earlier["actor_felt_attempt"],"SIGNAL","ORIENT")
           if op in ACTIONS and eligible(actor["body"],op)[0]]
    means=list(dict.fromkeys(means))[:3]
    if not means or not cur["received_sign_refs"]:return []
    # Without personally received cue terms, no globally named "caregiver"
    # or semantic category is installed inside a child.
    # The present sign vocabulary comes from the person's own sensed cues;
    # no analyst-named generic category can stand in for an absent sign.
    cues=cur["received_sign_tags"][:12]
    if not cues:
        return []
    # An LLM may offer a fallible interpretation, but cannot *create*
    # the operative goal by replacing actual episode/operation/need identity
    # with a more attractive unlicensed narrative.
    relieved_axis=sorted(cur["received_relief"],
        key=lambda axis:(-cur["received_relief"][axis],axis))[0]
    hypothesized_end=(
        "explore whether "+earlier["actor_felt_attempt"].lower()+
        " can help obtain "+relieved_axis+
        " after the earlier unfinished attempt")
    # The same material history can support distinct, competing *possible*
    # organizations. The LLM may select one typed interpretation; it cannot
    # supply an unseen caregiver, unattained bodily benefit, or invented act.
    licensed=[{
        "mode":"EXPERIMENT_WITH_OWN_PRIOR_OPERATION",
        "candidate_ref":stable_id("genetic_end_reading",{
            "actor":actor["id"],"later":cur["id"],"mode":"OWN_ACT"}),
        "object":hypothesized_end,
        "means":means,
        "addressed_party_ref":None,
        "source_received_sign_ref":cur["received_sign_refs"][0],
    }]
    independent_others=sorted({
        x["source_actor"] for x in cur.get(
            "personally_perceived_sign_sources",[])
        if type(x.get("source_actor")) is str
        and x["source_actor"]!=actor["id"]
        and x.get("kind") in (
            "performed_care","performed_feed","performed_signal")})
    if earlier["actor_felt_attempt"]=="SIGNAL" and (
            "SIGNAL" in means):
        for other in independent_others[:2]:
            sourced=next(x for x in cur["personally_perceived_sign_sources"]
                if x["source_actor"]==other and x.get("kind") in (
                    "performed_care","performed_feed","performed_signal"))
            licensed.append({
                "mode":"TRY_ADDRESSING_PERSONALLY_PERCEIVED_RESPONDER",
                "candidate_ref":stable_id("genetic_end_reading",{
                    "actor":actor["id"],"later":cur["id"],
                    "mode":"RESPONDER","other":other}),
                "object":"try signaling toward a previously sensed "+
                         "responder when seeking "+relieved_axis,
                "means":["SIGNAL"],"addressed_party_ref":other,
                "source_received_sign_ref":sourced["cue_ref"],
            })
    witness=stable_id("contrasted_lived_possibility",{
        "actor":actor["id"],"first":earlier["id"],"later":cur["id"]})
    if any(e.get("genesis_witness_ref")==witness
           for e in actor.get("possible_ends",[])):
        return []
    return [{
        "kind":"ACQUIRE_GENETIC_POSSIBLE_END",
        "genesis_witness_ref":witness,
        "prior_unfinished_episode_ref":earlier["id"],
        "later_relief_episode_ref":cur["id"],
        "later_perceived_cue_ref":cur["received_sign_refs"][0],
        "possible_object":hypothesized_end,
        "licensed_end_constructions":licensed,
        "chosen_end_mode":licensed[0]["mode"],
        "chosen_end_candidate_ref":licensed[0]["candidate_ref"],
        "relieved_bodily_axis":relieved_axis,
        "genesis_family":"SENSED_INTERRUPTION_THEN_RELIEF",
        "possible_means":means,
        "cue_terms":cues,
        "sourcefree_genesis_not_an_empirical_motive_law":True,
        "actor_conscious_explanation_not_imputed":True,
        "grade":GRADE}]


def admit_contrast_end(actor,experience,event_ref,proposal):
    """Existing development admission calls this on its staged actor copy."""
    if proposal.get("kind")!="ACQUIRE_GENETIC_POSSIBLE_END":
        raise ValueError("GENESIS_UNKNOWN_OPERATION")
    qualified=possible_contrast_end(actor,experience,event_ref)
    if len(qualified)!=1:
        raise ValueError("GENESIS_NO_DISTINCT_LIVED_CONTRAST")
    expected=qualified[0]
    productive=expected.get("productive_vocal_basis")
    first_field,second_field=(("prior_joint_episode_ref","later_independent_episode_ref")
                               if productive else ("prior_unfinished_episode_ref","later_relief_episode_ref"))
    if proposal.get("productive_vocal_basis")!=productive:
        raise ValueError("GENESIS_PRODUCTIVE_VOCAL_HISTORY_FORGERY")
    for field in ("genesis_witness_ref",first_field,second_field):
        if proposal.get(field)!=expected[field]:
            raise ValueError("GENESIS_HISTORICAL_SOURCE_FORGERY_"+field)
    if (proposal.get("genesis_family",expected["genesis_family"])!=expected["genesis_family"]
            or proposal.get("dependency_loss_basis")!=expected.get("dependency_loss_basis")):
        raise ValueError("GENESIS_DEPENDENCY_HISTORY_FORGERY")
    provided=proposal.get("possible_means")
    if (type(provided) is not list or not provided
            or len(provided)!=len(set(provided))
            or any(x not in expected["possible_means"] for x in provided)):
        raise ValueError("GENESIS_UNEXERCISED_FUTURE_MEANS")
    cue_terms=proposal.get("cue_terms",expected["cue_terms"])
    if (type(cue_terms) is not list or not cue_terms
            or any(type(x) is not str or x not in expected["cue_terms"]
                   for x in cue_terms)):
        raise ValueError("GENESIS_UNRECEIVED_SIGN_GENERALIZATION")
    selected_ref=proposal.get("chosen_end_candidate_ref",
                              expected["chosen_end_candidate_ref"])
    licensed=[v for v in expected["licensed_end_constructions"]
              if v["candidate_ref"]==selected_ref]
    if len(licensed)!=1:
        raise ValueError("GENESIS_UNLICENSED_QUALITATIVE_END")
    selected=licensed[0]
    # Distinct actually sensed responders may be represented by different
    # cue identities. The model must identify the EXACT one for its chosen
    # interpretation, rather than inherit the generic first cue.
    if proposal.get("later_perceived_cue_ref")!=selected[
            "source_received_sign_ref"]:
        raise ValueError("GENESIS_SELECTED_RESPONDER_SIGN_FORGED")
    mode=selected["mode"]
    if (proposal.get("chosen_end_mode",mode)!=mode or
            type(selected_ref) is not str):
        raise ValueError("GENESIS_END_MODE_CONFLICT")
    meaning=proposal.get("possible_object")
    # Reconstruct a contextual operation from lived sources, rather than
    # granting an arbitrary LLM-authored goal. A model can choose between
    # *licensed alternative readings* of one contradictory history.
    if meaning!=selected["object"]:
        raise ValueError("GENESIS_OPERATIVE_END_NOT_DERIVED_FROM_HISTORY")
    if any(x not in selected["means"] for x in provided):
        raise ValueError("GENESIS_SELECTED_END_MEANS_INCOMPATIBLE")
    interpretation=proposal.get("interpretive_hypothesis")
    if (interpretation is not None and
            (type(interpretation) is not str or len(interpretation)>512)):
        raise ValueError("GENESIS_INVALID_INTERPRETIVE_HYPOTHESIS")
    ident=stable_id("historically_emergent_end",{
        "actor":actor["id"],"witness":expected["genesis_witness_ref"]})
    if any(p.get("id")==ident for p in actor.get("possible_ends",[])):
        raise ValueError("GENESIS_DUPLICATE_END")
    first=next(x for x in actor["lived_genesis_episodes"]
               if x["id"]==expected[first_field])
    second=next(x for x in actor["lived_genesis_episodes"]
                if x["id"]==expected[second_field])
    end={
        "id":ident,"genesis_witness_ref":expected["genesis_witness_ref"],
        "possible_object":meaning,
        "genetic_end_mode":mode,
        "genetic_end_candidate_ref":selected_ref,
        "addressed_party_ref":selected["addressed_party_ref"],
        "source_responding_sign_ref":selected["source_received_sign_ref"],
        "genesis_family":expected["genesis_family"],
        "relieved_bodily_axis":expected["relieved_bodily_axis"],
        "model_interpretation_hypothesis_not_operative_end":interpretation,
        "possible_means":copy(provided),"cue_terms":copy(cue_terms),
        "status":"POSSIBLE_NOT_ACQUIRED_MOTIVE",
        "origin_event":event_ref,
        "origin_clock":experience["clock"],
        "experience_ref":experience["ref"],
        "actor_perceived_cue_ref":expected["later_perceived_cue_ref"],
        "eliciting_actor_action":first["actor_felt_attempt"],
        "actual_contrasted_episode_refs":[first["id"],second["id"]],
        "source_event_refs":[first["event_ref"],second["event_ref"]],
        "different_lived_events_required":True,
        "not_predeclared_project":True,
        "not_a_conscious_infant_end":True,
        "still_requires_future_takeup_to_become_motive":True,
        "phenomenological_meaning_is_defeasible":True,
        "grade":GRADE}
    if expected.get("dependency_loss_basis"):
        basis=copy(expected["dependency_loss_basis"])
        end["dependency_loss_basis"]=basis
        end["actual_contrasted_episode_refs"].insert(0,basis["supported_episode_ref"])
        end["source_event_refs"].insert(0,basis["supported_event_ref"])
        end["no_automatic_disaffection_or_independent_mastery"]=True
    if productive:
        end["productive_vocal_basis"]=copy(productive)
        if productive.get('source_route')=='ORDINARY_RESPONSIVE_COORDINATION_THEN_OWN_EXERCISE':
            end['source_event_refs'].insert(0,productive['earlier_response_event_ref'])
    actor.setdefault("possible_ends",[]).append(end)
    return {"kind":proposal["kind"],"possible_end":ident,
            "genesis_witness_ref":expected["genesis_witness_ref"],
            "status":"ADMITTED_CONTRASTED_POSSIBILITY_NOT_YET_MOTIVE",
            "grade":GRADE}


def possible_dependency_project_takeups(actor, experience, event_ref):
    """Offer a later enduring undertaking, not a reward for successful eating.

    The same dependency-derived end must have recruited an actual earlier
    trial. A distinct later self-selected nontrial course supplies the
    occasion for optional semantic reorganization. Original relation,
    event and practical power remain distinct from the newly acquired end.
    """
    aid=actor.get("id")
    clock=experience.get("clock")
    selected=experience.get("own_practical_selection") or {}
    request=selected.get("world_request") or {}
    if (experience.get("actor")!=aid or type(clock) is not int
            or experience.get("own_action")!="EAT"
            or experience.get("status")!="PERFORMED"
            or not experience.get("participated")
            or (experience.get("felt_enactment") or {}).get("attempted_operation")!="EAT"
            or selected.get("actor")!=aid
            or selected.get("status")!="ACTOR_POLICY_PRACTICAL_ATTEMPT"
            or selected.get("possible_end_trial") is not None
            or selected.get("selected_project_refs")!=[]
            or type(selected.get("option_id")) is not str
            or request.get("operation")!="EAT"
            or request.get("addressed_party_ref") is not None
            or experience.get("reciprocated_partner") is not None):
        return []
    rows=actor.get("lived_genesis_episodes",[])
    now=[x for x in rows if x.get("actor")==aid and x.get("event_ref")==event_ref
         and x.get("experience_ref")==experience.get("ref") and x.get("clock")==clock
         and x.get("actor_felt_attempt")=="EAT"
         and x.get("selected_practical_option_ref")==selected["option_id"]
         and x.get("received_relief",{}).get("nutrition")
         and not x.get("unfinished_own_activity")
         and not x.get("personally_lived_adverse_course")]
    if len(now)!=1:return []
    cur=now[0]
    signs=[c for c in experience.get("perceived_cues",[])
           if c.get("kind")=="performed_eat" and c.get("source_actor")==aid
           and c.get("id") in cur["received_sign_refs"]]
    if len(signs)!=1:return []
    candidates=[]
    for end in actor.get("possible_ends",[])[-128:]:
        if (end.get("status")!="POSSIBLE_NOT_ACQUIRED_MOTIVE"
                or end.get("genesis_family")!="INTERRUPTED_ACQUIRED_SUPPORT_THEN_INDEPENDENT_RELIEF"
                or end.get("possible_means")!=["EAT"]
                or not end.get("dependency_loss_basis")):continue
        origin=end["dependency_loss_basis"]
        seed=[x for x in rows if x.get("id")==origin.get("independent_episode_ref")
              and x.get("actor")==aid and x.get("event_ref")==end.get("origin_event")]
        if len(seed)!=1 or seed[0].get("location")!=cur.get("location"):continue
        if not ({str(t).casefold() for t in signs[0].get("tags",[])}
                & {str(t).casefold() for t in end.get("cue_terms",[])}):continue
        trials=[]
        for t in end.get("trial_history",[]):
            if (t.get("operation")!="EAT" or t.get("actor_experienced_status")!="PERFORMED"
                    or t.get("eliciting_possible_end_ref")!=end["id"]
                    or t.get("event_ref")==event_ref):continue
            lived=[x for x in rows if x.get("actor")==aid and x.get("event_ref")==t.get("event_ref")
                   and x.get("experience_ref")==t.get("experience_ref")
                   and x.get("actor_felt_attempt")=="EAT"
                   and seed[0]["clock"]<x["clock"]<clock
                   and x.get("location")==cur.get("location")
                   and x.get("received_relief",{}).get("nutrition")
                   and not x.get("unfinished_own_activity")
                   and not x.get("personally_lived_adverse_course")
                   and set(t.get("received_sign_refs",[]))&set(x.get("received_sign_refs",[]))]
            if len(lived)==1:trials.append((t,lived[0]))
        if not trials:continue
        t,prior=max(trials,key=lambda pair:pair[1]["clock"])
        basis={"dependency_practice_ref":origin["practice_ref"],
               "origin_independent_episode_ref":seed[0]["id"],
               "earlier_lived_trial_ref":t["id"],"earlier_trial_episode_ref":prior["id"],
               "later_independent_episode_ref":cur["id"],"later_selected_option_ref":selected["option_id"],
               "source_event_refs":[seed[0]["event_ref"],prior["event_ref"],event_ref],
               "not_proof_of_motive_fulfillment_or_mastery":True}
        candidates.append({"kind":"TAKE_UP_POSSIBLE_END","possible_end_ref":end["id"],
                           "later_perceived_cue_ref":signs[0]["id"],"means":["EAT"],
                           "priority":.4,"dependency_takeup_basis":basis})
    return candidates[:3]
