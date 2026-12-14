"""Candidate bridge from native historical receipts to bounded analytic recurrence.

No acquired state, personality class, probability, new motive, action or world
right is minted. This is a narrow evidence reader preceding optional semantics.
"""
from collections import Counter
from .types import canonical, copy, digest
from .recurrence_context import recurrent_context


def _coactivation_configuration(actor, path, episode, form_stands, origin_clocks):
    from .relational_metabolism import _coactivation_receipt,coactivation_form_matches_receipt
    r = _coactivation_receipt(actor, path)
    if not r or r.get('participated') is not True or r.get('not_actor_conscious_or_causal_proof') is not True:
        return None
    before = r.get('pre_clock')
    if (type(before) is not int or before >= episode['clock']
            or r.get('receipt_clock') != episode['clock'] or r.get('location') != episode['location']
            or r.get('received_cue_refs') != sorted(episode.get('received_sign_refs', []))):
        return None
    # Use the existing exact as-of relational effect owner. Neither
    # dropping the whole receipt nor silently flattening mediation into
    # its directly recruited sources conserves the acquisition complex.
    direct = r.get('direct_form_refs')
    inhibited = r.get('reached_inhibited_form_refs')
    origins = r.get('form_origin_digests')
    if (type(direct) is not list or type(inhibited) is not list or type(origins) is not dict
            or not direct or not all(type(q) is str and q for q in direct+inhibited)
            or len(set(direct+inhibited)) != len(direct+inhibited)
            or not 2 <= len(origins) <= 12 or set(origins) != set(direct+inhibited)):
        return None
    configuration = []
    for ref in sorted(origins):
        f = actor.get('forms', {}).get(ref)
        if (not isinstance(f, dict) or f.get('actor') != actor['id']
                or not isinstance(f.get('origin'), list) or not f['origin']
                or any(type(e) is not str or e not in origin_clocks or origin_clocks[e] > before for e in f['origin'])
                or not coactivation_form_matches_receipt(f,ref,r) or not form_stands(f)):
            return None
        meanings=r.get('form_meaning_digests',{})
        configuration.append({'form_ref': ref, 'origin_digest': origins[ref],
                              **({'meaning_digest':meanings[ref]} if ref in meanings else {}),
                              'situated_role': 'DIRECT' if ref in direct else 'REACHED_INHIBITED'})
    mediations=r.get('operative_mediations',[])
    if not isinstance(mediations,list) or len(mediations)>8:return None
    if mediations:
        from .relational_metabolism import coactivation_mediation_at_receipt
        seen=set()
        for m in mediations:
            if not isinstance(m,dict) or not isinstance(m.get('motif_ref'),str) or m['motif_ref'] in seen:return None
            seen.add(m['motif_ref'])
            actual=coactivation_mediation_at_receipt(actor,r,m['motif_ref'])
            if not actual or actual['receipt_effect']!=m:return None
            # Retain the operative relation and exact historical version
            # in the comparison key. Mere same operation, labels or form
            # IDs do not establish recurrent organization.
            configuration.append({'situated_role':'MEDIATED',
                **{k:copy(actual[k]) for k in ('motif_ref','motif_origin_digest','motif_effect_digest',
                     'motif_effect_revision_ref','source_form_refs','inhibited_source_refs')},
                'effect':copy(actual['effect'])})
        configuration[len(origins):]=sorted(configuration[len(origins):],key=lambda q:q['motif_ref'])
    return {'family': 'COACTIVATION', 'receipt_ref': r['id'], 'receipt_digest': digest(r),
            'configuration': configuration}


def _pressure_configuration(actor, path):
    from .historical_self_organization import _qualified_pressure_contexts
    raw = path.get('historical_pressure_context_analytic_only')
    if not isinstance(raw,dict) or not isinstance(raw.get('co_recruited_orientations'),list) or not 1 <= len(raw['co_recruited_orientations']) <= 8:
        return None
    rows = _qualified_pressure_contexts(actor, path, include_social=True)
    # Do not treat an invalid partial receipt as a genuine new configuration.
    if not rows or len(rows) != len(raw.get('co_recruited_orientations', [])):
        return None
    pp = sorted([q['particular_pressure'] for q in rows], key=lambda q: q['orientation_ref'])
    return {'family': 'PRESSURE', 'receipt_ref': raw['id'], 'receipt_digest': digest(raw),
            'configuration': [{k: copy(q[k]) for k in ('orientation_ref','orientation_origin_event',
                                'orientation_constitution_digest','polarities')} for q in pp],
            'as_of_revision_sources': [{k: copy(q[k]) for k in ('orientation_ref','revision_count',
                                         'revision_source_digest')} for q in pp]}


def _receipt(actor, path, form_stands, origin_clocks):
    from .historical_formation import _receiving_exercise
    from .historical_self_organization import _received_pressure_social_field
    event, ex = path.get('event'), path.get('experience_ref')
    if not any(k in path for k in ('historical_pressure_context_analytic_only','situated_coactivation_analytic_only')):
        return None
    ep = _receiving_exercise(actor, event, ex)
    if (not ep or type(ep.get('clock')) is not int or path.get('own_action') != ep.get('actor_felt_attempt')
            or path.get('practical_option_ref') != ep.get('selected_practical_option_ref')):
        return None
    social = _received_pressure_social_field(actor, path, ep)
    if social is None:
        return None
    sources = []
    if 'historical_pressure_context_analytic_only' in path:
        q = _pressure_configuration(actor, path)
        if q is None:
            return None
        sources.append(q)
    if 'situated_coactivation_analytic_only' in path:
        q = _coactivation_configuration(actor, path, ep, form_stands, origin_clocks)
        if q is None:
            return None
        sources.append(q)
    return {'actor':actor['id'], 'event_ref':event, 'experience_ref':ex, 'episode_ref':ep['id'],
            'episode_digest':digest(ep), 'clock':ep['clock'], 'location':ep['location'],
            'operation':ep['actor_felt_attempt'], 'perceived_company':social['perceived_other_refs'],
            'sources':sources}


def situated_recurrence_context(actor, experience, event):
    """Read at most 64 candidate path rows, only on an actual performed course.

    Known company and exact local operation are conserved. No inference from
    missing receipts, compressed periods, adult backfill or passage of time.
    Current standing is conservative; this is not a historical as-of database.
    """
    from .historical_formation import historical_form_standing_reader
    from .expectation_afterlife import _lived_receipt
    if (experience.get('actor') != actor['id'] or experience.get('status') != 'PERFORMED'
            or experience.get('participated') is not True or type(experience.get('clock')) is not int):
        return []
    paths = actor.get('evidence_paths', [])
    positions = [i for i,p in enumerate(paths) if p.get('event') == event]
    if len(positions) != 1 or positions[0] != len(paths)-1:
        return []
    current = paths[positions[0]]
    if current.get('experience_ref') != experience.get('ref') or not any(k in current for k in
            ('historical_pressure_context_analytic_only','situated_coactivation_analytic_only')):
        return []
    # Cheap necessary-condition filter: do not read all source histories on
    # a new or isolated course. This is a sample boundary, not forgetting.
    candidates = [p for p in paths[max(0, positions[0]-63):positions[0]]
                  if p.get('own_action') == current.get('own_action') and any(
                      isinstance(p.get(k),dict) and p[k].get('location') == experience.get('location')
                      for k in ('historical_pressure_context_analytic_only','situated_coactivation_analytic_only'))]
    if len(candidates) < 3:
        return []
    # Count ambiguous event identities across retained history. Candidate read
    # remains bounded; indexes below are ordinary in-memory read helpers.
    counts = Counter(p.get('event') for p in paths)
    by_origin = {}
    for ep in actor.get('lived_genesis_episodes', []):
        if ep.get('actor') == actor['id'] and type(ep.get('event_ref')) is str:
            by_origin.setdefault(ep['event_ref'], []).append(ep)
    origin_clocks = {}
    for ref, eps in by_origin.items():
        if len(eps) != 1 or counts[ref] != 1 or type(eps[0].get('clock')) is not int:
            continue
        origin_clocks[ref] = eps[0]['clock']
    # Exact origin receipt validation is lazy and only requested for a form
    # participating in the small candidate sample.
    standing = historical_form_standing_reader(actor)
    origin_standing = {}
    def form_stands(f):
        for ref in f['origin']:
            if ref not in origin_standing:
                ep = by_origin[ref][0]
                r = _lived_receipt(actor, ref, ep.get('experience_ref'))
                origin_standing[ref] = bool(r and r[1] == ep)
            if not origin_standing[ref]:
                return False
        return standing(f)
    now = _receipt(actor, current, form_stands, origin_clocks)
    if not now or now['clock'] != experience['clock'] or now['location'] != experience.get('location'):
        return []
    rows = [now]
    for p in candidates:
        if counts[p.get('event')] != 1 or p.get('own_action') != now['operation']:
            continue
        # Avoid full owner qualification for evidently unrelated scopes.
        raw = p.get('historical_pressure_context_analytic_only') or p.get('situated_coactivation_analytic_only')
        if not isinstance(raw, dict) or raw.get('location') != now['location']:
            continue
        q = _receipt(actor, p, form_stands, origin_clocks)
        if q and q['clock'] < now['clock'] and q['perceived_company'] == now['perceived_company']:
            rows.append(q)
    out = recurrent_context(rows, actor['id'], event, now['clock'])
    # Refuse whole over-budget hypotheses, never cut receipt ancestry or
    # silently truncate a configuration. No additional provider call.
    kept = []
    for hypothesis in out:
        if len(canonical(kept+[hypothesis]).encode('utf-8')) <= 24576:
            kept.append(hypothesis)
    return kept
