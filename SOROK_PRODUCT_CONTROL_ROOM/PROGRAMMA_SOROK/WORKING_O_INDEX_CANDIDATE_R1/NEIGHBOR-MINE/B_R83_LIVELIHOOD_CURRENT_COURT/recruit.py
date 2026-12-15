def _polarities(row, field=None):
    mode = row['orientation_mode']
    live = set(MODES - {'AMBIVALENT'}) if mode == 'AMBIVALENT' else {mode}
    for revision in row.get('revisions', []):
        if revision['mode'] == 'INHIBIT':
            basis = (revision.get('counterhistory_release_basis') or
                     revision.get('retrospective_repair_revaluation_basis'))
            # Repeated-course forms already recruit only in this field.
            # Earlier R19 orientations may be site-wide; do not globalize
            # counterhistory experienced in one particular social field.
            if (basis is None or row.get('acquisition') == 'REPEATED_LIVED_BODY_COURSE'
                    or (field is not None and list(field) == basis['coexperienced_other_refs'])):
                live = set()
        elif revision['mode'] == 'REINSTATE':
            live = set(MODES - {'AMBIVALENT'}) if mode == 'AMBIVALENT' else {mode}
        elif revision['mode'] == 'OPPOSE':
            live = {'APPROACH', 'WITHHOLD'}
    return sorted(live)


def pre_cue_pressures(constitution, access):
    """Actor-owned history recruits BEFORE matching any present cue category.

    Site-specific participation is a weak sourcefree practical premise, not a
    universal drive law. An unrecognized present sign and no sign at all may
    leave this historical pressure active. No world action is created here.
    """
    if constitution.actor != access.actor:
        raise ValueError('HISTORICAL_CONSTITUTION_ACTOR_MISMATCH')
    currents = []
    seen = set()
    readset = []
    origins = {r.get('id'): r for r in
               getattr(constitution, 'historical_orientations', [])
               if type(r) is dict and type(r.get('id')) is str}
    sources = [(r, 'NONDECLARATIVE_PRACTICE') for r in
               getattr(constitution, 'historical_orientations', [])]
    sources += [(r, 'ACQUIRED_SELF_ORGANIZATION') for r in
                constitution.self_model.get('operative', [])]
    for row, family in sources:
        if type(row) is not dict or row.get('actor') != constitution.actor:
            continue
        if row.get('location') != access.location:
            continue
        contextual_company=False
        if family=='ACQUIRED_SELF_ORGANIZATION':
            basis=row.get('cross_context_self_basis') or {}
            if basis.get('same_place_distinct_perceived_company') is True:
                contextual_company=True
                expected=basis.get('receiving_context',{}).get('received_social_field',{}).get('perceived_other_refs')
                perceived=sorted({c['source_actor'] for c in access.cues
                    if type(c) is dict and c.get('kind')=='coactor_present'
                    and type(c.get('source_actor')) is str and c['source_actor']!=constitution.actor})
                if type(expected) is not list or perceived!=expected:continue
        if row.get('acquisition')=='LIVED_DIRECTED_MONITORING_PRACTICE':
            # Attention owner alone consumes this particular orientation.
            # It is not a general motive to ORIENT.
            continue
        if row.get('acquisition')=='LIVED_SELF_AFFECT_MEDIATION':
            # Only the separately active and qualified affect can solicit it.
            continue
        if row.get('acquisition')=='LIVED_CONTRADICTORY_PROJECT_COURSE':
            # Specific practical alternatives, not every occurrence of the
            # physical operation, consume this form of historical pressure.
            continue
        if row.get('acquisition') == 'REPEATED_LIVED_BODY_COURSE':
            # R29: pre-symbolic source context, not a current motive cue.
            # Do not recruit an orientation learned amid one specific
            # social field simply because the action/site repeats amid
            # a different constellation of independently acting people.
            active_others={
                c.get('source_actor') for c in access.cues
                if type(c) is dict and c.get('kind')=='coactor_present'
                and type(c.get('source_actor')) is str}
            expected_others = set(row.get('coexperienced_other_refs',[]))
            if active_others != expected_others:
                continue
        if row.get('operation') not in ACTIONS:
            continue
        # Do not grant capability from psyche, self-belief, or source event.
        allowed, _ = eligible(constitution.body, row['operation'])
        if not allowed:
            continue
        source_id = row.get('id')
        if type(source_id) is not str or source_id in seen:
            continue
        seen.add(source_id)
        readset.append(source_id)
        current_field = tuple(sorted({c.get('source_actor') for c in access.cues
            if c.get('kind') == 'coactor_present' and type(c.get('source_actor')) is str}))
        for polarity in _polarities(row, current_field):
            currents.append({
                'kind': 'HISTORICALLY_RECRUITED_PRE_CUE_PRESSURE',
                'source_family': family, 'ref': source_id,
                'action': row['operation'], 'polarity': polarity,
                'origin_event': row['origin_event'],
                'source_modality': (row.get('source',{}).get('modality') or
                    origins.get(row.get('source_orientation_ref'),{}).get(
                        'source',{}).get('modality')),
                'source_self_claim_not_causal_truth': family == 'ACQUIRED_SELF_ORGANIZATION',
                'not_conscious_intent': True, 'not_a_new_project': True,
                'no_present_cue_required': not contextual_company,
                **({'qualified_perceived_company_context':True} if contextual_company else {}),
                'grade': GRADE,
            })
    return {'currents': currents, 'readset': readset, 'grade': GRADE}
