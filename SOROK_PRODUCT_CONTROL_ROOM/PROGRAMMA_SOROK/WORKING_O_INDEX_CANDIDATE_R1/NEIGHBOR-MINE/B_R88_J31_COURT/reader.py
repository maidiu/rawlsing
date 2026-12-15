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
