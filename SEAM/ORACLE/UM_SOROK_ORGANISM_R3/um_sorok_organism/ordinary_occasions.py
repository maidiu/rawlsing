"""Finite noninstrumental cultural occasions, independent of actual attendance.

An agreed occasion is a real social condition, not a common psyche, a promise
of performance, or a schedule of fictitious experiences. Existing world time,
body operations, structural gates and actor policy remain authoritative.
"""
from .types import GRADE,stable_id,digest,copy

POLICY='SOURCEFREE_ORDINARY_OCCASIONS_R1'
FLEX_POLICY='SOURCEFREE_ORDINARY_OCCASIONS_R2_FLEXIBLE_WINDOW'
DROP_IN_POLICY='SOURCEFREE_ORDINARY_OCCASIONS_R3_DROP_IN'
DROP_IN_SERIES_POLICY='SOURCEFREE_ORDINARY_OCCASIONS_R4_DROP_IN_SERIES'
DROP_IN_POLICIES=frozenset((DROP_IN_POLICY,DROP_IN_SERIES_POLICY))
OPEN_ROSTER_POLICY='ACTUAL_WORLD_ENTRANTS_NOT_PRENAMED'
DROP_IN_PREFIX='ordinary-drop-in:'
WINDOW_PREFIX='ordinary-window:'
COUNTER_PREFIX='ordinary-counter:'
OFFER='OFFER_ORDINARY_OCCASION'; ACCEPT='ACCEPT_ORDINARY_OCCASION'
DECLINE='DECLINE_ORDINARY_OCCASION'; CANCEL='CANCEL_ORDINARY_OCCASION'
OPERATIONS=frozenset((OFFER,ACCEPT,DECLINE,CANCEL))
LEGACY_ACTIVITIES=frozenset(('SING','REST','INSPECT'))
MATERIAL_PLAY_ACTIVITIES=frozenset(('TURN_OBJECT','MARK_OBJECT','ERASE_OBJECT_MARK'))
DROP_IN_ACTIVITIES=LEGACY_ACTIVITIES|{'PRACTICE'}|MATERIAL_PLAY_ACTIVITIES
ACTIVITIES=DROP_IN_ACTIVITIES


def charters(world):
    rows=world.get('ordinary_occasion_charters',{})
    if type(rows) is not dict:raise ValueError('OCCASION_INVALID_CHARTERS')
    for k,p in rows.items():
        if (type(p) is not dict or set(p)-{'public_notice_ref','activity_object_ref','series_interval','series_occurrences','eligibility_policy','required_material_context','required_material_contexts','activity_mark_form','paid_service_terms'}!={'id','policy','source_ref','site','activity','participants','places','start','end'}
            or type(k) is not str or not k or p['id']!=k or p['policy'] not in ({POLICY,FLEX_POLICY}|DROP_IN_POLICIES)
            or type(p['source_ref']) is not str or not p['source_ref'] or p['site'] not in world['sites']
            or p['activity'] not in (DROP_IN_ACTIVITIES if p['policy'] in DROP_IN_POLICIES else LEGACY_ACTIVITIES) or type(p['participants']) is not list
            or any(type(a) is not str or a not in world['positions'] for a in p['participants'])
            or len(set(p['participants']))!=len(p['participants']) or type(p['places']) is not int
            or not 1<=p['places']<=32 or type(p['start']) is not int or type(p['end']) is not int
            or not 1<=p['start']<p['end']<=1000000
            or ('public_notice_ref' in p and (p['policy'] not in ({FLEX_POLICY}|DROP_IN_POLICIES) or type(p['public_notice_ref']) is not str or not p['public_notice_ref']))):raise ValueError('OCCASION_INVALID_CHARTER')
        if 'eligibility_policy' in p and (p['policy'] not in DROP_IN_POLICIES
                or p['eligibility_policy']!=OPEN_ROSTER_POLICY or p['participants']):
            raise ValueError('OCCASION_INVALID_OPEN_ROSTER')
        if p['policy'] in DROP_IN_POLICIES and not p.get('public_notice_ref'):
            raise ValueError('OCCASION_DROP_IN_REQUIRES_PUBLIC_TERMS')
        if p['policy']==DROP_IN_SERIES_POLICY:
            interval=p.get('series_interval');count=p.get('series_occurrences')
            if ('@' in k or type(interval) is not int or not p['end']-p['start']<interval<=3650
                    or type(count) is not int or not 2<=count<=512
                    or p['end']+(count-1)*interval>1000000):
                raise ValueError('OCCASION_INVALID_DROP_IN_SERIES')
        elif 'series_interval' in p or 'series_occurrences' in p:
            raise ValueError('OCCASION_UNEXPECTED_SERIES_FIELDS')
        if 'required_material_contexts' in p:
            from .material_conjunction import _valid_material_condition_clause
            qs=p['required_material_contexts']
            if ('required_material_context' in p or p['policy'] not in DROP_IN_POLICIES
                    or type(qs) is not list or not 2<=len(qs)<=8
                    or any(type(q) is not dict or not _valid_material_condition_clause(q)
                           or q['kind']!='MATERIAL_OBJECT_CONDITION'
                           or q['object_ref'] not in world.get('material_objects',{}) for q in qs)
                    or len({q['object_ref'] for q in qs})!=len(qs)):
                raise ValueError('OCCASION_INVALID_PLURAL_MATERIAL_CONTEXT')
        if 'required_material_context' in p:
            from .material_conjunction import _valid_material_condition_clause
            q=p['required_material_context']
            if (p['policy'] not in DROP_IN_POLICIES or type(q) is not dict
                    or not _valid_material_condition_clause(q)
                    or q['object_ref'] not in world.get('material_objects',{})):
                raise ValueError('OCCASION_INVALID_MATERIAL_CONTEXT')
        if p['activity'] in ({'INSPECT'}|MATERIAL_PLAY_ACTIVITIES):
            if type(p.get('activity_object_ref')) is not str or p['activity_object_ref'] not in world.get('material_objects',{}):
                raise ValueError('OCCASION_INVALID_MATERIAL_OBJECT')
        elif 'activity_object_ref' in p:raise ValueError('OCCASION_UNEXPECTED_MATERIAL_OBJECT')
        if p['activity'] in ('MARK_OBJECT','ERASE_OBJECT_MARK'):
            from .material_objects import _ordinary_contract,_marking_contract
            contract=_ordinary_contract(world,world['material_objects'][p['activity_object_ref']])
            marks=_marking_contract(contract) if contract is not None else None
            if marks is None:raise ValueError('OCCASION_MARKING_CONTRACT_REQUIRED')
            if p['activity']=='MARK_OBJECT' and (type(p.get('activity_mark_form')) is not str
                    or p['activity_mark_form'] not in marks['forms']):
                raise ValueError('OCCASION_MARK_FORM_NOT_QUALIFIED')
        if p['activity']!='MARK_OBJECT' and 'activity_mark_form' in p:
            raise ValueError('OCCASION_UNEXPECTED_MARK_FORM')
        if 'paid_service_terms' in p:
            import math
            q=p['paid_service_terms']
            if (p['policy'] not in DROP_IN_POLICIES or p['activity'] not in ('SING','PRACTICE')
                    or type(q) is not dict or set(q)!={'work_regime_ref','wage_due'}
                    or type(q['work_regime_ref']) is not str or not q['work_regime_ref']
                    or type(q['wage_due']) not in (int,float) or not math.isfinite(q['wage_due'])
                    or not 0<q['wage_due']<=1000000):raise ValueError('OCCASION_INVALID_PAID_SERVICE_TERMS')
    # Preserve existing legacy IDs but refuse any ambiguous exact series
    # occurrence reference in a mixed charter set.
    for k,p in rows.items():
        if p['policy']!=DROP_IN_POLICY or '@' not in k:continue
        program,_,at=k.rpartition('@');series=rows.get(program)
        if series is not None and series['policy']==DROP_IN_SERIES_POLICY and _series_index(series,at) is not None:
            raise ValueError('OCCASION_AMBIGUOUS_DROP_IN_REFERENCE')
    return rows


def occasion_terms(row,start=None,end=None):
    """Exact public offer terms; object identity is not title or its condition."""
    return {'activity':row['activity'],'start':row['start'] if start is None else start,
            'end':row['end'] if end is None else end,
            **({'activity_object_ref':row['activity_object_ref']} if 'activity_object_ref' in row else {}),
            **({'activity_mark_form':row['activity_mark_form']} if 'activity_mark_form' in row else {}),
            **({'paid_service_terms':copy(row['paid_service_terms'])} if 'paid_service_terms' in row else {}),
            **({'required_material_context':copy(row['required_material_context'])} if 'required_material_context' in row else {}),
            **({'required_material_contexts':copy(row['required_material_contexts'])} if 'required_material_contexts' in row else {}),
            **({'attendance_policy':'INDEPENDENT_DROP_IN', 'places':row['places']}
               if row.get('policy') in DROP_IN_POLICIES or row.get('attendance_policy')=='INDEPENDENT_DROP_IN' else {}),
            **({'eligibility_policy':OPEN_ROSTER_POLICY} if row.get('eligibility_policy')==OPEN_ROSTER_POLICY else {}),
            **({'series_interval':row['series_interval'],'series_occurrences':row['series_occurrences'],
                'series_first_start':row.get('series_first_start',row['start']),
                'series_first_end':row.get('series_first_end',row['end'])}
               if row.get('policy')==DROP_IN_SERIES_POLICY or 'series_interval' in row else {})}


def inspection_object(world,actor,location,ref):
    from .material_objects import material_objects_present,ordinary_actor_visual_access
    if not ordinary_actor_visual_access(world,actor,location):return None
    objects=[obj for obj in material_objects_present(world,location) if obj['id']==ref]
    return objects[0] if len(objects)==1 else None


def drop_in_ref(program,start=None):
    """One exact charter or a particular finite recurring opportunity."""
    if type(program) is not str or not program:raise ValueError('OCCASION_DROP_IN_INVALID_PROGRAM')
    if start is not None and (type(start) is not int or not 1<=start<=1000000):
        raise ValueError('OCCASION_DROP_IN_INVALID_START')
    return DROP_IN_PREFIX+program+('' if start is None else '@'+str(start))


def _series_index(p,at):
    if (type(at) is not str or not at.isascii() or not at.isdecimal() or len(at)>7
            or at!=str(int(at))):return None
    delta=int(at)-p['start']
    if delta<0:return None
    i,remainder=divmod(delta,p['series_interval'])
    return i if not remainder and i<p['series_occurrences'] else None


def drop_in_program(ps,ref):
    if not isinstance(ref,str) or not ref.startswith(DROP_IN_PREFIX):return None
    key=ref[len(DROP_IN_PREFIX):]
    p=ps.get(key)
    if p is not None and p['policy']==DROP_IN_POLICY:return p
    program,sep,at=key.rpartition('@')
    p=ps.get(program)
    if (sep and p is not None and p['policy']==DROP_IN_SERIES_POLICY
            and _series_index(p,at) is not None):return p
    return None


def drop_in_window(p,ref):
    if p['policy']==DROP_IN_POLICY:
        return (p['start'],p['end']) if ref==drop_in_ref(p['id']) else None
    if p['policy']!=DROP_IN_SERIES_POLICY or not isinstance(ref,str):return None
    prefix=drop_in_ref(p['id'])+'@'
    if not ref.startswith(prefix):return None
    i=_series_index(p,ref[len(prefix):])
    if i is None:return None
    offset=i*p['series_interval']
    return p['start']+offset,p['end']+offset


def drop_in_final_end(p):
    return p['end']+((p['series_occurrences']-1)*p['series_interval']
                    if p['policy']==DROP_IN_SERIES_POLICY else 0)


def active_drop_in_ref(p,clock):
    """Arithmetic read of the current window, no synthetic history or timer."""
    if p['policy'] not in DROP_IN_POLICIES or clock<p['start'] or clock>=drop_in_final_end(p):return None
    if p['policy']==DROP_IN_POLICY:return drop_in_ref(p['id'])
    i=(clock-p['start'])//p['series_interval']
    start=p['start']+i*p['series_interval']
    ref=drop_in_ref(p['id'],start)
    bounds=drop_in_window(p,ref)
    return ref if bounds is not None and bounds[0]<=clock<bounds[1] else None


def _next_drop_in_boundary(p,now):
    if p['policy']==DROP_IN_POLICY:
        return [(t,drop_in_ref(p['id'])) for t in (p['start'],p['end']) if now<t]
    i=max(0,(now-p['start'])//p['series_interval'])
    if i>=p['series_occurrences']:return []
    out=[]
    # At most the current and next windows, independent of total series size.
    for j in (i,i+1):
        if j>=p['series_occurrences']:continue
        start=p['start']+j*p['series_interval'];ref=drop_in_ref(p['id'],start)
        out.extend((t,ref) for t in drop_in_window(p,ref) if now<t)
    return out


def drop_in_publication(world,p,clock):
    """Resolve actual immutable public terms, including a formerly posted notice.

    No attendance, personal awareness, access right or future success follows.
    The source must have been issued by the operative clock; an earlier finite
    posting can remain the historical basis of a later open activity window.
    """
    if p['policy'] not in DROP_IN_POLICIES:return None
    if len([q for q in charters(world).values() if q.get('public_notice_ref')==p['public_notice_ref']])!=1:return None
    rows=[n for n in world.get('public_notices',[]) if isinstance(n,dict)
          and n.get('id')==p['public_notice_ref']]
    if len(rows)!=1:return None
    n=rows[0];start=n.get('effective_from',0);end=n.get('effective_until')
    if (n.get('public') is not True or n.get('location')!=p['site']
            or n.get('ordinary_occasion_terms')!=occasion_terms(p)
            or type(start) is not int or not 0<=start<=clock
            or (end is not None and (type(end) is not int or end<start))):return None
    return n


def _drop_in_eligible_member(world,p,a):
    # Open institutions admit actual world entrants, never speculative unborn
    # IDs. Location, bodily and structural authorization remain separate.
    return (type(a) is str and a in world['positions'] and
            (p.get('eligibility_policy')==OPEN_ROSTER_POLICY or a in p['participants']))


def material_context_requirements(p):
    if 'required_material_contexts' in p:return p['required_material_contexts']
    return [p['required_material_context']] if 'required_material_context' in p else []


def _single_material_context(world,p,q):
    """Objective independent availability, not use, perception, or motive.

    The incumbent material rule, custody, terminal and handling owners
    qualify this opening state. A public charter is not a material supply.
    This optional condition is only for the exact current settlement.
    """
    from .material_conjunction import _material_condition
    from .material_objects import material_objects_present
    if _material_condition(world,p['site'],q)[0]!='MET':return None
    rows=[o for o in material_objects_present(world,p['site']) if o['id']==q['object_ref']]
    if len(rows)!=1:return None
    obj=rows[0]
    context={'opening_clock':world['clock'],'site':p['site'],'object_ref':q['object_ref'],
        'requirement_digest':digest(q),'object_snapshot_digest':digest(obj),
        'opening_condition':obj['condition'],'not_actual_use_or_personal_perception':True}
    context['id']=stable_id('ordinary_occasion_material_context',context)
    return context


def drop_in_material_context(world,p):
    """All independently existing material requisites at the same opening.

    This neither reserves nor consumes them, nor gives an actor knowledge of
    the institution's complete objective material constitution.
    """
    qs=material_context_requirements(p)
    if not qs:return None
    rows=[_single_material_context(world,p,q) for q in qs]
    if any(q is None for q in rows):return None
    if 'required_material_contexts' not in p:return rows[0]
    b={'opening_clock':world['clock'],'site':p['site'],
       'requirement_digest':digest(qs),'object_contexts':rows,
       'not_actual_use_or_personal_perception':True}
    return {**b,'id':stable_id('ordinary_occasion_conjunctive_material_context',b)}


def drop_in_physical_context(world,p):
    """Physical possibility at this opening, without participant rights.

    A remaining place cannot replenish spent marking material or create an
    erasable trace. This read delegates to the incumbent object transition,
    does not perform it, and does not assert that anyone can/will attend.
    """
    if p['activity'] not in MATERIAL_PLAY_ACTIVITIES:return None
    from .material_objects import (material_objects_present,ordinary_object_state,
        _ordinary_contract,_ordinary_next,ordinary_surface_room)
    objects=[o for o in material_objects_present(world,p['site'])
        if o['id']==p['activity_object_ref']]
    if len(objects)!=1:return None
    obj=objects[0];contract=_ordinary_contract(world,obj)
    if contract is None:return None
    before=ordinary_object_state(world,obj)
    after=_ordinary_next(world,contract,before,p['activity'],p.get('activity_mark_form'))
    if after is None or not ordinary_surface_room(world,after['location'],after['surface'],obj['id']):
        return None
    row={'object_ref':obj['id'],'opening_clock':world['clock'],'operation':p['activity'],
        'physical_target':p.get('activity_mark_form'),'object_state_digest':digest(before),
        'possible_next_state_digest':digest(after),'contract_digest':digest(contract),
        'not_actor_authority_willingness_or_actual_act':True}
    row['id']=stable_id('ordinary_occasion_physical_context',row)
    return row


def _qualified_single_historical_material_context(p,t,q,row):
    """Conserve the committed opening receipt, not today's object state.

    The actual public occurrence independently names the complete hashed
    occasion row; the existing ledger owns transaction integrity. No
    historical condition is interpolated from the later object.
    """
    import math
    fields={'id','opening_clock','site','object_ref','requirement_digest','object_snapshot_digest',
            'opening_condition','not_actual_use_or_personal_perception'}
    if (type(row) is not dict or set(row)!=fields
            or row['id']!=stable_id('ordinary_occasion_material_context',{k:v for k,v in row.items() if k!='id'})
            or type(row['opening_clock']) is not int or row['opening_clock']!=t-1
            or row['site']!=p['site'] or row['object_ref']!=q['object_ref'] or row['requirement_digest']!=digest(q)
            or type(row['object_snapshot_digest']) is not str or len(row['object_snapshot_digest'])!=64
            or any(x not in '0123456789abcdef' for x in row['object_snapshot_digest'])
            or type(row['opening_condition']) not in (int,float)
            or not q['minimum_condition']<=row['opening_condition']<=1
            or not math.isfinite(row['opening_condition']) or row['not_actual_use_or_personal_perception'] is not True):
        raise ValueError('OCCASION_INVALID_MATERIAL_CONTEXT_RECEIPT')
    return copy(row)


def _qualified_historical_material_context(p,t,row):
    qs=material_context_requirements(p)
    if not qs:
        if row is not None:raise ValueError('OCCASION_UNEXPECTED_MATERIAL_CONTEXT_RECEIPT')
        return None
    if 'required_material_contexts' not in p:
        return _qualified_single_historical_material_context(p,t,qs[0],row)
    fields={'id','opening_clock','site','requirement_digest','object_contexts',
            'not_actual_use_or_personal_perception'}
    if (type(row) is not dict or set(row)!=fields
            or row['id']!=stable_id('ordinary_occasion_conjunctive_material_context',{k:v for k,v in row.items() if k!='id'})
            or type(row['opening_clock']) is not int or row['opening_clock']!=t-1
            or row['site']!=p['site'] or row['requirement_digest']!=digest(qs)
            or row['not_actual_use_or_personal_perception'] is not True
            or type(row['object_contexts']) is not list or len(row['object_contexts'])!=len(qs)):
        raise ValueError('OCCASION_INVALID_PLURAL_MATERIAL_CONTEXT_RECEIPT')
    for q,c in zip(qs,row['object_contexts']):
        _qualified_single_historical_material_context(p,t,q,c)
    return copy(row)


def _drop_in_receipt(world,p,t,a,ref,publication,material_context=None,object_act_ref=None,service_basis=None):
    bounds=drop_in_window(p,ref)
    if bounds is None:raise ValueError('OCCASION_INVALID_DROP_IN_WINDOW')
    return _receipt(world,p,t,a,p['activity'],ref,None,**occasion_terms(p,*bounds),
        public_notice_ref=publication['id'],public_notice_digest=digest(publication),
        **({'material_context_receipt':_qualified_historical_material_context(p,t,material_context)}
           if material_context_requirements(p) else {}),
        **({'ordinary_object_act_ref':object_act_ref} if p['activity'] in MATERIAL_PLAY_ACTIVITIES else {}),
        **({'paid_service_basis':copy(service_basis)} if service_basis is not None else {}),
        no_independent_consent_or_attendance_inferred=True)


def window_request(program,start,end):
    """An independently selected proposal, not a reservation or new charter."""
    if type(program) is not str or not program or type(start) is not int or type(end) is not int:
        raise ValueError('OCCASION_WINDOW_REQUEST_INVALID')
    return f'{WINDOW_PREFIX}{program}:{start}:{end}'


def offer_terms(ps,ref):
    """Resolve old exact-charter requests and opted-in particular proposals."""
    if type(ref) is not str:return None
    if ref in ps:
        p=ps[ref]
        return None if p['policy'] in DROP_IN_POLICIES else (p,p['start'],p['end'])
    if not ref.startswith(WINDOW_PREFIX):return None
    parts=ref[len(WINDOW_PREFIX):].rsplit(':',2)
    if len(parts)!=3:return None
    program,start,end=parts;p=ps.get(program)
    if p is None or p['policy']!=FLEX_POLICY:return None
    if any(not q.isascii() or not q.isdecimal() or len(q)>7 for q in (start,end)):return None
    start,end=int(start),int(end)
    if ref!=window_request(program,start,end) or not p['start']<=start<end<=p['end']:return None
    return p,start,end


def available_window_requests(p,now,preferences=()):
    """Bounded positive affordances from a known charter, not another's calendar."""
    if p['policy']!=FLEX_POLICY:return []
    lo=max(p['start'],now+2);hi=p['end'];pairs=[]
    if type(preferences) is list:
        pairs.extend(tuple(q) for q in preferences[:16] if type(q) is list and len(q)==2
                     and all(type(x) is int for x in q) and lo<=q[0]<q[1]<=hi)
    if lo<hi:
        # Short, intermediate and entire remaining venue windows are offered;
        # no term is selected until an actor chooses one. No private roster.
        for duration in sorted({min(2,hi-lo),min(4,hi-lo),hi-lo}):
            for start in sorted({lo,(lo+hi-duration)//2,hi-duration}):
                pairs.append((start,start+duration))
    return [window_request(p['id'],*q) for q in dict.fromkeys(pairs)][:24]


def counter_request(prior,start,end):
    """A new offer referencing a separately declined earlier offer."""
    if type(prior) is not str or not prior.startswith('ordinary_occasion_') or type(start) is not int or type(end) is not int:
        raise ValueError('OCCASION_COUNTER_REQUEST_INVALID')
    return f'{COUNTER_PREFIX}{prior}:{start}:{end}'


def _proposal_terms(ps,ref,offers,closed,actor,other,t):
    if type(ref) is not str:return None
    if not ref.startswith(COUNTER_PREFIX) or ref in ps:
        terms=offer_terms(ps,ref)
        return (*terms,None) if terms else None
    parts=ref[len(COUNTER_PREFIX):].rsplit(':',2)
    if len(parts)!=3:return None
    prior,start,end=parts;o=offers.get(prior);declined=closed.get(prior)
    if (o is None or declined is None or declined['operation']!=DECLINE
            or declined['actor']!=actor or o['other']!=actor or o['actor']!=other
            or declined['clock']>=t or any(q.get('counteroffer_of')==prior for q in offers.values())):return None
    if any(not q.isascii() or not q.isdecimal() or len(q)>7 for q in (start,end)):return None
    start,end=int(start),int(end);p=ps[o['program']]
    if (ref!=counter_request(prior,start,end) or p['policy']!=FLEX_POLICY
            or not t<start or not p['start']<=start<end<=p['end']
            or (start,end)==(o['start'],o['end'])):return None
    return p,start,end,prior


def gate_object_ref(world,attempt):
    """A chosen interval cannot evade the institution's charter-specific gate."""
    if attempt.action in ACTIVITIES and bound_activity(world,attempt):
        ps,offers,_,_,_=history(world);p=drop_in_program(ps,attempt.object_ref)
        if p is not None and p['activity']==attempt.action:
            return p.get('activity_object_ref',p['id'])
        o=offers.get(attempt.object_ref)
        if o is not None and o['activity']=='INSPECT':return ps[o['program']]['activity_object_ref']
    if attempt.action!=OFFER:return attempt.object_ref
    if isinstance(attempt.object_ref,str) and attempt.object_ref.startswith(COUNTER_PREFIX):
        ps,offers,_,closed,_=history(world)
        terms=_proposal_terms(ps,attempt.object_ref,offers,closed,attempt.actor,attempt.target,world['clock']+1)
    else:terms=offer_terms(charters(world),attempt.object_ref)
    return terms[0]['id'] if terms else attempt.object_ref


def _offer_receipt(world,p,t,a,other,request,start,end,prior=None):
    extra={} if request==p['id'] else {'window_request_ref':request}
    if prior is not None:extra['counteroffer_of']=prior
    return _receipt(world,p,t,a,OFFER,None,other,**occasion_terms(p,start,end),**extra)


def _receipt(world,p,t,actor,op,offer,other,**extra):
    r={'program':p['id'],'charter_digest':digest(p),'clock':t,'actor':actor,'operation':op,
       'offer_ref':offer,'other':other,'site':p['site'],'grade':GRADE,**extra}
    r['id']=stable_id('ordinary_occasion',{'world':world['id'],**r});return r


def _reserved(p,o,offers,accepted,closed,t):
    active=[q for ref,q in offers.items() if ref in accepted and ref not in closed
        and t<=q['end'] and max(q['start'],o['start'])<min(q['end'],o['end'])]
    if any({o['actor'],o['other']}&{q['actor'],q['other']} for q in active):return True
    same=[q for q in active if q['program']==p['id']]
    # A long proposal can intersect two disjoint bookings without requiring
    # their simultaneous capacity. Sweep exact half-open intervals instead.
    points={o['start']}|{max(q['start'],o['start']) for q in same}
    return any(sum(q['start']<=at<q['end'] for q in same)>=p['places'] for at in points)


def history(world,*,allow_due=False):
    ps=charters(world);offers={};accepted={};closed={};acts={};seen=set();last=-1;now=world['clock']
    rows=world.get('ordinary_occasion_history',[])
    if type(rows) is not list:raise ValueError('OCCASION_INVALID_HISTORY')
    actual_clocks=set();events={}
    for e in world.get('public_history',[]):
        if e.get('ordinary_occasion_ref') is not None:events.setdefault(e['ordinary_occasion_ref'],[]).append(e)
    for r in rows:
        if type(r) is not dict:raise ValueError('OCCASION_INVALID_RECEIPT')
        p=ps.get(r.get('program'));t=r.get('clock');a=r.get('actor');op=r.get('operation');ref=r.get('offer_ref');other=r.get('other')
        if (p is None or type(t) is not int or not last<=t<=now or r.get('id') in seen):raise ValueError('OCCASION_INVALID_RECEIPT')
        seen.add(r['id']);last=t
        if op==OFFER:
            obj=r.get('window_request_ref',p['id']);terms=_proposal_terms(ps,obj,offers,closed,a,other,t)
            if (terms is None or terms[0]!=p or a not in p['participants'] or other not in p['participants']
                or a==other or ref is not None or t>=terms[1]):
                raise ValueError('OCCASION_INVALID_OFFER')
            expected=_offer_receipt(world,p,t,a,other,obj,terms[1],terms[2],terms[3])
            target=other
            offers[r['id']]=r
        elif p['policy'] in DROP_IN_POLICIES:
            bounds=drop_in_window(p,ref)
            # Each participation is an actual separate operation. Capacity
            # counts distinct admitted performances over the complete window,
            # not simultaneous seats, promises, mental presence or affiliation.
            if (op!=p['activity'] or bounds is None or other is not None
                    or not _drop_in_eligible_member(world,p,a) or not bounds[0]<t<=bounds[1]
                    or a in acts.get(ref,{}) or len(acts.get(ref,{}))>=p['places']):
                raise ValueError('OCCASION_INVALID_DROP_IN_ACTIVITY')
            obj=ref;target=None
            publication=drop_in_publication(world,p,t-1)
            if publication is None:raise ValueError('OCCASION_DROP_IN_PUBLICATION_MISSING')
            context=_qualified_historical_material_context(p,t,r.get('material_context_receipt'))
            object_act_ref=None
            if op in MATERIAL_PLAY_ACTIVITIES:
                from .material_objects import ordinary_object_state
                material=world['material_objects'][p['activity_object_ref']]
                ordinary_object_state(world,material)
                object_act_ref=r.get('ordinary_object_act_ref')
                matches=[q for q in material.get('ordinary_handling_history',[]) if q['id']==object_act_ref
                    and q['participant_kind']=='ACTOR' and q['participant']==a and q['clock']==t
                    and q['operation']==op and q['target']==p.get('activity_mark_form') and q['after']['location']==p['site']]
                if len(matches)!=1:raise ValueError('OCCASION_PHYSICAL_ACTIVITY_SOURCE_MISSING')
                obj=material['id'];target=p.get('activity_mark_form')
            from .labor_dependency import historical_service_basis
            service=historical_service_basis(world,p,r)
            expected=_drop_in_receipt(world,p,t,a,ref,publication,context,object_act_ref,service)
            acts.setdefault(ref,{})[a]=r
        else:
            o=offers.get(ref)
            if o is None or o['program']!=p['id'] or ref in closed:raise ValueError('OCCASION_INVALID_CONTINUATION')
            parties={o['actor'],o['other']}
            obj=ref;target=None
            if op in (ACCEPT,DECLINE):
                if a!=o['other'] or other!=o['actor'] or ref in accepted or not o['clock']<t<=o['start']:
                    raise ValueError('OCCASION_INVALID_RESPONSE')
                target=other
                if op==ACCEPT:
                    if _reserved(p,o,offers,accepted,closed,t):raise ValueError('OCCASION_RESERVATION_CONFLICT')
                    accepted[ref]=r
                else:closed[ref]=r
                expected=_receipt(world,p,t,a,op,ref,other)
            elif op==CANCEL:
                if a not in parties or other is not None or t>o['end'] or (ref not in accepted and a!=o['actor']):raise ValueError('OCCASION_INVALID_CANCEL')
                actual_site=r.get('actual_site')
                if actual_site not in world['sites']:raise ValueError('OCCASION_INVALID_CANCELLATION_SITE')
                expected=_receipt(world,p,t,a,op,ref,None,actual_site=actual_site);closed[ref]=r
            elif op==p['activity']:
                if a not in parties or other is not None or ref not in accepted or not o['start']<t<=o['end'] or a in acts.get(ref,{}):
                    raise ValueError('OCCASION_INVALID_ACTIVITY')
                expected=_receipt(world,p,t,a,op,ref,None,**({'activity_object_ref':p['activity_object_ref']} if op=='INSPECT' else {}));acts.setdefault(ref,{})[a]=r
            elif op=='WINDOW_ELAPSED':
                due=o['end'] if ref in accepted else o['start']
                if a is not None or other is not None or t!=due:raise ValueError('OCCASION_INVALID_ELAPSE')
                performed=acts.get(ref,{})
                expected=_receipt(world,p,t,None,op,ref,None,performed_refs=sorted(q['id'] for q in performed.values()),
                    unrepresented_participants=sorted(parties-set(performed)),not_inferred_refusal_or_experience=True)
                closed[ref]=r
            else:raise ValueError('OCCASION_UNKNOWN_OPERATION')
        if r!=expected:raise ValueError('OCCASION_RECEIPT_DIVERGENCE')
        if op!='WINDOW_ELAPSED' and t<=now:
            if t in actual_clocks:raise ValueError('OCCASION_AMBIGUOUS_ACT_CLOCK')
            actual_clocks.add(t)
            matches=[e for e in events.get(r['id'],[]) if e.get('clock')==t
                and e.get('ordinary_occasion_site')==r.get('actual_site',r['site']) and e.get('actor')==a and e.get('action')==op and e.get('object_ref')==obj and e.get('target')==target
                and e.get('status')=='PERFORMED']
            if len(matches)!=1:raise ValueError('OCCASION_ACTUAL_OCCURRENCE_MISSING_OR_AMBIGUOUS')
            if 'paid_service_basis' in r and matches[0].get('material_claim_ref')!=r['paid_service_basis']['claim_index']:
                raise ValueError('OCCASION_PAID_SERVICE_OCCURRENCE_DIVERGENCE')
            if op=='INSPECT' and matches[0].get('inspected_material_object_ref')!=p['activity_object_ref']:raise ValueError('OCCASION_INSPECTED_OBJECT_DIVERGENCE')
            if op in MATERIAL_PLAY_ACTIVITIES and (matches[0].get('ordinary_object_act_ref')!=r['ordinary_object_act_ref']
                    or matches[0].get('ordinary_occasion_request_ref')!=ref):raise ValueError('OCCASION_PHYSICAL_ACTIVITY_DIVERGENCE')
    if set(events)-seen:raise ValueError('OCCASION_RECEIPT_MISSING')
    for ref,o in offers.items():
        due=o['end'] if ref in accepted else o['start']
        if ref not in closed and (now>due or now==due and not allow_due):raise ValueError('OCCASION_ELAPSE_MISSING')
    return ps,offers,accepted,closed,acts


def next_boundary(world,horizon):
    ps,offers,accepted,closed,_=history(world);now=world['clock'];cuts=[]
    for p in ps.values():
        if p['policy'] in DROP_IN_POLICIES:
            cuts.extend((t,ref) for t,ref in _next_drop_in_boundary(p,now) if t<=now+horizon)
    for ref,o in offers.items():
        if ref in closed:continue
        for t in ([o['start'],o['end']] if ref in accepted else [o['start']]):
            if now<t<=now+horizon:cuts.append((t,ref))
    if not cuts:return None
    t,ref=min(cuts);return {'at':t,'kind':'ORDINARY_OCCASION_BOUNDARY','source_ref':ref,'actor':None,'grade':GRADE}


def settle_boundary(world):
    ps,offers,accepted,closed,acts=history(world,allow_due=True);now=world['clock'];out=[]
    for ref,o in sorted(offers.items()):
        if ref in closed:continue
        due=o['end'] if ref in accepted else o['start']
        if now!=due:continue
        actual=acts.get(ref,{})
        r=_receipt(world,ps[o['program']],now,None,'WINDOW_ELAPSED',ref,None,
            performed_refs=sorted(q['id'] for q in actual.values()),unrepresented_participants=sorted({o['actor'],o['other']}-set(actual)),
            not_inferred_refusal_or_experience=True)
        world.setdefault('ordinary_occasion_history',[]).append(r);out.append(r['id'])
    history(world);return out


def bound_activity(world,attempt):
    return attempt.action in ACTIVITIES and isinstance(attempt.object_ref,str) and attempt.object_ref.startswith(('ordinary_occasion_',DROP_IN_PREFIX))


def _drop_in_opening(world,actors,p,a,op,ref,other,loc,acts):
    """Shared actual opening checks, separate from selection and settlement."""
    now=world['clock']
    def blocked(reason):return {'status':'BLOCKED','outcome':reason}
    if (op!=p['activity'] or other is not None or not _drop_in_eligible_member(world,p,a) or loc!=p['site']
            or world['positions'].get(a)!=loc or active_drop_in_ref(p,now)!=ref
            or a in acts.get(ref,{}) or len(acts.get(ref,{}))>=p['places']):
        return blocked('OCCASION_DROP_IN_UNAVAILABLE')
    publication=drop_in_publication(world,p,now)
    if publication is None:return blocked('OCCASION_DROP_IN_PUBLICATION_UNQUALIFIED')
    inspected=None;physical=None
    if op=='INSPECT' or op in MATERIAL_PLAY_ACTIVITIES:
        obj=inspection_object(world,actors[a],loc,p['activity_object_ref'])
        if obj is None:return blocked('OCCASION_MATERIAL_OBJECT_UNAVAILABLE')
        if op=='INSPECT':inspected=obj
    context=drop_in_material_context(world,p)
    if material_context_requirements(p) and context is None:
        return blocked('OCCASION_MATERIAL_CONTEXT_UNAVAILABLE')
    if op in MATERIAL_PLAY_ACTIVITIES:
        from .material_objects import qualify_ordinary_object_change
        physical=qualify_ordinary_object_change(world,a,'ACTOR',loc,op,p['activity_object_ref'],p.get('activity_mark_form'))
        if physical['status']!='QUALIFIED':return blocked(physical['outcome'])
    service=None
    if 'paid_service_terms' in p:
        from .labor_dependency import qualify_compensated_service
        service=qualify_compensated_service(world,p,a)
        if service is None:return blocked('OCCASION_PAID_SERVICE_CONTRACT_UNAVAILABLE')
    return {'status':'QUALIFIED','publication':publication,'context':context,
            'inspected':inspected,'physical':physical,'service':service}


def feasible_drop_in_for_actor(world,actors,location,actor_ref,program_ref,activity):
    """A named actor could now attempt this objective particular occasion.

    Analyst-only, does not allocate capacity, insert an option, or attest
    knowledge, willingness, independent reception or future performance.
    """
    from .organism import eligible
    from .material_conjunction import evaluate_material_conjunction
    ps,_,_,_,acts=history(world);p=ps.get(program_ref);actor=actors.get(actor_ref)
    if (p is None or p['policy'] not in DROP_IN_POLICIES or actor is None
            or actor.get('id')!=actor_ref or actor.get('location')!=location
            or p['activity']!=activity or world['positions'].get(actor_ref)!=location):return None
    ref=active_drop_in_ref(p,world['clock'])
    if ref is None or not eligible(actor['body'],activity)[0]:return None
    gate=evaluate_material_conjunction(world,actor_ref,location,activity,
        object_ref=p.get('activity_object_ref',p['id']),recipient_ref=None)
    if gate['decision'] in ('BLOCKED','UNRESOLVED'):return None
    q=_drop_in_opening(world,actors,p,actor_ref,activity,ref,None,location,acts)
    if q['status']!='QUALIFIED':return None
    return {'actor_ref':actor_ref,'program_ref':program_ref,'charter_digest':digest(p),
            'activity':activity,'active_window_ref':ref,'active_window':list(drop_in_window(p,ref)),
            'notice_ref':q['publication']['id'],'notice_digest':digest(q['publication']),
            'remaining_places':p['places']-len(acts.get(ref,{})),
            'body_gate_qualified':True,'structural_gate_decision':gate['decision'],
            'structural_gate_readset':copy(gate['readset']),
            **({'material_context_receipt':q['context']} if q['context'] is not None else {}),
            **({'qualified_physical_change_digest':digest(q['physical']['receipt'])}
               if q['physical'] is not None else {}),
            **({'paid_service_contract_ref':q['service']['basis']['contract_ref']} if q['service'] is not None else {}),
            'not_allocated_place_or_personal_knowledge_or_willingness':True}


def departable_to_free_drop_in(world,actors,origin,actor_ref,destination,program_ref,activity):
    """Actual current departure plus a distinct presently open cultural context.

    A caregiver grant alone cannot release the person's movement: recruit
    the existing actual-care handoff owner. Destination capacity and time
    are read now, not reserved. We do NOT project an actor to the destination,
    invent future care, or certify later participation after a real crossing.
    """
    from .organism import eligible
    from .ordinary_mobility import route_available,departure_release
    from .residential_tenure import residence_entry_allowed
    from .world import _qualified_members
    from .material_conjunction import evaluate_material_conjunction
    actor=actors.get(actor_ref);now=world['clock']
    if (actor is None or actor.get('id')!=actor_ref or actor.get('location')!=origin
            or world['positions'].get(actor_ref)!=origin or origin==destination
            or destination not in world['sites'] or activity not in ('REST','SING','PRACTICE')
            or not eligible(actor['body'],'MOVE')[0] or not eligible(actor['body'],activity)[0]):
        return None
    ps,_,_,_,acts=history(world);p=ps.get(program_ref)
    if (p is None or p['policy'] not in DROP_IN_POLICIES or p['site']!=destination
            or p['activity']!=activity or 'paid_service_terms' in p
            or not _drop_in_eligible_member(world,p,actor_ref)):
        return None
    ref=active_drop_in_ref(p,now)
    if ref is None:return None
    bounds=drop_in_window(p,ref);remaining=p['places']-len(acts.get(ref,{}))
    if bounds[1]-now<2 or remaining<1 or actor_ref in acts.get(ref,{}):return None
    notice=drop_in_publication(world,p,now)
    if notice is None:return None
    context=drop_in_material_context(world,p)
    if material_context_requirements(p) and context is None:return None
    site=world['sites'][destination]
    if (not residence_entry_allowed(world,actor_ref,destination)
            or (site.get('access')!='public' and actor_ref not in _qualified_members(
                site,'admitted','INVALID_SITE_ADMISSION'))):return None
    gate=evaluate_material_conjunction(world,actor_ref,origin,'MOVE',
                                      object_ref=destination,recipient_ref=None)
    if gate['decision'] in ('BLOCKED','UNRESOLVED'):return None
    allowed,edge=route_available(world,origin,destination,'ACTOR')
    if not allowed:return None
    release=departure_release(world,actors,actor_ref,destination)
    if release is None:return None
    basis={'actor_ref':actor_ref,'origin':origin,'destination':destination,'activity':activity,
        'opening_clock':now,'program_ref':program_ref,'charter_digest':digest(p),
        'active_window_ref':ref,'active_window':list(bounds),'remaining_places':remaining,
        'notice_ref':notice['id'],'notice_digest':digest(notice),
        'route_ref':edge['id'] if edge else None,'route_digest':digest(edge) if edge else None,
        'move_gate_decision':gate['decision'],'move_gate_readset':copy(gate['readset']),
        'actual_departure_care_release':copy(release),
        **({'destination_material_context':context} if context is not None else {}),
        'not_arrival_or_future_body_or_destination_actor_gate_or_actual_attendance':True,
        'not_reserved_capacity_personal_knowledge_or_desire':True,'grade':GRADE}
    return {**basis,'id':stable_id('departable_to_free_drop_in',basis)}


def feasible_distinct_drop_in_openings(world,actors,location,actor_refs,program_ref,activity):
    """A bounded, independently feasible plurality at one material cut.

    Each person is checked separately through the same owner. Distinct
    potential participation must fit both the unallocated place count and
    the actual remaining opening ticks. This is not an allocation, schedule,
    prediction of serial feasibility after changes, or collective intention.
    """
    if (type(actor_refs) is not list or not 2<=len(actor_refs)<=8
            or any(type(a) is not str or not a.strip() or len(a)>160 for a in actor_refs)
            or len(set(actor_refs))!=len(actor_refs)):
        raise ValueError('DISTINCT_DROP_IN_INVALID_ACTORS')
    rows=[]
    for aid in sorted(actor_refs):
        row=feasible_drop_in_for_actor(world,actors,location,aid,program_ref,activity)
        if row is None:return None
        rows.append(row)
    common=('program_ref','charter_digest','activity','active_window_ref','active_window',
            'notice_ref','notice_digest','remaining_places')
    first=rows[0]
    if any(any(q[k]!=first[k] for k in common) for q in rows[1:]):
        raise ValueError('DISTINCT_DROP_IN_INCONSISTENT_OPENING')
    remaining_ticks=first['active_window'][1]-world['clock']
    if min(first['remaining_places'],remaining_ticks)<len(rows):return None
    return {**{k:copy(first[k]) for k in common},'actor_refs':sorted(actor_refs),
        'independent_feasibility_receipts':rows,'remaining_opening_ticks':remaining_ticks,
        'not_allocated_or_jointly_chosen_or_future_serial_success':True,
        'not_personal_knowledge_or_shared_purpose':True}


def settle_action(world,actors,attempt,loc):
    ps,offers,accepted,closed,acts=history(world);a=attempt.actor;op=attempt.action;ref=attempt.object_ref;other=attempt.target;now=world['clock'];t=now+1
    def blocked(reason):return {'status':'BLOCKED','outcome':reason}
    inspected=None;physical=None;service_claim_index=None
    p=drop_in_program(ps,ref)
    if p is not None:
        q=_drop_in_opening(world,actors,p,a,op,ref,other,loc,acts)
        if q['status']!='QUALIFIED':return q
        publication=q['publication'];context=q['context'];inspected=q['inspected']
        if q['physical'] is not None:
            from .material_objects import settle_ordinary_object
            physical=settle_ordinary_object(world,a,'ACTOR',loc,op,p['activity_object_ref'],p.get('activity_mark_form'))
            if physical['status']!='PERFORMED' or physical['receipt']!=q['physical']['receipt']:
                raise ValueError('OCCASION_QUALIFICATION_SETTLEMENT_DIVERGENCE')
        r=_drop_in_receipt(world,p,t,a,ref,publication,context,
            physical['receipt']['id'] if physical else None,q['service']['basis'] if q['service'] else None)
        if q['service'] is not None:
            from .labor_dependency import settle_compensated_service
            service_claim_index=settle_compensated_service(world,p,r,q['service'])
    elif op==OFFER:
        terms=_proposal_terms(ps,ref,offers,closed,a,other,t)
        if terms is None:return blocked('OCCASION_OFFER_UNAVAILABLE')
        p,start,end,prior=terms
        if (loc!=p['site'] or a not in p['participants'] or other not in p['participants'] or other==a
            or world['positions'].get(other)!=loc or t>=start):return blocked('OCCASION_OFFER_UNAVAILABLE')
        # Offer itself can occur without uptake; recipient access is separate.
        r=_offer_receipt(world,p,t,a,other,ref,start,end,prior)
    else:
        o=offers.get(ref)
        if o is None or ref in closed:return blocked('OCCASION_REFERENCE_UNAVAILABLE')
        p=ps[o['program']];parties={o['actor'],o['other']}
        if op in (ACCEPT,DECLINE):
            if (a!=o['other'] or other!=o['actor'] or loc!=p['site'] or world['positions'].get(other)!=loc
                or ref in accepted or not o['clock']<=now<o['start']):return blocked('OCCASION_RESPONSE_UNAVAILABLE')
            if op==ACCEPT and _reserved(p,o,offers,accepted,closed,t):return blocked('OCCASION_RESERVATION_CONFLICT')
        elif op==CANCEL:
            if a not in parties or other is not None or now>=o['end'] or (ref not in accepted and a!=o['actor']):return blocked('OCCASION_CANCELLATION_UNAVAILABLE')
        elif op==p['activity']:
            if (a not in parties or other is not None or ref not in accepted or loc!=p['site'] or not o['start']<=now<o['end']
                or a in acts.get(ref,{})):return blocked('OCCASION_ACTIVITY_UNAVAILABLE')
            if op=='INSPECT':
                inspected=inspection_object(world,actors[a],loc,p['activity_object_ref'])
                if inspected is None:return blocked('OCCASION_MATERIAL_OBJECT_UNAVAILABLE')
        else:return blocked('OCCASION_ACTIVITY_UNAVAILABLE')
        r=_receipt(world,p,t,a,op,ref,other,**({'actual_site':loc} if op==CANCEL else
            {'activity_object_ref':inspected['id']} if inspected is not None else {}))
    world.setdefault('ordinary_occasion_history',[]).append(r)
    return {'status':'PERFORMED','outcome':('SOLO_PRACTICE' if op in ('SING','PRACTICE') else 'BODY_RESTED' if op=='REST' else 'VISIBLE_MATERIAL_OBJECT_INSPECTED' if inspected is not None else 'ORDINARY_OCCASION_ACTIVITY_PERFORMED'),'receipt_ref':r['id'],**({'inspected_object':inspected} if inspected is not None else {}),
            **({'ordinary_object_act':physical} if physical is not None else {}),
            **({'paid_service_claim_index':service_claim_index} if service_claim_index is not None else {})}


def _received(world,actor,access,row,event_field,kind):
    """A source-addressed sign, not a read of the other's private decision."""
    from .artifact_activity import _received_path
    ev=[e for e in world['public_history'] if e.get('ordinary_occasion_ref')==row['id']]
    if len(ev)!=1:return False
    ref=ev[0].get(event_field)
    if ref is None:return False
    signs=[c for c in world['cues'] if c.get('id')==ref and c.get('kind')==kind
           and c.get('private_to')==actor['id'] and c.get('source_actor')==row['actor'] and c.get('clock')==row['clock']]
    if len(signs)!=1:return False
    c=signs[0]
    if row['operation']==OFFER:
        if (c.get('ordinary_occasion_offer_ref')!=row['id'] or c.get('occasion_terms')!=occasion_terms(row)
                or c.get('occasion_predecessor_ref')!=row.get('counteroffer_of')):return False
    elif (c.get('ordinary_occasion_offer_ref')!=row['offer_ref'] or c.get('ordinary_occasion_response_ref')!=row['id']
          or c.get('occasion_response')!=row['operation']):return False
    return any(q.get('id')==ref and q.get('kind')==kind for q in access.cues) or _received_path(actor,ref)


def occasion_alternatives(world,actor,access,option):
    """M1-facing, optional actor-owned named courses, never a global calendar.

    A named project is an authored/previously constituted premise. It is not
    inferred from a roster. A response needs actual actor-local sign access;
    the inviter's later activity needs the independently received response.
    A participant can still sing or rest outside the arrangement.
    """
    ps,offers,accepted,closed,acts=history(world);a=actor['id'];now=world['clock'];op=option['action'];out=[]
    if op not in OPERATIONS|ACTIVITIES or a!=access.actor or now!=access.world_clock:return out
    present={c.get('source_actor') for c in access.cues if c.get('kind')=='coactor_present'}
    for base in option.get('practical_alternatives',[]):
        project=next((p for p in actor.get('projects',[]) if p['id']==base.get('project_id')),None)
        if project is None or op not in project.get('means',[]) or project.get('status','active')!='active':continue
        p=ps.get(project.get('ordinary_occasion_program_ref'));other=project.get('ordinary_occasion_partner_ref')
        if p is None or p['policy'] in DROP_IN_POLICIES or a not in p['participants'] or other not in p['participants'] or other==a:continue
        choices=[]
        if op==OFFER and other in present and access.location==p['site']:
            if now+1<p['start']:choices.append((p['id'],other))
            if p['policy']==FLEX_POLICY:
                # Optional actor-owned preferences supplement bounded positive
                # affordances; they do not become another person's obligations.
                for request in available_window_requests(p,now,project.get('ordinary_occasion_window_preferences',[])):
                    choices.append((request,other))
        for ref,o in offers.items():
            if ref in closed or o['program']!=p['id'] or {a,other}!={o['actor'],o['other']}:continue
            own_invite=o['actor']==a;agreement=accepted.get(ref)
            known_offer=own_invite or _received(world,actor,access,o,'occasion_offer_cue_ref','addressed_ordinary_occasion_offer')
            if not known_offer:continue
            if op in (ACCEPT,DECLINE) and not own_invite and agreement is None and other in present and access.location==p['site'] and now<o['start']:
                choices.append((ref,other))
            known_agreement=agreement and (not own_invite or _received(world,actor,access,agreement,'occasion_response_cue_ref','addressed_ordinary_occasion_response'))
            if op==CANCEL and (own_invite or known_agreement) and now<o['end']:
                choices.append((ref,None))
            if op==p['activity'] and known_agreement and access.location==p['site'] and o['start']<=now<o['end'] and a not in acts.get(ref,{}):
                if op!='INSPECT' or inspection_object(world,actor,access.location,p['activity_object_ref']) is not None:
                    choices.append((ref,None))
        for ref,target in sorted(set(choices)):
            row=copy(base);row.update(grounds_status='ACTOR_LOCAL_ORDINARY_OCCASION_COURSE',binding_status='OWN_SITUATED_COURSE_NOT_ASSENT_OR_SUCCESS',
                option_id=stable_id('occasion_option',{'base':base['option_id'],'ref':ref,'clock':now}),
                world_request={'operation':op,'addressed_party_ref':target,'material_object_ref':ref})
            terms=offer_terms(ps,ref) if op==OFFER else None
            terms=(occasion_terms(terms[0],terms[1],terms[2]) if terms else
                   occasion_terms(offers[ref]))
            row['occasion_terms']=terms
            out.append(row)
    return out[:24]


def posted_occasion(world,notice):
    """Publicly offered terms, distinct from the institution's private charter."""
    from .practical_inquiry import notices_present
    matches=[n for n in notices_present(world,notice.get('location'),world['clock']) if n['id']==notice.get('id')]
    if len(matches)!=1 or matches[0]!=notice:return None
    ps=charters(world)
    rows=[p for p in ps.values() if p.get('public_notice_ref')==notice['id'] and p['site']==notice['location']]
    if len(rows)!=1:return None
    p=rows[0];terms=occasion_terms(p)
    if notice.get('ordinary_occasion_terms')!=terms:return None
    return p,terms


def _own_notice_terms(world,actor,notice,terms,*,require_public_at_receipt=False):
    if not require_public_at_receipt:
        from .artifact_activity import _received_path
    a=actor['id'];ref=notice['id']
    for ev in world.get('public_history',[]):
        if ev.get('actor')!=a or ev.get('action')!='INSPECT' or ev.get('status')!='PERFORMED' or ev.get('inspected_public_notice_ref')!=ref:continue
        if require_public_at_receipt:
            at=ev['clock']-1;finish=notice.get('effective_until')
            if not notice.get('effective_from',0)<=at or (finish is not None and at>finish):continue
        cue_ref=ev.get('primary_occurrence_cue_ref')
        cues=[c for c in world['cues'] if c.get('id')==cue_ref and c.get('source_actor')==a and c.get('private_to')==a
              and c.get('kind')=='performed_inspect' and c.get('clock')==ev['clock'] and c.get('public_notice_ref')==ref
              and c.get('public_occasion_terms')==terms]
        if len(cues)!=1:continue
        if require_public_at_receipt:
            if _personally_lived_occurrence(world,actor,ev,'INSPECT',notice['location']) is not None:return True
        elif _received_path(actor,cue_ref,'INSPECT'):return True
    return False


def _public_occasion_options(world,actor,access,operation,present):
    from .practical_inquiry import notices_present
    a=actor['id'];now=world['clock'];out=[]
    visible={c.get('public_notice_ref') for c in access.cues if c.get('kind')=='public_notice_visible'}
    current=notices_present(world,access.location,now)
    published={n['id']:n for n in current}
    # A past actual own receipt can support later attendance even when the
    # notice itself is gone from immediate perception. Do not project the
    # terms of an expired uninspected notice to anyone.
    drop_ins={}
    for p in charters(world).values():
        if p['policy'] not in DROP_IN_POLICIES or p['site']!=access.location or now>=drop_in_final_end(p):continue
        n=drop_in_publication(world,p,now)
        if n is None:continue
        published[n['id']]=n
        drop_ins[n['id']]=p
    for notice in sorted(published.values(),key=lambda n:n['id']):
        p=drop_ins.get(notice['id'])
        if p is None:
            advertised=posted_occasion(world,notice)
            if advertised is None:continue
            p,terms=advertised
        else:terms=occasion_terms(p)
        own=_own_notice_terms(world,actor,notice,terms,require_public_at_receipt=p['policy'] in DROP_IN_POLICIES)
        choices=[]
        if p['policy'] in DROP_IN_POLICIES:
            if now>=drop_in_final_end(p):continue
            if operation=='INSPECT' and not own and notice['id'] in visible and now+1<drop_in_final_end(p):
                choices.append((notice['id'],None,None))
            elif own and operation==p['activity']:
                # Do not project the private eligible roster, another's
                # attendance or remaining capacity. Actual owner settles.
                ref=active_drop_in_ref(p,now)
                if ref is not None:
                    prior=[q for q in world.get('ordinary_occasion_history',[]) if q.get('offer_ref')==ref and q.get('actor')==a]
                    if not prior and (operation not in ({'INSPECT'}|MATERIAL_PLAY_ACTIVITIES) or inspection_object(world,actor,access.location,p['activity_object_ref']) is not None):
                        choices.append((ref,None,occasion_terms(p,*drop_in_window(p,ref))))
        elif now+2>=p['end']:continue
        elif operation=='INSPECT' and not own and notice['id'] in visible:
            choices.append((notice['id'],None,None))
        elif operation==OFFER and own:
            # Current own encountered public terms; no other person's private
            # admission, calendar or willingness is exposed by the candidate.
            for ref in available_window_requests(p,now):
                _,start,end=offer_terms({p['id']:p},ref)
                for other in sorted(present-{None,a}):choices.append((ref,other,occasion_terms(p,start,end)))
        for ref,other,particular in choices:
            # An actual posted material activity can recruit an already
            # acquired particular object investment. Only the actor's own
            # received terms identify the object, and only actor-local
            # investments enter; no private roster or future outcome.
            invested={}
            if (own and particular is not None and operation in MATERIAL_PLAY_ACTIVITIES
                    and type(p.get('activity_object_ref')) is str):
                obj=p['activity_object_ref']
                rows=[q for q in actor.get('material_investments',[]) if q.get('actor')==a
                    and q.get('material_object_ref')==obj and q.get('status')=='ACTIVE']
                if rows:
                    directions=sorted({q['orientation'] for q in rows})
                    invested={'acquired_object_orientations':directions,
                        'source_investment_refs':[q['id'] for q in rows],
                        'opposed_object_orientation_unresolved':'SUSTAIN' in directions and 'WITHHOLD' in directions,
                        'invested_occasion_object_ref':obj,
                        'not_a_world_permission_or_actor_self_report':True}
            out.append({'option_id':stable_id('posted_occasion_option',{'actor':a,'clock':now,'operation':operation,'notice':notice['id'],'request':ref,'other':other}),
                'actor':a,'as_of_clock':now,'operation':operation,'project_id':None,
                'grounds_status':'ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION',
                'binding_status':'PERSONAL_SOURCE_NOT_ASSENT_OR_SUCCESS',
                'occasion_basis':'OWN_INSPECTED_PUBLIC_TERMS' if own else 'VISIBLE_PUBLIC_NOTICE_NOT_YET_READ',
                'occasion_notice_ref':notice['id'],
                **invested,
                **({'occasion_terms':particular} if particular else {}),
                **({'prior_own_lived_occasion_refs':[q['id'] for q in
                    personally_lived_drop_in_participation(world,actor,p['id'])[-8:]],
                    'prior_own_participation_not_future_willingness':True}
                   if p['policy'] in DROP_IN_POLICIES and own and particular is not None else {}),
                'world_request':{'operation':operation,'addressed_party_ref':other,'material_object_ref':ref},
                'anticipated_difference':None,'beneficiary_as_apprehended':None,'priority':None,
                'not_actor_self_account':True,'not_world_outcome':True,'source_grade':GRADE})
    return out[:24]



def _personally_lived_occurrence(world,actor,ev,op,site):
    """Exact owner-local receipt join, independent of any M1 admission."""
    aid=actor['id'];cue_ref=ev.get('primary_occurrence_cue_ref');clock=ev.get('clock')
    if ev.get('actor')!=aid or ev.get('action')!=op or ev.get('status')!='PERFORMED':return None
    signs=[c for c in world['cues'] if c.get('id')==cue_ref and c.get('kind')=='performed_'+op.lower()
        and c.get('source_actor')==aid and c.get('clock')==clock and c.get('location')==site]
    if type(cue_ref) is not str or len(signs)!=1:return None
    paths=[q for q in actor.get('evidence_paths',[]) if q.get('own_action')==op and cue_ref in q.get('received_cue_refs',[])]
    if len(paths)!=1:return None
    path=paths[0];event=path.get('event');experience=path.get('experience_ref')
    if not all(type(x) is str and x for x in (event,experience)):return None
    participation=[q for q in actor.get('participation_history',[])
        if q.get('actor')==aid and q.get('event_ref')==event and q.get('experience_ref')==experience
        and q.get('own_attempted_operation')==op and q.get('own_status')=='PERFORMED'
        and q.get('experienced_clock')==clock and cue_ref in q.get('received_cue_refs',[])]
    episodes=[q for q in actor.get('lived_genesis_episodes',[])
        if q.get('actor')==aid and q.get('event_ref')==event and q.get('experience_ref')==experience
        and q.get('clock')==clock and q.get('location')==site
        and q.get('actor_felt_attempt')==op and q.get('unfinished_own_activity') is False
        and cue_ref in q.get('received_sign_refs',[])]
    if len(participation)!=1 or len(episodes)!=1:return None
    q=participation[0];e=episodes[0]
    if (q.get('id')!=stable_id('participation',{'actor':aid,'event':event,'experience':experience,'operation':op})
            or e.get('id')!=stable_id('personally_lived_genesis_episode',{'actor':aid,'event':event,'experience':experience})):
        return None
    return {'event_ref':event,'experience_ref':experience,'perceived_cue_ref':cue_ref,
        'participation_ref':q['id'],'episode_ref':e['id'],
        'participation_digest':digest(q),'episode_digest':digest(e)}


def elapsed_drop_in_result(world,program_ref,window_ref,location,activity):
    """Exact bounded institutional result, not a personal missed experience.

    A previously published finite window can have zero or more independently
    enacted contributions. Empty capacity does NOT establish that the occasion
    remained physically available, that anyone knew of it, or why no one came.
    No roster, synthetic absence event, actual-use inference or new scheduler.
    """
    ps,_,_,_,acts=history(world)
    p=ps.get(program_ref)
    if (p is None or p['policy'] not in DROP_IN_POLICIES
            or p['site']!=location or p['activity']!=activity
            or drop_in_program(ps,window_ref)!=p):
        return None
    bounds=drop_in_window(p,window_ref)
    if bounds is None or world['clock']<bounds[1]:return None
    # The public terms must have been issued by the actual opening, rather
    # than reconstructed from a later publication or a present charter alone.
    notice=drop_in_publication(world,p,bounds[0])
    if notice is None:return None
    rows=sorted(acts.get(window_ref,{}).values(),key=lambda r:(r['clock'],r['id']))
    result={'program_ref':program_ref,'charter_digest':digest(p),
        'window_ref':window_ref,'from_clock':bounds[0],'through_clock':bounds[1],
        'site':location,'activity':activity,'notice_ref':notice['id'],
        'notice_digest':digest(notice),'chartered_places':p['places'],
        'actual_performed_count':len(rows),'unfilled_chartered_places':p['places']-len(rows),
        'performed_receipts':[{'ref':r['id'],'digest':digest(r)} for r in rows],
        'not_continuous_feasibility_or_personal_absence_or_refusal':True,
        'not_motive_or_personal_reception':True,'grade':GRADE}
    return {**result,'id':stable_id('elapsed_drop_in_result',result)}


def personally_lived_drop_in_participation(world,actor,program_ref):
    """Join independently settled attendance to this actor's actual receipt.

    Recurrence of public windows, other attendances and missed opportunities
    are not episodes of this person's life. This read has no private roster,
    no invented refusal, no inferred enjoyment and no developmental write.
    """
    ps,_,_,_,acts=history(world);p=ps.get(program_ref)
    if p is None or p['policy'] not in DROP_IN_POLICIES:return []
    aid=actor['id'];out=[]
    for ref,performances in sorted(acts.items()):
        row=performances.get(aid)
        if row is None or row['program']!=program_ref:continue
        events=[e for e in world['public_history'] if e.get('ordinary_occasion_ref')==row['id']]
        if len(events)!=1:continue
        own=_personally_lived_occurrence(world,actor,events[0],row['operation'],row['site'])
        if own is None:continue
        basis={'actor':aid,'program_ref':program_ref,'operation':row['operation'],'site':row['site'],
            'window_ref':ref,'clock':row['clock'],'settled_occasion_ref':row['id'],
            **own,'no_automatic_motive_or_enjoyment':True,'grade':GRADE}
        basis['id']=stable_id('personally_lived_drop_in_participation',basis)
        out.append(basis)
    return sorted(out,key=lambda q:(q['clock'],q['id']))



def actual_care_mediated_drop_in(world,actor_ref,program_ref,window_ref,max_crossing_gap):
    """Exact enacted participation following the actor's care-released departure.

    The preceding actual MOVE must be the last crossing before the cultural
    act, its destination must be that occasion's site, and its recorded care
    release must replay through the incumbent mobility owner. This qualifies
    a material enabling relation at departure, NOT ongoing care after it or
    the actor's felt causal explanation, purpose of moving, or new motive.
    """
    from .ordinary_mobility import _network
    if type(max_crossing_gap) is not int or not 1<=max_crossing_gap<=32:
        raise ValueError('CARE_CULTURAL_INVALID_CROSSING_GAP')
    ps,_,_,_,acts=history(world)
    p=ps.get(program_ref);row=acts.get(window_ref,{}).get(actor_ref)
    if (p is None or p['policy'] not in DROP_IN_POLICIES or row is None
            or row['program']!=program_ref):return None
    if _network(world) is None:return None
    prior=[r for r in world.get('ordinary_mobility_history',[])
           if r['clock']<row['clock'] and (r['participant']==actor_ref or r.get('dependent')==actor_ref)]
    if not prior:return None
    crossing=max(prior,key=lambda r:r['clock'])
    if (sum(r['clock']==crossing['clock'] for r in prior)!=1
            or crossing['mode']!='ACTOR' or crossing['participant']!=actor_ref
            or crossing.get('dependent') is not None or not crossing.get('care_release')
            or crossing['destination']!=row['site']
            or row['clock']-crossing['clock']>max_crossing_gap):return None
    moves=[e for e in world.get('public_history',[]) if e.get('actor')==actor_ref
           and e.get('clock')==crossing['clock'] and e.get('action')=='MOVE'
           and e.get('status')=='PERFORMED' and e.get('object_ref')==crossing['destination']]
    if len(moves)!=1:raise ValueError('CARE_CULTURAL_ACTUAL_MOVEMENT_SOURCE_DIVERGENCE')
    basis={'actor_ref':actor_ref,'program_ref':program_ref,'window_ref':window_ref,
           'site':row['site'],'operation':row['operation'],'performance_clock':row['clock'],
           'settled_occasion_ref':row['id'],'settled_occasion_digest':digest(row),
           'crossing_ref':crossing['id'],'crossing_digest':digest(crossing),
           'crossing_clock':crossing['clock'],'actual_move_event_digest':digest(moves[0]),
           'actual_departure_care_release':copy(crossing['care_release']),
           'not_continuous_care_or_actor_knowledge_of_causal_mediation':True,
           'not_motive_for_movement_or_attendance':True,'grade':GRADE}
    return {**basis,'id':stable_id('actual_care_mediated_drop_in',basis)}


def personally_lived_care_mediated_drop_in(world,actor,program_ref,window_ref,max_crossing_gap):
    """Join own actual experience to the material relation, without transfer
    of the analyst's knowledge of the care release into the person's psyche.
    """
    basis=actual_care_mediated_drop_in(world,actor['id'],program_ref,window_ref,max_crossing_gap)
    if basis is None:return None
    own=[q for q in personally_lived_drop_in_participation(world,actor,program_ref)
         if q['settled_occasion_ref']==basis['settled_occasion_ref'] and q['window_ref']==window_ref]
    if len(own)>1:raise ValueError('CARE_CULTURAL_OWN_RECEIPT_AMBIGUOUS')
    if not own:return None
    result={'actor':actor['id'],'own_participation_ref':own[0]['id'],
            'own_participation_digest':digest(own[0]),'own_experience_ref':own[0]['experience_ref'],
            'own_perceived_cue_ref':own[0]['perceived_cue_ref'],
            'material_relation_analyst_only':basis,
            'not_personally_received_care_or_formed_meaning':True,'grade':GRADE}
    return {**result,'id':stable_id('personally_lived_care_mediated_drop_in',result)}


def _dependent_arrival_at(world,crossing_ref,child,location,at,max_crossing_gap):
    """Last actual dependent crossing into this place, not generic proximity."""
    from .ordinary_mobility import actual_dependent_transport,_position_before
    if type(max_crossing_gap) is not int or not 1<=max_crossing_gap<=32:
        raise ValueError('DEPENDENT_CULTURAL_INVALID_CROSSING_GAP')
    actual=actual_dependent_transport(world,crossing_ref)
    if (actual is None or actual['child_ref']!=child or actual['destination']!=location
            or not 0<=at-actual['clock']<=max_crossing_gap
            or _position_before(world,child,at)!=location):return None
    if any(actual['clock']<row['clock']<=at and
           (row['participant']==child or row.get('dependent')==child)
           for row in world.get('ordinary_mobility_history',[])):return None
    return actual


def feasible_cultural_contact_after_dependent_arrival(world,actors,location,child_ref,other_ref,
                                                        crossing_ref,program_ref,activity,max_crossing_gap):
    """Actual prior relocation and present independent Other's opening.
    
    This does NOT require or confer the child's ability to perform the
    activity. Hearing, seeing, attending, remaining, willingness and any
    later personal effect are distinct, independently qualified matters.
    """
    child=actors.get(child_ref)
    if (child is None or child.get('id')!=child_ref or child.get('role')!='child'
            or child.get('location')!=location or child_ref==other_ref):return None
    arrival=_dependent_arrival_at(world,crossing_ref,child_ref,location,world['clock'],max_crossing_gap)
    if arrival is None:return None
    opening=feasible_drop_in_for_actor(world,actors,location,other_ref,program_ref,activity)
    if opening is None:return None
    basis={'child_ref':child_ref,'other_ref':other_ref,'site':location,'clock':world['clock'],
           'actual_dependent_arrival':arrival,'independent_other_opening':opening,
           'not_child_performance_or_other_future_act_or_sensory_receipt':True,'grade':GRADE}
    return {**basis,'id':stable_id('feasible_cultural_contact_after_dependent_arrival',basis)}


def actual_cultural_contact_after_dependent_arrival(world,child_ref,other_ref,crossing_ref,
                                                    program_ref,window_ref,max_crossing_gap):
    """Independent Other actually acts during the child's post-arrival stay.
    A material occasion for contact is not the child's personal experience.
    """
    if child_ref==other_ref:return None
    ps,_,_,_,acts=history(world);p=ps.get(program_ref)
    row=acts.get(window_ref,{}).get(other_ref)
    if (p is None or p['policy'] not in DROP_IN_POLICIES or row is None
            or row['program']!=program_ref or row['actor']!=other_ref):return None
    t=row['clock'];site=row['site']
    arrival=_dependent_arrival_at(world,crossing_ref,child_ref,site,t-1,max_crossing_gap)
    if arrival is None:return None
    if _dependent_arrival_at(world,crossing_ref,child_ref,site,t,max_crossing_gap) is None:return None
    events=[e for e in world.get('public_history',[]) if e.get('ordinary_occasion_ref')==row['id']]
    if len(events)!=1:raise ValueError('DEPENDENT_CULTURAL_OCCURRENCE_AMBIGUOUS')
    ev=events[0];signs=[q for q in world.get('cues',[]) if q.get('id')==ev.get('primary_occurrence_cue_ref')]
    if (ev.get('clock')!=t or ev.get('actor')!=other_ref or ev.get('action')!=row['operation']
            or ev.get('status')!='PERFORMED' or len(signs)!=1 or signs[0].get('clock')!=t
            or signs[0].get('location')!=site or signs[0].get('source_actor')!=other_ref
            or signs[0].get('kind')!='performed_'+row['operation'].lower()):
        raise ValueError('DEPENDENT_CULTURAL_ACTUAL_SOURCE_DIVERGENCE')
    basis={'child_ref':child_ref,'other_ref':other_ref,'site':site,'performance_clock':t,
           'program_ref':program_ref,'window_ref':window_ref,'operation':row['operation'],
           'actual_dependent_arrival':arrival,'settled_occasion_ref':row['id'],
           'settled_occasion_digest':digest(row),'occurrence_digest':digest(ev),
           'other_outward_sign_ref':signs[0]['id'],'other_outward_sign_digest':digest(signs[0]),
           'not_child_activity_or_personal_perception_or_shared_purpose':True,'grade':GRADE}
    return {**basis,'id':stable_id('actual_cultural_contact_after_dependent_arrival',basis)}


def read_lived_cultural_contact_after_dependent_arrival(ledger,child_ref,other_ref,crossing_ref,
                                                        program_ref,window_ref,max_crossing_gap,*,world_id='w1'):
    """Retain two distinct personal histories: being carried and the Other's act.
    The existing own cultural-contact reader alone qualifies the latter.
    """
    from .ordinary_mobility import read_lived_dependent_transport
    version,w=ledger.world(world_id)
    actual=actual_cultural_contact_after_dependent_arrival(w,child_ref,other_ref,crossing_ref,
                                                           program_ref,window_ref,max_crossing_gap)
    if actual is None:return None
    arrival=read_lived_dependent_transport(ledger,crossing_ref,world_id=world_id)
    t=actual['performance_clock']
    course=read_personally_received_cultural_contacts(ledger,child_ref,t-1,t,world_id=world_id)
    if ledger.world(world_id)[0]!=version or arrival['ledger_cut']!=course['ledger_cut']:
        raise ValueError('DEPENDENT_CULTURAL_LEDGER_CUT_CHANGED')
    hits=[q for q in course['contacts'] if q['other_as_received']==other_ref
          and q['clock']==t and q['received_sign_ref']==actual['other_outward_sign_ref']
          and q['objective_source_analyst_only']['settled_occasion_ref']==actual['settled_occasion_ref']]
    if len(hits)>1:raise ValueError('DEPENDENT_CULTURAL_OWN_CONTACT_AMBIGUOUS')
    basis={'actor':child_ref,'actual_material_course_analyst_only':actual,'own_transport_receipt':arrival,
           'own_received_cultural_contact':hits[0] if hits else None,'ledger_cut':course['ledger_cut'],
           'personal_contact_status':('QUALIFIED_OWN_RECEIVED_OTHER_ACT' if hits else
                                      'NO_QUALIFIED_OTHER_SIGN_NOT_NO_EXPERIENCE'),
           'not_shared_purpose_or_acquired_valuation_or_child_authored_travel':True,'grade':GRADE}
    return {**basis,'id':stable_id('lived_cultural_contact_after_dependent_arrival',basis)}


def read_personally_received_cultural_contacts(ledger,actor_id,start_clock,end_clock,*,world_id='w1',maximum_segments=256):
    """Particular Other's enacted cultural contribution, personally received.

    The public performance locates the objective source; the actor's own
    detailed receipt, not co-location or a charter roster, qualifies contact.
    This is a source read for formation, not friendship, shared purpose,
    awareness of institutional membership, or a new memory write.
    """
    from .ordinary_life import read_actor_lived_course
    course=read_actor_lived_course(ledger,actor_id,start_clock,end_clock,
        world_id=world_id,maximum_segments=maximum_segments)
    with ledger.tx():
        if ledger.verify_chain()['last_hash']!=course['ledger_cut']:
            raise ValueError('CULTURAL_CONTACT_LEDGER_CUT_CHANGED')
        _,world=ledger.world(world_id);_,actor=ledger.actor(actor_id)
        ps,_,_,_,acts=history(world)
        events_by_ref={}
        for ev in world['public_history']:
            if ev.get('ordinary_occasion_ref') is not None:
                events_by_ref.setdefault(ev['ordinary_occasion_ref'],[]).append(ev)
        received={}
        for seg in course['timeline']:
            if seg['kind']!='OWN_DETAILED_RECEIPT':continue
            for sign in seg['received_sign_sources']:
                if sign['source_actor'] not in (None,actor_id):
                    received.setdefault((seg['end_clock'],sign['ref']),[]).append((seg,sign))
        own={}
        for pid,p in ps.items():
            if p['policy'] in DROP_IN_POLICIES:
                for basis in personally_lived_drop_in_participation(world,actor,pid):
                    own.setdefault(basis['window_ref'],[]).append(basis)
        # Source-specific earlier participation across windows, not mere
        # co-attendance. An identical mark made by somebody else is not own.
        own_by_act={}
        for performances in acts.values():
            for row in performances.values():
                if row['actor']!=actor_id or not row.get('ordinary_object_act_ref'):continue
                matches=[b for b in own.get(row['offer_ref'],[])
                         if b['settled_occasion_ref']==row['id']]
                if len(matches)>1:raise ValueError('CULTURAL_CONTACT_OWN_SOURCE_AMBIGUOUS')
                if matches:own_by_act[row['ordinary_object_act_ref']]=matches[0]
        contacts=[]
        for ref,performances in acts.items():
            for other,row in performances.items():
                if other==actor_id or ps[row['program']]['policy'] not in DROP_IN_POLICIES:continue
                events=events_by_ref.get(row['id'],[])
                if len(events)!=1:raise ValueError('CULTURAL_CONTACT_OCCURRENCE_AMBIGUOUS')
                cue=events[0].get('primary_occurrence_cue_ref')
                if cue is None:continue
                hits=received.get((row['clock'],cue),[])
                if len(hits)>1:raise ValueError('CULTURAL_CONTACT_RECEIPT_AMBIGUOUS')
                if not hits:continue
                seg,sign=hits[0]
                if (sign['source_actor']!=other or sign['kind']!='performed_'+row['operation'].lower()
                        or seg['location']!=row['site']):
                    continue
                received_material=None
                if row['operation'] in MATERIAL_PLAY_ACTIVITIES:
                    # Only the actual material sign retained in the personal
                    # receipt, not the present face or an analyst's object history.
                    q=sign.get('received_material_change')
                    if (type(q) is not dict
                            or q.get('object_ref_as_received')!=ps[row['program']]['activity_object_ref']
                            or q.get('act_ref_as_received')!=row.get('ordinary_object_act_ref')
                            or type(q.get('surface_as_received')) is not dict):
                        continue
                    received_material=copy(q)
                earlier=[b['id'] for b in own.get(ref,[]) if b['clock']<row['clock']]
                prior_mark=None
                if row['operation']=='ERASE_OBJECT_MARK' and received_material is not None:
                    from .material_objects import ordinary_erased_mark_origin
                    lineage=ordinary_erased_mark_origin(world,received_material['object_ref_as_received'],
                                                         row['ordinary_object_act_ref'])
                    if (lineage is not None and lineage['origin_participant_kind']=='ACTOR'
                            and lineage['origin_participant']==actor_id
                            and lineage['erasure_participant_kind']=='ACTOR'
                            and lineage['erasure_participant']==other
                            and lineage['origin_act_ref'] in own_by_act):
                        own_mark=own_by_act[lineage['origin_act_ref']]
                        if own_mark['clock']!=lineage['origin_clock']:
                            raise ValueError('CULTURAL_CONTACT_PRIOR_MARK_CLOCK_DIVERGENCE')
                        prior_mark={'material_lineage':lineage,'own_prior_lived_participation_ref':own_mark['id'],
                            'own_prior_settled_occasion_ref':own_mark['settled_occasion_ref'],
                            'not_actor_recognition_of_own_mark_or_new_end':True}
                contact={'actor':actor_id,'other_as_received':other,
                    'clock':row['clock'],'received_sign_ref':cue,
                    'received_modality':sign['modality'],'own_experience_ref':seg['experience_ref'],
                    'own_detailed_receipt_ref':seg['id'],
                    'objective_source_analyst_only':{'settled_occasion_ref':row['id'],
                        'program_ref':row['program'],'window_ref':ref},
                    'prior_own_lived_participation_refs':earlier,
                    **({'received_material_change':received_material} if received_material is not None else {}),
                    **({'own_prior_mark_erasure_basis_analyst_only':prior_mark} if prior_mark is not None else {}),
                    'not_shared_intention_affiliation_or_relation_formation':True,'grade':GRADE}
                contact['id']=stable_id('personally_received_cultural_contact',contact)
                contacts.append(contact)
                if len(contacts)>maximum_segments:raise ValueError('CULTURAL_CONTACT_QUERY_TOO_BROAD')
        return {'actor':actor_id,'ledger_cut':course['ledger_cut'],'start_clock':start_clock,
            'end_clock':end_clock,'contacts':sorted(contacts,key=lambda q:(q['clock'],q['id'])),
            'not_exhaustive_social_history':True,'grade':GRADE}


def _own_performed(world,actor,row):
    from .artifact_activity import _received_path
    events=[e for e in world['public_history'] if e.get('ordinary_occasion_ref')==row['id']]
    return (row['actor']==actor['id'] and len(events)==1 and
            _received_path(actor,events[0].get('primary_occurrence_cue_ref'),row['operation']))


def preproject_occasion_alternatives(world,actor,access,operation):
    """First possible ordinary participation without a preinstalled project.

    Exact addressed signs or personally enacted conduct qualify this course;
    global reservations, other histories and institutional rosters are not
    projected. An option is neither a motive nor independent world settlement.
    """
    from .organism import eligible
    a=actor['id'];now=world['clock'];loc=access.location
    if (operation not in OPERATIONS|ACTIVITIES|{'INSPECT'} or a!=access.actor
            or access.world_clock!=now or world['positions'].get(a)!=loc
            or not eligible(actor['body'],operation)[0]):return []
    ps,offers,accepted,closed,acts=history(world)
    present={c.get('source_actor') for c in access.cues if c.get('kind')=='coactor_present'}
    out=_public_occasion_options(world,actor,access,operation,present) if operation in ACTIVITIES else []
    if operation==OFFER:
        for ref,o in sorted(offers.items()):
            decline=closed.get(ref);p=ps[o['program']];other=o['actor']
            if (a!=o['other'] or decline is None or decline['operation']!=DECLINE
                    or p['policy']!=FLEX_POLICY or loc!=p['site'] or other not in present
                    or not _own_performed(world,actor,decline)
                    or not _received(world,actor,access,o,'occasion_offer_cue_ref','addressed_ordinary_occasion_offer')):continue
            for proposed in available_window_requests(p,now):
                _,start,end=offer_terms(ps,proposed);request=counter_request(ref,start,end)
                if _proposal_terms(ps,request,offers,closed,a,other,now+1) is None:continue
                out.append({'option_id':stable_id('preproject_counter_option',{'actor':a,'clock':now,'request':request}),
                    'actor':a,'as_of_clock':now,'operation':OFFER,'project_id':None,
                    'grounds_status':'ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION',
                    'binding_status':'PERSONAL_SOURCE_NOT_ASSENT_OR_SUCCESS',
                    'occasion_basis':'OWN_DECLINE_AND_RECEIVED_INVITATION',
                    'occasion_predecessor_ref':ref,'occasion_terms':occasion_terms(p,start,end),
                    'world_request':{'operation':OFFER,'addressed_party_ref':other,'material_object_ref':request},
                    'anticipated_difference':None,'beneficiary_as_apprehended':None,'priority':None,
                    'not_actor_self_account':True,'not_world_outcome':True,'source_grade':GRADE})
        return (out+_public_occasion_options(world,actor,access,operation,present))[:24]
    for ref,o in sorted(offers.items()):
        if ref in closed or a not in (o['actor'],o['other']):continue
        inviter=a==o['actor'];other=o['other'] if inviter else o['actor'];p=ps[o['program']]
        agreement=accepted.get(ref)
        own_invitation=inviter and _own_performed(world,actor,o)
        received_invitation=not inviter and _received(world,actor,access,o,'occasion_offer_cue_ref','addressed_ordinary_occasion_offer')
        own_acceptance=agreement and not inviter and _own_performed(world,actor,agreement)
        received_acceptance=agreement and own_invitation and _received(world,actor,access,agreement,'occasion_response_cue_ref','addressed_ordinary_occasion_response')
        known_agreement=own_acceptance or received_acceptance
        target=None;basis=None
        if (operation in (ACCEPT,DECLINE) and received_invitation and not agreement
                and other in present and loc==p['site'] and now<o['start']):
            target=other;basis='PERSONALLY_RECEIVED_INVITATION'
        elif operation==CANCEL and (own_invitation or known_agreement) and now<o['end']:
            basis='OWN_INVITATION_OR_KNOWN_AGREEMENT'
        elif (operation==p['activity'] and known_agreement and loc==p['site']
                and o['start']<=now<o['end'] and a not in acts.get(ref,{})):
            if operation=='INSPECT' and inspection_object(world,actor,loc,p['activity_object_ref']) is None:continue
            basis='OWN_PERFORMED_ACCEPTANCE' if own_acceptance else 'PERSONALLY_RECEIVED_ACCEPTANCE'
        if basis is None:continue
        out.append({'option_id':stable_id('preproject_occasion_option',{'actor':a,'clock':now,'operation':operation,'offer':ref,'basis':basis}),
            'actor':a,'as_of_clock':now,'operation':operation,'project_id':None,
            'grounds_status':'ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION',
            'binding_status':'PERSONAL_SOURCE_NOT_ASSENT_OR_SUCCESS',
            'occasion_basis':basis,'occasion_terms':occasion_terms(o),
            'world_request':{'operation':operation,'addressed_party_ref':target,'material_object_ref':ref},
            'anticipated_difference':None,'beneficiary_as_apprehended':None,'priority':None,
            'not_actor_self_account':True,'not_world_outcome':True,'source_grade':GRADE})
    return out[:24]


def compensated_project_alternatives(actor,rows,alternatives):
    """Offer an encountered paid means to an independently eligible project.

    A real paid occasion may serve an already constituted nonpecuniary end.
    Neither a matching means nor a wage implies why the actor would choose it.
    No new project, new legal permission, private roster or guaranteed income.
    """
    out=[]
    for row in rows:
        terms=row.get('occasion_terms',{})
        if 'paid_service_terms' not in terms:continue
        for base in alternatives:
            if (base.get('grounds_status')!='AVAILABLE_SINGLE_PROJECT_COURSE'
                    or base.get('project_id') is None or base.get('actor')!=actor['id']
                    or base.get('operation')!=row['operation']
                    or base.get('world_request',{}).get('material_object_ref') is not None
                    or base.get('world_request',{}).get('addressed_party_ref') is not None):continue
            project=next((p for p in actor.get('projects',[]) if p.get('id')==base['project_id']
                         and p.get('status','active')=='active'),None)
            if project is None or row['operation'] not in project.get('means',[]):continue
            q=copy(base);q.update(
                option_id=stable_id('compensated_project_option',{'base':base['option_id'],'occasion':row['option_id']}),
                grounds_status='ACTOR_LOCAL_COMPENSATED_PROJECT_COURSE',
                binding_status='OWN_PUBLIC_TERMS_AND_AVAILABLE_PROJECT_NOT_ASSENT_OR_SUCCESS',
                world_request=copy(row['world_request']),occasion_terms=copy(terms),
                occasion_notice_ref=row['occasion_notice_ref'],
                underlying_occasion_option_ref=row['option_id'],
                underlying_project_option_ref=base['option_id'],
                project_not_identical_to_wage_purpose=True,
                not_world_outcome=True)
            out.append(q)
    return out[:24]
