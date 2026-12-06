"""Bounded actor-local return of access to retained repair-origin memory.

No archive read becomes a recollection. Re-access is a defeasible formation
following a later independently selected and received inspection of the
particular formative object. The original memory and prior loss of access
remain in the existing memory owner. This is not a general memory law.
"""
from .types import copy, digest, GRADE
from .practical_powers import active_repair_technique


def _one(rows, **fields):
    found = [r for r in rows if isinstance(r, dict) and
             all(r.get(k) == v for k, v in fields.items())]
    return found[0] if len(found) == 1 else None


def _episode(actor, event, experience, operation, sign, option):
    p = _one(actor.get('evidence_paths', []), event=event,
             experience_ref=experience, own_action=operation)
    e = _one(actor.get('lived_genesis_episodes', []), actor=actor['id'],
             event_ref=event, experience_ref=experience, actor_felt_attempt=operation)
    if (not p or not e or not isinstance(option, str) or not isinstance(sign, str)
            or p.get('practical_option_ref') != option
            or e.get('selected_practical_option_ref') != option
            or e.get('unfinished_own_activity') is not False
            or sign not in p.get('received_cue_refs', [])
            or sign not in e.get('received_sign_refs', [])
            or type(e.get('clock')) is not int):
        return None
    return e


def _repair(actor, ref):
    r = _one(actor.get('power_exercises', []), id=ref, actor=actor['id'],
             operation='REPAIR', attempt_status_analyst_receipt='PERFORMED',
             participation_configuration='NO_PERCEIVED_JOINT_PARTICIPATION')
    if not r or type(r.get('worked_object_ref')) is not str:return None
    ep = _episode(actor, r.get('event_ref'), r.get('experience_ref'), 'REPAIR',
                  r.get('own_selected_repair_sign_ref'), r.get('own_selected_option_ref'))
    if not ep or ep['clock'] != r.get('event_clock'):return None
    return r


def _loss_warrant(actor, memory, loss):
    """Recheck the existing ACCESS_DECREASE chain, not a status string alone."""
    if (loss.get('kind') != 'ACCESS_DECREASE' or loss.get('from') != 'ACCESSIBLE'
            or loss.get('to') != 'INACCESSIBLE'):return None
    b = loss.get('basis') or {}
    if (b.get('actor') != actor['id'] or b.get('memory_ref') != memory.get('id')
            or memory.get('origin') != [b.get('formation_event_ref')]
            or b.get('later_event_ref') != loss.get('event_ref')):return None
    facility = active_repair_technique(actor, b.get('location'))
    if not facility or facility['id'] != b.get('technique_ref'):return None
    origin = _repair(actor, facility['basis']['later_exercise_ref'])
    later = _repair(actor, b.get('later_exercise_ref'))
    if (not origin or not later or origin.get('event_ref') != b.get('formation_event_ref')
            or memory.get('experience') != origin.get('experience_ref')
            or later.get('event_ref') != loss.get('event_ref')
            or later.get('experience_ref') != loss.get('experience_ref')
            or later.get('own_selected_repair_sign_ref') != b.get('received_sign_ref')
            or later.get('worked_object_ref') in facility['basis']['distinct_worked_objects']
            or not origin['event_clock'] < later['event_clock']):return None
    return origin, later


def _inspection(actor, event, experience, option, cue, obj):
    ep = _episode(actor, event, experience, 'INSPECT', cue, option)
    if not ep:return None
    observed = _one(actor.get('object_encounters', []), actor=actor['id'],
        event_ref=event, experience_ref=experience, perceived_cue_ref=cue,
        material_object_ref=obj, source_kind='performed_inspect',
        personally_attempted_operation='INSPECT')
    if not observed:return None
    return ep, observed


def possible_memory_reaccess(actor, experience, event_ref):
    """Offer only opaque qualified source handles, never inaccessible content."""
    if (experience.get('actor') != actor['id'] or experience.get('own_action') != 'INSPECT'
            or experience.get('status') != 'PERFORMED' or experience.get('participated') is not True):return []
    sel = experience.get('own_practical_selection') or {}
    request = sel.get('world_request') or {}
    obj = request.get('material_object_ref')
    if (sel.get('actor') != actor['id'] or sel.get('status') != 'ACTOR_POLICY_PRACTICAL_ATTEMPT'
            or request.get('operation') != 'INSPECT' or not isinstance(obj, str)
            or sel.get('possible_end_trial') is not None):return []
    signs = [c for c in experience.get('perceived_cues', []) if c.get('kind') == 'performed_inspect'
             and c.get('source_actor') == actor['id'] and c.get('private_to') == actor['id']
             and c.get('material_object_ref') == obj and c.get('public_appearance_not_complete_object_history') is True]
    if len(signs) != 1:return []
    cue = signs[0]['id'];exp = experience['ref'];option = sel.get('option_id')
    inspection = _inspection(actor,event_ref,exp,option,cue,obj)
    if not inspection or inspection[0]['clock'] != experience.get('clock'):return []
    out = []
    for m in actor.get('memories', []):
        if (m.get('status') != 'ACTOR_INACCESSIBLE' or m.get('retention_state') != 'RETAINED'
                or m.get('memory_accessibility_state') != 'INACCESSIBLE'
                or type(m.get('content')) is not str or not m['content'].strip()):continue
        transitions = m.get('accessibility_transitions', [])
        if not transitions:continue
        loss = transitions[-1]
        warrant = _loss_warrant(actor,m,loss)
        if not warrant:continue
        origin,later = warrant
        if origin['worked_object_ref'] != obj or later['event_clock'] >= inspection[0]['clock']:continue
        out.append({'kind':'ACCESS_RESTORE','basis':{
            'actor':actor['id'],'memory_ref':m['id'],'loss_digest':digest(loss),
            'object_ref':obj,'current_event_ref':event_ref,'current_experience_ref':exp,
            'current_option_ref':option,'current_cue_ref':cue,
            'current_encounter_ref':inspection[1]['id'],'location':inspection[0]['location']}})
        if len(out) >= 8:break
    return out


def admit_memory_reaccess(actor,experience,event_ref,candidate):
    if candidate not in possible_memory_reaccess(actor,experience,event_ref):
        raise ValueError('MEMORY_ACCESS_RESTORE_UNQUALIFIED_HISTORY')
    b=candidate['basis'];m=next(m for m in actor['memories'] if m['id']==b['memory_ref'])
    m['accessibility_transitions'].append({'kind':'ACCESS_RESTORE','from':'INACCESSIBLE',
        'to':'ACCESSIBLE','basis':copy(b),'event_ref':event_ref,'experience_ref':experience['ref'],
        'grade':GRADE,'no_veridical_recall_or_skill_inferred':True})
    m['status']='ACTOR_ACCESSIBLE';m['memory_accessibility_state']='ACCESSIBLE'
    return {'kind':'ACCESS_RESTORE','ref':m['id'],'status':'ADMITTED_SOURCEFREE_FICTIONAL'}


def restored_access_qualified(actor,memory,clock):
    """Ordinary accessible memories unaffected. A restored memory retains
    its extra historical warrant; severance cannot leave a usable recall.
    """
    changes=memory.get('accessibility_transitions',[])
    if not changes or changes[-1].get('kind')!='ACCESS_RESTORE':return True
    if len(changes)<2:return False
    r=changes[-1];loss=changes[-2];b=r.get('basis') or {}
    if (r.get('from')!='INACCESSIBLE' or r.get('to')!='ACCESSIBLE'
            or b.get('actor')!=actor['id'] or b.get('memory_ref')!=memory.get('id')
            or b.get('loss_digest')!=digest(loss) or b.get('current_event_ref')!=r.get('event_ref')
            or b.get('current_experience_ref')!=r.get('experience_ref')):return False
    w=_loss_warrant(actor,memory,loss)
    if not w or w[0]['worked_object_ref']!=b.get('object_ref'):return False
    i=_inspection(actor,b.get('current_event_ref'),b.get('current_experience_ref'),
                  b.get('current_option_ref'),b.get('current_cue_ref'),b.get('object_ref'))
    return bool(i and i[1]['id']==b.get('current_encounter_ref') and i[0]['location']==b.get('location')
                and w[1]['event_clock']<i[0]['clock']<=clock)
