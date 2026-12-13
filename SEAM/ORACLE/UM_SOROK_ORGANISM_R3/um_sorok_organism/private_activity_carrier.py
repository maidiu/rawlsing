"""Bounded concurrent nonlinguistic activity, not a new world operation."""


def carrier_for_rows(rows, companion=None):
    if not isinstance(rows, list) or len(rows) not in (1, 2):
        return None
    if any(not isinstance(q, dict) for q in rows):
        return None
    kinds = [q.get('carrier_operation') for q in rows]
    if kinds == ['REST'] and companion is None:
        return 'REST'
    if all(k == 'WAIT' for k in kinds):
        return 'WAIT'
    return None


def rest_nomination(proposed):
    return (isinstance(proposed, dict)
            and proposed.get('action') == 'REST'
            and isinstance(proposed.get('nondeclarative_rehearsal_id'), str)
            and bool(proposed['nondeclarative_rehearsal_id'].strip())
            and proposed.get('task','actor_attempt') == 'actor_attempt'
            and set(proposed) <= {'task', 'action', 'nondeclarative_rehearsal_id',
                                  'semantic_grade'})


def rest_selection(selection):
    return (isinstance(selection, dict)
            and isinstance(selection.get('option_id'), str) and bool(selection['option_id'])
            and selection.get('status') == 'ACTOR_POLICY_PRACTICAL_ATTEMPT'
            and selection.get('selected_project_refs') == []
            and selection.get('possible_end_trial') is None
            and selection.get('world_request') == {
                'operation': 'REST', 'addressed_party_ref': None,
                'material_object_ref': None})


def rest_marker(selection):
    if not rest_selection(selection):
        return None
    return {'operation': 'REST', 'option_ref': selection['option_id'],
            'world_request': dict(selection['world_request'])}


def rest_path(path, episode):
    if not isinstance(path,dict) or not isinstance(episode,dict):
        return False
    option=path.get('practical_option_ref')
    if not isinstance(option,str) or not option or episode.get('selected_practical_option_ref') != option:
        return False
    marker={'operation':'REST','option_ref':option,'world_request':{
        'operation':'REST','addressed_party_ref':None,'material_object_ref':None}}
    return (path.get('own_action') == 'REST'
            and path.get('purpose_status') == 'ACTOR_POLICY_NO_ATTESTED_PROJECT_PURPOSE'
            and path.get('selected_project_refs') == []
            and path.get('concurrent_nondeclarative_carrier_analytic_only') == marker
            and episode.get('actor_felt_attempt') == 'REST'
            and episode.get('selection_source') == 'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            and episode.get('selected_project_refs') == []
            and episode.get('selected_possible_end_trial_ref') is None
            and episode.get('selected_addressed_party_ref') is None)


def rest_packet(packet, rec):
    """Compiler-side shape/selection join; the native owner still requalifies."""
    if not isinstance(packet,dict) or not isinstance(rec,dict):
        return False
    e = packet.get('experience', {})
    path = packet.get('evidence_path', {})
    if not isinstance(e,dict) or not isinstance(path,dict):
        return False
    sel = e.get('own_practical_selection') or {}
    if not rest_selection(sel) or not isinstance(sel.get('private_rehearsal'),dict):
        return False
    rows = rec.get('representation_sources')
    return (rec.get('concurrent_carrier_operation') == 'REST'
            and carrier_for_rows(rows, rec.get('mature_memory_companion')) == 'REST'
            and e.get('own_action') == 'REST' and e.get('status') == 'PERFORMED'
            and e.get('participated') is True and rest_selection(sel)
            and sel.get('actor')==e.get('actor') and type(e.get('clock')) is int
            and sel.get('as_of_clock')==e['clock']-1
            and (sel.get('private_rehearsal') or {}).get('nondeclarative_options') == rows
            and path.get('own_action') == 'REST'
            and path.get('purpose_status') == 'ACTOR_POLICY_NO_ATTESTED_PROJECT_PURPOSE'
            and path.get('selected_project_refs') == []
            and path.get('practical_option_ref') == sel['option_id']
            and path.get('concurrent_nondeclarative_carrier_analytic_only') == rest_marker(sel)
            and path.get('nondeclarative_representation_analytic_only') ==
                [q.get('rehearsal_id') for q in rows])


def rest_carrier_available(options):
    if type(options) is not list:
        return False
    rows=[q for q in options if isinstance(q,dict) and q.get('action')=='REST']
    if len(rows)!=1:
        return False
    alternatives=rows[0].get('practical_alternatives',[])
    if type(alternatives) is not list or any(type(q) is not dict for q in alternatives):
        return False
    free=[q for q in alternatives if q.get('project_id') is None]
    return not free or free[0].get('world_request')=={
        'operation':'REST','addressed_party_ref':None,'material_object_ref':None}


def attach_rest_options(packet, rows, *, raw_cap=128000):
    from .types import canonical
    if not rows or 'nondeclarative_rest_options' in packet:
        return packet
    candidate={**packet,'nondeclarative_rest_options':rows}
    return candidate if len(canonical(candidate).encode('utf-8'))<=raw_cap else packet


def conditional_rest_choice(rule, packet):
    """Exact current-only lowering of a previously proposed conditional choice."""
    if (type(rule) is not dict or set(rule)!={'primary','carrier_operation'}
            or rule.get('carrier_operation')!='REST'):
        return None
    m=rule.get('primary')
    if (type(m) is not dict or not m or not set(m)<={'trace_ref','form_ref','event_ref','source_kind'}
            or not set(m)&{'trace_ref','form_ref','event_ref'}
            or any(type(v) is not str or not v.strip() or len(v)>512 for v in m.values())
            or ('source_kind' in m and m['source_kind'] not in ('TYPED_AFFECT','ACQUIRED_FORM'))):
        return None
    a=packet.get('actor',{}).get('id');access=packet.get('accessible',{});situated=packet.get('situated',{})
    clock=access.get('world_clock');loc=access.get('location')
    if (type(a) is not str or not a or packet.get('requesting_actor') is not None
            or access.get('actor')!=a or situated.get('actor')!=a or type(clock) is not int
            or situated.get('clock')!=clock or type(loc) is not str or not loc
            or not rest_carrier_available(packet.get('options',[]))):
        return None
    rows=packet.get('nondeclarative_rest_options',[])
    if (type(rows) is not list or not 1<=len(rows)<=4
            or any(type(q) is not dict or q.get('actor')!=a for q in rows)):
        return None
    matches=[]
    for q in rows:
        source=q.get('source')
        if (type(source) is dict and source.get('actor')==a and all(source.get(k)==v for k,v in m.items())
                and type(q.get('rehearsal_id')) is str and q['rehearsal_id']
                and q.get('carrier_operation')=='REST' and q.get('not_current_perception_or_inner_speech') is True
                and q.get('as_of_clock')==clock and q.get('location')==loc
                and type(source.get('clock')) is int and source['clock']<clock
                and type(source.get('event_ref')) is str and source['event_ref']):
            matches.append(q)
    if len(matches)!=1 or sum(q.get('rehearsal_id')==matches[0]['rehearsal_id'] for q in rows)!=1:
        return None
    return {'task':'actor_attempt','action':'REST','nondeclarative_rehearsal_id':matches[0]['rehearsal_id']}
