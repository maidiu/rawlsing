"""R4: historical relation-of-relation metabolism, derived from the actor's iceberg.

A sourcefree PRE-A0 Personal Relational Field *consumer*, NOT a new native
psychological store, unconscious truth oracle, or clinical model. It projects
already admitted relations and motifs into current recruitment and action.
The actor does not manage this machinery consciously; the semantic renderer
must not acquire these private currents as self-knowledge.
"""
from __future__ import annotations

from .types import GRADE, copy, stable_id, digest
from .organism import ACTIONS

# PRE-A0's historically specified relation families, not a universal force scale.
RELATIONS = frozenset({
    "RECRUITS", "SUPPORTS", "INHIBITS", "COMPETES", "CONTRADICTS", "DERIVED_FROM",
    "REINFORCES", "LICENSES", "JUSTIFIES", "SUBORDINATES", "SUPPRESSES",
    "COMPENSATES_FOR", "RATIONALIZES", "INTERPRETS_THROUGH", "CONFLICTS_WITH",
    "QUARANTINES_FROM", "ACTIVATES", "INSTRUMENTALIZES",
    "MUTUALLY_REINFORCES", "MUTUALLY_CONSTRAINS", "REVALUES",
})
# Motifs are *acquired configurations* of previously acquired actor forms.
# They may route possible action or interpret the significance of a relation.
# They do not invent new action opcodes, facts about other minds, or world power.
EFFECTS = frozenset({"ACTION_CURRENT", "RELATION_MEDIATION", "RECRUIT_FORM"})
POLARITIES = frozenset({"APPROACH", "WITHHOLD"})


class InvalidRelationalMotif(ValueError):
    pass


def link_ref(link):
    """Stable identification of an admitted relation even for inherited R3 edges.

    Historical revisions keep the ID; content-changing links without an ID
    retain a deterministic endpoint/relation identity on first admission.
    """
    return link.get("id") or stable_id("psychic_relation", {
        "source": link["source"], "target": link["target"],
        "relation": link["relation"], "origin": link.get("origin", []),
    })


def validate_motif(motif, forms):
    """Reject psychological free variables and unconstrained model programs."""
    if not isinstance(motif, dict):
        raise InvalidRelationalMotif("INVALID_MOTIF")
    sources = motif.get("source_forms")
    if (type(sources) is not list or not 2 <= len(sources) <= 4
            or any(type(x) is not str or x not in forms for x in sources)
            or len(set(sources)) != len(sources)):
        raise InvalidRelationalMotif("MOTIF_REQUIRES_TWO_TO_FOUR_ACQUIRED_FORMS")
    if any(not forms[x].get("origin") for x in sources):
        raise InvalidRelationalMotif("MOTIF_REQUIRES_ACTUAL_FORM_ANCESTRY")
    # An actor-specific historical relation to an identifiable Other may
    # require an actually *received event* from that Other, not mere
    # co-presence, a generic label or an analyst's claim of authority.
    witness = motif.get("witnessed_source_actor_ref")
    if witness is not None and (type(witness) is not str or not witness.strip()):
        raise InvalidRelationalMotif("INVALID_MOTIF_WITNESSED_SOURCE_ACTOR")
    cues = motif.get("cue_terms", [])
    locations = motif.get("locations", [])
    if (type(cues) is not list or type(locations) is not list
            or len(cues) > 20 or len(locations) > 12
            or any(type(s) is not str or not s for s in cues + locations)):
        raise InvalidRelationalMotif("INVALID_MOTIF_CONTEXT")
    effects = motif.get("effects", [])
    if type(effects) is not list or not 1 <= len(effects) <= 8:
        raise InvalidRelationalMotif("MOTIF_REQUIRES_BOUNDED_EFFECTS")
    for effect in effects:
        if not isinstance(effect, dict) or effect.get("kind") not in EFFECTS:
            raise InvalidRelationalMotif("INVALID_MOTIF_EFFECT")
        if effect["kind"] == "ACTION_CURRENT":
            if (effect.get("action") not in ACTIONS
                    or effect.get("polarity") not in POLARITIES):
                raise InvalidRelationalMotif("MOTIF_ACTION_NOT_QUALIFIED")
        elif effect["kind"] == "RELATION_MEDIATION":
            if (effect.get("source") not in sources or
                    effect.get("target") not in sources or
                    effect["source"] == effect["target"] or
                    effect.get("relation") not in RELATIONS):
                raise InvalidRelationalMotif("MOTIF_RELATION_NOT_QUALIFIED")
            # A learned relation can *also* carry an operative transduction,
            # but only into an ability already acquired by its TARGET form.
            # No learned theology/ideology may conjure a world permission,
            # physical operation, agency of another person, or fixed morality.
            if ("mediated_action" in effect or "polarity" in effect):
                target = forms[effect["target"]]
                action = effect.get("mediated_action")
                enables = target.get("enables", [])
                if (type(action) is not str or action not in ACTIONS
                        or type(enables) is not list or action not in enables
                        or effect.get("polarity") not in POLARITIES):
                    raise InvalidRelationalMotif(
                        "MOTIF_MEDIATED_ACTION_NOT_ACQUIRED_BY_TARGET")
        else:
            # A historical configuration can recruit an *already acquired*
            # third form across cues; it cannot invent the target, bypass its
            # organismic scope, or override an independently admitted veto.
            target = effect.get("target_form")
            if (type(target) is not str or target not in forms
                    or target in sources or not forms[target].get("origin")):
                raise InvalidRelationalMotif("MOTIF_RECRUITMENT_TARGET_UNQUALIFIED")
    if motif.get("status", "ACTIVE") not in ("ACTIVE", "DORMANT"):
        raise InvalidRelationalMotif("INVALID_MOTIF_STATUS")
    return True


def _tokens(access):
    return {str(v).lower() for c in access.cues
            for v in c.get("tags", []) + [c.get("kind", "")]}


def _in_context(qualified, access, cues):
    return ((not qualified.get("contexts")
             or access.location in qualified["contexts"])
            and (not qualified.get("locations")
                 or access.location in qualified["locations"])
            and (not qualified.get("cue_terms")
                 or bool({str(x).lower() for x in qualified["cue_terms"]} & cues)))


def derive_relational_metabolism(constitution, access, active_forms, inhibited):
    """Pure, context-bounded person×event relation projection.

    An *inhibited* form may still shape another current through a historically
    admitted relation, but is never thereby restored to direct action/ability.
    A motif with two source forms fires only when both are situatedly reached
    and at least one remains active. Its effects remain private, provisional,
    and tied to a real actor-specific historical ancestor.
    """
    forms = constitution.forms
    active = set(active_forms)
    blocked = set(inhibited) & set(forms)
    situated = active | blocked
    cues = _tokens(access)
    currents = []
    action_currents = []
    recruitment_candidates = []
    readset = set()
    partitions=quarantine_pairs(constitution.links,access.location)
    for link in situated_relation_links(constitution.links,access.location):
        if (link.get("source") not in situated
                or link.get("target") not in situated
                or not _in_context(link, access, cues)):
            continue
        relation = link.get("relation")
        if relation not in RELATIONS:
            continue
        lid = link_ref(link)
        both_direct = link["source"] in active and link["target"] in active
        currents.append({
            "kind": ("OPERATIVE_RELATION" if both_direct
                     else "INDIRECT_INHIBITED_RELATION"),
            "relation_ref": lid,
            "relation": relation,
            "source_form_ref": link["source"],
            "target_form_ref": link["target"],
            "source_directly_recruited": link["source"] in active,
            "target_directly_recruited": link["target"] in active,
            "actor_access": "NONCONSCIOUS_POSSIBLE_NOT_PROVEN",
            "not_an_objective_world_fact": True,
            "grade": GRADE,
        })
        readset.add(lid)

    for motif in getattr(constitution, "relational_motifs", []):
        validate_motif(motif, forms)
        if motif.get("status", "ACTIVE") != "ACTIVE":
            continue
        if not _in_context(motif, access, cues):
            continue
        witnessed_actor = motif.get("witnessed_source_actor_ref")
        if witnessed_actor is not None and not any(
                cue.get("source_actor") == witnessed_actor
                and cue.get("kind") not in (
                    "coactor_present", "material_object_present",
                    "public_notice_visible")
                for cue in access.cues):
            continue
        sources = set(motif["source_forms"])
        if not sources <= situated or not sources & active:
            continue
        mid = motif["id"]
        readset.add(mid)
        currents.append({
            "kind": "ACQUIRED_RELATIONAL_CONFIGURATION",
            "motif_ref": mid,
            "source_form_refs": sorted(sources),
            "inhibited_source_refs": sorted(sources & blocked),
            "origin": copy(motif.get("origin", [])),
            "not_a_self_known_reason": True,
            "grade": GRADE,
        })
        for effect_index, effect in enumerate(motif["effects"]):
            if effect["kind"] == "ACTION_CURRENT":
                action_currents.append({
                    "action": effect["action"],
                    "polarity": effect["polarity"],
                    "motif_ref": mid,
                    "source_form_refs": sorted(sources),
                    "has_inhibited_source": bool(sources & blocked),
                })
            elif effect["kind"] == "RECRUIT_FORM":
                if any((source,effect['target_form']) in partitions for source in sources):
                    continue
                association=motif.get('coenactment_association_origin')
                if association:
                    readset.update(association['source_form_refs'])
                    readset.update(association[k] for k in ('id','target_form_ref','target_origin_event_ref',
                        'target_origin_episode_ref','coenactment_formation_source_ref','coenactment_ref',
                        'current_event_ref','current_experience_ref','current_episode_ref','current_receipt_ref','current_sign_ref'))
                    for version in association['operative_motif_versions']:
                        readset.add(version['motif_ref'])
                        if version['effect_revision_ref']:readset.add(version['effect_revision_ref'])
                recruitment_candidates.append({
                    "target_form": effect["target_form"],
                    "motif_ref": mid,
                    "source_form_refs": sorted(sources),
                    "suppressed_source_refs": sorted(sources & blocked),
                    "qualification": "SITUATED_ACQUIRED_ASSOCIATIVE_RECRUITMENT",
                    **({"coenactment_association_basis_ref":motif["coenactment_association_origin"]["id"]}
                       if "coenactment_association_origin" in motif else {}),
                    "grade": GRADE,
                })
            else:
                # Relational mediation is not merely a diagnostic label.
                # A historically acquired way of interpreting care through
                # institutional discipline, for example, can make an
                # *already acquired* practical operation newly attractive
                # or aversive. The source may remain inhibited; the TARGET
                # must remain directly recruited, not be resurrected.
                operative = "mediated_action" in effect
                target_direct = effect["target"] in active
                currents.append({
                    "kind": "ACQUIRED_PERSONAL_SENSE_MEDIATION",
                    "motif_ref": mid,
                    "source_form_ref": effect["source"],
                    "target_form_ref": effect["target"],
                    "relation": effect["relation"],
                    "has_inhibited_source": effect["source"] in blocked,
                    "target_directly_recruited": target_direct,
                    "operative_mediation": operative and target_direct,
                    "not_objective_justification_of_conduct": True,
                    "no_automatic_motive_fulfillment": True,
                    "grade": GRADE,
                })
                if operative and target_direct:
                    latest=(motif.get("motif_history") or [{}])[-1]
                    bridge=latest.get("lived_cross_context_basis",{})
                    provenance=({"lived_cross_context_revaluation": {
                        "historical_orientation_ref":bridge["historical_orientation_ref"],
                        "earlier_location":bridge["earlier_location"],
                        "later_location":bridge["later_location"],
                        "revaluation_event":latest["event"],
                        "not_actor_self_knowledge":True}}
                        if bridge.get("effect_index")==effect_index else {})
                    action_currents.append({
                        "action": effect["mediated_action"],
                        "polarity": effect["polarity"],
                        "motif_ref": mid,
                        "source_form_refs": sorted(sources),
                        "has_inhibited_source": bool(sources & blocked),
                        "mode": "HISTORICALLY_ACQUIRED_RELATION_TRANSDUCTION",
                        "mediation_relation": effect["relation"],
                        "mediation_source_ref": effect["source"],
                        "mediation_target_ref": effect["target"],
                        "not_actor_self_account": True,
                        "not_objective_justification_of_conduct": True,
                        **provenance,
                    })
    return {
        "currents": currents,
        "action_currents": action_currents,
        "recruitment_candidates": recruitment_candidates,
        "readset": sorted(readset),
        "grade": GRADE,
        "not_a_clinical_unconscious_etiology": True,
    }


def retained_formation_meaning(form):
    """Particular acquired semantic organization, not today's scope or access.

    Reuse the retained-method-meaning principle for the ordinary form owner.
    The existing ADD_FORM/DIFFERENTIATE writer creates new identities;
    changes of recruitment scope/lifecycle are not replacement of meaning.
    Legacy unbound forms and receipts are not silently upgraded.
    """
    if (not isinstance(form,dict) or not isinstance(form.get('historical_formation'),dict)
            or not isinstance(form.get('content'),str)):return None
    return digest({'kind':form.get('kind'),'content':form['content'],
                   'historical_formation':form['historical_formation']})


def coactivation_form_matches_receipt(form,ref,receipt):
    if not isinstance(form,dict) or form.get('id')!=ref:return False
    if digest(form.get('origin'))!=receipt.get('form_origin_digests',{}).get(ref):return False
    meanings=receipt.get('form_meaning_digests',{})
    if not isinstance(meanings,dict):return False
    if ref in meanings:
        return isinstance(meanings[ref],str) and retained_formation_meaning(form)==meanings[ref]
    return True  # earlier receipt has no claim of exact semantic identity


# Initial extension to actually performed, targetless embodied exploration
# and signaling. Existing REST/SING mediated receipt shapes remain intact.
DIRECT_RECURRENT_OPERATIONS=frozenset(('PRACTICE','SIGNAL'))


def direct_current_source(form,operation,polarity):
    if (operation not in DIRECT_RECURRENT_OPERATIONS or polarity not in ('APPROACH','WITHHOLD')
            or operation not in (form.get('historical_formation') or {}).get('qualified_operations',[])
            or operation not in form.get('enables',[])):return None
    ts=[t for t in form.get('tendencies',[]) if t.get('action')==operation and t.get('polarity')==polarity]
    meaning=retained_formation_meaning(form)
    if not ts or not meaning or not form.get('origin'):return None
    return {'form_ref':form['id'],'operation':operation,'polarity':polarity,
            'origin_digest':digest(form['origin']),'meaning_digest':meaning,
            'tendency_family_digest':digest(ts)}


def _direct_recurrent_current_partition(forms,rows):
    if not isinstance(rows,list) or not 2<=len(rows)<=16:return False
    seen=set();independent=[]
    for q in rows:
        if not isinstance(q,dict):return False
        f=forms.get(q.get('form_ref'))
        if not f or direct_current_source(f,q.get('operation'),q.get('polarity'))!=q:return False
        k=(q['form_ref'],q['operation'],q['polarity'])
        if k in seen:return False
        seen.add(k);independent.append(set(f['origin']))
    # Two distinct formations, not two polarity labels on one identity or
    # two copies of a single event. No assertion that they are sole causes.
    return (len({q['form_ref'] for q in rows})>=2
            and len({q['operation'] for q in rows})==1
            and any(q['polarity']=='APPROACH' for q in rows)
            and any(not a&b for j,a in enumerate(independent) for b in independent[j+1:]))


def freeze_direct_recurrent_currents(actor,prior,experience,active):
    op=experience.get('own_action');sel=experience.get('own_practical_selection') or {}
    if (op not in DIRECT_RECURRENT_OPERATIONS or experience.get('status')!='PERFORMED'
            or experience.get('participated') is not True or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
            or sel.get('selected_project_refs')!=[] or sel.get('possible_end_trial') is not None
            or sel.get('world_request')!={'operation':op,'addressed_party_ref':None,'material_object_ref':None}
            or sel.get('option_id')!=stable_id('practical_option',{'actor':actor['id'],
                'clock':prior['clock'],'action':op,'project_ref':None})):return []
    rows={}
    for q in prior.get('currents',[]):
        if (q.get('kind')!='ACQUIRED_ACTION_CURRENT' or q.get('action')!=op
                or q.get('form_ref') not in active):continue
        f=actor['forms'][q['form_ref']]
        if f.get('actor')!=actor['id']:return []
        src=direct_current_source(f,op,q.get('polarity'))
        # Do not discard an unqualified co-current to manufacture a pure
        # configuration. An unsupported history remains analytic only.
        if src is None:return []
        rows[(src['form_ref'],src['polarity'])]=src
    out=[rows[k] for k in sorted(rows)]
    return out if _direct_recurrent_current_partition(actor['forms'],out) else []


def freeze_situated_coactivation(actor, prior, experience, event):
    """One sparse conjunction, not pairwise learned links or self-knowledge.

    Only an actual local receipt can conserve its pre-transition situated
    organization. A bodily-ineligible, dormant or merely stored form is
    not a reached inhibited form. MOVE is not evidence of coactivation in
    its destination; conservatively withhold cross-site transitions here.
    """
    if (experience.get('actor')!=actor['id'] or prior['location']!=experience['location']
            or prior['clock']>=experience['clock']
            or not (experience.get('participated') or experience.get('perceived_cues'))):return None
    active=sorted(set(prior['recruited_form_refs']))
    inhibited=sorted(set(prior['reached_inhibited_form_refs'])-set(active))
    refs=sorted(set(active)|set(inhibited))
    if not active or len(refs)<2:return None
    forms=actor['forms']
    if any(ref not in forms or not forms[ref].get('origin') for ref in refs):return None
    mediations=[{'motif_ref':c['motif_ref'],'source':c['relation_source_ref'],
                 'target':c['relation_target_ref'],'relation':c['relation_transduced'],
                 'mediated_action':c['action'],'polarity':c['polarity']}
                for c in prior.get('currents',[])
                if c.get('kind')=='RELATIONALLY_MEDIATED_ACTION_CURRENT'
                and c.get('mediation_mode')=='HISTORICALLY_ACQUIRED_RELATION_TRANSDUCTION']
    meanings={ref:q for ref in refs if (q:=retained_formation_meaning(forms[ref])) is not None}
    direct_currents=freeze_direct_recurrent_currents(actor,prior,experience,active)
    basis={'actor':actor['id'],'event_ref':event,'experience_ref':experience['ref'],
           **({'operative_direct_currents':direct_currents} if direct_currents else {}),
           **({'operative_mediations':mediations} if mediations else {}),
           **({'form_meaning_digests':meanings} if meanings else {}),
           'pre_clock':prior['clock'],'receipt_clock':experience['clock'],
           'location':prior['location'],'direct_form_refs':active,'reached_inhibited_form_refs':inhibited,
           'form_origin_digests':{ref:digest(forms[ref]['origin']) for ref in refs},
           'received_cue_refs':sorted({c['id'] for c in experience.get('perceived_cues',[])}),
           'participated':bool(experience.get('participated')),
           'not_actor_conscious_or_causal_proof':True}
    return {'id':stable_id('situated_coactivation',basis),**basis}


def _coactivation_receipt(actor, path):
    row=path.get('situated_coactivation_analytic_only')
    if not isinstance(row,dict):return None
    data={k:v for k,v in row.items() if k!='id'}
    if (row.get('id')!=stable_id('situated_coactivation',data)
            or row.get('actor')!=actor['id'] or row.get('event_ref')!=path.get('event')
            or row.get('experience_ref')!=path.get('experience_ref')
            or row.get('direct_form_refs')!=sorted(set(path.get('pre_event_affective_recruitment_analytic_only',[])))
            or row.get('received_cue_refs')!=sorted(set(path.get('received_cue_refs',[])))):return None
    return row


def _coactivation_receipts_for_ref(actor,ref):
    """Select by stored identity before hashing; still qualify every match.

    No index or verdict survives this read. Unrelated receipt payloads need
    not be serialized just to establish that their IDs are different.
    """
    if not isinstance(ref,str):return []
    rows=[]
    for p in actor.get('evidence_paths',[]):
        raw=p.get('situated_coactivation_analytic_only')
        if isinstance(raw,dict) and raw.get('id')==ref:
            r=_coactivation_receipt(actor,p)
            if r:rows.append(r)
    return rows


def _coactivation_basis(actor, first, current):
    if (first['event_ref']==current['event_ref'] or first['receipt_clock']>current['pre_clock']
            or first['location']!=current['location']):return None
    from .historical_formation import historical_form_standing
    forms=actor['forms'];refs=[]
    for ref,origin in current['form_origin_digests'].items():
        if (first['form_origin_digests'].get(ref)==origin and ref in forms
                and coactivation_form_matches_receipt(forms[ref],ref,first)
                and coactivation_form_matches_receipt(forms[ref],ref,current)
                and historical_form_standing(actor,forms[ref])):refs.append(ref)
    direct=sorted(set(refs)&set(first['direct_form_refs'])&set(current['direct_form_refs']))
    means={ref:sorted(set(forms[ref].get('enables',[]))) for ref in direct}
    # Earlier direct forms not presently reached can become optional
    # associative targets, never automatic links. Their actual origin and
    # distinct earlier receipt remain necessary after acquisition.
    targets=sorted(ref for ref in first['direct_form_refs']
        if ref not in current['form_origin_digests'] and ref in forms
        and coactivation_form_matches_receipt(forms[ref],ref,first)
        and historical_form_standing(actor,forms[ref]))
    if len(refs)<2 or not direct or not (any(means.values()) or targets):return None
    basis={'actor':actor['id'],'location':current['location'],'earlier_receipt_ref':first['id'],
           'current_receipt_ref':current['id'],'earlier_digest':digest(first),'current_digest':digest(current),
           'source_form_refs':sorted(refs),'direct_target_means':means,
           **({'earlier_direct_associative_targets':targets} if targets else {}),
           'not_automatic_association_or_causal_proof':True}
    return {'id':stable_id('coactivation_motif_basis',basis),**basis}


def possible_coactivation_motifs(actor, experience, event):
    if experience.get('actor')!=actor['id']:return []
    paths=actor.get('evidence_paths',[])
    now=[_coactivation_receipt(actor,p) for p in paths if p.get('event')==event and p.get('experience_ref')==experience.get('ref')]
    if len(now)!=1 or not now[0]:return []
    out=[]
    for path in reversed(paths[-33:-1]):
        prior=_coactivation_receipt(actor,path)
        if prior and (basis:=_coactivation_basis(actor,prior,now[0])):
            out.append(basis)
            if len(out)>=8:return out
    # The incumbent recent receipt prefix is unchanged. Older conjunctions
    # can fill spare slots only when their retained structural evidence
    # could qualify against the current actual situated receipt.
    current=now[0];older_checked=0
    if len(paths)<=33:return out
    # Standing refuses ambiguous retained receipt identities. Do not issue
    # a new older offer whose exact source could not pass that reader.
    seen=set();ambiguous=set()
    for path in paths:
        row=path.get('situated_coactivation_analytic_only')
        ref=row.get('id') if isinstance(row,dict) else None
        if not isinstance(ref,str):continue
        if ref in seen:ambiguous.add(ref)
        seen.add(ref)
    if current['id'] in ambiguous:return out
    for index in range(len(paths)-34,-1,-1):
        path=paths[index]
        row=path.get('situated_coactivation_analytic_only')
        if (not isinstance(row,dict) or row.get('location')!=current['location']
                or not isinstance(row.get('id'),str) or row['id'] in ambiguous):continue
        clock=row.get('receipt_clock')
        if type(clock) is not int or clock>current['pre_clock']:continue
        origins=row.get('form_origin_digests')
        if not isinstance(origins,dict):continue
        shared={ref for ref,origin in current['form_origin_digests'].items() if origins.get(ref)==origin}
        direct=row.get('direct_form_refs')
        if len(shared)<2 or not isinstance(direct,list) or not all(isinstance(ref,str) for ref in direct):continue
        if not shared.intersection(direct,current['direct_form_refs']):continue
        prior=_coactivation_receipt(actor,path)
        if not prior:continue
        older_checked+=1
        basis=_coactivation_basis(actor,prior,current)
        if basis and basis not in out:out.append(basis)
        if len(out)>=8 or older_checked>=32:break
    return out


def _coactivation_effect_allowed(motif,basis):
    sources=motif.get('source_forms',[]);effects=motif.get('effects',[])
    if (not set(sources)<=set(basis['source_form_refs']) or motif.get('locations')!=[basis['location']]
            or motif.get('cue_terms',[]) or motif.get('witnessed_source_actor_ref') is not None or len(effects)!=1):return False
    e=effects[0]
    if e.get('kind')=='RECRUIT_FORM':
        return (set(e)=={'kind','target_form'} and e['target_form'] not in sources
                and e['target_form'] in basis.get('earlier_direct_associative_targets',[])
                and bool(set(sources)&set(basis['direct_target_means'])))
    return (set(e)=={'kind','source','target','relation','mediated_action','polarity'}
            and e['kind']=='RELATION_MEDIATION' and e['source'] in sources and e['target'] in sources
            and e['source']!=e['target'] and e['relation'] in RELATIONS and e['polarity'] in POLARITIES
            and e['mediated_action'] in basis['direct_target_means'].get(e['target'],[]))


def _coactivation_motif_standing(actor,motif):
    b=motif.get('coactivation_origin')
    if not isinstance(b,dict) or b.get('id')!=stable_id('coactivation_motif_basis',{k:v for k,v in b.items() if k!='id'}):return False
    paths=actor.get('evidence_paths',[]);found={}
    for p in paths:
        if (p.get('situated_coactivation_analytic_only') or {}).get('id') in (b.get('earlier_receipt_ref'),b.get('current_receipt_ref')):
            r=_coactivation_receipt(actor,p)
            if not r or r['id'] in found:return False
            found[r['id']]=r
    first=found.get(b.get('earlier_receipt_ref'));current=found.get(b.get('current_receipt_ref'))
    if not first or not current or digest(first)!=b.get('earlier_digest') or digest(current)!=b.get('current_digest'):return False
    if (first['event_ref']==current['event_ref'] or first['receipt_clock']>current['pre_clock']
            or first['location']!=current['location'] or current['location']!=b.get('location')):return False
    # Qualify the exact selected sources; changes to unrelated acquired
    # forms must not silently retract or widen the historical conjunction.
    from .historical_formation import historical_form_standing
    for ref in motif.get('source_forms',[]):
        f=actor['forms'].get(ref)
        if (not f or not historical_form_standing(actor,f)
                or not coactivation_form_matches_receipt(f,ref,first)
                or not coactivation_form_matches_receipt(f,ref,current)
                or first['form_origin_digests'].get(ref)!=current['form_origin_digests'].get(ref)):return False
    for effect in motif.get('effects',[]):
        if effect.get('kind')=='RECRUIT_FORM':
            ref=effect.get('target_form');f=actor['forms'].get(ref)
            if (not f or not historical_form_standing(actor,f)
                    or ref not in first['direct_form_refs'] or ref in current['form_origin_digests']
                    or not coactivation_form_matches_receipt(f,ref,first)):return False
    return (_coactivation_effect_allowed(motif,b) and motif.get('origin')==[current['event_ref']]
            and motif.get('experience_ref')==current['experience_ref'])


def _elected_contradiction_revaluation(actor,motif,row,episode,previous_ref,previous_effect):
    """An own performed election can occasion revaluation of one mediation.

    The prior operative effect is supplied by the incumbent revision reader.
    Re-read the retained election and contemporaneous mediation receipts,
    never today's effects of the other motifs (which may have since changed).
    Do not recursively project this motif through its own new revision.
    """
    from .psychodynamics import coenactment_current_partition,coenactment_mediated_ground
    paths=[p for p in actor.get('evidence_paths',[]) if p.get('event')==row['event_ref']
           and p.get('experience_ref')==row['experience_ref']]
    if len(paths)!=1:return None
    path=paths[0];w=path.get('pre_world_operative_policy_witness_analytic_only') or {}
    election=w.get('relational_coenactment')
    if not isinstance(election,dict):return None
    partition=coenactment_current_partition(election)
    if not partition:return None
    support,opposed=partition
    op=episode['actor_felt_attempt'];clock=row['pre_clock']
    # A mere independently performed operation is not evidence of an
    # elected contradictory course. Require a witnessed contrary mediation.
    contrary=election.get('retained_mediated_opposition',[])
    if (not contrary or not opposed or election.get('semantic_selection_only') is not True
            or election.get('contradiction_not_resolved_by_positive_joint_course') is not True
            or election.get('id')!=stable_id('relational_coenactment',{k:v for k,v in election.items() if k!='id'})
            or election.get('actor')!=actor['id'] or election.get('location')!=row['location']
            or election.get('operation')!=op or election.get('as_of_clock')!=clock
            or w.get('actor')!=actor['id'] or w.get('as_of_clock')!=clock
            or w.get('chosen_operation')!=op
            or w.get('policy_path')!='SEMANTIC_EXPLICIT_RELATIONAL_COENACTMENT_NOT_CAUSAL_PROOF'
            or w.get('recruited_ground_refs_at_choice')!=support
            or w.get('retained_countercurrent_refs')!=opposed
            or w.get('affected_option_refs')!=[election.get('option_ref')]
            or not isinstance(election.get('option_ref'),str)
            or path.get('practical_option_ref')!=election['option_ref']
            or episode.get('selected_practical_option_ref')!=election['option_ref']
            or episode.get('selected_project_refs')!=[] or w.get('selected_project_refs')!=[]
            or episode.get('selected_addressed_party_ref') is not None
            or episode.get('selected_possible_end_trial_ref') is not None
            or _coactivation_receipt(actor,path)!=row):return None
    # These revisions concern the elected activity, not a new attribution
    # of material-object significance. Keep the initial extension local
    # to targetless SING/REST; other operations need their own exact joins.
    if op not in ('SING','REST') or 'practical_binding' in election:return None
    if election['option_ref']!=stable_id('practical_option',{'actor':actor['id'],'clock':clock,'action':op,'project_ref':None}):return None
    keys=('motif_ref','motif_origin_digest','motif_effect_digest',
          'motif_effect_revision_ref','motif_origin_receipt_refs','mediated_current')
    primary={k:election.get(k) for k in keys}
    grounds=[primary,*election.get('additional_mediated_grounds',[]),*contrary]
    direct=set(row['direct_form_refs']);inhibited=set(row['reached_inhibited_form_refs'])
    found=[];actual=[]
    for g in grounds:
        mid=g.get('motif_ref');current=g.get('mediated_current')
        if not isinstance(current,dict):return None
        matches=[m for m in actor.get('relational_motifs',[]) if m.get('id')==mid]
        if len(matches)!=1:return None
        m=matches[0];origin=m.get('coactivation_origin')
        if not isinstance(origin,dict) or digest(origin)!=g.get('motif_origin_digest'):return None
        # Conserve the exact recorded pre-election version of each other
        # mediation, without invoking their current revision projections.
        history=m.get('coactivation_effect_revisions',[])
        versions=[v for v in history if v.get('basis',{}).get('clock',clock+1)<=clock]
        prior=versions[-1]['id'] if versions else None
        effect=versions[-1]['new_effect'] if versions else m.get('coactivation_initial_effect',m['effects'][0])
        if mid==motif['id']:
            if prior!=previous_ref or effect!=previous_effect:return None
            found.append(g)
        at={**m,'effects':[effect],'coactivation_effect_revisions':versions}
        if coenactment_mediated_ground(at,current,op,current.get('polarity'))!=g:return None
        sources=set(m['source_forms'])
        exact={**{k:v for k,v in effect.items() if k!='kind'},'motif_ref':mid}
        if (row.get('operative_mediations',[]).count(exact)!=1 or effect['target'] not in direct
                or not sources<=direct|inhibited
                or current.get('has_inhibited_source') is not bool(sources&inhibited)
                or any(not coactivation_form_matches_receipt(actor['forms'].get(ref),ref,row)
                       for ref in sources)):return None
        actual.append(exact)
    if len(found)!=1:return None
    signs=[s['cue_ref'] for s in episode.get('personally_perceived_sign_sources',[])
           if s.get('source_actor')==actor['id'] and s.get('kind')=='performed_'+op.lower()]
    if len(signs)!=1 or signs[0] not in path.get('received_cue_refs',[]):return None
    return {'coenactment_ref':election['id'],'coenactment_digest':digest(election),
            'own_performed_sign_ref':signs[0],'selected_mediation':copy(found[0]),
            'actual_mediation_receipts':copy(actual),'retained_countercurrent_refs':copy(opposed),
            'not_proof_of_resolution_or_automatic_revaluation':True}


def _coactivation_revision_basis(actor,motif,row,previous_ref,previous_effect):
    """A new own performed course while the exact earlier mediation was operative.

    This is evidence for optional reconstitution, not evidence that the course
    proved the new relation, resolved contradiction, or fulfilled a motive.
    """
    from .historical_symbolic_means import performed_episode
    if (previous_effect.get('kind')!='RELATION_MEDIATION' or row['location']!=motif['locations'][0]
            or not set(motif['source_forms'])<=set(row['form_origin_digests'])
            or previous_effect['target'] not in row['direct_form_refs']
            or any(not coactivation_form_matches_receipt(actor['forms'].get(ref),ref,row)
                   for ref in motif['source_forms'])):return None
    exact={k:v for k,v in previous_effect.items() if k!='kind'};exact['motif_ref']=motif['id']
    if row.get('operative_mediations',[]).count(exact)!=1:return None
    es=[e for e in actor.get('lived_genesis_episodes',[]) if e.get('actor')==actor['id']
        and e.get('event_ref')==row['event_ref'] and e.get('experience_ref')==row['experience_ref']]
    if len(es)!=1:return None
    e=es[0];op=e.get('actor_felt_attempt')
    if (e.get('id')!=stable_id('personally_lived_genesis_episode',{'actor':actor['id'],'event':row['event_ref'],'experience':row['experience_ref']})
            or e.get('clock')!=row['receipt_clock'] or e.get('location')!=row['location']
            or e.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            or op in (None,'WAIT')
            or op not in motif['coactivation_origin']['direct_target_means'].get(previous_effect['target'],[])
            or not performed_episode(actor,e)):return None
    elected=None
    if op==previous_effect['mediated_action']:
        elected=_elected_contradiction_revaluation(actor,motif,row,e,previous_ref,previous_effect)
        if not elected:return None
    return {'actor':actor['id'],'motif_ref':motif['id'],'origin_digest':digest(motif['coactivation_origin']),
            'receipt_ref':row['id'],'receipt_digest':digest(row),'episode_ref':e['id'],'episode_digest':digest(e),
            'event_ref':row['event_ref'],'experience_ref':row['experience_ref'],'clock':row['receipt_clock'],
            'previous_revision_ref':previous_ref,'previous_effect':copy(previous_effect),
            **({'actual_elected_contradictory_operation':op,'elected_contradiction_receipt':elected}
               if elected else {'actual_different_performed_operation':op}),
            'not_proof_of_cause_or_resolution':True}


def project_coactivation_motif(actor,motif):
    # The initial historical qualification is independent of later revisions.
    base=copy(motif);base['effects']=[copy(motif.get('coactivation_initial_effect',motif['effects'][0]))]
    if not _coactivation_motif_standing(actor,base):return None
    effect=base['effects'][0];prior=None;accepted=[]
    first=next(iter(_coactivation_receipts_for_ref(actor,motif['coactivation_origin']['current_receipt_ref'])),None)
    if not first:return None
    clock=first['receipt_clock']
    for rev in motif.get('coactivation_effect_revisions',[]):
        b=rev.get('basis',{});new=rev.get('new_effect',{})
        rs=_coactivation_receipts_for_ref(actor,b.get('receipt_ref'))
        if (len(rs)!=1 or rs[0]['pre_clock']<clock or rs[0]['receipt_clock']<=clock
                or b!=_coactivation_revision_basis(actor,motif,rs[0],prior,effect)
                or new==effect or {k:v for k,v in new.items() if k not in ('relation','polarity')}!={k:v for k,v in effect.items() if k not in ('relation','polarity')}
                or not _coactivation_effect_allowed({**base,'effects':[new]},motif['coactivation_origin'])
                or rev.get('id')!=stable_id('coactivation_effect_revision',{'basis':b,'new_effect':new})):break
        effect=copy(new);prior=rev['id'];clock=rs[0]['receipt_clock'];accepted.append(copy(rev))
    base['effects']=[effect]
    if 'coactivation_effect_revisions' in motif:base['coactivation_effect_revisions']=accepted
    return base


def coactivation_mediation_at_receipt(actor,receipt,motif_ref):
    """Exact earlier relational transduction, shared by historical consumers.

    Read the actual original coactivation owner and its valid effect prefix
    as of pre-event composition. Later changes neither replace the old
    effect nor make a new historical cause available retroactively.
    This is a receipt projection, not a new historical or motive store.
    """
    clock=receipt.get('pre_clock')
    if type(clock) is not int or not isinstance(motif_ref,str):return None
    matches=[m for m in actor.get('relational_motifs',[]) if m.get('id')==motif_ref]
    if len(matches)!=1:return None
    m=matches[0];origin=m.get('coactivation_origin')
    if not isinstance(origin,dict):return None
    origins=_coactivation_receipts_for_ref(actor,origin.get('current_receipt_ref'))
    if (len(origins)!=1 or origins[0]['receipt_clock']>clock
            or origins[0]['location']!=receipt.get('location')):return None
    # Preserve valid-prefix semantics; don't ask future revisions to qualify
    # an earlier acquisition or create a dependency on future forms.
    history=m.get('coactivation_effect_revisions',[])
    if not isinstance(history,list):return None
    prefix=[]
    for rev in history:
        if not isinstance(rev,dict) or type(rev.get('basis',{}).get('clock')) is not int:return None
        if rev['basis']['clock']>clock:break
        prefix.append(rev)
    bounded={**m,'coactivation_effect_revisions':prefix}
    q=project_coactivation_motif(actor,bounded)
    if not q or len(q.get('coactivation_effect_revisions',[]))!=len(prefix):return None
    effect=q['effects'][0];sources=set(q['source_forms'])
    direct=set(receipt.get('direct_form_refs',[]));inhibited=set(receipt.get('reached_inhibited_form_refs',[]))
    origins_at_receipt=receipt.get('form_origin_digests')
    if (effect.get('kind')!='RELATION_MEDIATION' or not isinstance(origins_at_receipt,dict)
            or effect.get('target') not in direct or not sources<=direct|inhibited
            or any(not coactivation_form_matches_receipt(actor['forms'].get(ref),ref,receipt)
                   for ref in sources)):return None
    exact={**{k:v for k,v in effect.items() if k!='kind'},'motif_ref':motif_ref}
    if receipt.get('operative_mediations',[]).count(exact)!=1:return None
    return {'motif':q,'effect':copy(effect),'receipt_effect':exact,
            'motif_ref':motif_ref,'motif_origin_digest':digest(origin),
            'motif_effect_digest':digest(effect),
            'motif_effect_revision_ref':prefix[-1]['id'] if prefix else None,
            'source_form_refs':sorted(sources),'inhibited_source_refs':sorted(sources&inhibited)}


def possible_coactivation_revisions(actor,experience,event):
    if experience.get('actor')!=actor['id']:return []
    rows=[r for p in actor.get('evidence_paths',[]) if (r:=_coactivation_receipt(actor,p))
          and r['event_ref']==event and r['experience_ref']==experience.get('ref')]
    if len(rows)!=1:return []
    out=[]
    for m in actor.get('relational_motifs',[]):
        if 'coactivation_origin' not in m or m.get('status')!='ACTIVE':continue
        q=project_coactivation_motif(actor,m);history=m.get('coactivation_effect_revisions',[])
        if not q or len(q.get('coactivation_effect_revisions',[]))!=len(history):continue
        previous=history[-1]['id'] if history else None
        b=_coactivation_revision_basis(actor,m,rows[0],previous,q['effects'][0])
        if b and (not history or b['clock']>history[-1]['basis']['clock']):
            out.append({'basis_ref':stable_id('coactivation_revision_basis',b),'basis':b})
        if len(out)>=8:break
    return out


def revise_coactivation_motif(actor,motif,candidate,event,experience):
    if set(candidate)!={'kind','motif_id','coactivation_revision_basis_ref','new_relation','new_polarity'}:
        raise InvalidRelationalMotif('COACTIVATION_REVISION_FIELDS')
    b=next((q['basis'] for q in possible_coactivation_revisions(actor,experience,event)
            if q['basis_ref']==candidate['coactivation_revision_basis_ref'] and q['basis']['motif_ref']==motif['id']),None)
    if not b:raise InvalidRelationalMotif('COACTIVATION_REVISION_UNISSUED')
    new=copy(b['previous_effect']);new.update(relation=candidate['new_relation'],polarity=candidate['new_polarity'])
    if new==b['previous_effect'] or not _coactivation_effect_allowed({**motif,'effects':[new]},motif['coactivation_origin']):
        raise InvalidRelationalMotif('COACTIVATION_REVISION_NO_VALID_CHANGE')
    motif.setdefault('coactivation_initial_effect',copy(b['previous_effect']))
    rev={'id':stable_id('coactivation_effect_revision',{'basis':b,'new_effect':new}),'basis':copy(b),'new_effect':new}
    motif.setdefault('coactivation_effect_revisions',[]).append(rev);motif['effects']=[new]
    q=project_coactivation_motif(actor,motif)
    if not q or q['effects']!=[new] or len(q['coactivation_effect_revisions'])!=len(motif['coactivation_effect_revisions']):
        raise InvalidRelationalMotif('COACTIVATION_REVISION_STANDING')
    return rev


def _coenactment_association_basis(actor,target_ref,event,experience_ref):
    """A later actual receipt can bind an already formed meaning to the
    historical relational organization from which it developed.

    The target must have been acquired on a distinct earlier receiving
    activity, yet absent from the later pre-event reached forms. The original
    joint election is requalified by the existing historical form owner.
    The later encounter reactivates the original mediations in their then
    actual effect versions. No new means, memory, or self-causing form.
    """
    from .historical_formation import historical_form_standing,_receiving_exercise
    target=actor['forms'].get(target_ref)
    if not isinstance(target,dict) or target.get('id')!=target_ref:return None
    formation=target.get('historical_formation') or {}
    joint=formation.get('coenactment_formation_basis')
    if not isinstance(joint,dict) or not joint.get('retained_mediated_opposition'):return None
    prior=_receiving_exercise(actor,formation.get('event'),formation.get('experience_ref'))
    now=_receiving_exercise(actor,event,experience_ref)
    if (not prior or not now or prior.get('id')!=joint.get('receiving_episode_ref')
            or target.get('origin')!=[formation.get('event')]
            or prior['clock']>=now['clock'] or prior['location']!=now['location']
            or now['location']!=joint.get('location')
            or now.get('actor_felt_attempt')!=joint.get('joint_operation')
            or now.get('actor_felt_attempt') not in ('SING','REST')
            or now.get('selected_project_refs') or now.get('selected_addressed_party_ref')
            or target.get('scope',{}).get('locations')!=[now['location']]
            or target.get('scope',{}).get('counterpart')):return None
    paths=actor.get('evidence_paths',[])
    current=[p for p in paths if p.get('event')==event and p.get('experience_ref')==experience_ref]
    if len(current)!=1:return None
    receipt=_coactivation_receipt(actor,current[0])
    if (not receipt or receipt['receipt_clock']!=now['clock']
            or receipt['pre_clock']<prior['clock'] or receipt['location']!=now['location']
            or target_ref in receipt['form_origin_digests']):return None
    signs=[s['cue_ref'] for s in now.get('personally_perceived_sign_sources',[])
           if s.get('source_actor')==actor['id'] and s.get('kind')=='performed_'+now['actor_felt_attempt'].lower()]
    if len(signs)!=1 or signs[0] not in current[0].get('received_cue_refs',[]):return None
    earlier=[p for p in paths
             if ((p.get('pre_world_operative_policy_witness_analytic_only') or {}).get('relational_coenactment') or {}).get('id')==joint.get('coenactment_ref')]
    if len(earlier)!=1:return None
    election=earlier[0]['pre_world_operative_policy_witness_analytic_only']['relational_coenactment']
    original=_coactivation_receipt(actor,earlier[0])
    if (digest(election)!=joint.get('coenactment_digest') or not original
            or original['receipt_clock']>=prior['clock']
            or target_ref in original['form_origin_digests']):return None
    # Enforce historical direction before entering the specialized standing
    # reader. The later target cannot be one of its own earlier sources.
    direct_refs=([election.get('direct_form_ref')] if election.get('direct_form_ref') else [])
    direct_refs.extend(q.get('form_ref') for q in election.get('additional_direct_grounds',[])+election.get('retained_opposition',[]))
    if target_ref in direct_refs or any(ref not in original['form_origin_digests'] for ref in direct_refs):return None
    # All original mediated configurations contribute their source forms.
    # Respect the native motif arity; do not truncate or invent a substitute.
    grounds=[election,*election.get('additional_mediated_grounds',[]),*election.get('retained_mediated_opposition',[])]
    sources=set();versions=[];approach=False
    direct=set(receipt['direct_form_refs']);inhibited=set(receipt['reached_inhibited_form_refs'])
    for g in grounds:
        matches=[m for m in actor.get('relational_motifs',[]) if m.get('id')==g.get('motif_ref')]
        if len(matches)!=1:return None
        m=matches[0];origin=m.get('coactivation_origin')
        if not isinstance(origin,dict) or digest(origin)!=g.get('motif_origin_digest'):return None
        refs=set(m['source_forms'])
        if (target_ref in refs or not refs<=set(original['form_origin_digests'])):return None
        projected=project_coactivation_motif(actor,m)
        if not projected:return None
        before=[v for v in projected.get('coactivation_effect_revisions',[]) if v['basis']['clock']<=receipt['pre_clock']]
        e=before[-1]['new_effect'] if before else m.get('coactivation_initial_effect',m['effects'][0])
        if (e.get('kind')!='RELATION_MEDIATION' or e.get('mediated_action')!=now['actor_felt_attempt']
                or e.get('target') not in direct or not refs<=direct|inhibited
                or any(not coactivation_form_matches_receipt(actor['forms'].get(ref),ref,receipt)
                       for ref in refs)):return None
        exact={**{k:v for k,v in e.items() if k!='kind'},'motif_ref':m['id']}
        if receipt.get('operative_mediations',[]).count(exact)!=1:return None
        sources.update(refs);approach=approach or e.get('polarity')=='APPROACH'
        versions.append({'motif_ref':m['id'],'effect_digest':digest(e),
                         'effect_revision_ref':before[-1]['id'] if before else None})
    if (not approach or not 2<=len(sources)<=4 or target_ref in sources
            or not sources&direct or not historical_form_standing(actor,target)):return None
    basis={'actor':actor['id'],'location':now['location'],'target_form_ref':target_ref,
           'target_formation_digest':digest(formation),'target_origin_event_ref':formation['event'],
           'target_origin_episode_ref':prior['id'],'target_origin_episode_digest':digest(prior),
           'coenactment_formation_source_ref':joint['id'],'coenactment_ref':election['id'],
           'coenactment_digest':digest(election),'source_form_refs':sorted(sources),
           'current_event_ref':event,'current_experience_ref':experience_ref,
           'current_episode_ref':now['id'],'current_episode_digest':digest(now),
           'current_receipt_ref':receipt['id'],'current_receipt_digest':digest(receipt),
           'current_sign_ref':signs[0],'clock':now['clock'],'operative_motif_versions':versions,
           'no_new_means_or_automatic_association':True}
    return {'id':stable_id('coenactment_association_basis',basis),**basis}


def possible_coenactment_associations(actor,experience,event):
    if experience.get('actor')!=actor['id'] or experience.get('status')!='PERFORMED':return []
    if experience.get('own_action') not in ('SING','REST'):return []
    out=[]
    for ref,f in sorted(actor['forms'].items()):
        if not (f.get('historical_formation') or {}).get('coenactment_formation_basis'):continue
        b=_coenactment_association_basis(actor,ref,event,experience['ref'])
        if not b:continue
        if any(m.get('coenactment_association_origin',{}).get('target_form_ref')==ref
               and m.get('locations')==[b['location']]
               and sorted(m.get('source_forms',[]))==b['source_form_refs']
               for m in actor.get('relational_motifs',[])):continue
        out.append(b)
        if len(out)>=8:break
    return out


def _coenactment_association_effect_allowed(motif,b):
    refs=motif.get('source_forms')
    return (isinstance(refs,list) and all(isinstance(ref,str) for ref in refs)
            and sorted(refs)==b.get('source_form_refs')
            and isinstance(b.get('location'),str)
            and motif.get('locations')==[b['location']] and not motif.get('cue_terms')
            and motif.get('witnessed_source_actor_ref') is None
            and isinstance(b.get('target_form_ref'),str)
            and motif.get('effects')==[{'kind':'RECRUIT_FORM','target_form':b['target_form_ref']}])


def project_coenactment_association(actor,motif):
    b=motif.get('coenactment_association_origin')
    if (not isinstance(b,dict) or any(k in motif for k in
            ('coactivation_origin','care_authority_mediation_basis','affective_motif_origin'))
            or b.get('id')!=stable_id('coenactment_association_basis',{k:v for k,v in b.items() if k!='id'})):return None
    if (any(not isinstance(b.get(k),str) or not b[k] for k in
            ('target_form_ref','current_event_ref','current_experience_ref'))
            or motif.get('origin')!=[b.get('current_event_ref')]
            or motif.get('experience_ref')!=b.get('current_experience_ref')
            or motif.get('status') not in ('ACTIVE','DORMANT')
            or not _coenactment_association_effect_allowed(motif,b)):return None
    if _coenactment_association_basis(actor,b['target_form_ref'],b['current_event_ref'],b['current_experience_ref'])!=b:return None
    return copy(motif)


def admit_motif(actor, candidate, event_ref, experience, index):
    """Prepare one bounded, actor-owned fictional motif for atomic admission."""
    motif = copy(candidate.get("motif", {}))
    if any(k in motif for k in ('coactivation_origin','coactivation_initial_effect','coactivation_effect_revisions','coenactment_association_origin')):raise InvalidRelationalMotif('COACTIVATION_REQUIRES_ISSUED_HISTORY')
    if 'coenactment_association_basis_ref' in candidate:
        if set(candidate)!={'kind','motif','coenactment_association_basis_ref'} or not set(motif)<={'source_forms','locations','cue_terms','effects'}:
            raise InvalidRelationalMotif('COENACTMENT_ASSOCIATION_WRONG_OWNER_OR_FIELDS')
        validate_motif(motif,actor['forms'])
        basis=next((b for b in possible_coenactment_associations(actor,experience,event_ref)
                    if b['id']==candidate['coenactment_association_basis_ref']),None)
        if not basis or not _coenactment_association_effect_allowed(motif,basis):
            raise InvalidRelationalMotif('COENACTMENT_ASSOCIATION_UNQUALIFIED')
        motif['coenactment_association_origin']=copy(basis)
    if 'coactivation_basis_ref' in candidate:
        if set(candidate)!={'kind','motif','coactivation_basis_ref'} or not set(motif)<={'source_forms','locations','cue_terms','effects'}:
            raise InvalidRelationalMotif('COACTIVATION_MOTIF_WRONG_OWNER_OR_FIELDS')
        validate_motif(motif,actor['forms'])
        basis=next((b for b in possible_coactivation_motifs(actor,experience,event_ref) if b['id']==candidate['coactivation_basis_ref']),None)
        if not basis or not _coactivation_effect_allowed(motif,basis):raise InvalidRelationalMotif('COACTIVATION_MOTIF_UNQUALIFIED')
        motif['coactivation_origin']=copy(basis)
        motif['coactivation_initial_effect']=copy(motif['effects'][0])
    if "care_authority_relation_ref" in candidate and "affective_motif_basis_ref" in candidate:
        raise InvalidRelationalMotif("MOTIF_COMPETING_HISTORICAL_OWNERS")
    if 'affective_motif_origin' in motif or 'motif_history' in motif and any('affective_motif_revision' in h for h in motif['motif_history']):raise InvalidRelationalMotif('AFFECTIVE_MOTIF_REQUIRES_ISSUED_HISTORY')
    refuse_unissued_cross_context_history(motif)
    if "care_authority_mediation_basis" in motif or ("care_authority_relation_ref" in candidate and "motif_history" in motif):
        raise InvalidRelationalMotif("MOTIF_UNISSUED_CARE_AUTHORITY_BASIS")
    validate_motif(motif, actor["forms"])
    witness = motif.get("witnessed_source_actor_ref")
    # A semantic proposal cannot manufacture having recognized or actually
    # received a particular person's act. This sourcefree witness requirement
    # applies at acquisition, not only later during recruitment.
    if witness is not None and not any(
            isinstance(cue, dict) and cue.get("source_actor") == witness
            for cue in experience.get("perceived_cues", [])):
        raise InvalidRelationalMotif("MOTIF_WITNESSED_OTHER_NOT_RECEIVED")
    if (not experience.get("participated")
            and not experience.get("perceived_cues")):
        raise InvalidRelationalMotif("MOTIF_HAS_NO_ACTOR_EXPERIENCE")
    if len(actor.get("relational_motifs", [])) >= 256:
        raise InvalidRelationalMotif("MOTIF_STORAGE_BUDGET")
    # The proposal must not acquire an unrecognized social authority or an
    # objective event; all referenced forms are existing actor-owned history.
    motif["id"] = stable_id("relational_motif", {
        "actor": actor["id"], "event": event_ref, "index": index,
        "sources": sorted(motif["source_forms"]), "effects": motif["effects"],
    })
    if any(x.get("id") == motif["id"] for x in actor.get("relational_motifs", [])):
        raise InvalidRelationalMotif("DUPLICATE_RELATIONAL_MOTIF")
    motif["origin"] = [event_ref]
    motif["experience_ref"] = experience["ref"]
    motif["grade"] = GRADE
    motif["status"] = "ACTIVE"
    motif["not_a_validated_unconscious_explanation"] = True
    motif.setdefault("cue_terms", [])
    motif.setdefault("locations", [])
    if "care_authority_relation_ref" in candidate:
        basis = _care_authority_mediation_basis(actor, motif, candidate["care_authority_relation_ref"], event_ref)
        if basis is None:
            raise InvalidRelationalMotif("MOTIF_CARE_AUTHORITY_HISTORY_UNQUALIFIED")
        motif["care_authority_mediation_basis"] = basis
    return motif


def possible_witnessed_third_party_relation(actor, experience):
    """A third person may revalue a relation they actually witnessed.

    The objective source/target and performed act come from the world-owned
    public sign, subsequently gated by this actor's own sensory access.
    Earlier other-models are ONLY this actor's provisional hypotheses.
    The candidate never alters a relation, invents another's motive, or makes
    an unseen household event into actor memory. A model may propose NO_CHANGE.
    """
    if experience.get('actor')!=actor.get('id'):
        return []
    previous=actor.get('other_models',{})
    if type(previous) is not dict:
        return []
    from .historical_relational_formation import witnessed_receipts,revaluation_offers
    revisions=revaluation_offers(actor,experience)
    issued={r['witnessed_cue_ref']:r['id'] for r in witnessed_receipts(actor,experience)}
    candidates=[]
    for cue in experience.get('perceived_cues',[]):
        if type(cue) is not dict:
            continue
        kind=cue.get('kind')
        source=cue.get('source_actor')
        target=cue.get('actor_accessible_target_ref')
        if (kind not in ('performed_care','performed_feed','performed_impose')
                or cue.get('public_person_directed_act_not_private_intention') is not True
                or type(cue.get('id')) is not str
                or type(source) is not str or type(target) is not str
                or source==target or actor['id'] in (source,target)):
            continue
        old_source=previous.get(source,[])
        old_target=previous.get(target,[])
        candidates.append({
            'kind':'WITNESSED_THIRD_PARTY_RELATION_OCCASION',
            'actor':actor['id'],'source_actor_ref':source,
            'target_actor_ref':target,'witnessed_act':kind.removeprefix('performed_').upper(),
            'witnessed_cue_ref':cue['id'],
            **({'operative_model_ref':issued[cue['id']]} if cue['id'] in issued else {}),
            'prior_source_models_actor_hypotheses_only':copy(
                old_source[-3:] if type(old_source) is list else []),
            'prior_target_models_actor_hypotheses_only':copy(
                old_target[-3:] if type(old_target) is list else []),
            'qualified_later_revaluations':[copy(r) for r in revisions if r['later_witness_ref']==issued.get(cue['id'])],
            'no_mandatory_revaluation':True,
            'no_private_other_psychology_or_consent_inferred':True,
            'grade':GRADE})
    return candidates[:4]

def refuse_unissued_cross_context_history(motif):
    """The R32 provenance key is owned by later typed reorganization only."""
    if type(motif) is dict and any(
            type(row) is dict and 'lived_cross_context_basis' in row
            for row in (motif.get('motif_history') or [])):
        raise InvalidRelationalMotif('CROSS_CONTEXT_UNISSUED_HISTORY')


def possible_lived_cross_context_revaluations(actor, experience, event_ref):
    """Optional reorganization of an OLD motif through a different lived site.

    A narrow provisional bridge: the same personally enacted operation occurs
    in two material settings, but its relational significance need not be the
    same. R28-R31 supply the earlier acquired orientation and actual episodes;
    R4/R23 supply the existing motif and its acquired means. The semantic
    owner, not a valence conversion rule, proposes how the relation changes.
    No orientation is copied into the new setting or declared conscious.
    """
    aid=actor.get('id')
    clock=experience.get('clock')
    operation=experience.get('own_action')
    site=experience.get('location')
    if (experience.get('actor')!=aid or type(clock) is not int
            or type(event_ref) is not str or not event_ref
            or type(site) is not str or not site or site!=actor.get('location')
            or type(operation) is not str or operation not in ACTIONS
            or not actor.get('relational_motifs')
            or experience.get('participated') is not True
            or (experience.get('felt_enactment') or {}).get(
                'attempted_operation')!=operation):
        return []
    signs=[c for c in experience.get('perceived_cues',[])
           if type(c) is dict]
    # The shared operation must be personally received, not an ambient
    # co-presence or analyst-supplied abstract similarity.
    kind='performed_'+operation.lower()
    received=[c for c in signs if c.get('kind')==kind
              and c.get('source_actor')==aid and type(c.get('id')) is str]
    if len(received)!=1:
        return []
    sign=received[0]
    episodes=actor.get('lived_genesis_episodes',[])
    now=[w for w in episodes if w.get('actor')==aid
         and w.get('event_ref')==event_ref
         and w.get('experience_ref')==experience.get('ref')
         and w.get('clock')==clock and w.get('location')==site
         and w.get('actor_felt_attempt')==operation
         and sign['id'] in w.get('received_sign_refs',[])]
    if len(now)!=1:
        return []
    current=now[0]
    # At least a personally lived bodily difference or incomplete operation
    # is required; mere repetition of a word cannot revalue a relation.
    if not (current.get('received_relief')
            or current.get('personally_lived_adverse_course')
            or current.get('unfinished_own_activity')):
        return []
    sources=[]
    by_id={w.get('id'):w for w in episodes if w.get('actor')==aid}
    for row in actor.get('historical_orientations',[])[-128:]:
        if (row.get('actor')!=aid or row.get('acquisition')!=
                'REPEATED_LIVED_BODY_COURSE'
                or row.get('operation')!=operation
                or row.get('location')==site
                or type(row.get('origin_clock')) is not int
                or row['origin_clock']>=clock
                or type(row.get('id')) is not str):
            continue
        basis=row.get('lived_genesis_basis',{})
        witnesses=[by_id.get(basis.get(k)) for k in (
            'first_lived_episode_ref','later_lived_episode_ref')]
        if any(w is None for w in witnesses):
            continue
        if (witnesses[0]['id']==witnesses[1]['id']
                or [w.get('event_ref') for w in witnesses]!=basis.get('source_event_refs')
                or [w.get('experience_ref') for w in witnesses]!=basis.get('source_experience_refs')
                or any(w.get('event_ref')==event_ref
                       or w.get('location')!=row['location']
                       or w.get('actor_felt_attempt')!=operation
                       or type(w.get('clock')) is not int
                       or w['clock']>=clock
                       or not any(c.get('kind')==kind and c.get('source_actor')==aid
                                  for c in w.get('personally_perceived_sign_sources',[]))
                       for w in witnesses)
                or witnesses[0]['clock']>=witnesses[1]['clock']
                or witnesses[1]['event_ref']!=row.get('origin_event')
                or witnesses[1]['clock']!=row['origin_clock']):
            continue
        sources.append((row,witnesses))
    candidates=[]
    terms={str(v).lower() for c in signs
           for v in c.get('tags',[])+[c.get('kind','')]}
    forms=actor.get('forms',{})
    for motif in actor.get('relational_motifs',[]):
        # Explicitly bound motifs use their source-qualified lifecycle and
        # refunction offers, not a generic unbound effect revision.
        if 'care_authority_mediation_basis' in motif or 'affective_motif_origin' in motif:continue
        if (motif.get('status','ACTIVE')!='ACTIVE'
                or not motif.get('origin') or event_ref in motif['origin']
                or any(h.get('event')==event_ref for h in motif.get('motif_history',[]))
                or (motif.get('locations') and site not in motif['locations'])
                or (motif.get('cue_terms') and not
                    terms.intersection(t.lower() for t in motif['cue_terms']))):
            continue
        witness=motif.get('witnessed_source_actor_ref')
        if witness is not None and not any(
                c.get('source_actor')==witness and c.get('kind') not in
                ('coactor_present','material_object_present','public_notice_visible')
                for c in signs):
            continue
        validate_motif(motif,forms)
        if any(forms[f].get('actor')!=aid or
               event_ref in forms[f].get('origin',[])
               for f in motif['source_forms']):
            continue
        for i,effect in enumerate(motif['effects']):
            if (effect.get('kind')!='RELATION_MEDIATION'
                    or effect.get('mediated_action')!=operation):
                continue
            for row,witnesses in sources:
                # This is an optional historical connection, not proof of
                # similarity of goods, an obligation to heal, or a motive.
                candidates.append({
                    'kind':'REORGANIZE_RELATIONAL_MOTIF',
                    'motif_id':motif['id'],
                    'lived_cross_context_basis':{
                        'historical_orientation_ref':row['id'],
                        'earlier_location':row['location'],
                        'later_location':site,
                        'earlier_orientation_mode':row['orientation_mode'],
                        'earlier_episode_refs':[w['id'] for w in witnesses],
                        'earlier_event_refs':[w['event_ref'] for w in witnesses],
                        'later_episode_ref':current['id'],
                        'later_event_ref':event_ref,
                        'later_experience_ref':experience['ref'],
                        'later_received_sign_ref':sign['id'],
                        'shared_enacted_operation':operation,
                        'effect_index':i,
                        'previous_effect':copy(effect),
                        'not_proof_of_functional_equivalence_or_causation':True,
                    },
                    'semantic_choice_required':{
                        'new_relation':sorted(RELATIONS),
                        'new_polarity':sorted(POLARITIES),
                        'or_no_change':True},
                    'grade':GRADE,
                })
                if len(candidates)>=12:
                    return candidates
    return candidates


def qualify_lived_cross_context_revaluation(actor, experience, event_ref, candidate):
    """Recompute the occasion; revise just one existing effect, never a form.

    The model can choose either polarity and any existing relation family;
    no change remains possible by abstaining. Context, action, endpoints,
    witnesses and all other effects are conserved by the existing motif owner.
    """
    permitted={'kind','motif_id','lived_cross_context_basis','new_relation',
               'new_polarity','interpretive_hypothesis'}
    if set(candidate)-permitted:
        raise InvalidRelationalMotif('CROSS_CONTEXT_UNQUALIFIED_REWRITE')
    matches=[p for p in possible_lived_cross_context_revaluations(
        actor,experience,event_ref) if p['motif_id']==candidate.get('motif_id')
        and p['lived_cross_context_basis']==candidate.get('lived_cross_context_basis')]
    if len(matches)!=1:
        raise InvalidRelationalMotif('CROSS_CONTEXT_NO_ACTOR_LIVED_BRIDGE')
    basis=copy(matches[0]['lived_cross_context_basis'])
    relation=candidate.get('new_relation')
    polarity=candidate.get('new_polarity')
    if (type(relation) is not str or relation not in RELATIONS
            or type(polarity) is not str or polarity not in POLARITIES):
        raise InvalidRelationalMotif('CROSS_CONTEXT_INVALID_SEMANTIC_CHOICE')
    hypothesis=candidate.get('interpretive_hypothesis')
    if hypothesis is not None and (type(hypothesis) is not str
            or not hypothesis.strip() or len(hypothesis)>512):
        raise InvalidRelationalMotif('CROSS_CONTEXT_INVALID_HYPOTHESIS')
    motif=next(m for m in actor['relational_motifs']
               if m['id']==candidate['motif_id'])
    effects=copy(motif['effects'])
    effect=effects[basis['effect_index']]
    if (effect['relation'],effect['polarity'])==(relation,polarity):
        raise InvalidRelationalMotif('CROSS_CONTEXT_NO_RELATIONAL_CHANGE')
    effect.update({'relation':relation,'polarity':polarity})
    basis['interpretive_hypothesis_not_causal_truth']=hypothesis
    basis['new_relation']=relation
    basis['new_polarity']=polarity
    return basis,effects



def care_authority_revision_standing(actor, link, revision):
    """Re-read the retained particular history, not the current Other's conduct.

    The old relationship and the admitted interpretation remain stored even
    when a required source is absent. Only the operative local projection is
    withheld. No replay of old acts or inference of the Other's intention.
    """
    from .care_commitment_genesis import _qualified_care_sources
    from .historical_formation import historical_form_standing
    b=revision.get('basis',{}); encounter=b.get('care_authority_encounter',{})
    aid=actor.get('id'); site=revision.get('location'); clock=encounter.get('clock')
    event=revision.get('event_ref'); experience=revision.get('experience_ref')
    paths=actor.get('evidence_paths',[]); forms=actor.get('forms',{})
    endpoints=(b.get('caring_form_ref'),b.get('material_frustration_form_ref'))
    if (not event or not experience or type(clock) is not int or not site
            or b.get('relation_ref')!=link_ref(link)
            or set(endpoints)!={link.get('source'),link.get('target')}
            or endpoints[0]==endpoints[1] or any(x not in forms for x in endpoints)
            or b.get('location')!=site or encounter.get('location')!=site
            or encounter.get('actor')!=aid
            or encounter.get('formation_source')!='WITNESSED_POWER_OF_CARE_RECIPIENT'
            or encounter.get('power_event_ref')!=event
            or encounter.get('power_experience_ref')!=experience
            or b.get('previous_situated_relation')!=revision.get('previous_relation')
            or revision.get('previous_relation') not in RELATIONS
            or revision.get('new_relation') not in RELATIONS
            or revision.get('new_relation')==revision.get('previous_relation')
            or not any(p.get('event') in link.get('origin',[]) for p in paths)):
        return False
    caring,frustrated=(forms[x] for x in endpoints)
    if any(f.get('actor')!=aid or not historical_form_standing(actor,f)
           or not any(p.get('event') in f.get('origin',[])
                      and p.get('experience_ref')==f.get('evidence',{}).get('experience_ref')
                      for p in paths) for f in (caring,frustrated)):
        return False
    practice=[r for r in actor.get('care_practical_commitments',[])
              if r.get('id')==encounter.get('practice_ref') and r.get('actor')==aid
              and r.get('recipient_ref')==encounter.get('recipient_ref')
              and r.get('status')=='HISTORICALLY_PRACTICED_CONTINGENT_CARE']
    if len(practice)!=1:return False
    sources=_qualified_care_sources(actor,practice[0],site)
    if (not sources or sources[-1]['clock']>=clock
            or [x['id'] for x in sources]!=encounter.get('earlier_contribution_refs')
            or [x['event_ref'] for x in sources]!=encounter.get('earlier_care_event_refs')
            or not set(caring.get('origin',[])).intersection(encounter['earlier_care_event_refs'])):
        return False
    blocked=[x for x in actor.get('material_dependency_encounters',[])
             if x.get('id')==b.get('earlier_blocked_feeding_ref')
             and x.get('event_ref')==b.get('earlier_blocked_event_ref')
             and x.get('event_ref') in frustrated.get('origin',[])
             and x.get('actor')==aid and x.get('location')==site
             and x.get('own_operation_attempted')=='FEED'
             and type(x.get('clock')) is int and x['clock']<clock
             and any(p.get('event')==x.get('event_ref')
                     and p.get('experience_ref')==x.get('experience_ref')
                     and p.get('own_action')=='FEED'
                     and x.get('received_nonperformance_sign_ref') in p.get('received_cue_refs',[])
                     for p in paths)]
    if len(blocked)!=1:return False
    sign=encounter.get('received_power_sign',{}); source=encounter.get('recipient_ref')
    cue=sign.get('received_cue_ref')
    if not cue or not source or sign.get('source_actor_ref')!=source:return False
    received=[p for p in paths if p.get('event')==event and p.get('experience_ref')==experience
              and cue in p.get('received_cue_refs',[])]
    if len(received)!=1:return False
    path=received[0]
    if sign.get('operation')=='SANCTION_PANTRY_ACCESS':
        expected={'actor':aid,'source_actor_ref':source,'operation':'SANCTION_PANTRY_ACCESS',
                  'location':site,'clock':clock,'event_ref':event,'experience_ref':experience,
                  'received_cue_ref':cue}
        rec=path.get('received_enacted_food_power',{})
        return all(rec.get(k)==v for k,v in expected.items())
    if sign.get('operation')=='IMPOSE':
        target=sign.get('visible_target_ref')
        expected={'actor':aid,'experience_ref':experience,'clock':clock,'location':site,
                  'source_actor_ref':source,'target_actor_ref':target,
                  'witnessed_cue_ref':cue,'witnessed_kind':'performed_impose'}
        return (type(target) is str and target not in (aid,source)
                and any(all(rec.get(k)==v for k,v in expected.items())
                        for rec in path.get('witnessed_third_party_receipts',[])))
    return False


def qualified_relation_links(actor):
    """Materialize only source-standing local revisions, conserving raw history.

    A later revision that expressly rests on an earlier situated relation may
    not revive an unqualified intermediate interpretation. Different local
    histories remain independent. No current access or action is a condition
    for historical standing.
    """
    result=[]
    event_order=None
    from .historical_formation import reconstitutive_link_standing, project_reconstitutive_relation_revisions
    for link in actor.get('links',[]):
        if not reconstitutive_link_standing(actor,link):continue
        link=project_reconstitutive_relation_revisions(actor,link)
        if not link.get('contextual_revaluations'):
            result.append(copy(link));continue
        if event_order is None:
            event_order={p.get('event'):i for i,p in enumerate(actor.get('evidence_paths',[]))}
        row=copy(link); accepted=[]; by_site={}; seen_events=set()
        for rev in link['contextual_revaluations']:
            site=rev.get('location'); ev=rev.get('event_ref'); rank=event_order.get(ev)
            if rank is None or ev in seen_events:continue
            seen_events.add(ev)
            predecessor=by_site.get(site)
            # A later general relation revision does not erase earlier local
            # history. Read the general relation as it stood on that earlier
            # event, insofar as the retained event ordering establishes it.
            def later_general(r):
                general_rank=event_order.get(r.get('event'),-1)
                if general_rank!=rank:return general_rank>rank
                # Exact within-event order only for owner-authored new rows.
                # Legacy rows with no ordinal retain the prior event-only
                # projection; do not invent missing historical chronology.
                g=r.get('admission_ordinal'); l=rev.get('admission_ordinal')
                return type(g) is int and type(l) is int and 0<=l<g
            previous=next((r['relation'] for r in link.get('relational_history',[])
                           if later_general(r)),link['relation'])
            if predecessor is not None:previous=predecessor['new_relation']
            claimed=rev.get('basis',{}).get('previous_contextual_revaluation_event_ref')
            if claimed is not None and (not predecessor or claimed!=predecessor['event_ref']):continue
            if (predecessor is not None and event_order[predecessor['event_ref']]>=rank):continue
            if 'shared_origin_contexts' in rev.get('basis',{}):
                from .historical_formation import shared_reconstitutive_revision_standing
                stands=shared_reconstitutive_revision_standing(actor,link,rev,previous,predecessor,event_order)
            else:
                stands=care_authority_revision_standing(actor,link,rev)
            if rev.get('previous_relation')==previous and stands:
                accepted.append(copy(rev));by_site[site]=rev
        row['contextual_revaluations']=accepted
        result.append(row)
    return result


def situated_relation_links(links,location):
    """A later revaluation can be local; do not overwrite the old relation
    in every other activity field. The historical link retains its identity."""
    result=[]
    for link in links:
        rows=[x for x in link.get('contextual_revaluations',[])
              if x.get('location')==location]
        if rows:
            row=rows[-1]
            projected=copy(link);projected['relation']=row['new_relation']
            projected['contextual_revaluation_event_ref']=row['event_ref']
            result.append(projected)
        else:result.append(link)
    return result


def quarantine_pairs(links,location):
    """A contextual partition stops this associative route, not the target
    form itself, its other routes, its direct sensory recruitment or action."""
    return {(x['source'],x['target']) for x in situated_relation_links(links,location)
            if x.get('relation')=='QUARANTINES_FROM'
            and (not x.get('contexts') or location in x['contexts'])}


def possible_care_authority_revaluations(actor,experience,event_ref):
    """Connect separately lived care and thwarted material activity through
    an actual later reception of the care recipient exercising power.

    No claim that the observed power caused the earlier blocked feeding.
    The proposed relation is between the actor's already acquired forms.
    """
    from .care_commitment_genesis import lived_care_authority_encounters
    aid=actor['id'];paths=actor.get('evidence_paths',[]);forms=actor.get('forms',{})
    out=[]
    encounters=lived_care_authority_encounters(actor,experience,event_ref)
    if not encounters:return out
    qualified={link_ref(q):q for q in qualified_relation_links(actor)}
    for b in encounters:
        site=b['location'];clock=b['clock']
        blocked=[x for x in actor.get('material_dependency_encounters',[])
                 if x.get('actor')==aid and x.get('location')==site
                 and x.get('own_operation_attempted')=='FEED'
                 and type(x.get('clock')) is int and x['clock']<clock
                 and any(p.get('event')==x.get('event_ref')
                         and p.get('experience_ref')==x.get('experience_ref')
                         and p.get('own_action')=='FEED'
                         and x.get('received_nonperformance_sign_ref') in p.get('received_cue_refs',[])
                         for p in paths)]
        for link in actor.get('links',[]):
            if (link.get('relation') not in RELATIONS
                    or link.get('source')==link.get('target')
                    or link.get('source') not in forms or link.get('target') not in forms
                    or (link.get('contexts') and site not in link['contexts'])
                    or not link.get('origin') or event_ref in link['origin']
                    or not any(p.get('event') in link['origin'] for p in paths)
                    or any(x.get('event_ref')==event_ref for x in link.get('contextual_revaluations',[]))):
                continue
            fs=[forms[link['source']],forms[link['target']]]
            if any(f.get('actor')!=aid or not f.get('origin') or event_ref in f['origin']
                   or not any(p.get('event') in f['origin']
                              and p.get('experience_ref')==f.get('evidence',{}).get('experience_ref')
                              for p in paths) for f in fs):continue
            for i in (0,1):
                caring,frustrated=fs[i],fs[1-i]
                if not set(caring['origin']).intersection(b['earlier_care_event_refs']):continue
                matches=[x for x in blocked if x['event_ref'] in frustrated['origin']]
                if len(matches)!=1:continue
                projection=situated_relation_links([qualified[link_ref(link)]],site)[0]
                current=projection['relation']
                basis={'care_authority_encounter':copy(b),'relation_ref':link_ref(link),
                       'caring_form_ref':caring['id'],'material_frustration_form_ref':frustrated['id'],
                       'earlier_blocked_feeding_ref':matches[0]['id'],
                       'earlier_blocked_event_ref':matches[0]['event_ref'],
                       'previous_situated_relation':current,'location':site,
                       'not_a_proven_institutional_causal_explanation':True}
                if projection.get('contextual_revaluation_event_ref'):
                    basis['previous_contextual_revaluation_event_ref']=projection['contextual_revaluation_event_ref']
                out.append({'kind':'REVALUE_RELATION','relation_id':link_ref(link),
                            'lived_care_authority_basis':basis,
                            'new_relation_choices':sorted(RELATIONS-{current}),
                            'semantic_hypothesis_required_or_abstain':True})
                if len(out)>=12:return out
    return out


def qualify_care_authority_revaluation(actor,experience,event_ref,candidate):
    allowed={'kind','relation_id','lived_care_authority_basis','new_relation','interpretive_hypothesis'}
    if set(candidate)!=allowed:
        raise InvalidRelationalMotif('CARE_AUTHORITY_RELATION_UNQUALIFIED_FIELDS')
    h=candidate['interpretive_hypothesis']
    rows=[x for x in possible_care_authority_revaluations(actor,experience,event_ref)
          if x['relation_id']==candidate['relation_id']
          and x['lived_care_authority_basis']==candidate['lived_care_authority_basis']
          and candidate['new_relation'] in x['new_relation_choices']]
    if len(rows)!=1 or type(h) is not str or not 1<=len(h.strip())<=512:
        raise InvalidRelationalMotif('CARE_AUTHORITY_RELATION_UNQUALIFIED_HISTORY')
    b=copy(rows[0]['lived_care_authority_basis'])
    return {'event_ref':event_ref,'experience_ref':experience['ref'],
            'location':b['location'],'previous_relation':b['previous_situated_relation'],
            'new_relation':candidate['new_relation'],'basis':b,
            'interpretive_hypothesis_not_causal_truth':h.strip(),'grade':GRADE}


def _care_authority_mediation_basis(actor, motif, relation_ref, event_ref):
    """Opt-in exact conjunction; no standing law for other generic motifs.

    Reuse an admitted source-standing care-authority revision and a personally
    inspected public procedure. An actor's interpretation remains hypothetical;
    petition choice, quorum, food rights and Other activity remain independent.
    This bounded candidate qualifies only the original one-effect acquisition.
    """
    from .historical_formation import historical_form_standing
    links = [l for l in qualified_relation_links(actor) if link_ref(l)==relation_ref]
    if len(links)!=1:return None
    rows=[r for r in links[0].get('contextual_revaluations',[]) if r.get('event_ref')==event_ref
          and r.get('experience_ref')==motif.get('experience_ref')]
    if len(rows)!=1 or motif.get('origin')!=[event_ref]:return None
    rev=rows[0]; b=rev['basis']; enc=b['care_authority_encounter']
    effects=motif.get('effects',[])
    if len(effects)!=1:return None
    effect=effects[0]; source=b['caring_form_ref']; target=effect.get('target')
    if (effect.get('kind')!='RELATION_MEDIATION' or effect.get('source')!=source
            or effect.get('mediated_action')!='SIGN_FOOD_PETITION'
            or effect.get('polarity')!='APPROACH'
            or set(motif.get('source_forms',[]))!={source,target}
            or motif.get('locations')!=[b['location']]
            or motif.get('witnessed_source_actor_ref')!=enc['recipient_ref']):return None
    form=actor.get('forms',{}).get(target,{})
    if (form.get('actor')!=actor.get('id') or 'SIGN_FOOD_PETITION' not in form.get('enables',[])
            or not historical_form_standing(actor,form)):return None
    paths=actor.get('evidence_paths',[])
    notices=[n for n in actor.get('notice_exposures',[])
             if n.get('event_ref') in form.get('origin',[])
             and n.get('experience_ref')==form.get('evidence',{}).get('experience_ref')
             and type(n.get('inspected_at_clock')) is int and n['inspected_at_clock']<enc['clock']
             and 'public_petition' in n.get('public_words_available',[])
             and any(p.get('event')==n.get('event_ref') and p.get('experience_ref')==n.get('experience_ref')
                     and p.get('own_action')=='INSPECT' and n.get('received_cue_ref') in p.get('received_cue_refs',[])
                     for p in paths)]
    if len(notices)!=1:return None
    n=notices[0]
    return {'relation_ref':relation_ref,'revision_event_ref':event_ref,
            'revision_digest':digest(rev),'notice_exposure_ref':n['id'],
            'notice_digest':digest(n),'effect_digest':digest(effect),
            'not_a_proven_causal_or_moral_truth':True}


def qualified_relational_motifs(actor):
    """Withhold only an expressly source-bound motif's projection; retain raw history."""
    result=[]
    for motif in actor.get('relational_motifs',[]):
        if 'care_authority_mediation_basis' not in motif:
            result.append(copy(motif));continue
        if 'affective_motif_origin' in motif:continue
        basis=motif['care_authority_mediation_basis']
        if (type(basis) is dict and _care_authority_mediation_basis(
                actor,motif,basis.get('relation_ref'),basis.get('revision_event_ref'))==basis):
            effective=_care_authority_lifecycle_projection(actor,motif)
            if effective is not None:result.append(effective)
    return result


# Bounded optional lifecycle and refunction of a source-bound motif.
# No new executive or world-right grant; exact receipts qualify the change.
def _care_lifecycle_source(actor,motif,event,experience_ref,previous):
    paths=[p for p in actor.get('evidence_paths',[]) if p.get('event')==event]
    if len(paths)!=1 or paths[0].get('experience_ref')!=experience_ref:return None
    path=paths[0]; site=motif['locations'][0]
    if previous=='ACTIVE':
        # Positive personal material uptake, not merely a petition signature,
        # an analyst's causal attribution, or a requested/blocked feeding.
        rows=[r for r in actor.get('performed_feeding_events',[])
              if r.get('event_ref')==event and r.get('giver')==actor['id']
              and r.get('site')==site and r.get('material_food_source')=='SHARED_SITE_FOOD'
              and r.get('original_action_was_actor_selected') is True
              and r.get('actual_action_selection_source')=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
              and r.get('own_somatic_enactment_qualified') is True
              and type(r.get('applied_nutrition_change')) in (int,float)
              and r['applied_nutrition_change']>0
              and path.get('own_action')=='FEED'
              and path.get('purpose_status')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
              and r.get('received_action_sign_ref') in path.get('received_cue_refs',[])]
        source_kind='OWN_SELECTED_SHARED_FEED'
    elif previous=='DORMANT':
        rows=[r for r in path.get('witnessed_third_party_receipts',[])
              if r.get('actor')==actor['id'] and r.get('experience_ref')==experience_ref
              and r.get('location')==site and r.get('witnessed_kind')=='performed_impose'
              and r.get('source_actor_ref')==motif.get('witnessed_source_actor_ref')
              and type(r.get('target_actor_ref')) is str
              and r['target_actor_ref'] not in (actor['id'],r['source_actor_ref'])
              and r.get('witnessed_cue_ref') in path.get('received_cue_refs',[])]
        source_kind='RECEIVED_FRESH_DIRECTED_POWER'
    else:return None
    if len(rows)!=1 or type(rows[0].get('clock')) is not int:return None
    return {'source_kind':source_kind,'source_ref':rows[0]['id'],
            'source_digest':digest(rows[0]),'path_digest':digest(path),
            'clock':rows[0]['clock']}


def _care_scope_at_event(actor,form,event):
    """Historical target scope at a unique actual event, not current access.

    Read the existing prior_scopes history. No same-event candidate order is
    invented; old unanchored modeled scope generalization cannot certify a
    reconstructed cut. No scope is written back into the living form.
    """
    paths=actor.get('evidence_paths',[])
    positions={}
    for i,p in enumerate(paths):
        if isinstance(p.get('event'),str):positions.setdefault(p['event'],[]).append(i)
    cut=positions.get(event,[])
    current=form.get('scope');history=form.get('prior_scopes',[])
    if len(cut)!=1 or not isinstance(history,list) or (current is not None and not isinstance(current,dict)):
        return False,None
    changes=form.get('changes',[])
    if not isinstance(changes,list):return False,None
    previous=-1;first_after=None;has_after=False
    if history and any(isinstance(c,dict) and c.get('type')=='AGGREGATE_MODELED_SCOPE_GENERALIZATION' for c in changes):
        return False,None
    for index,row in enumerate(history):
        if not isinstance(row,dict) or not isinstance(row.get('scope'),dict):return False,None
        ranks=positions.get(row.get('event'),[])
        if len(ranks)!=1 or ranks[0]<=previous:return False,None
        previous=ranks[0];p=paths[previous]
        evidence=[c for c in changes if isinstance(c,dict) and c.get('event')==row['event']
                  and c.get('actor')==actor.get('id') and c.get('experience_ref')==p.get('experience_ref')]
        if not evidence:return False,None
        if 'scope_present' in row or 'new_scope' in row or 'experience_ref' in row:
            if (type(row.get('scope_present')) is not bool or not isinstance(row.get('new_scope'),dict)
                    or row.get('experience_ref')!=p.get('experience_ref')
                    or not row['scope_present'] and row['scope']!={}):return False,None
            following=history[index+1] if index+1<len(history) else None
            if following is not None and not isinstance(following,dict):return False,None
            after=following.get('scope') if following is not None else current
            if row['new_scope']!=after:return False,None
        # The old writer conserved event, but not order within the event.
        if previous==cut[0]:return False,None
        if previous>cut[0] and not has_after:
            first_after=row['scope'] if row.get('scope_present',True) else None
            has_after=True
    return True,copy(first_after if has_after else current)


def _care_target_constitution_basis(actor,form,event):
    ok,scope=_care_scope_at_event(actor,form,event)
    if not ok:return None
    basis={k:copy(form.get(k)) for k in ('id','actor','kind','origin','evidence','enables','content')}
    return {**basis,'scope':scope}


def _relocated_care_lifecycle_source(actor,motif,event,experience_ref,previous):
    """The transferred recipient's own local material course can occasion
    optional dormancy or renewed significance. Never restore old authority.
    A personally unfinished attempt is not causal knowledge of its failure.
    """
    if len(motif.get('locations',[]))!=1 or len(motif.get('effects',[]))!=1:return None
    site=motif['locations'][0];effect=motif['effects'][0]
    if effect.get('mediated_action')!='FEED' or motif.get('witnessed_source_actor_ref') is not None:return None
    target=actor.get('forms',{}).get(effect.get('target'),{})
    ok,scope=_care_scope_at_event(actor,target,event)
    if not ok or not isinstance(scope,dict):return None
    recipient=scope.get('counterpart')
    if scope.get('locations')!=[site] or type(recipient) is not str:return None
    if previous=='ACTIVE':
        src=_held_feeding_source(actor,event,experience_ref)
        if src is None or src['feeding'].get('recipient')!=recipient or src['feeding'].get('site')!=site:return None
        return {'source_kind':'OWN_SELECTED_RELOCATED_HELD_FEED','clock':src['feeding']['clock'],
                'recipient':recipient,'site':site,'receipt':src}
    if previous!='DORMANT':return None
    paths=[p for p in actor.get('evidence_paths',[]) if p.get('event')==event and p.get('experience_ref')==experience_ref]
    eps=[e for e in actor.get('lived_genesis_episodes',[]) if e.get('event_ref')==event and e.get('experience_ref')==experience_ref]
    if len(paths)!=1 or len(eps)!=1:return None
    path=paths[0];ep=eps[0];aid=actor['id'];ids=ep.get('selected_project_refs',[])
    if (ep.get('actor')!=aid or ep.get('location')!=site or ep.get('selected_addressed_party_ref')!=recipient
            or ep.get('id')!=stable_id('personally_lived_genesis_episode',{'actor':aid,'event':event,'experience':experience_ref})
            or type(ep.get('clock')) is not int or ep.get('actor_felt_attempt')!='FEED'
            or ep.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            or ep.get('unfinished_own_activity') is not True or len(ids)!=1
            or path.get('own_action')!='FEED' or path.get('purpose_status')!='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
            or path.get('selected_project_refs')!=ids or not path.get('practical_option_ref')
            or path['practical_option_ref']!=ep.get('selected_practical_option_ref')
            or 'attempt_not_completed' not in path.get('received_cue_tags',[])
            or any(r.get('event_ref')==event for r in actor.get('performed_feeding_events',[]))):return None
    projects=[p for p in actor.get('projects',[]) if p.get('id')==ids[0]]
    if len(projects)!=1:return None
    p=projects[0]
    lived=[a for a in p.get('lived_attempt_history',[]) if a.get('event')==event and a.get('project')==ids[0]
           and a.get('attempted_operation')=='FEED' and a.get('felt')=='SOMATIC_ATTEMPT_ONLY']
    settled=[a for a in p.get('operational_history',[]) if a.get('event')==event and a.get('project')==ids[0]
             and a.get('operation')=='FEED' and a.get('performed_status')=='BLOCKED'
             and a.get('selected_at_actor_attempt') is True and a.get('intent_attribution')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
             and a.get('object_transformation',{}).get('participant_settlement',{}).get('recipient')==recipient]
    if len(lived)!=1 or len(settled)!=1:return None
    received=sorted(set(path.get('received_cue_refs',[])) & set(ep.get('received_sign_refs',[])) & set(lived[0].get('accessible_cue_refs',[])))
    if not received:return None
    return {'source_kind':'OWN_UNFINISHED_RELOCATED_FEED','clock':ep['clock'],'site':site,'recipient':recipient,
            'episode_ref':ep['id'],'episode_digest':digest(ep),'path_digest':digest(path),
            'lived_attempt_digest':digest(lived[0]),'settlement_digest':digest(settled[0]),
            'received_sign_refs':received,'not_a_known_objective_cause':True}


def _prior_feeding_form_basis(actor, motif, target, before_event):
    """Earlier personal attempt and acquired form, not inferred need or ability.
    A blocked attempt can occasion a concern; it does not demonstrate mastery.
    """
    from .historical_formation import historical_form_standing
    if type(target) is not str:return None
    f=actor.get('forms',{}).get(target,{})
    if (target in motif['source_forms'] or f.get('actor')!=actor.get('id')
            or f.get('kind') not in ('PRACTICE','RELATIONAL_INVESTMENT')
            or 'FEED' not in f.get('enables',[]) or not historical_form_standing(actor,f)):
        return None
    paths=actor.get('evidence_paths',[])
    later=[i for i,p in enumerate(paths) if p.get('event')==before_event]
    prior=[(i,p) for i,p in enumerate(paths) if p.get('event') in f.get('origin',[])
           and p.get('experience_ref')==f.get('evidence',{}).get('experience_ref')
           and p.get('own_action')=='FEED' and p.get('purpose_status')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
           and 'attempt_not_completed' in p.get('received_cue_tags',[])]
    if len(later)!=1 or len(prior)!=1 or prior[0][0]>=later[0]:return None
    # Only bind constitution fields, not later legitimate changes of strength.
    form_basis=_care_target_constitution_basis(actor,f,before_event)
    if form_basis is None:return None
    return {'form_ref':target,'form_digest':digest(form_basis),'attempt_event':prior[0][1]['event'],
            'attempt_path_digest':digest(prior[0][1])}


def _held_feeding_source(actor,event,ex):
    """Actor-local actual selection and material uptake, not transferable title."""
    paths=[p for p in actor.get('evidence_paths',[]) if p.get('event')==event]
    if len(paths)!=1 or paths[0].get('experience_ref')!=ex:return None
    path=paths[0]
    rows=[r for r in actor.get('performed_feeding_events',[])
          if r.get('event_ref')==event and r.get('giver')==actor['id']
          and r.get('material_food_source')=='GIVER_HELD_FOOD'
          and r.get('original_action_was_actor_selected') is True
          and r.get('actual_action_selection_source')=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
          and r.get('own_somatic_enactment_qualified') is True
          and type(r.get('applied_nutrition_change')) in (int,float)
          and r['applied_nutrition_change']>0
          and path.get('own_action')=='FEED'
          and path.get('purpose_status')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
          and r.get('received_action_sign_ref') in path.get('received_cue_refs',[])]
    if len(rows)!=1 or type(rows[0].get('clock')) is not int:return None
    return {'feeding':copy(rows[0]),'path_digest':digest(path)}


def _cross_context_feed_basis(actor,raw,effective,event,ex,last,prior_digest,target):
    """One bounded re-situation of the same motif: distinct recipient/site,
    local acquired form and two actual held-food acts. No old authority or
    entitlement is imported. Keep the original historical ancestor intact.
    """
    from .historical_formation import historical_form_standing
    if (effective['status']!='ACTIVE' or effective['locations']!=raw['locations']
            or effective['effects'][0].get('mediated_action')!='FEED'
            or target in effective['source_forms']):return None
    now=_held_feeding_source(actor,event,ex)
    if now is None:return None
    later=now['feeding'];site=later['site'];recipient=later['recipient']
    if site in raw['locations'] or recipient in (actor['id'],raw.get('witnessed_source_actor_ref')):return None
    paths=actor.get('evidence_paths',[])
    old_paths=[p for p in paths if p.get('event')==last]
    if len(old_paths)!=1:return None
    old=_care_lifecycle_source(actor,raw,last,old_paths[0].get('experience_ref'),'ACTIVE')
    if old is None:return None
    earlier=[r for r in actor.get('performed_feeding_events',[]) if r.get('id')==old['source_ref']]
    if len(earlier)!=1 or earlier[0].get('recipient')==recipient:return None
    f=actor.get('forms',{}).get(target,{})
    ok,scope=_care_scope_at_event(actor,f,event)
    if (not ok or f.get('actor')!=actor['id'] or f.get('kind') not in ('PRACTICE','RELATIONAL_INVESTMENT')
            or f.get('enables')!=['FEED'] or scope!={'locations':[site],'counterpart':recipient}
            or not historical_form_standing(actor,f) or len(f.get('origin',[]))!=1):return None
    first=_held_feeding_source(actor,f['origin'][0],f.get('evidence',{}).get('experience_ref'))
    if first is None:return None
    a=first['feeding']
    if (a['site']!=site or a['recipient']!=recipient
            or not earlier[0]['clock']<a['clock']<later['clock']):return None
    new_effect={**copy(effective['effects'][0]),'target':target}
    new_forms=[new_effect['source'],target]
    try:validate_motif({**effective,'source_forms':new_forms,'effects':[new_effect],
                        'locations':[site],'witnessed_source_actor_ref':None},actor['forms'])
    except InvalidRelationalMotif:return None
    form_basis=_care_target_constitution_basis(actor,f,event)
    if form_basis is None:return None
    return {'source':{'source_kind':'TWO_OWN_SELECTED_LOCAL_HELD_FEEDS','clock':later['clock'],
                       'earlier_home_source':old,'first_local_source':first,'later_local_source':now},
            'prior_event':last,'prior_digest':prior_digest,'previous_effect':copy(effective['effects'][0]),
            'new_effect':new_effect,'new_source_forms':new_forms,'new_locations':[site],
            'new_witnessed_source_actor_ref':None,'target_formation_basis':{'form_ref':target,'form_digest':digest(form_basis)},
            'not_transfer_of_authority_rights_or_recipient_consent':True}


def _refunction_offer_basis(actor, raw, effective, event, ex, last, prior_digest, target):
    """Two historically distinct occasions; optional change of operative object.
    Reuse the existing mediated-action consumer, never a permission or project grant.
    """
    original=raw['effects'][0]; current=effective['effects'][0]
    if effective['status']!='ACTIVE' or effective['locations']!=raw['locations']:return None
    if current!=original and target!=original['target']:
        return _cross_context_feed_basis(actor,raw,effective,event,ex,last,prior_digest,target)
    if current==original:
        source=_care_lifecycle_source(actor,raw,event,ex,'ACTIVE')
        form_basis=_prior_feeding_form_basis(actor,raw,target,event)
        if source is None or form_basis is None:return None
        nxt={**copy(original),'target':target,'mediated_action':'FEED'}
    else:
        if target!=original['target'] or current['mediated_action']!='FEED':return None
        source=_care_lifecycle_source(actor,raw,event,ex,'DORMANT')
        if source is None:return None
        form_basis=None; nxt=copy(original)
    new_forms=[nxt['source'],nxt['target']]
    try:validate_motif({**effective,'source_forms':new_forms,'effects':[nxt]},actor['forms'])
    except InvalidRelationalMotif:return None
    return {'source':source,'prior_event':last,'prior_digest':prior_digest,
            'previous_effect':copy(current),'new_effect':nxt,'new_source_forms':new_forms,
            'target_formation_basis':form_basis}


def _care_authority_lifecycle_projection(actor,motif):
    """Replay one existing motif history. Source loss withholds the whole
    dependent projection, never silently rewinds to an earlier meaning.
    Raw initial constitution and revisions remain separately inspectable.
    """
    origin=motif.get('origin',[]); paths=actor.get('evidence_paths',[])
    if len(origin)!=1:return None
    ranks={}
    for i,p in enumerate(paths):ranks.setdefault(p.get('event'),[]).append(i)
    if len(ranks.get(origin[0],[]))!=1:return None
    effective=copy(motif); effective['status']='ACTIVE'
    last=origin[0]; prior_digest=digest(motif['care_authority_mediation_basis'])
    history=motif.get('motif_history',[])
    if type(history) is not list:return None
    for r in history:
        if type(r) is not dict:return None
        ev=r.get('event'); ex=r.get('experience_ref')
        if len(ranks.get(ev,[]))!=1 or ranks[ev][0]<=ranks[last][0]:return None
        if 'care_authority_refunction_basis' in r:
            b=r['care_authority_refunction_basis']
            if type(b) is not dict:return None
            n=b.get('new_effect')
            if type(n) is not dict:return None
            expected=_refunction_offer_basis(actor,motif,effective,ev,ex,last,prior_digest,n.get('target'))
            if expected is None or b!=expected:return None
            h=r.get('interpretive_hypothesis_not_causal_truth')
            if type(h) is not str or not 1<=len(h.strip())<=512:return None
            effective['effects']=[copy(n)];effective['source_forms']=copy(b['new_source_forms'])
            effective['interpretive_hypothesis']=h
            if 'new_locations' in b:
                effective['locations']=copy(b['new_locations'])
                effective['witnessed_source_actor_ref']=b['new_witnessed_source_actor_ref']
        else:
            b=r.get('care_authority_lifecycle_basis');previous=effective['status']
            if type(b) is not dict:return None
            source=(_care_lifecycle_source(actor,motif,ev,ex,previous) if effective['locations']==motif['locations']
                    else _relocated_care_lifecycle_source(actor,effective,ev,ex,previous))
            target='DORMANT' if previous=='ACTIVE' else 'ACTIVE'
            expected={'source':source,'prior_event':last,'prior_digest':prior_digest,
                      'previous_status':previous,'new_status':target}
            if (source is None or b!=expected or r.get('previous')!={k:copy(effective.get(k))
                        for k in ('cue_terms','locations','effects','status','witnessed_source_actor_ref')}
                    or r.get('new_status')!=target):return None
            effective['status']=target
        last=ev;prior_digest=digest(r)
    return effective if motif.get('status')==effective['status'] else None


def _care_authority_lifecycle_standing(actor,motif):
    return _care_authority_lifecycle_projection(actor,motif) is not None


def possible_care_authority_lifecycle_reorganizations(actor,experience,event_ref):
    """Source-issued optional semantic occasion, not a prescribed response."""
    if experience.get('actor')!=actor.get('id'):return []
    out=[]
    for m in qualified_relational_motifs(actor):
        if 'care_authority_mediation_basis' not in m:continue
        history=m.get('motif_history',[]); previous=m['status']; last=history[-1]['event'] if history else m['origin'][0]
        paths=actor.get('evidence_paths',[])
        earlier=[i for i,p in enumerate(paths) if p.get('event')==last]
        current=[i for i,p in enumerate(paths) if p.get('event')==event_ref]
        if len(earlier)!=1 or len(current)!=1 or earlier[0]>=current[0]:continue
        raw=next(r for r in actor['relational_motifs'] if r['id']==m['id'])
        prior_digest=digest(history[-1] if history else raw['care_authority_mediation_basis'])
        if m['locations']!=raw['locations']:
            if experience.get('location') not in m['locations']:continue
            source=_relocated_care_lifecycle_source(actor,m,event_ref,experience.get('ref'),previous)
            if source is not None and source['clock']==experience.get('clock'):
                target='DORMANT' if previous=='ACTIVE' else 'ACTIVE'
                b={'source':source,'prior_event':last,'prior_digest':prior_digest,'previous_status':previous,'new_status':target}
                out.append({'kind':'REORGANIZE_RELATIONAL_MOTIF','motif_id':m['id'],'status':target,
                            'care_authority_lifecycle_basis':b,'semantic_hypothesis_required_or_abstain':True})
            continue
        if experience.get('location') not in m['locations']:
            for target in sorted(actor.get('forms',{})):
                b=_cross_context_feed_basis(actor,raw,m,event_ref,experience.get('ref'),last,prior_digest,target)
                if (b is not None and b['source']['clock']==experience.get('clock')
                        and b['new_locations']==[experience.get('location')]):
                    out.append({'kind':'REORGANIZE_RELATIONAL_MOTIF','motif_id':m['id'],
                                'care_authority_refunction_basis':b,'semantic_hypothesis_required_or_abstain':True})
            continue
        source=_care_lifecycle_source(actor,raw,event_ref,experience.get('ref'),previous)
        if source is not None and source['clock']==experience.get('clock'):
            target='DORMANT' if previous=='ACTIVE' else 'ACTIVE'
            b={'source':source,'prior_event':last,'prior_digest':prior_digest,
               'previous_status':previous,'new_status':target}
            out.append({'kind':'REORGANIZE_RELATIONAL_MOTIF','motif_id':m['id'],'status':target,
                        'care_authority_lifecycle_basis':b,'semantic_hypothesis_required_or_abstain':True})
        # Qualified existing target options, not a new model call or new action.
        targets=sorted(actor.get('forms',{})) if m['effects']==raw['effects'] else [raw['effects'][0]['target']]
        for target in targets:
            b=_refunction_offer_basis(actor,raw,m,event_ref,experience.get('ref'),last,prior_digest,target)
            if b is None or b['source']['clock']!=experience.get('clock'):continue
            out.append({'kind':'REORGANIZE_RELATIONAL_MOTIF','motif_id':m['id'],
                        'care_authority_refunction_basis':b,'semantic_hypothesis_required_or_abstain':True})
    return out[:12]


def admit_care_authority_lifecycle(actor,experience,event_ref,candidate,found):
    if 'care_authority_refunction_basis' in candidate:
        keys={'kind','motif_id','care_authority_refunction_basis','interpretive_hypothesis'}
        h=candidate.get('interpretive_hypothesis')
        if set(candidate)!=keys or type(h) is not str or not 1<=len(h.strip())<=512:
            raise InvalidRelationalMotif('CARE_AUTHORITY_REFUNCTION_UNQUALIFIED_FIELDS')
        rows=[r for r in possible_care_authority_lifecycle_reorganizations(actor,experience,event_ref)
              if all(r.get(k)==candidate[k] for k in keys-{'interpretive_hypothesis'})]
        if len(rows)!=1:raise InvalidRelationalMotif('CARE_AUTHORITY_REFUNCTION_UNQUALIFIED_HISTORY')
        found.setdefault('motif_history',[]).append({'event':event_ref,'experience_ref':experience['ref'],
            'care_authority_refunction_basis':copy(rows[0]['care_authority_refunction_basis']),
            'interpretive_hypothesis_not_causal_truth':h.strip(),'grade':GRADE})
        return
    if set(candidate)!={'kind','motif_id','status','care_authority_lifecycle_basis','interpretive_hypothesis'}:
        raise InvalidRelationalMotif('CARE_AUTHORITY_LIFECYCLE_UNQUALIFIED_FIELDS')
    h=candidate['interpretive_hypothesis']
    if type(h) is not str or not 1<=len(h.strip())<=512:
        raise InvalidRelationalMotif('CARE_AUTHORITY_LIFECYCLE_HYPOTHESIS_REQUIRED')
    rows=[r for r in possible_care_authority_lifecycle_reorganizations(actor,experience,event_ref)
          if all(r[k]==candidate[k] for k in ('kind','motif_id','status','care_authority_lifecycle_basis'))]
    if len(rows)!=1:raise InvalidRelationalMotif('CARE_AUTHORITY_LIFECYCLE_UNQUALIFIED_HISTORY')
    effective=_care_authority_lifecycle_projection(actor,found)
    if effective is None:raise InvalidRelationalMotif('CARE_AUTHORITY_LIFECYCLE_UNQUALIFIED_PREDECESSOR')
    found.setdefault('motif_history',[]).append({'event':event_ref,'experience_ref':experience['ref'],
        'previous':{key:copy(effective.get(key)) for key in ('cue_terms','locations','effects','status','witnessed_source_actor_ref')},
        'new_status':candidate['status'],'care_authority_lifecycle_basis':copy(rows[0]['care_authority_lifecycle_basis']),
        'interpretive_hypothesis_not_causal_truth':h.strip(),'grade':GRADE})
    found['status']=candidate['status']
# A-G20: historically acquired affective configurations, using the existing
# motif owner and the same relation-mediated current. Original and revised
# operation stay distinguishable; private choice is not objective permission.
def _motif_source(owner,f):
    from .historical_formation import historical_form_standing
    from .types import digest
    if not f.get('origin') or not historical_form_standing(owner,f):return None
    b=f.get('lived_affect') or f.get('historical_formation')
    if not b:return None
    return {'form_ref':f['id'],'origin':copy(f['origin']),'source_digest':digest(b)}


def cross_practice_motif_witness(owner,p,e,source_ref,target_ref,action,sign):
    """A previously scoped valuation may mediate a DIFFERENT actually lived course.

    This is the same receiving contract as later motif exercise, at the origin
    occasion. No cross-practice relation follows merely from co-recruitment.
    The prior valuation's own practice remains independently situated.
    """
    forms=owner.get('forms',{});src=forms.get(source_ref,{})
    basis=(src.get('lived_affect') or {}).get('basis',{})
    scope=basis.get('particular_practice_scope')
    if not isinstance(scope,dict) or basis.get('mediated_practice_scope') is not None:return None
    source_practice=scope.get('practice_form_ref');clock=e.get('clock')
    recruited=p.get('pre_event_affective_recruitment_analytic_only',[])
    if (type(clock) is not int or type(basis.get('clock')) is not int
            or basis['clock']>=clock or src.get('actor')!=owner['id']
            or scope.get('location')!=e.get('location') or source_practice==target_ref
            or not all(isinstance(x,str) and x for x in (source_practice,source_ref,target_ref))
            or not {source_ref,source_practice,target_ref}<=set(recruited)
            or scope.get('operation') not in forms.get(source_practice,{}).get('enables',[])):return None
    # No new synthetic origin or persisted motif is constructed here:
    # this argument supplies only the exact before-clock to the shared reader.
    receiving=_mediated_practice_course(owner,p,e,
        {'affective_motif_origin':{'basis':{'clock':clock}}},
        {'source':source_ref,'target':target_ref,'mediated_action':action})
    if (receiving is None or receiving['current_mediated_practice']['own_sign_ref']!=sign
            or receiving['scope']['project_ref']==scope.get('project_ref')):return None
    return {'prior_scope':copy(scope),'source_valuation_ref':source_ref,
            'receiving_course':receiving,'not_scope_transfer_or_exclusive_cause':True}


def _affective_motif_basis(owner,event,experience,source_refs,action,sign):
    from .expectation_afterlife import _lived_receipt,_lived_owner
    from .types import digest
    a=_lived_owner(owner);receipt=_lived_receipt(a,event,experience)
    if not receipt or len(source_refs)!=2 or len(set(source_refs))!=2:return None
    p,e=receipt
    if not set(source_refs)<=set(p.get('pre_event_affective_recruitment_analytic_only',[])):return None
    forms=a['forms'];s,t=[forms.get(x,{}) for x in source_refs]
    if not s.get('lived_affect') or action not in t.get('enables',[]):return None
    from .particular_practice_affect import motif_target_allowed
    cross=None
    if not motif_target_allowed(s,source_refs[1]):
        cross=cross_practice_motif_witness(a,p,e,source_refs[0],source_refs[1],action,sign)
        if cross is None:return None
    if s['lived_affect']['basis']['clock']>=e['clock'] or any(event in f.get('origin',[]) for f in (s,t)):return None
    sources=[_motif_source(a,f) for f in (s,t)]
    if not all(sources):return None
    # Actual local receipt, not a bare co-presence or a model's remembered
    # assertion. Origin from earlier distinct acquired configurations.
    if sign not in p.get('received_cue_refs',[]) or sign not in e.get('received_sign_refs',[]):return None
    rows=[q for q in p.get('lived_affect_signs_analytic_only',[]) if q['ref']==sign and q.get('kind') not in ('coactor_present','material_object_present','public_notice_visible','visitor_vocal_partner')]
    if len(rows)!=1:return None
    return {'actor':a['id'],'event_ref':event,'experience_ref':experience,'clock':e['clock'],'location':e['location'],
            'path_digest':digest(p),'episode_digest':digest(e),'received_sign_ref':sign,
            'source_forms':source_refs,'source_witnesses':sources,'mediated_action':action,
            **({'cross_practice_origin_witness':cross} if cross is not None else {}),
            'not_conscious_reason_or_permission':True}


def _nondeclarative_motif_basis(owner,rec,action):
    from .expectation_afterlife import _lived_owner,_nondeclarative_record
    from .types import digest
    a=_lived_owner(owner)
    if not rec or _nondeclarative_record(a,rec.get('id'))!=rec:return None
    rows=[q['source'] for q in rec.get('representation_sources',[])]
    companion=rec.get('mature_memory_companion')
    if companion:
        if len(rows)!=1 or rows[0]['source_kind']!='TYPED_AFFECT':return None
        refs=[rows[0]['form_ref'],companion['form_ref']]
    else:
        if len(rows)!=2 or {q['source_kind'] for q in rows}!={'TYPED_AFFECT','ACQUIRED_FORM'}:return None
        s=next(q for q in rows if q['source_kind']=='TYPED_AFFECT');t=next(q for q in rows if q['source_kind']=='ACQUIRED_FORM');refs=[s['form_ref'],t['form_ref']]
    forms=a['forms']
    if action not in forms[refs[1]].get('enables',[]):return None
    from .particular_practice_affect import motif_target_allowed
    if not motif_target_allowed(forms[refs[0]],refs[1]):return None
    witnesses=[_motif_source(a,forms[f]) for f in refs]
    if not all(witnesses):return None
    return {'actor':a['id'],'event_ref':rec['event_ref'],'experience_ref':rec['experience_ref'],'clock':rec['clock'],'location':rec['location'],
            'source_kind':'NONDECLARATIVE_REPRESENTATION','representation_ref':rec['id'],'representation_digest':digest(rec),
            'source_forms':refs,'source_witnesses':witnesses,'mediated_action':action,'not_conscious_reason_or_permission':True}


def affective_motif_origin_standing(owner,motif):
    from .expectation_afterlife import _lived_owner
    from .types import digest
    a=_lived_owner(owner);orig=motif.get('affective_motif_origin')
    if not isinstance(orig,dict):return False
    b=orig.get('basis',{});base=orig.get('base',{})
    if (not isinstance(base,dict) or motif.get('source_forms')!=b.get('source_forms')
            or motif.get('origin')!=[b.get('event_ref')] or motif.get('experience_ref')!=b.get('experience_ref')
            or orig.get('id')!=stable_id('affective_motif_origin',{'basis':b,'base':base})
            or orig.get('motif_ref')!=motif.get('id')
            or b.get('actor')!=a['id']):return False
    if b.get('source_kind')=='NONDECLARATIVE_REPRESENTATION':
        from .expectation_afterlife import _nondeclarative_record
        if _nondeclarative_motif_basis(a,_nondeclarative_record(a,b.get('representation_ref')),b.get('mediated_action'))!=b:return False
    elif _affective_motif_basis(a,b.get('event_ref'),b.get('experience_ref'),b.get('source_forms',[]),b.get('mediated_action'),b.get('received_sign_ref'))!=b:return False
    if (base.get('locations')!=[b['location']] or base.get('cue_terms')!=[] or base.get('status')!='ACTIVE'
            or base.get('witnessed_source_actor_ref') is not None):return False
    effects=base.get('effects',[])
    return len(effects)==1 and _affective_effect_matches(effects[0],b)


def _affective_effect_matches(effect,b):
    return (set(effect)=={'kind','source','target','relation','mediated_action','polarity'}
            and effect['kind']=='RELATION_MEDIATION' and [effect['source'],effect['target']]==b['source_forms']
            and effect['relation'] in RELATIONS and effect['mediated_action']==b['mediated_action']
            and effect['polarity'] in POLARITIES)


def private_motif_memory_witness(owner,memory,motif_ref):
    """Historical memory of an actual selected private formation, not perception.

    The exact private representation and both earlier origins stand through
    the incumbent motif reader. No invented sensory cue or new autobiography.
    """
    from .expectation_afterlife import _lived_owner,_nondeclarative_record
    from .types import digest
    a=_lived_owner(owner);ms=[m for m in a.get('relational_motifs',[]) if m.get('id')==motif_ref]
    if len(ms)!=1:return None
    m=ms[0];o=m.get('affective_motif_origin',{});b=o.get('basis',{})
    if (b.get('source_kind')!='NONDECLARATIVE_REPRESENTATION' or memory.get('origin')!=m.get('origin')
            or memory.get('experience')!=m.get('experience_ref') or not affective_motif_origin_standing(a,m)):return None
    rec=_nondeclarative_record(a,b['representation_ref'])
    if not rec or rec['clock']!=b['clock']:return None
    return {'actor':a['id'],'motif_ref':m['id'],'origin_digest':digest(o),'event_ref':b['event_ref'],
            'experience_ref':b['experience_ref'],'clock':b['clock'],'representation_ref':rec['id'],
            'representation_digest':digest(rec),'not_world_perception_or_infant_autobiography':True}


def private_motif_memory_terms(owner,witness):
    from .expectation_afterlife import _lived_owner,_nondeclarative_record
    a=_lived_owner(owner);r=_nondeclarative_record(a,witness.get('representation_ref'))
    if not r:return set()
    out=set()
    for q in r['representation_sources']:out.update(str(t).lower() for t in q['source']['analyst_source_terms_not_actor_words'] if t)
    c=r.get('mature_memory_companion')
    if c:out.update(str(t).lower() for t in a['forms'].get(c['form_ref'],{}).get('cues',[]) if t)
    return out


def affective_motif_object(owner,memory,motif_ref):
    from .expectation_afterlife import _lived_owner
    from .types import digest
    a=_lived_owner(owner);rows=[m for m in a.get('relational_motifs',[]) if m.get('id')==motif_ref]
    if len(rows)!=1:return None
    m=rows[0];o=m.get('affective_motif_origin')
    if not o or not affective_motif_origin_standing(a,m) or memory.get('origin')!=m['origin'] or memory.get('experience')!=m['experience_ref']:return None
    return {'motif_ref':motif_ref,'source_forms':copy(m['source_forms']),'origin_digest':digest(o),'not_current_activation_or_world_fact':True}


def _affective_motif_revision_basis(owner,motif,rec,previous_ref,previous):
    from .expectation_afterlife import _lived_owner,_comparison_record
    from .types import digest
    a=_lived_owner(owner)
    if not rec or _comparison_record(a,rec.get('id'))!=rec:return None
    opts=[x['option'] for x in rec['comparison_sources']]
    objects=[q['affective_motif_object'] for q in opts if 'affective_motif_object' in q]
    refs=[o.get('motif_ref') for o in objects]
    # A performed comparison may concern two separately constituted motifs.
    # Each revision retains its own source, identity and previous-effect chain.
    if not 1<=len(refs)<=2 or len(set(refs))!=len(refs) or motif['id'] not in refs:return None
    o=motif['affective_motif_origin'];b=o['basis']
    if rec['clock']<=b['clock'] or rec['location']!=b['location']:return None
    return {'actor':a['id'],'motif_ref':motif['id'],'origin_digest':digest(o),
            'comparison_ref':rec['id'],'comparison_digest':digest(rec),'event_ref':rec['event_ref'],
            'experience_ref':rec['experience_ref'],'clock':rec['clock'],'location':rec['location'],
            'previous_revision_ref':previous_ref,'previous_effect':copy(previous),
            'not_self_known_motive_or_permission':True}


def project_affective_motif(owner,motif):
    """Read a valid historical prefix; preserve old motif and unrelated forms."""
    if 'care_authority_mediation_basis' in motif:
        if 'affective_motif_origin' in motif:return None
        return next((m for m in qualified_relational_motifs(owner) if m['id']==motif['id']),None)
    if 'affective_motif_origin' not in motif:return copy(motif)
    from .expectation_afterlife import _comparison_record
    if not affective_motif_origin_standing(owner,motif):return None
    origin=motif['affective_motif_origin'];base=origin['base'];effect=copy(base['effects'][0]);prior=None;clock=origin['basis']['clock'];accepted=[]
    for h in motif.get('motif_history',[]):
        rev=h.get('affective_motif_revision',{});b=rev.get('basis',{});new=rev.get('new_effect',{})
        rec=_comparison_record(owner,b.get('comparison_ref'))
        if (not rec or rec['clock']<=clock or h.get('event')!=rec['event_ref'] or h.get('experience_ref')!=rec['experience_ref']
            or b!=_affective_motif_revision_basis(owner,motif,rec,prior,effect)
            or not _affective_effect_matches(new,origin['basis']) or new==effect
            or rev.get('id')!=stable_id('affective_motif_revision',{'basis':b,'new_effect':new})):break
        effect=copy(new);prior=rev['id'];clock=rec['clock'];accepted.append(copy(h))
    row=copy(motif);row.update(copy(base));row['effects']=[effect];row['motif_history']=accepted
    return row


def affective_motif_at_exercise(owner,motif,clock):
    """Read the exact accepted prefix BEFORE a later lived activity.

    Later comparison cannot rewrite its operative history. A broken earlier
    revision must not silently substitute the base or a shorter prefix.
    """
    if type(clock) is not int or 'affective_motif_origin' not in motif:return None
    origin=motif['affective_motif_origin']
    if type(origin.get('basis',{}).get('clock')) is not int or origin['basis']['clock']>=clock:return None
    prefix=[]
    for h in motif.get('motif_history',[]):
        t=h.get('affective_motif_revision',{}).get('basis',{}).get('clock')
        if type(t) is not int:return None
        if t>=clock:break
        prefix.append(h)
    bounded={**motif,'motif_history':copy(prefix)}
    projected=project_affective_motif(owner,bounded)
    if not projected or projected.get('motif_history')!=prefix:return None
    return projected


def _own_project_practice_receipt(owner,p,e,project,operation,target_form):
    """Exact own unaddressed practical election and independently settled exercise.

    Shared receiving contract, not a new definition of activity or a means grant.
    Refuse material/party-bound variants rather than generalize their scope.
    """
    from .historical_symbolic_means import performed_episode
    aid=owner['id'];pid=project['id'];ev=e.get('event_ref');ex=e.get('experience_ref')
    clock=e.get('clock');site=e.get('location');option=e.get('selected_practical_option_ref')
    if (type(clock) is not int or type(site) is not str or not site
            or type(operation) is not str or operation=='WAIT'
            or e.get('actor')!=aid
            or e.get('actor_felt_attempt')!=operation or e.get('selected_project_refs')!=[pid]
            or e.get('selected_addressed_party_ref') is not None or e.get('selected_possible_end_trial_ref')
            or e.get('selected_material_object_ref') is not None
            or e.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            or p.get('event')!=ev or p.get('experience_ref')!=ex
            or p.get('purpose_status')!='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
            or p.get('selected_project_refs')!=[pid] or p.get('own_action')!=operation
            or p.get('practical_option_ref')!=option or p.get('provisional_end_trial_ref_analytic_only')
            or option!=stable_id('practical_option',{'actor':aid,'clock':clock-1,'action':operation,
                'project_ref':pid,'expected_difference':p.get('anticipated_difference_analytic_only'),
                'addressed_party_ref':None})
            or target_form not in p.get('pre_event_affective_recruitment_analytic_only',[])
            or not performed_episode(owner,e)):return None
    hs=[h for h in project.get('operational_history',[]) if h.get('event')==ev]
    if len(hs)!=1:return None
    h=hs[0]
    if (h.get('project')!=pid or h.get('operation')!=operation or h.get('performed_status')!='PERFORMED'
            or h.get('selected_at_actor_attempt') is not True
            or h.get('intent_attribution')!='ACTOR_POLICY_SELECTED_PROJECT_COURSE'):return None
    signs=[s['cue_ref'] for s in e.get('personally_perceived_sign_sources',[])
           if s.get('source_actor')==aid and s.get('kind')=='performed_'+operation.lower()
           and s.get('cue_ref') in p.get('received_cue_refs',[]) and s.get('cue_ref') in e.get('received_sign_refs',[])]
    if len(signs)!=1:return None
    return {'event_ref':ev,'experience_ref':ex,'episode_ref':e['id'],'episode_digest':digest(e),
            'operational_digest':digest(h),'clock':clock,'location':site,'own_sign_ref':signs[0],
            'option_ref':option}


def _matched_formed_practice(sources,receipt):
    """Join incumbent formed-course rows; mere co-recruitment is not use."""
    rows=[r for r in sources
          if r.get('episode_ref')==receipt['episode_ref']
          and r.get('event_ref')==receipt['event_ref']
          and r.get('experience_ref')==receipt['experience_ref']
          and r.get('episode_digest')==receipt['episode_digest']
          and r.get('operational_receipt_digest')==receipt['operational_digest']
          and receipt['own_sign_ref'] in r.get('received_sign_refs',[])]
    return rows[0] if len(rows)==1 else None


def scoped_practice_revaluation_source(owner,p,e,parent,sign):
    """A new valuation of an already constituted practice through actual use.

    Preserve its typed scope and prior affect; a received generic sign or
    co-recruitment alone cannot mint an acquired relation to this practice.
    """
    from .historical_formation import exercised_formation_source_rows
    f=owner.get('forms',{}).get(parent,{})
    old=(f.get('lived_affect') or {}).get('basis',{})
    keys=[k for k in ('mediated_practice_scope','particular_practice_scope') if k in old]
    if len(keys)!=1:return None
    key=keys[0];scope=old[key]
    if not isinstance(scope,dict):return None
    target=scope.get('target_form_ref' if key=='mediated_practice_scope' else 'practice_form_ref')
    pid=scope.get('project_ref');op=scope.get('operation');site=scope.get('location')
    clock=e.get('clock');aid=owner['id']
    if (not all(isinstance(x,str) and x for x in (target,pid,op,site,sign))
            or f.get('actor')!=aid or type(clock) is not int
            or type(old.get('clock')) is not int or old['clock']>=clock
            or e.get('location')!=site or parent not in p.get('pre_event_affective_recruitment_analytic_only',[])
            or e.get('selected_material_object_ref') is not None
            or e.get('selected_addressed_party_ref') is not None):return None
    forms=owner.get('forms',{});practice=forms.get(target,{})
    projects=[q for q in owner.get('projects',[]) if q.get('id')==pid]
    if (len(projects)!=1 or practice.get('actor')!=aid
            or not practice.get('historical_formation') or op not in practice.get('enables',[])):return None
    receipt=_own_project_practice_receipt(owner,p,e,projects[0],op,target)
    if not receipt or receipt['own_sign_ref']!=sign:return None
    formed=_matched_formed_practice(exercised_formation_source_rows(
        owner,practice,site,clock+1,[receipt['episode_ref']]),receipt)
    if (not formed or formed.get('project_ref')!=pid or formed.get('operation')!=op
            or formed.get('source_form_ref')!=target):return None
    return {'scope_kind':key,'scope':copy(scope),'parent_form_ref':parent,
            'parent_constitution_digest':digest(f['lived_affect']),
            'own_practice_receipt':receipt,'formed_course_receipt':formed,
            'not_automatic_revaluation_or_exclusive_cause':True}


def _mediated_practice_course(owner,p,e,motif,effect):
    """A particular historically mediated course may acquire a new valuation.

    The receiver was an independently exercised form/course before this motif.
    Keep the originating affect as ancestry, not as a portable authorization.
    """
    from .expectation_afterlife import _lived_receipt
    from .historical_formation import exercised_formation_source_rows
    op=e.get('actor_felt_attempt');refs=e.get('selected_project_refs')
    if (type(refs) is not list or len(refs)!=1 or effect.get('mediated_action')!=op
            or effect.get('source')==effect.get('target')):return None
    pid=refs[0];target=effect.get('target');source=effect.get('source')
    rows=[p for p in owner.get('projects',[]) if p.get('id')==pid]
    if len(rows)!=1:return None
    project=rows[0];f=owner.get('forms',{}).get(target,{})
    if (op not in f.get('enables',[]) or not f.get('origin')
            or f.get('actor')!=owner['id'] or not f.get('historical_formation')):return None
    parent=owner.get('forms',{}).get(source,{}).get('lived_affect',{}).get('basis',{})
    # Do not relabel the very same scoped undertaking as an independent one.
    for key in ('ensemble_affect_scope','mediated_practice_scope','particular_practice_scope'):
        if (parent.get(key) or {}).get('project_ref')==pid:return None
    current=_own_project_practice_receipt(owner,p,e,project,op,target)
    if not current:return None
    origin=motif['affective_motif_origin']['basis']['clock']
    current_formed=_matched_formed_practice(exercised_formation_source_rows(
        owner,f,current['location'],current['clock']+1,[current['episode_ref']]),current)
    if (not current_formed or current_formed.get('project_ref')!=pid
            or current_formed.get('operation')!=op):return None
    # One source read per historical cut, not a full retained-history scan
    # for every candidate episode. Only exact actual receipt matches survive.
    prior_sources=exercised_formation_source_rows(owner,f,current['location'],origin)
    prior_by_episode={}
    for row in prior_sources:
        if row.get('project_ref')==pid and row.get('operation')==op:
            prior_by_episode.setdefault(row['episode_ref'],[]).append(row)
    prior=[]
    for ep in owner.get('lived_genesis_episodes',[]):
        if (ep.get('id') not in prior_by_episode
                or type(ep.get('clock')) is not int or ep['clock']>=origin
                or ep.get('location')!=current['location'] or ep.get('selected_project_refs')!=[pid]
                or ep.get('actor_felt_attempt')!=op):continue
        rec=_lived_receipt(owner,ep.get('event_ref'),ep.get('experience_ref'))
        if not rec or rec[1]!=ep:continue
        old=_own_project_practice_receipt(owner,rec[0],ep,project,op,target)
        if old:
            formed=_matched_formed_practice(prior_by_episode[old['episode_ref']],old)
            if formed and formed.get('project_ref')==pid and formed.get('operation')==op:
                prior.append((old,formed))
    if not prior:return None
    latest=max(x[0]['clock'] for x in prior)
    old=[x for x in prior if x[0]['clock']==latest]
    if len(old)!=1:return None
    return {'scope':{'project_ref':pid,'operation':op,'location':current['location'],
                     'target_form_ref':target},'independent_earlier_practice':old[0][0],
            'current_mediated_practice':current,'formed_course_receipts':{
                'prior':old[0][1],'current':current_formed},
            'not_source_scope_transfer_or_exclusive_cause':True}


def exercised_lived_affect_motif_sources(owner,event,experience,*,motif_ref=None):
    """Actual independent practice under a historically acquired affective mediation.

    Read the existing pre-event coactivation receipt, actual own selection
    and personal receipt; preserve the historical effect as of the exercise.
    No proof that the relation caused the election, no new means/permission,
    and no equivalence to the project-affect exercise owner.
    """
    from .expectation_afterlife import _lived_owner,_lived_receipt
    from .historical_symbolic_means import performed_episode
    a=_lived_owner(owner);receipt=_lived_receipt(a,event,experience)
    if not receipt:return []
    p,e=receipt;aid=a['id'];clock=e['clock'];site=e['location'];op=e.get('actor_felt_attempt')
    projects=e.get('selected_project_refs')
    project_course=type(projects) is list and len(projects)==1
    if (type(op) is not str or op=='WAIT' or e.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            or e.get('selected_addressed_party_ref') is not None or e.get('selected_possible_end_trial_ref')
            or p.get('provisional_end_trial_ref_analytic_only')
            or p.get('practical_option_ref')!=e.get('selected_practical_option_ref')
            or not performed_episode(a,e)):return []
    if not project_course and (op!='REST' or projects!=[] or p.get('selected_project_refs')!=[]
            or p.get('purpose_status')!='ACTOR_POLICY_NO_ATTESTED_PROJECT_PURPOSE'
            or p.get('practical_option_ref')!=stable_id('practical_option',{'actor':aid,'clock':clock-1,'action':op,'project_ref':None})):return []
    parts=[q for q in a.get('participation_history',[]) if q.get('actor')==aid
           and q.get('event_ref')==event and q.get('experience_ref')==experience and q.get('own_attempted_operation')==op]
    if len(parts)!=1:return []
    part=parts[0]
    if (part.get('experienced_clock')!=clock or part.get('id')!=stable_id('participation',
            {'actor':aid,'event':event,'experience':experience,'operation':op})):return []
    signs=[q['cue_ref'] for q in e.get('personally_perceived_sign_sources',[]) if q.get('kind')=='performed_'+op.lower()
           and q.get('source_actor')==aid and q.get('cue_ref') in p.get('received_cue_refs',[])
           and q.get('cue_ref') in e.get('received_sign_refs',[]) and q.get('cue_ref') in part.get('received_cue_refs',[])]
    if len(signs)!=1:return []
    sign=signs[0];r=_coactivation_receipt(a,p)
    if not r or r.get('pre_clock')!=clock-1 or r.get('receipt_clock')!=clock or r.get('location')!=site or r.get('participated') is not True:return []
    out=[];forms=a['forms'];motifs=a.get('relational_motifs',[])
    for mid in sorted({q.get('motif_ref') for q in r.get('operative_mediations',[])
                       if q.get('mediated_action')==op and isinstance(q.get('motif_ref'),str)}):
        if motif_ref is not None and mid!=motif_ref:continue
        ms=[q for q in motifs if q.get('id')==mid]
        if len(ms)!=1:continue
        m=ms[0];proj=affective_motif_at_exercise(a,m,clock)
        if proj is None:continue
        o=m['affective_motif_origin'];b=o['basis'];refs=b['source_forms'];effect=proj['effects'][0]
        if (b.get('location')!=site or effect.get('mediated_action')!=op
                or not set(refs)<=set(r['direct_form_refs'])
                or any(ref not in forms or digest(forms[ref].get('origin'))!=r['form_origin_digests'].get(ref) for ref in refs)):continue
        exact={**{k:v for k,v in effect.items() if k!='kind'},'motif_ref':mid}
        if r.get('operative_mediations',[]).count(exact)!=1:continue
        practice=_mediated_practice_course(a,p,e,m,effect) if project_course else None
        if project_course and (practice is None or practice['current_mediated_practice']['own_sign_ref']!=sign):continue
        prefix=proj.get('motif_history',[]);last=(prefix or [{}])[-1].get('affective_motif_revision',{})
        row={'actor':aid,'event_ref':event,'experience_ref':experience,'clock':clock,'location':site,
             'operation':op,'own_sign_ref':sign,'option_ref':p['practical_option_ref'],
             'motif_ref':mid,'motif_origin_digest':digest(o),'revision_ref_at_exercise':last.get('id'),
             'revision_prefix_digest':digest(prefix),'effect_at_exercise':copy(effect),
             'source_forms':copy(refs),'source_witnesses':copy(b['source_witnesses']),
             **({'mediated_practice_course':practice} if practice is not None else {}),
             'coactivation_digest':digest(r),'participation_digest':digest(part),
             'episode_digest':digest(e),'not_exclusive_cause_or_new_means':True,'grade':GRADE}
        out.append({'id':stable_id('exercised_lived_affect_motif_source',row),**row})
        if motif_ref is None and len(out)>=4:break
    return out


def qualified_motifs(actor):
    # Preserve the two existing qualification contracts, never silently
    # substitute generic standing or valid-prefix for a care-bound chain.
    care={m['id']:m for m in qualified_relational_motifs(actor) if 'care_authority_mediation_basis' in m}
    out=[]
    for m in actor.get('relational_motifs',[]):
        if 'coenactment_association_origin' in m:q=project_coenactment_association(actor,m)
        elif 'care_authority_mediation_basis' in m:
            if 'affective_motif_origin' in m:continue
            q=care.get(m['id'])
        elif 'coactivation_origin' in m:q=project_coactivation_motif(actor,m)
        else:q=project_affective_motif(actor,m)
        if q is not None:out.append(q)
    return out


def possible_affective_motifs(actor,experience,event,selected,private_comparison):
    offers=[];active={f['id']:f for f in selected.get('recruited',[])}
    forms=actor['forms']
    if private_comparison and private_comparison.get('comparison_sources'):
        objs=[x['option']['affective_motif_object'] for x in private_comparison['comparison_sources'] if 'affective_motif_object' in x['option']]
        for obj in objs if 1<=len(objs)<=2 and len({x['motif_ref'] for x in objs})==len(objs) else ():
            m=next((x for x in actor.get('relational_motifs',[]) if x['id']==obj['motif_ref']),None)
            proj=project_affective_motif(actor,m) if m and m.get('affective_motif_origin') and 'care_authority_mediation_basis' not in m else None
            if proj and len(proj.get('motif_history',[]))==len(m.get('motif_history',[])):
                prev=(m.get('motif_history') or [{}])[-1].get('affective_motif_revision',{}).get('id')
                b=_affective_motif_revision_basis(actor,m,private_comparison,prev,proj['effects'][0])
                if b:offers.append({'kind':'REORGANIZE_RELATIONAL_MOTIF','basis':b,'basis_ref':stable_id('affective_motif_revision_basis',b)})
    if private_comparison and private_comparison.get('representation_sources'):
        refs=[q['source']['form_ref'] for q in private_comparison['representation_sources']]
        if private_comparison.get('mature_memory_companion'):refs.append(private_comparison['mature_memory_companion']['form_ref'])
        for ref in refs:
            f=forms.get(ref,{})
            for op in f.get('enables',[]):
                b=_nondeclarative_motif_basis(actor,private_comparison,op)
                if b:offers.append({'kind':'ACQUIRE_RELATIONAL_MOTIF','basis':b,'basis_ref':stable_id('affective_motif_basis',b)})
    # Existing actual forms, including zero-means affect, must be situated;
    # only target's already acquired action is available for transduction.
    for sid,s in active.items():
        if not s.get('lived_affect'):continue
        for tid,t in active.items():
            if sid==tid:continue
            for op in t.get('enables',[]):
                for cue in experience.get('perceived_cues',[]):
                    b=_affective_motif_basis(actor,event,experience['ref'],[sid,tid],op,cue['id'])
                    if b:
                        offers.append({'kind':'ACQUIRE_RELATIONAL_MOTIF','basis':b,'basis_ref':stable_id('affective_motif_basis',b)})
                        break
                if len(offers)>=12:return offers
    return offers


def admit_affective_motif(actor,motif,candidate,issued):
    q=[x for x in issued if x.get('kind')=='ACQUIRE_RELATIONAL_MOTIF' and x.get('basis_ref')==candidate.get('affective_motif_basis_ref')]
    if len(q)!=1:raise InvalidRelationalMotif('AFFECTIVE_MOTIF_UNISSUED_HISTORY')
    b=q[0]['basis'];base={k:copy(motif.get(k)) for k in ('effects','cue_terms','locations','status','witnessed_source_actor_ref')}
    if motif['source_forms']!=b['source_forms'] or len(base['effects'])!=1 or not _affective_effect_matches(base['effects'][0],b):raise InvalidRelationalMotif('AFFECTIVE_MOTIF_UNQUALIFIED_EFFECT')
    motif['affective_motif_origin']={'id':stable_id('affective_motif_origin',{'basis':b,'base':base}),'motif_ref':motif['id'],'basis':copy(b),'base':base}
    if not affective_motif_origin_standing(actor,motif):raise InvalidRelationalMotif('AFFECTIVE_MOTIF_ORIGIN_UNQUALIFIED')


def revise_affective_motif(actor,motif,candidate,issued,event,experience):
    if set(candidate)!={'kind','motif_id','affective_motif_revision_basis_ref','new_relation','new_polarity'}:raise InvalidRelationalMotif('AFFECTIVE_MOTIF_REVISION_FIELDS')
    rows=[q for q in issued if q.get('kind')=='REORGANIZE_RELATIONAL_MOTIF' and q.get('basis_ref')==candidate['affective_motif_revision_basis_ref'] and q['basis']['motif_ref']==motif['id']]
    if len(rows)!=1:raise InvalidRelationalMotif('AFFECTIVE_MOTIF_REVISION_UNISSUED')
    b=rows[0]['basis'];proj=project_affective_motif(actor,motif)
    if not proj or len(proj['motif_history'])!=len(motif.get('motif_history',[])) or b['event_ref']!=event or b['experience_ref']!=experience['ref'] or proj['effects']!=[b['previous_effect']]:raise InvalidRelationalMotif('AFFECTIVE_MOTIF_REVISION_STALE')
    new=copy(b['previous_effect']);new.update(relation=candidate['new_relation'],polarity=candidate['new_polarity'])
    if not _affective_effect_matches(new,motif['affective_motif_origin']['basis']) or new==b['previous_effect']:raise InvalidRelationalMotif('AFFECTIVE_MOTIF_REVISION_NO_VALID_CHANGE')
    rev={'id':stable_id('affective_motif_revision',{'basis':b,'new_effect':new}),'basis':copy(b),'new_effect':new}
    motif.setdefault('motif_history',[]).append({'event':event,'experience_ref':experience['ref'],'affective_motif_revision':rev,'grade':GRADE});motif['effects']=[new]
    if project_affective_motif(actor,motif)['effects']!=[new]:raise InvalidRelationalMotif('AFFECTIVE_MOTIF_REVISION_STANDING')
    return rev
