"""Bounded actor-local return of access to retained repair-origin memory.

No archive read becomes a recollection. Re-access is a defeasible formation
following a later independently selected and received inspection of the
particular formative object. The original memory and prior loss of access
remain in the existing memory owner. This is not a general memory law.
"""
from .types import copy, digest, GRADE, stable_id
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


def _existing_memory_reaccess(actor, experience, event_ref):
    """Offer only opaque qualified source handles, never inaccessible content."""
    if experience.get('own_action') in ('ORIENT','WAIT'):
        return possible_compared_memory_reaccess(actor,experience,event_ref)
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


def possible_memory_reaccess(actor, experience, event_ref):
    """Retain older offers; renewed own attempts use the same transition owner."""
    return (_existing_memory_reaccess(actor,experience,event_ref)+
            _possible_attempt_memory_reaccess(actor,experience,event_ref)+
            _possible_received_event_reaccess(actor,experience,event_ref))[:8]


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
    if _is_comparison_access(memory):
        return _comparison_access_chain(actor,memory,clock)=='ACCESSIBLE'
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


# Historically qualified changes of access to relational and affective memory.
# Neither accessibility nor its absence constitutes or destroys the underlying
# formation. Historical use at an earlier clock remains a distinct receipt.
_COMPARISON_ACCESS = 'COMPARED_FOCAL_HISTORICAL_MEMORY'


def _settled(actor, event, experience, op):
    from .historical_symbolic_means import performed_episode
    p = _one(actor.get('evidence_paths', []), event=event, experience_ref=experience, own_action=op)
    e = _one(actor.get('lived_genesis_episodes', []), actor=actor['id'], event_ref=event,
             experience_ref=experience, actor_felt_attempt=op)
    if (not p or not e or type(e.get('clock')) is not int
            or p.get('purpose_status') != 'ACTOR_POLICY_NO_ATTESTED_PROJECT_PURPOSE'
            or p.get('selected_project_refs') != [] or not performed_episode(actor,e)):
        return None
    return p,e


def _focal_source(actor,event,experience):
    r=_settled(actor,event,experience,'ORIENT')
    if not r:return None
    p,e=r;f=p.get('focal_encounter') or {}
    if (f.get('actor')!=actor['id'] or f.get('location')!=e.get('location')
            or f.get('received_at_clock')!=e['clock'] or f.get('as_of_clock')!=e['clock']-1
            or f.get('cue_ref') not in p.get('received_cue_refs',[])
            or f.get('cue_ref') not in e.get('received_sign_refs',[])
            or f.get('encounter_kind')!='DIRECTED_VISITOR_SPEECH'
            or type(f.get('counterpart_ref')) is not str
            or type(f.get('source_user_event_ref')) is not str
            or type(f.get('source_ledger_ref')) is not str):return None
    fields=('actor','as_of_clock','location','cue_ref','counterpart_ref','encounter_kind','source_user_event_ref','source_ledger_ref')
    if f.get('attention_id')!=stable_id('focal_encounter',{k:f[k] for k in fields}):return None
    return f,e


def _origin(actor,memory):
    origins=memory.get('origin')
    if (type(origins) is not list or len(origins)!=1 or type(memory.get('content')) is not str
            or not memory['content'].strip()):return None
    r=_focal_source(actor,origins[0],memory.get('experience'))
    if not r or r[0]!=memory.get('focal_encounter'):return None
    return r


def _private_origin(actor,memory):
    """Exact historical private acquisition, not an external event."""
    from .relational_metabolism import private_motif_memory_witness
    from .expectation_afterlife import _nondeclarative_record
    w=memory.get('private_motif_memory')
    if not w or private_motif_memory_witness(actor,memory,w.get('motif_ref'))!=w:return None
    rec=_nondeclarative_record(actor,w.get('representation_ref'))
    return (w,rec) if rec else None


def _representation_source_key(rec):
    c=rec.get('mature_memory_companion')
    return {'sources':[copy(q['source']) for q in rec.get('representation_sources',[])],
            'companion':{'form_ref':c['form_ref'],'memory_ref':c['memory_option']['memory_ref'],
                         'memory_event_ref':c['memory_option']['memory_event_ref']} if c else None}


def _private_origin_restore_basis(actor,memory,loss,event,experience):
    from .reflective_regulation import nondeclarative_representation_standing
    origin=_private_origin(actor,memory)
    if not origin:return None
    w,old=origin
    recs=[q for t in actor.get('traces',[]) for q in t.get('private_representations',[])
          if q.get('event_ref')==event and q.get('experience_ref')==experience]
    if len(recs)!=1:return None
    rec=recs[0];settled=_settled(actor,event,experience,'WAIT')
    if (not settled or not nondeclarative_representation_standing(actor,rec)
            or rec.get('clock')!=settled[1]['clock'] or rec['id']==old['id']
            or rec['clock']<=loss.get('basis',{}).get('current_clock',rec['clock'])
            or _representation_source_key(rec)!=_representation_source_key(old)):return None
    return {'access_source_kind':_COMPARISON_ACCESS,'actor':actor['id'],'memory_ref':memory['id'],
            'previous_transition_digest':digest(loss),'private_origin_digest':digest(w),
            'current_representation_ref':rec['id'],'current_receipt_digest':digest(rec),
            'current_event_ref':event,'current_experience_ref':experience,'current_clock':rec['clock'],
            'no_external_encounter_or_recovered_content_inferred':True}


def _private_product_origin(actor,memory):
    from .reflective_regulation import _product_local_source,private_product_memory_standing
    w=memory.get('private_product_memory')
    if not isinstance(w,dict) or not private_product_memory_standing(actor,actor['id'],memory):return None
    local=_product_local_source(actor,actor['id'],memory,w.get('comparison_ref'))
    return (w,local[1]) if local and local[0]==w else None


def _private_affect_origin(actor,memory):
    """A retained memory of an actually admitted private affect, not its
    present accessibility or a recollected outward event."""
    from .reflective_regulation import private_lived_affect_memory_witness
    from .expectation_afterlife import _comparison_record
    w=memory.get('private_lived_affect_memory')
    if not isinstance(w,dict) or private_lived_affect_memory_witness(actor,memory,w.get('form_ref'))!=w:return None
    rec=_comparison_record(actor,w.get('comparison_ref'))
    return (w,rec) if rec else None


def _comparison_source_key(rec):
    # Keep the exact selected source witnesses, including typed object and
    # prior private-product identities and original source locations. The
    # new selection clock, current setting and derived option id may differ.
    # Each selection must separately stand in its own actual lived setting.
    # No imagined content equality or transferred practical power is implied.
    return [{**{k:copy(v) for k,v in row.items() if k!='option'},
             'option':{k:copy(v) for k,v in row['option'].items()
                       if k not in ('as_of_clock','rehearsal_id','location')}}
            for row in rec.get('comparison_sources',[])]


def _private_product_restore_basis(actor,memory,loss,event,experience):
    from .reflective_regulation import private_comparison_standing
    affect=bool(memory.get('private_lived_affect_memory'))
    origin=_private_affect_origin(actor,memory) if affect else _private_product_origin(actor,memory)
    if not origin:return None
    w,old=origin
    rows=[q for m in actor.get('memories',[]) for q in m.get('private_rehearsals',[])
          if q.get('event_ref')==event and q.get('experience_ref')==experience and q.get('comparison_sources')]
    settled=_settled(actor,event,experience,'WAIT')
    if len(rows)!=1 or not settled:return None
    rec=rows[0]
    if (not private_comparison_standing(actor,actor['id'],rec)
            or rec.get('clock')!=settled[1]['clock'] or rec['id']==old['id']
            or rec['clock']<=loss.get('basis',{}).get('current_clock',rec['clock'])
            or rec.get('location')!=settled[1].get('location')
            or any(x['option'].get('as_of_clock')!=rec['clock']-1 or x['option'].get('memory_ref')==memory['id'] for x in rec['comparison_sources'])
            or _comparison_source_key(rec)!=_comparison_source_key(old)):return None
    return {'access_source_kind':_COMPARISON_ACCESS,'actor':actor['id'],'memory_ref':memory['id'],
            'previous_transition_digest':digest(loss),
            ('private_affect_origin_digest' if affect else 'private_product_origin_digest'):digest(w),
            'current_comparison_ref':rec['id'],'current_receipt_digest':digest(rec),
            'current_event_ref':event,'current_experience_ref':experience,'current_clock':rec['clock'],
            'no_recovered_content_or_world_fact_inferred':True}


def _attempt_course(actor,event,experience):
    """Exact selected single project course, not an inferred motive or object.

    Repetition of operation and named project in the same site, with the same
    addressed party where one was selected, is a bounded occasion for access.
    It is not evidence of identical objects, successful performance, or recall.
    """
    from .reflective_regulation import _lived_attempt_memory_witness
    w=_lived_attempt_memory_witness(actor,actor['id'],{'origin':[event],'experience':experience})
    if not w:return None
    e=_one(actor.get('lived_genesis_episodes',[]),id=w['episode_ref'],event_ref=event,experience_ref=experience)
    p=_one(actor.get('evidence_paths',[]),event=event,experience_ref=experience)
    part=_one(actor.get('participation_history',[]),actor=actor['id'],event_ref=event,experience_ref=experience)
    if not e or not p or not part:return None
    refs=e.get('selected_project_refs')
    if (not isinstance(refs,list) or len(refs)!=1 or not isinstance(refs[0],str)
            or p.get('purpose_status')!='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
            or p.get('selected_project_refs')!=refs or p.get('selected_project_ref')!=refs[0]
            or e.get('selected_practical_option_ref')!=w['option_ref']
            or e.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            or e.get('selected_possible_end_trial_ref') is not None
            or type(e.get('clock')) is not int or not isinstance(e.get('location'),str)
            or e.get('selected_addressed_party_ref')!=part.get('own_selected_addressed_party_ref')):return None
    return {'witness':w,'clock':e['clock'],'location':e['location'],'project_ref':refs[0],
            'operation':w['operation'],'addressed_party_ref':e.get('selected_addressed_party_ref')}


def _attempt_origin(actor,memory):
    from .reflective_regulation import lived_attempt_memory_standing
    w=memory.get('lived_attempt_memory')
    if not isinstance(w,dict) or not lived_attempt_memory_standing(actor,actor['id'],memory):return None
    return _attempt_course(actor,w['event_ref'],w['experience_ref'])


def _attempt_restore_basis(actor,memory,loss,event,experience):
    old=_attempt_origin(actor,memory);new=_attempt_course(actor,event,experience)
    if not old or not new:return None
    c=loss.get('basis',{}).get('current_clock')
    if (type(c) is not int or not old['clock']<c<new['clock']
            or any(old[k]!=new[k] for k in ('location','project_ref','operation','addressed_party_ref'))):return None
    return {'access_source_kind':_COMPARISON_ACCESS,'actor':actor['id'],'memory_ref':memory['id'],
            'previous_transition_digest':digest(loss),'lived_attempt_origin_digest':digest(memory['lived_attempt_memory']),
            'original_course':old,'renewed_course':new,'current_event_ref':event,
            'current_experience_ref':experience,'current_clock':new['clock'],
            'no_identical_object_outcome_or_accurate_recall_inferred':True}


def _possible_attempt_memory_reaccess(actor,experience,event_ref):
    if (experience.get('actor')!=actor['id'] or experience.get('participated') is not True
            or experience.get('status') not in ('PERFORMED','PARTIAL','BLOCKED')):return []
    out=[]
    for m in actor.get('memories',[]):
        ts=m.get('accessibility_transitions',[])
        if (not m.get('lived_attempt_memory') or m.get('status')!='ACTOR_INACCESSIBLE'
                or m.get('retention_state')!='RETAINED' or not _is_comparison_access(m)
                or _comparison_access_chain(actor,m,experience['clock'])!='INACCESSIBLE'):continue
        b=_attempt_restore_basis(actor,m,ts[-1],event_ref,experience['ref'])
        if (b and b['current_clock']==experience['clock'] and b['renewed_course']['operation']==experience.get('own_action')
                and b['renewed_course']['witness']['witness']['own_status']==experience['status']):out.append({'kind':'ACCESS_RESTORE','basis':b})
    return out


def _received_restore_basis(actor,memory,loss,event,experience):
    """A fresh actual reception, not a successful own act or identical situation.

    Source actor, outward kind and local setting are a bounded occasion for
    recall; they do not certify the old interpretation or the Other's motive.
    """
    from .reflective_regulation import received_event_memory_standing,_received_event_memory_witness
    old=memory.get('received_event_memory')
    if not old or not received_event_memory_standing(actor,actor['id'],memory):return None
    path=_one(actor.get('evidence_paths',[]),event=event,experience_ref=experience)
    if not path:return None
    r=path.get('received_event_source_analytic_only')
    if not isinstance(r,dict):return None
    clock=r.get('clock');last=loss.get('basis',{}).get('current_clock')
    if (type(clock) is not int or type(last) is not int or not old['clock']<last<clock
            or r.get('location')!=old['location'] or event==old['event_ref']):return None
    matches=[q for q in r.get('signs',[]) if q.get('source_actor')==old['source_actor']
             and q.get('kind')==old['sign_kind'] and q.get('ref')!=old['sign_ref']]
    if len(matches)!=1:return None
    current=_received_event_memory_witness(actor,actor['id'],{'origin':[event],'experience':experience},matches[0]['ref'])
    if not current:return None
    return {'access_source_kind':_COMPARISON_ACCESS,'actor':actor['id'],'memory_ref':memory['id'],
            'previous_transition_digest':digest(loss),'received_event_origin_digest':digest(old),
            'renewed_reception':current,'current_event_ref':event,'current_experience_ref':experience,
            'current_clock':clock,'no_identical_event_motive_or_accurate_recall_inferred':True}


def _possible_received_event_reaccess(actor,experience,event_ref):
    from .reflective_regulation import received_event_source,_capacity
    current=received_event_source(experience,event_ref)
    if not current or current['actor']!=actor['id'] or not _capacity(actor['body']):return []
    out=[]
    for m in actor.get('memories',[]):
        ts=m.get('accessibility_transitions',[])
        if (not m.get('received_event_memory') or m.get('status')!='ACTOR_INACCESSIBLE'
                or m.get('retention_state')!='RETAINED' or not _is_comparison_access(m)
                or _comparison_access_chain(actor,m,experience['clock'])!='INACCESSIBLE'):continue
        b=_received_restore_basis(actor,m,ts[-1],event_ref,experience['ref'])
        if b and b['current_clock']==experience['clock'] and b['renewed_reception']['received_source_digest']==digest(current):
            out.append({'kind':'ACCESS_RESTORE','basis':b})
            if len(out)>=8:break
    return out


def _comparison_loss_basis(actor,memory,rec,previous):
    from .reflective_regulation import private_comparison_standing
    if not private_comparison_standing(actor,actor['id'],rec):return None
    sources=[s for s in rec['comparison_sources'] if s['option'].get('memory_ref')==memory['id']]
    if len(sources)!=1:return None
    opt=sources[0]['option']
    if memory.get('received_event_memory'):
        from .reflective_regulation import received_event_memory_standing
        old=memory['received_event_memory'];r=_settled(actor,rec.get('event_ref'),rec.get('experience_ref'),'WAIT')
        if (not received_event_memory_standing(actor,actor['id'],memory) or not r
                or r[1]['clock']!=rec.get('clock') or old['clock']>=rec['clock']
                or rec.get('actor')!=actor['id'] or opt.get('received_event_memory')!=old
                or type(opt.get('as_of_clock')) is not int or opt['as_of_clock']+1!=rec['clock']):return None
        return {'access_source_kind':_COMPARISON_ACCESS,'actor':actor['id'],'memory_ref':memory['id'],
                'previous_transition_digest':digest(previous) if previous else None,
                'comparison_ref':rec['id'],'comparison_digest':digest(rec),'comparison_source_digest':digest(sources[0]),
                'received_event_origin_digest':digest(old),'current_event_ref':rec['event_ref'],
                'current_experience_ref':rec['experience_ref'],'current_clock':rec['clock']}
    if memory.get('lived_attempt_memory'):
        origin=_attempt_origin(actor,memory);r=_settled(actor,rec.get('event_ref'),rec.get('experience_ref'),'WAIT')
        if (not origin or not r or r[1]['clock']!=rec.get('clock') or origin['clock']>=rec['clock']
                or rec.get('actor')!=actor['id'] or opt.get('lived_attempt_memory')!=memory['lived_attempt_memory']
                or type(opt.get('as_of_clock')) is not int or opt['as_of_clock']+1!=rec['clock']):return None
        return {'access_source_kind':_COMPARISON_ACCESS,'actor':actor['id'],'memory_ref':memory['id'],
                'previous_transition_digest':digest(previous) if previous else None,
                'comparison_ref':rec['id'],'comparison_digest':digest(rec),'comparison_source_digest':digest(sources[0]),
                'lived_attempt_origin_digest':digest(memory['lived_attempt_memory']),
                'current_event_ref':rec['event_ref'],'current_experience_ref':rec['experience_ref'],'current_clock':rec['clock']}
    product=memory.get('private_product_memory');affect=memory.get('private_lived_affect_memory')
    if not product and not affect and not any(k in opt for k in ('affective_motif_object','lived_affect_object','relation_object')):return None
    private=(_private_affect_origin(actor,memory) if affect else
             _private_product_origin(actor,memory) if product else
             _private_origin(actor,memory) if memory.get('private_motif_memory') else None)
    origin=None if affect or product or memory.get('private_motif_memory') else _origin(actor,memory)
    if not private and not origin:return None
    r=_settled(actor,rec.get('event_ref'),rec.get('experience_ref'),'WAIT')
    if (not r or r[1]['clock']!=rec.get('clock')
            or (private[0]['clock'] if private else origin[1]['clock'])>=rec['clock'] or rec.get('actor')!=actor['id']
            or type(opt.get('as_of_clock')) is not int or opt['as_of_clock']+1!=rec['clock']):return None
    if affect:
        if opt.get('private_lived_affect_memory')!=private[0] or opt.get('lived_affect_object')!=private[0]['object']:return None
    elif product:
        if opt.get('private_product_memory')!=private[0]:return None
    elif private and (opt.get('private_motif_memory')!=private[0]
                    or opt.get('affective_motif_object',{}).get('motif_ref')!=private[0]['motif_ref']):return None
    return {'access_source_kind':_COMPARISON_ACCESS,'actor':actor['id'],'memory_ref':memory['id'],
            'previous_transition_digest':digest(previous) if previous else None,
            'comparison_ref':rec['id'],'comparison_digest':digest(rec),
            'comparison_source_digest':digest(sources[0]),
            **({'private_affect_origin_digest':digest(private[0])} if affect else
               {'private_product_origin_digest':digest(private[0])} if product else
               {'private_origin_digest':digest(private[0])} if private else {'origin_attention_id':origin[0]['attention_id']}),
            'current_event_ref':rec['event_ref'],'current_experience_ref':rec['experience_ref'],
            'current_clock':rec['clock']}


def _comparison_restore_basis(actor,memory,loss,event,experience):
    if memory.get('received_event_memory'):
        return _received_restore_basis(actor,memory,loss,event,experience)
    if memory.get('lived_attempt_memory'):
        return _attempt_restore_basis(actor,memory,loss,event,experience)
    if memory.get('private_product_memory') or memory.get('private_lived_affect_memory'):
        return _private_product_restore_basis(actor,memory,loss,event,experience)
    if memory.get('private_motif_memory'):
        return _private_origin_restore_basis(actor,memory,loss,event,experience)
    origin=_origin(actor,memory);current=_focal_source(actor,event,experience)
    if not origin or not current:return None
    old,old_ep=origin;new,new_ep=current
    if (new['location']!=old['location'] or new['counterpart_ref']!=old['counterpart_ref']
            or new['attention_id']==old['attention_id'] or new['source_user_event_ref']==old['source_user_event_ref']
            or new_ep['clock']<=loss.get('basis',{}).get('current_clock',new_ep['clock'])):return None
    return {'access_source_kind':_COMPARISON_ACCESS,'actor':actor['id'],'memory_ref':memory['id'],
            'previous_transition_digest':digest(loss),'origin_attention_id':old['attention_id'],
            'current_attention_id':new['attention_id'],'current_event_ref':event,
            'current_experience_ref':experience,'current_clock':new_ep['clock'],
            'current_receipt_digest':digest(new)}


def _comparison_access_chain(actor,memory,clock):
    """Reconstruct access at a clock from exact ordered receipts, never a guess
    from elapsed time. Inaccessible content is retained but is not offered.
    Fail closed on broken ancestry, including a previously lost receipt.
    Existing repair-specific transitions are a separate established course.
    """
    previous=None;last=-1;state='ACCESSIBLE'
    for t in memory.get('accessibility_transitions',[]):
        b=t.get('basis') or {};c=b.get('current_clock')
        if type(c) is not int:return None
        if c>clock:break
        if (b.get('access_source_kind')!=_COMPARISON_ACCESS or c<=last
                or b.get('actor')!=actor['id'] or b.get('memory_ref')!=memory['id']
                or t.get('event_ref')!=b.get('current_event_ref') or t.get('experience_ref')!=b.get('current_experience_ref')
                or t.get('from')!=state or b.get('previous_transition_digest')!=(digest(previous) if previous else None)):
            return None
        if state=='ACCESSIBLE' and t.get('kind')=='ACCESS_DECREASE' and t.get('to')=='INACCESSIBLE':
            rows=[r for m in actor.get('memories',[]) for r in m.get('private_rehearsals',[])
                  if r.get('id')==b.get('comparison_ref')]
            if len(rows)!=1 or _comparison_loss_basis(actor,memory,rows[0],previous)!=b:return None
        elif state=='INACCESSIBLE' and t.get('kind')=='ACCESS_RESTORE' and t.get('to')=='ACCESSIBLE':
            if _comparison_restore_basis(actor,memory,previous,t['event_ref'],t['experience_ref'])!=b:return None
        else:return None
        state=t['to'];previous=t;last=c
    return state


def _is_comparison_access(memory):
    return any(t.get('basis',{}).get('access_source_kind')==_COMPARISON_ACCESS
               for t in memory.get('accessibility_transitions',[]))


def possible_compared_memory_access_decrease(actor,experience,event_ref):
    if (experience.get('actor')!=actor['id'] or experience.get('own_action')!='WAIT'
            or experience.get('status')!='PERFORMED' or experience.get('participated') is not True):return []
    out=[];clock=experience['clock']
    rows=[r for m in actor.get('memories',[]) for r in m.get('private_rehearsals',[])
          if r.get('event_ref')==event_ref and r.get('experience_ref')==experience['ref'] and r.get('comparison_sources')]
    if len(rows)!=1:return []
    for m in actor.get('memories',[]):
        ts=m.get('accessibility_transitions',[])
        if (m.get('status')!='ACTOR_ACCESSIBLE' or (ts and not _is_comparison_access(m))
                or _comparison_access_chain(actor,m,clock)!='ACCESSIBLE'):continue
        b=_comparison_loss_basis(actor,m,rows[0],ts[-1] if ts else None)
        if b:out.append({'kind':'ACCESS_DECREASE','basis':b})
    return out


def possible_compared_memory_reaccess(actor,experience,event_ref):
    if (experience.get('actor')!=actor['id'] or experience.get('own_action') not in ('ORIENT','WAIT')
            or experience.get('status')!='PERFORMED' or experience.get('participated') is not True):return []
    out=[];clock=experience['clock']
    for m in actor.get('memories',[]):
        ts=m.get('accessibility_transitions',[])
        if m.get('lived_attempt_memory') or m.get('received_event_memory'):continue
        if bool(m.get('private_motif_memory') or m.get('private_product_memory') or m.get('private_lived_affect_memory'))!=(experience.get('own_action')=='WAIT'):continue
        if (m.get('status')!='ACTOR_INACCESSIBLE' or m.get('retention_state')!='RETAINED'
                or not _is_comparison_access(m) or _comparison_access_chain(actor,m,clock)!='INACCESSIBLE'):continue
        b=_comparison_restore_basis(actor,m,ts[-1],event_ref,experience['ref'])
        if b:out.append({'kind':'ACCESS_RESTORE','basis':b})
        if len(out)>=8:break
    return out
