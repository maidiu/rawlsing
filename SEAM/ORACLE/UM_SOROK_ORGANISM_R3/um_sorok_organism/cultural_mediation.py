"""SORACLE R3: world-grounded cultural object mediation, not installed language.

A particular other person can enact public SPEAK with a materially present,
visible object. The learner only has an accessible auditory/visual *occasion*,
not the speaker's word, private intention or a mastered semantic category.
A distinct learner-initiated investigation of that same object can condition
a reusable, provisional way to attend to it. The world keeps object identity
and ownership. The learner keeps only personally acquired practices.

These are typed fictional hypotheses, not a universal social-learning law.
"""
from .types import copy, stable_id, GRADE
from .organism import eligible
from .social_vocal_development import ordinary_expressive_opportunity

DEMONSTRATION_KIND="performed_speak"
ACQUIRED="ACQUIRED_SITUATED_PUBLIC_OBJECT_REFERENCE"
SUSPENDED="SUSPENDED_AFTER_FAILED_OBJECT_INQUIRY"


def _present_obj(world,actor_id,object_ref):
    loc=world.get("positions",{}).get(actor_id)
    obj=world.get("material_objects",{}).get(object_ref)
    return (type(obj) is dict and obj.get("id")==object_ref
            and obj.get("visible") is True
            and obj.get("location")==loc)


def conserve_personally_heard_reference(actor,experience,event_ref,world):
    """Retain the actual source sign, never the speaker's alleged intention."""
    if (experience.get("actor")!=actor.get("id")
            or type(event_ref) is not str or not event_ref
            or type(experience.get("clock")) is not int
            or experience.get("clock")!=world.get("clock")):
        raise ValueError("CULTURE_EXPERIENCE_NOT_AT_ACTUAL_WORLD_EVENT")
    rows=[]
    for cue in experience.get("perceived_cues",[]):
        if not (type(cue) is dict and
                cue.get("kind")==DEMONSTRATION_KIND
                and cue.get("actual_spoken_object_demonstration") is True
                and type(cue.get("source_actor")) is str
                and cue["source_actor"]!=actor["id"]
                and type(cue.get("id")) is str
                and type(cue.get("material_object_ref")) is str):
            continue
        obj=cue["material_object_ref"]
        if not _present_obj(world,actor["id"],obj):continue
        if cue.get("modality")!="auditory":continue
        ref=stable_id("personally_heard_object_reference",{
            "actor":actor["id"],"event":event_ref,"cue":cue["id"],
            "object":obj})
        if any(x.get("id")==ref for x in actor.get("cultural_demonstrations",[])):
            raise ValueError("CULTURE_DUPLICATED_PERSONAL_DEMONSTRATION")
        row={"id":ref,"actor":actor["id"],"event_ref":event_ref,
            "experience_ref":experience["ref"],
            "clock":experience["clock"],
            "heard_source_actor":cue["source_actor"],
            "received_public_sign_ref":cue["id"],
            "object_ref":obj,"location":experience.get("location"),
            "speaker_was_observed_not_assumed_teacher":True,
            "public_sound_actually_heard":True,
            "object_materially_present":True,
            "specific_word_not_encoded":True,
            "speaker_private_meaning_not_known":True,
            "not_yet_an_acquired_cultural_meaning":True,
            "grade":GRADE}
        actor.setdefault("cultural_demonstrations",[]).append(row)
        rows.append(row)
    return rows


def possible_cultural_object_inquiry(actor,experience,event_ref):
    """Formation requires a distinct *own actual investigation* of this object."""
    if experience.get("actor")!=actor.get("id"):return []
    if not (experience.get("own_action")=="INSPECT"
            and experience.get("status")=="PERFORMED"
            and (experience.get("felt_enactment") or {}).get(
                "attempted_operation")=="INSPECT"
            and type(experience.get("clock")) is int):
        return []
    signs=[c for c in experience.get("perceived_cues",[])
           if type(c) is dict and c.get("kind")=="performed_inspect"
           and type(c.get("material_object_ref")) is str
           and type(c.get("id")) is str
           and c.get("source_actor")==actor["id"]]
    if len(signs)!=1:return []
    obj=signs[0]["material_object_ref"]
    prior=[x for x in actor.get("cultural_demonstrations",[])
           if x.get("actor")==actor["id"]
           and x.get("object_ref")==obj
           and x.get("event_ref")!=event_ref
           and x.get("location")==experience.get("location")
           and type(x.get("clock")) is int
           and x["clock"]<experience["clock"]]
    if not prior:return []
    earlier=max(prior,key=lambda x:(x["clock"],x["id"]))
    identity=stable_id("situated_public_object_reference",{
        "actor":actor["id"],"demonstration":earlier["id"],
        "investigation":event_ref,"object":obj})
    if any(x.get("id")==identity for x in actor.get(
            "cultural_reference_practices",[])):
        return []
    return [{
        "kind":"ACQUIRE_SITUATED_CULTURAL_REFERENCE",
        "practice_ref":identity,"object_ref":obj,
        "demonstration_ref":earlier["id"],
        "personal_inspection_sign_ref":signs[0]["id"],
        "speaker_ref":earlier["heard_source_actor"],
        "hypothesis":"ATTEND_AGAIN_TO_OBJECT_PUBLICLY_REFERRED_TO_BY_OTHER",
        "no_lexical_understanding_or_inferred_private_intent":True,
        "grade":GRADE}]


def admit_cultural_reference(actor,experience,event_ref,proposal):
    possible=possible_cultural_object_inquiry(actor,experience,event_ref)
    if len(possible)!=1:raise ValueError("CULTURE_NO_INDEPENDENT_PRACTICED_REFERENCE")
    required=possible[0]
    for key in ("practice_ref","object_ref","demonstration_ref",
                "personal_inspection_sign_ref","speaker_ref","hypothesis"):
        if proposal.get(key)!=required[key]:
            raise ValueError("CULTURE_UNSOURCED_"+key)
    old=next(x for x in actor["cultural_demonstrations"]
             if x["id"]==required["demonstration_ref"])
    rec={"id":required["practice_ref"],"actor":actor["id"],
         "object_ref":required["object_ref"],
         "particular_speaker_ref":required["speaker_ref"],
         "source_demonstration_ref":old["id"],
         "source_investigation_ref":required["personal_inspection_sign_ref"],
         "source_event_refs":[old["event_ref"],event_ref],
         "origin_clock":experience["clock"],
         "location":experience.get("location"),
         "status":ACQUIRED,"operation":"INSPECT",
         "function":"PERSONALLY_PRACTICED_FOLLOWING_OF_OTHER_PUBLIC_ATTENTION",
         "not_learning_any_specific_word":True,
         "not_assuming_speaker_was_teaching":True,
         "not_a_universal_cultural_fitness_score":True,
         "other_private_meaning_unavailable":True,
         "material_owner_not_transferred":True,
         "revisions":[],"grade":GRADE}
    actor.setdefault("cultural_reference_practices",[]).append(rec)
    return {"kind":proposal["kind"],"reference_ref":rec["id"],
            "status":"ACQUIRED_SOURCEFREE_SITUATED_REFERENCE_NOT_WORD",
            "grade":GRADE}


def cultural_object_alternatives(constitution,access,option):
    """One person's own exposure changes their next exact-object option."""
    if option.get("action")=="SPEAK":
        # A previously acquired way of attending to a particular thing can
        # become an occasion of *one's own* expression once independent
        # social vocal life has actually generated expressive capacity.
        # Do not produce a lexical item, project, correct concept or teaching
        # intention. World authority still settles material presence.
        expression=ordinary_expressive_opportunity(constitution,access)
        if expression is None:return []
        present={c.get("material_object_ref") for c in access.cues
                 if c.get("kind")=="material_object_present"}
        out=[];seen=set()
        for record,demo,investigation in qualified_exercised_cultural_sources(
                constitution.actor,constitution.clock,
                constitution.cultural_reference_practices,
                constitution.cultural_demonstrations,constitution.object_encounters):
            obj=record["object_ref"]
            if (obj in seen or obj not in present
                    or record.get("location")!=access.location):continue
            # Preserve the current acquired status and the exact historical
            # receipt before an object-bound expressive alternative stands.
            if not _reference_ancestry(constitution,constitution.actor,
                                       record["id"],constitution.clock):continue
            seen.add(obj)
            basis={"actor":constitution.actor,"clock":constitution.clock,
                   "reference":record["id"],
                   "vocal_coordination":expression["vocal_coordination_practice_ref"],
                   "object":obj}
            out.append({"option_id":stable_id("cultural_reference_to_own_expression",basis),
                "actor":constitution.actor,"as_of_clock":constitution.clock,
                "operation":"SPEAK","project_id":None,"priority":None,
                "anticipated_difference":None,"beneficiary_as_apprehended":None,
                "grounds_status":"ACQUIRED_CULTURAL_ATTENTION_MEETS_ACQUIRED_VOCAL_COORDINATION",
                "world_request":{"operation":"SPEAK","material_object_ref":obj,
                                 "addressed_party_ref":None},
                "binding_status":"ACTUAL_PRESENT_OBJECT_NOT_SEMANTIC_MASTERY",
                "cultural_reference_ref":record["id"],
                "vocal_coordination_practice_ref":expression["vocal_coordination_practice_ref"],
                "source_event_refs":list(dict.fromkeys(record["source_event_refs"]+
                                     expression["source_event_refs"])),
                "source_aggregate_refs":copy(expression["source_aggregate_refs"]),
                "not_a_learned_word_or_intended_teaching":True,
                "not_a_granted_property_right":True,"grade":GRADE})
        return out
    if option.get("action")!="INSPECT" or "INSPECT" not in access.affordances:
        return []
    ok,_=eligible(constitution.body,"INSPECT")
    if not ok:return []
    available={c.get("material_object_ref") for c in access.cues
              if type(c) is dict and c.get("kind")=="material_object_present"}
    proposals=[]
    already=set()
    invalid_acquired_demonstrations=set()
    for record in reversed(getattr(constitution,
                                   "cultural_reference_practices",[])):
        obj=record.get("object_ref")
        if (record.get("status")!=ACQUIRED or
                obj in already or obj not in available or
                record.get("location")!=access.location):
            continue
        # The same ancestry reader already protects actual exercised
        # cultural inquiry. Use it before issuing the acquired alternative,
        # including a practice acquired at the just-settled current clock.
        # Do not erase history or convert a severed acquisition into a
        # purported first demonstration of the very same source.
        if not _reference_ancestry(constitution,constitution.actor,
                                   record.get("id"),constitution.clock+1):
            invalid_acquired_demonstrations.add(record.get("source_demonstration_ref"))
            continue
        already.add(obj)
        proposals.append({
            "option_id":stable_id("culturally_acquired_object_inquiry",{
                "actor":constitution.actor,"clock":constitution.clock,
                "reference":record["id"]}),
            "actor":constitution.actor,"as_of_clock":constitution.clock,
            "operation":"INSPECT","project_id":None,
            "grounds_status":"ACTOR_ACQUIRED_SITUATED_CULTURAL_REFERENCE",
            "world_request":{"operation":"INSPECT",
                "material_object_ref":obj,"addressed_party_ref":None},
            "binding_status":"ACTUAL_PRESENT_OBJECT_NOT_SEMANTIC_MASTERY",
            "cultural_reference_ref":record["id"],
            "source_event_refs":copy(record["source_event_refs"]),
            "not_a_granted_property_right":True,
            "not_a_mindreading_claim":True,
            "grade":GRADE})
    for record in reversed(getattr(constitution,"cultural_demonstrations",[])):
        obj=record.get("object_ref")
        if (record.get("id") in invalid_acquired_demonstrations
                or obj in already or obj not in available
                or record.get("location")!=access.location):
            continue
        already.add(obj)
        proposals.append({
            "option_id":stable_id("personally_heard_object_trial",{
                "actor":constitution.actor,"clock":constitution.clock,
                "demonstration":record["id"]}),
            "actor":constitution.actor,"as_of_clock":constitution.clock,
            "operation":"INSPECT","project_id":None,
            "grounds_status":"UNTESTED_PERSONALLY_HEARD_PUBLIC_OBJECT_REFERENCE",
            "world_request":{"operation":"INSPECT",
                "material_object_ref":obj,"addressed_party_ref":None},
            "binding_status":"OBJECT_PRESENT_NO_MEANING_YET_ACQUIRED",
            "source_demonstration_ref":record["id"],
            "speaker_private_intent":"UNKNOWN",
            "grade":GRADE})
    return proposals


def choose_culturally_situated_object_inquiry(options):
    """No invisible preference slider: pick one warranted exact-object trial.

    Abstain on incompatible projects, active opposed current or several equally
    learned referents. This is a sourcefree fallback policy, not human science.
    """
    if any(o.get("project_courses")
           or o.get("psychodynamic_status")=="UNRESOLVED_CONTRADICTION"
           for o in options):
        return None
    alts=[a for o in options if o.get("action")=="INSPECT"
          for a in o.get("practical_alternatives",[])
          if a.get("grounds_status") in (
              "ACTOR_ACQUIRED_SITUATED_CULTURAL_REFERENCE",
              "UNTESTED_PERSONALLY_HEARD_PUBLIC_OBJECT_REFERENCE")]
    strong=[a for a in alts if a["grounds_status"]==(
        "ACTOR_ACQUIRED_SITUATED_CULTURAL_REFERENCE")]
    eligible_set=strong if strong else alts
    if len(eligible_set)!=1:return None
    return {
        "action":"INSPECT",
        "practical_option_id":eligible_set[0]["option_id"],
        "sourcefree_policy":"PARTICULAR_ACTOR_HISTORY_GUIDES_INQUIRY",
        "speaker_does_not_select_childs_action":True,
        "not_an_inferred_conscious_intention":True}


def possible_reference_revision(actor,experience,event_ref):
    """Material frustration changes practice without denying the past."""
    if experience.get("actor")!=actor.get("id") or (
            experience.get("own_action")!="INSPECT" or
            experience.get("status")!="PARTIAL" or
            (experience.get("felt_enactment") or {}).get(
                "attempted_operation")!="INSPECT"):
        return []
    # An incomplete INSPECT is NOT automatically an object-specific failure.
    # Require the actor's independently frozen exact-object practical choice.
    choice=experience.get("own_practical_selection") or {}
    if choice.get("world_request",{}).get("operation")!="INSPECT":
        return []
    obj=choice.get("world_request",{}).get("material_object_ref")
    chosen_ref=choice.get("cultural_reference_ref")
    chosen_clock=choice.get("as_of_clock")
    # The same thing can sustain several acquired practices, each through
    # a different historical occasion. Do not infer which was exercised
    # from object identity, list order, or the number of standing records.
    if (type(chosen_ref) is not str or not chosen_ref
            or type(obj) is not str or choice.get("actor")!=actor["id"]
            or choice.get("project_id") is not None
            or type(chosen_clock) is not int
            or type(experience.get("clock")) is not int
            or chosen_clock>=experience["clock"]
            or choice.get("option_id")!=stable_id("culturally_acquired_object_inquiry",{
                "actor":actor["id"],"clock":chosen_clock,"reference":chosen_ref})):
        return []
    # Allow a practice acquired at the preceding event boundary to be used
    # immediately. Recheck its exact own demonstration and inspection, not
    # an objective description of what the speaker intended.
    refs=[r for r,_,_ in qualified_exercised_cultural_sources(
            actor["id"],chosen_clock+1,actor.get("cultural_reference_practices",[]),
            actor.get("cultural_demonstrations",[]),actor.get("object_encounters",[]))
          if r["id"]==chosen_ref and r["object_ref"]==obj
          and r.get("location")==experience.get("location")]
    if len(refs)!=1:return []
    return [{"kind":"REVISE_SITUATED_CULTURAL_REFERENCE",
             "practice_ref":refs[0]["id"],
             "source_failed_attempt_event":event_ref,
             "status":"SUSPEND_AFTER_PERSONALLY_FAILED_INQUIRY",
             "does_not_prove_false_word_meaning":True,"grade":GRADE}]


def admit_reference_revision(actor,experience,event_ref,proposal):
    cands=possible_reference_revision(actor,experience,event_ref)
    if len(cands)!=1 or any(proposal.get(k)!=cands[0][k]
                           for k in ("practice_ref",
                                     "source_failed_attempt_event","status")):
        raise ValueError("CULTURE_REVISION_UNQUALIFIED")
    record=next(r for r in actor["cultural_reference_practices"]
                if r["id"]==cands[0]["practice_ref"])
    record["revisions"].append({"event_ref":event_ref,
         "prior_status":record["status"],"next_status":SUSPENDED,
         "experience_ref":experience["ref"],
         "not_a_refutation_of_other_person_intent":True,
         "grade":GRADE})
    record["status"]=SUSPENDED
    return {"kind":proposal["kind"],"reference_ref":record["id"],
            "status":"SUSPENDED_BY_ACTOR_FAILED_INQUIRY_NOT_FALSE_MEANING",
            "grade":GRADE}


def qualified_exercised_cultural_sources(actor_id, clock, practices, demos, encounters):
    """Common historical qualification for R55 formation and R56 recruitment.

    A source is an admitted cultural reference with its own earlier heard
    demonstration and actual investigation, not a recalled proposition.
    No assertion that an analyst's historical relation is the actor's concept.
    """
    for practice in practices:
        acquired=practice.get('origin_clock')
        old=practice.get('object_ref')
        events=practice.get('source_event_refs',[])
        if (practice.get('actor')!=actor_id or practice.get('status')!=ACQUIRED
                or type(old) is not str or type(acquired) is not int
                or acquired>=clock or len(events)!=2 or len(set(events))!=2):
            continue
        source=[d for d in demos if d.get('id')==practice.get('source_demonstration_ref')
                and d.get('actor')==actor_id and d.get('object_ref')==old
                and d.get('event_ref')==events[0]
                and d.get('heard_source_actor')==practice.get('particular_speaker_ref')
                and type(d.get('clock')) is int and d['clock']<acquired]
        exercised=[e for e in encounters if e.get('actor')==actor_id
                   and e.get('event_ref')==events[1]
                   and e.get('material_object_ref')==old
                   and e.get('perceived_cue_ref')==practice.get('source_investigation_ref')
                   and e.get('personally_attempted_operation')=='INSPECT']
        if len(source)==len(exercised)==1:
            yield practice,source[0],exercised[0]


def recruit_cross_object_attention(constitution,access):
    """An exercised social way of attending can mediate a NEW material thing.

    A current accessible sign of that particular Other actually making a
    different visible object can recruit a former way of attending. This is
    a provisional contextual transfer, not semantic equivalence, inferred
    teaching intention, recognition of ownership, or a new acquired end.
    One bounded focal nomination; retain actual sign and source identities.
    """
    if constitution.actor!=access.actor:
        raise ValueError('CULTURE_ATTENTION_FOREIGN_ACTOR')
    if ('INSPECT' not in access.affordances
            or not eligible(constitution.body,'INSPECT')[0]):
        return []
    present={c.get('material_object_ref'):c for c in access.cues
             if c.get('kind')=='material_object_present'
             and c.get('location')==access.location
             and c.get('clock')==access.world_clock}
    signs=[c for c in access.cues
           if c.get('kind')=='performed_make_object'
           and c.get('modality')=='visual'
           and c.get('clock')==access.world_clock
           and c.get('location')==access.location
           and c.get('material_object_ref') in present
           and type(c.get('source_actor')) is str
           and c['source_actor']!=constitution.actor]
    if not signs:return []
    sources=list(qualified_exercised_cultural_sources(
        constitution.actor,constitution.clock,
        constitution.cultural_reference_practices,
        constitution.cultural_demonstrations,constitution.object_encounters))
    out=[]
    for practice,demo,exercised in sources:
        ancestry=_reference_ancestry(constitution,constitution.actor,practice['id'],constitution.clock)
        if ancestry is None:continue
        for sign in signs:
            obj=sign['material_object_ref']
            if (obj==practice['object_ref']
                    or sign['source_actor']!=demo['heard_source_actor']):
                continue
            # Do not grant a novel orientation after the actor has already
            # independently investigated this particular object. Mere prior
            # passive reception of its making is not a completed inquiry.
            if any(e.get('actor')==constitution.actor
                   and e.get('material_object_ref')==obj
                   and e.get('source_kind')=='performed_inspect'
                   and e.get('personally_attempted_operation')=='INSPECT'
                   for e in constitution.object_encounters):
                continue
            basis={'actor':constitution.actor,'as_of_clock':access.world_clock,
                   'location':access.location,'source_practice_ref':practice['id'],
                   'source_demonstration_ref':demo['id'],
                   'source_exercised_encounter_ref':exercised['id'],
                   'earlier_material_object_ref':practice['object_ref'],
                   'new_material_object_ref':obj,
                   'current_making_sign_ref':sign['id'],
                   'current_visible_object_cue_ref':present[obj]['id'],
                   'particular_other_ref':sign['source_actor'],'source_ancestry':ancestry}
            out.append({**basis,
                'recruitment_ref':stable_id('cross_object_attention',basis),
                'kind':'ACQUIRED_SOCIAL_ATTENTION_RECRUITED_ACROSS_OBJECTS',
                'not_a_conscious_analogy_or_motive':True,
                'not_actual_attention_or_material_permission':True,
                'grade':GRADE})
    # Ambiguity remains a real limitation; pick a bounded historically
    # qualified occasion, without a numeric strength or ranking of desires.
    return sorted(out,key=lambda x:(x['current_making_sign_ref'],
                                    x['source_practice_ref']))[:1]


def _history(owner, key):
    return owner.get(key, []) if isinstance(owner, dict) else getattr(owner, key, [])


def _one(rows):
    return rows[0] if len(rows) == 1 else None


def _reference_ancestry(owner, aid, ref, clock):
    """Historical identity, not present applicability of the practice.

    A subsequent suspension does not retroactively erase an earlier exercise.
    We still require the original personally heard and investigated sources.
    """
    from .types import digest
    row = _one([r for r in _history(owner, 'cultural_reference_practices')
                if r.get('id') == ref and r.get('status') in (ACQUIRED, SUSPENDED)])
    if not row:return None
    original = {k:v for k,v in row.items() if k not in ('status','revisions')}
    found = _one(list(qualified_exercised_cultural_sources(aid, clock,
        [{**row,'status':ACQUIRED}], _history(owner,'cultural_demonstrations'),
        _history(owner,'object_encounters'))))
    if not found:return None
    _, demo, encounter = found
    if ref != stable_id('situated_public_object_reference', {
            'actor':aid,'demonstration':demo['id'],
            'investigation':encounter['event_ref'],'object':row['object_ref']}):return None
    if demo['id']!=stable_id('personally_heard_object_reference',{'actor':aid,'event':demo['event_ref'],
            'cue':demo['received_public_sign_ref'],'object':row['object_ref']}):return None
    if encounter['id']!=stable_id('object_experience',{'actor':aid,'event':encounter['event_ref'],
            'cue':encounter['perceived_cue_ref'],'object':row['object_ref']}):return None
    paths = _history(owner,'evidence_paths')
    for source, sign, kind, speaker in ((demo,demo['received_public_sign_ref'],'performed_speak',row['particular_speaker_ref']),
                         (encounter,encounter['perceived_cue_ref'],'performed_inspect',aid)):
        p = _one([p for p in paths if p.get('event')==source['event_ref']
                    and p.get('experience_ref')==source['experience_ref']
                    and sign in p.get('received_cue_refs',[])])
        ep=_one([e for e in _history(owner,'lived_genesis_episodes') if e.get('actor')==aid
                 and e.get('event_ref')==source['event_ref'] and e.get('experience_ref')==source['experience_ref']])
        if not p:return None
        # Passive personally heard demonstrations need not create a genesis
        # episode; their dedicated cultural receipt is the native owner.
        if kind=='performed_speak':
            if demo.get('public_sound_actually_heard') is not True or demo.get('object_materially_present') is not True or demo.get('heard_source_actor')!=speaker or speaker==aid:return None
        elif not ep or not any(z.get('cue_ref')==sign and z.get('kind')==kind and z.get('source_actor')==speaker
                                      for z in ep.get('personally_perceived_sign_sources',[])):return None
    return {'reference_digest':digest(original),'demonstration_digest':digest(demo),
            'investigation_digest':digest(encounter),'object_ref':row['object_ref'],
            'speaker_ref':row['particular_speaker_ref'],'location':row['location']}


def freeze_exercised_cultural_inquiry(actor, experience):
    """Compact exact selected and settled reference; never a conscious reason."""
    s=experience.get('own_practical_selection') or {}; ref=s.get('cultural_reference_ref')
    clock=s.get('as_of_clock'); aid=actor['id']
    if (experience.get('actor')!=aid or experience.get('own_action')!='INSPECT'
            or experience.get('status')!='PERFORMED' or s.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
            or not isinstance(ref,str) or s.get('actor')!=aid or type(clock) is not int
            or clock>=experience['clock'] or s.get('selected_project_refs')!=[]
            or s.get('possible_end_trial') or s.get('option_id')!=stable_id('culturally_acquired_object_inquiry',
                    {'actor':aid,'clock':clock,'reference':ref})):return None
    r=_one([r for r in actor.get('cultural_reference_practices',[]) if r['id']==ref and r['status']==ACQUIRED])
    if not r:return None
    a=_reference_ancestry(actor,aid,ref,clock+1)
    if (not a or a['location']!=experience.get('location') or s.get('world_request',{}).get('operation')!='INSPECT'
            or s['world_request'].get('material_object_ref')!=a['object_ref']):return None
    sign=_one([q for q in experience.get('perceived_cues',[]) if q.get('kind')=='performed_inspect'
               and q.get('source_actor')==aid and q.get('material_object_ref')==a['object_ref']])
    if not sign:return None
    return {'actor':aid,'reference_ref':ref,'as_of_clock':clock,'option_ref':s['option_id'],
            'received_sign_ref':sign['id'],**a,'not_choice_reason_or_self_knowledge':True}


def exercised_cross_object_inquiry_sources(owner,location,before_clock,episode_refs=None):
    """A way of attending, actually used beyond its original object.

    Reuse the existing selected R56 witness. The Other and original object
    need not be present in the later receiving activity. No claim of an
    acquired general concept, conscious analogy, or automatic formation.
    """
    from .types import digest
    from .unintended_goods import selected_cross_object_attention_use
    if type(before_clock) is not int:return []
    aid=owner['id'] if isinstance(owner,dict) else owner.actor
    paths=_history(owner,'evidence_paths')
    episodes=_history(owner,'lived_genesis_episodes')
    encounters=_history(owner,'object_encounters')
    out=[]
    for p in paths:
        n=p.get('selected_cross_object_attention_analytic_only')
        if not isinstance(n,dict) or n.get('actor')!=aid or n.get('location')!=location:continue
        ev=p.get('event');ex=p.get('experience_ref');obj=n.get('new_material_object_ref')
        ep=_one([e for e in episodes if e.get('actor')==aid and e.get('event_ref')==ev
            and e.get('experience_ref')==ex and e.get('location')==location
            and type(e.get('clock')) is int and e['clock']<before_clock
            and (episode_refs is None or e.get('id') in episode_refs)])
        if not ep:continue
        enc=_one([q for q in encounters if q.get('actor')==aid and q.get('event_ref')==ev
            and q.get('experience_ref')==ex and q.get('material_object_ref')==obj
            and q.get('source_kind')=='performed_inspect' and q.get('personally_attempted_operation')=='INSPECT'
            and q.get('perceived_cue_ref') in p.get('received_cue_refs',[])])
        if not enc:continue
        sign=enc['perceived_cue_ref']
        if not any(z.get('cue_ref')==sign and z.get('kind')=='performed_inspect'
                   and z.get('source_actor')==aid for z in ep.get('personally_perceived_sign_sources',[])):continue
        use=selected_cross_object_attention_use(owner,ev,ex,obj,sign)
        if not use:continue
        prior=_one([q for q in encounters if q.get('id')==n.get('source_exercised_encounter_ref')])
        if not prior:continue
        b={'actor':aid,'reference_ref':use['source_practice_ref'],
           'speaker_ref':use['source_ancestry']['speaker_ref'],'object_ref':obj,
           'earlier_object_ref':use['source_ancestry']['object_ref'],
           'location':location,'clock':ep['clock'],'as_of_clock':before_clock,'episode_ref':ep['id'],
           'event_ref':ev,'experience_ref':ex,'encounter_ref':enc['id'],
           'selection_digest':use['nomination_digest'],'episode_digest':digest(ep),'encounter_digest':digest(enc),
           'source_kind':'ACTUALLY_EXERCISED_CROSS_OBJECT_ATTENTION',
           'selected_attention_use':use,
           'earlier_received_description':copy(prior.get('received_public_description')),
           'exercised_received_description':copy(enc.get('received_public_description')),
           'not_current_permission_or_speakers_intent':True}
        out.append({'id':stable_id('exercised_cultural_inquiry_source',b),**b})
    return sorted(out,key=lambda r:(r['clock'],r['id']),reverse=True)


def exercised_cultural_inquiry_sources(owner, location, before_clock, episode_refs=None):
    """Exact prior acquired-reference inquiry, distinct from its first genesis."""
    from .types import digest
    from .historical_symbolic_means import performed_episode
    aid=owner['id'] if isinstance(owner,dict) else owner.actor
    paths=_history(owner,'evidence_paths'); encounters=_history(owner,'object_encounters')
    view={'id':aid,'evidence_paths':paths,'participation_history':_history(owner,'participation_history')}
    out=[]
    # Only retained settled selection witnesses are eligible for this route.
    for p in paths:
        w=p.get('selected_cultural_inquiry_analytic_only')
        if not isinstance(w,dict) or w.get('actor')!=aid or w.get('location')!=location:continue
        ev=p.get('event'); ex=p.get('experience_ref'); ref=w.get('reference_ref'); clock=w.get('as_of_clock')
        if type(clock) is not int or clock>=before_clock or w.get('not_choice_reason_or_self_knowledge') is not True:continue
        a=_reference_ancestry(owner,aid,ref,clock+1)
        if (not a or any(w.get(k)!=v for k,v in a.items()) or w.get('option_ref')!=stable_id(
                'culturally_acquired_object_inquiry',{'actor':aid,'clock':clock,'reference':ref})
                or p.get('practical_option_ref')!=w['option_ref']):continue
        sign=w.get('received_sign_ref')
        ep=_one([e for e in _history(owner,'lived_genesis_episodes') if e.get('event_ref')==ev and e.get('experience_ref')==ex
                and e.get('actor')==aid and e.get('actor_felt_attempt')=='INSPECT' and e.get('location')==location
                and e.get('selection_source')=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
                and e.get('selected_practical_option_ref')==w['option_ref'] and not e.get('selected_project_refs')
                and not e.get('selected_possible_end_trial_ref') and type(e.get('clock')) is int
                and clock<e['clock']<before_clock and (episode_refs is None or e.get('id') in episode_refs)])
        if (not ep or ep.get('id')!=stable_id('personally_lived_genesis_episode',{'actor':aid,'event':ev,'experience':ex})
                or sign not in ep.get('received_sign_refs',[]) or sign not in p.get('received_cue_refs',[])
                or not performed_episode(view,ep)):continue
        enc=_one([q for q in encounters if q.get('actor')==aid and q.get('event_ref')==ev and q.get('experience_ref')==ex
                  and q.get('material_object_ref')==w['object_ref'] and q.get('perceived_cue_ref')==sign
                  and q.get('personally_attempted_operation')=='INSPECT' and q.get('source_kind')=='performed_inspect'
                  and q.get('id')==stable_id('object_experience',{'actor':aid,'event':ev,'cue':sign,'object':w['object_ref']})])
        if (not enc or not any(z.get('cue_ref')==sign and z.get('kind')=='performed_inspect' and z.get('source_actor')==aid
                              for z in ep.get('personally_perceived_sign_sources',[]))):continue
        b={'actor':aid,'reference_ref':ref,'speaker_ref':w['speaker_ref'],'object_ref':w['object_ref'],
           'location':location,'clock':ep['clock'],'as_of_clock':before_clock,'episode_ref':ep['id'],
           'event_ref':ev,'experience_ref':ex,'encounter_ref':enc['id'],
           'selection_digest':digest(w),'episode_digest':digest(ep),'encounter_digest':digest(enc),
           'not_current_permission_or_speakers_intent':True}
        out.append({'id':stable_id('exercised_cultural_inquiry_source',b),**b})
    out.extend(exercised_cross_object_inquiry_sources(owner,location,before_clock,episode_refs))
    return sorted(out,key=lambda r:(r['clock'],r['id']),reverse=True)


def qualified_cultural_inquiry_occurrences(world,owner,use):
    """Requalify the actual demonstration, first investigation and later use.

    The actor-local reader retains what was personally heard and perceived;
    this separate analytic witness does not turn public settlement into
    knowledge of the speaker's intention or a general semantic category.
    """
    from .types import digest
    if not isinstance(use,dict) or not isinstance(world,dict):return None
    aid=owner['id'] if isinstance(owner,dict) else owner.actor
    if use not in exercised_cultural_inquiry_sources(owner,use.get('location'),use.get('as_of_clock'),[use.get('episode_ref')]):return None
    ref=_one([q for q in _history(owner,'cultural_reference_practices') if q.get('id')==use.get('reference_ref')])
    if not ref:return None
    demo=_one([q for q in _history(owner,'cultural_demonstrations') if q.get('id')==ref.get('source_demonstration_ref')])
    original=_one([q for q in _history(owner,'object_encounters') if q.get('perceived_cue_ref')==ref.get('source_investigation_ref')])
    actual=_one([q for q in _history(owner,'object_encounters') if q.get('id')==use.get('encounter_ref')])
    if not demo or not original or not actual:return None
    out={}
    for label,sign,actor,op,obj,clock in (
            ('demonstration',demo.get('received_public_sign_ref'),use.get('speaker_ref'),'SPEAK',ref.get('object_ref'),demo.get('clock')),
            ('acquisition_inquiry',original.get('perceived_cue_ref'),aid,'INSPECT',ref.get('object_ref'),original.get('clock')),
            ('exercised_inquiry',actual.get('perceived_cue_ref'),aid,'INSPECT',use.get('object_ref'),use.get('clock'))):
        if not all(isinstance(v,str) and v for v in (sign,actor,obj)):return None
        row=_one([q for q in world.get('public_history',[]) if q.get('primary_occurrence_cue_ref')==sign])
        if (not row or row.get('actor')!=actor or row.get('action')!=op or row.get('status')!='PERFORMED'
                or row.get('object_ref')!=obj or type(row.get('clock')) is not int
                or (clock is not None and row['clock']!=clock)
                or (op=='INSPECT' and row.get('inspected_material_object_ref')!=obj)):return None
        out[label]={'sign_ref':sign,'actor':actor,'operation':op,'object_ref':obj,
                    'clock':row['clock'],'occurrence_digest':digest(row)}
    if not out['demonstration']['clock']<out['acquisition_inquiry']['clock']<out['exercised_inquiry']['clock']:return None
    if use.get('source_kind')=='ACTUALLY_EXERCISED_CROSS_OBJECT_ATTENTION':
        # The new thing was not merely present: the historically qualified
        # selection recruited through this particular Other's actual making.
        # Reuse its retained actor-local nomination, not current object title.
        path=_one([p for p in _history(owner,'evidence_paths') if p.get('event')==use.get('event_ref')
                   and p.get('experience_ref')==use.get('experience_ref')])
        nomination=(path or {}).get('selected_cross_object_attention_analytic_only')
        if not isinstance(nomination,dict):return None
        sign=nomination.get('current_making_sign_ref')
        maker=nomination.get('particular_other_ref')
        clock=nomination.get('as_of_clock')
        row=_one([q for q in world.get('public_history',[]) if q.get('primary_occurrence_cue_ref')==sign])
        if (not isinstance(sign,str) or not sign or not row or maker!=use.get('speaker_ref') or maker==aid
                or row.get('actor')!=maker or row.get('action')!='MAKE_OBJECT' or row.get('status')!='PERFORMED'
                or row.get('worked_material_object_ref')!=use.get('object_ref') or type(clock) is not int
                or row.get('clock')!=clock or not out['acquisition_inquiry']['clock']<clock<out['exercised_inquiry']['clock']):return None
        out['independent_making']={'sign_ref':sign,'actor':maker,'operation':'MAKE_OBJECT',
            'object_ref':use['object_ref'],'clock':clock,'occurrence_digest':digest(row)}
    b={'use_ref':use['id'],'actor':aid,'occurrences':out,'not_actor_knowledge_or_permission':True}
    return {'id':stable_id('exercised_cultural_inquiry_occurrences',b),**b}


def _cross_object_receiving_signs(owner,ep):
    """A later actual selected receiving act must have its own retained path."""
    p=_one([p for p in _history(owner,'evidence_paths') if p.get('event')==ep.get('event_ref')
        and p.get('experience_ref')==ep.get('experience_ref')])
    if (not p or p.get('practical_option_ref')!=ep.get('selected_practical_option_ref')
            or p.get('own_action')!=ep.get('actor_felt_attempt')):return set()
    return set(p.get('received_cue_refs',[])) & set(ep.get('received_sign_refs',[]))


def possible_exercised_cultural_inquiry_sources(actor, experience, event_ref):
    from .expectation_afterlife import _affect_receiving_episode
    if (not actor.get('cultural_reference_practices') or experience.get('actor')!=actor['id'] or experience.get('status')!='PERFORMED'
            or experience.get('own_action') in (None,'INSPECT','WAIT')
            or not (experience.get('own_practical_selection') or {}).get('status')=='ACTOR_POLICY_PRACTICAL_ATTEMPT'):return []
    ep=_affect_receiving_episode(actor,event_ref,experience['ref'])
    if not ep:return []
    cross_receiving=(ep.get('clock')==experience.get('clock') and ep.get('location')==experience.get('location')
                     and ep.get('actor_felt_attempt')==experience.get('own_action')
                     and bool(_cross_object_receiving_signs(actor,ep)))
    out=[];seen=set();routes=set();alternates=[]
    for r in exercised_cultural_inquiry_sources(actor,experience['location'],experience['clock']):
        if r.get('source_kind')=='ACTUALLY_EXERCISED_CROSS_OBJECT_ATTENTION' and not cross_receiving:continue
        ref=r['reference_ref'];route=(ref,r.get('source_kind','DIRECT_ACQUIRED_REFERENCE_INQUIRY'))
        if route in routes:continue
        routes.add(route)
        if ref not in seen:
            seen.add(ref);out.append(r)
            if len(out)==8:break
        else:alternates.append(r)
    # Retain reference diversity first; a different actually exercised
    # route of that reference can occupy an otherwise unused offer slot.
    return (out+alternates)[:8]


def exercised_cultural_inquiry_uses_standing(owner, formation):
    from .expectation_afterlife import _affect_receiving_episode
    claim=formation.get('exercised_cultural_inquiry_source_ref');use=formation.get('exercised_cultural_inquiry_use')
    if claim is None and use is None:return True
    if not isinstance(use,dict) or claim!=use.get('id') or use.get('episode_ref') not in {e['ref'] for e in formation.get('prior_episodes',[])}:return False
    ep=_affect_receiving_episode(owner,formation.get('event'),formation.get('experience_ref'))
    if (not ep or ep.get('clock')!=use.get('as_of_clock') or ep.get('location')!=use.get('location')
            or ep.get('actor_felt_attempt') in (None,'INSPECT','WAIT') or not formation.get('received_signs')
            or not {x['ref'] for x in formation['received_signs']}<=set(ep.get('received_sign_refs',[]))):return False
    if (use.get('source_kind')=='ACTUALLY_EXERCISED_CROSS_OBJECT_ATTENTION'
            and not {x['ref'] for x in formation['received_signs']}<=_cross_object_receiving_signs(owner,ep)):return False
    return use in exercised_cultural_inquiry_sources(owner,use['location'],use['as_of_clock'],[use['episode_ref']])
