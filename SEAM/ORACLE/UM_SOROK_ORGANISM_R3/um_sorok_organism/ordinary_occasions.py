"""Finite noninstrumental cultural occasions, independent of actual attendance.

An agreed occasion is a real social condition, not a common psyche, a promise
of performance, or a schedule of fictitious experiences. Existing world time,
body operations, structural gates and actor policy remain authoritative.
"""
from .types import GRADE,stable_id,digest,copy

POLICY='SOURCEFREE_ORDINARY_OCCASIONS_R1'
FLEX_POLICY='SOURCEFREE_ORDINARY_OCCASIONS_R2_FLEXIBLE_WINDOW'
WINDOW_PREFIX='ordinary-window:'
OFFER='OFFER_ORDINARY_OCCASION'; ACCEPT='ACCEPT_ORDINARY_OCCASION'
DECLINE='DECLINE_ORDINARY_OCCASION'; CANCEL='CANCEL_ORDINARY_OCCASION'
OPERATIONS=frozenset((OFFER,ACCEPT,DECLINE,CANCEL))
ACTIVITIES=frozenset(('SING','REST'))


def charters(world):
    rows=world.get('ordinary_occasion_charters',{})
    if type(rows) is not dict:raise ValueError('OCCASION_INVALID_CHARTERS')
    for k,p in rows.items():
        if (type(p) is not dict or set(p)!={'id','policy','source_ref','site','activity','participants','places','start','end'}
            or type(k) is not str or not k or p['id']!=k or p['policy'] not in (POLICY,FLEX_POLICY)
            or type(p['source_ref']) is not str or not p['source_ref'] or p['site'] not in world['sites']
            or p['activity'] not in ACTIVITIES or type(p['participants']) is not list
            or any(type(a) is not str or a not in world['positions'] for a in p['participants'])
            or len(set(p['participants']))!=len(p['participants']) or type(p['places']) is not int
            or not 1<=p['places']<=32 or type(p['start']) is not int or type(p['end']) is not int
            or not 1<=p['start']<p['end']<=1000000):raise ValueError('OCCASION_INVALID_CHARTER')
    return rows


def window_request(program,start,end):
    """An independently selected proposal, not a reservation or new charter."""
    if type(program) is not str or not program or type(start) is not int or type(end) is not int:
        raise ValueError('OCCASION_WINDOW_REQUEST_INVALID')
    return f'{WINDOW_PREFIX}{program}:{start}:{end}'


def offer_terms(ps,ref):
    """Resolve old exact-charter requests and opted-in particular proposals."""
    if type(ref) is not str:return None
    if ref in ps:
        p=ps[ref];return p,p['start'],p['end']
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


def gate_object_ref(world,attempt):
    """A chosen interval cannot evade the institution's charter-specific gate."""
    if attempt.action!=OFFER:return attempt.object_ref
    terms=offer_terms(charters(world),attempt.object_ref)
    return terms[0]['id'] if terms else attempt.object_ref


def _offer_receipt(world,p,t,a,other,request,start,end):
    extra={} if request==p['id'] else {'window_request_ref':request}
    return _receipt(world,p,t,a,OFFER,None,other,start=start,end=end,activity=p['activity'],**extra)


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
            obj=r.get('window_request_ref',p['id']);terms=offer_terms(ps,obj)
            if (terms is None or terms[0]!=p or a not in p['participants'] or other not in p['participants']
                or a==other or ref is not None or t>=terms[1]):
                raise ValueError('OCCASION_INVALID_OFFER')
            expected=_offer_receipt(world,p,t,a,other,obj,terms[1],terms[2])
            target=other
            offers[r['id']]=r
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
                expected=_receipt(world,p,t,a,op,ref,None);acts.setdefault(ref,{})[a]=r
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
    if set(events)-seen:raise ValueError('OCCASION_RECEIPT_MISSING')
    for ref,o in offers.items():
        due=o['end'] if ref in accepted else o['start']
        if ref not in closed and (now>due or now==due and not allow_due):raise ValueError('OCCASION_ELAPSE_MISSING')
    return ps,offers,accepted,closed,acts


def next_boundary(world,horizon):
    _,offers,accepted,closed,_=history(world);now=world['clock'];cuts=[]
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
    return attempt.action in ACTIVITIES and isinstance(attempt.object_ref,str) and attempt.object_ref.startswith('ordinary_occasion_')


def settle_action(world,actors,attempt,loc):
    ps,offers,accepted,closed,acts=history(world);a=attempt.actor;op=attempt.action;ref=attempt.object_ref;other=attempt.target;now=world['clock'];t=now+1
    def blocked(reason):return {'status':'BLOCKED','outcome':reason}
    if op==OFFER:
        terms=offer_terms(ps,ref)
        if terms is None:return blocked('OCCASION_OFFER_UNAVAILABLE')
        p,start,end=terms
        if (loc!=p['site'] or a not in p['participants'] or other not in p['participants'] or other==a
            or world['positions'].get(other)!=loc or t>=start):return blocked('OCCASION_OFFER_UNAVAILABLE')
        # Offer itself can occur without uptake; recipient access is separate.
        r=_offer_receipt(world,p,t,a,other,ref,start,end)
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
        else:return blocked('OCCASION_ACTIVITY_UNAVAILABLE')
        r=_receipt(world,p,t,a,op,ref,other,**({'actual_site':loc} if op==CANCEL else {}))
    world.setdefault('ordinary_occasion_history',[]).append(r)
    return {'status':'PERFORMED','outcome':('SOLO_PRACTICE' if op=='SING' else 'BODY_RESTED' if op=='REST' else 'ORDINARY_OCCASION_ACTIVITY_PERFORMED'),'receipt_ref':r['id']}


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
        if c.get('ordinary_occasion_offer_ref')!=row['id'] or c.get('occasion_terms')!={k:row[k] for k in ('activity','start','end')}:return False
    elif (c.get('ordinary_occasion_offer_ref')!=row['offer_ref'] or c.get('ordinary_occasion_response_ref')!=row['id']
          or c.get('occasion_response')!=row['operation']):return False
    return any(q.get('id')==ref and q.get('kind')==kind for q in access.cues) or _received_path(actor,ref)


def received_ordinary_occasion_choices(world,actor,access):
    """BG21 recipient-side exploratory courses, not installed interests or assent.
    
    C32 receives the existing H51 proposal on H52: exact OFFER interval,
    not the encompassing charter window, governs the response and activity.
    Later participation requires own actually selected performed acceptance.
    """
    if not world.get('ordinary_occasion_charters') or actor['id']!=access.actor or access.world_clock!=world['clock']:
        return []
    from .artifact_activity import _received_path
    from .organism import eligible
    ps,offers,accepted,closed,acts=history(world)
    a=actor['id'];now=world['clock'];out=[]
    present={c.get('source_actor') for c in access.cues if c.get('kind')=='coactor_present'}
    for ref,o in offers.items():
        if o['other']!=a or ref in closed:continue
        p=ps[o['program']];other=o['actor']
        if not _received(world,actor,access,o,'occasion_offer_cue_ref','addressed_ordinary_occasion_offer'):continue
        agreement=accepted.get(ref)
        if agreement is None:
            if other in present and access.location==p['site'] and now<o['start']:
                out.extend((op,ref,other) for op in (ACCEPT,DECLINE) if eligible(actor['body'],op)[0])
            continue
        ev=[e for e in world['public_history'] if e.get('ordinary_occasion_ref')==agreement['id']]
        if len(ev)!=1:continue
        cue=ev[0].get('primary_occurrence_cue_ref')
        if not _received_path(actor,cue,ACCEPT):continue
        paths=[x for x in actor.get('evidence_paths',[]) if cue in x.get('received_cue_refs',[]) and x.get('own_action')==ACCEPT]
        if len(paths)!=1 or not paths[0].get('practical_option_ref') or paths[0].get('purpose_status')=='EXTERNALLY_INJECTED_NO_ATTESTED_ACTOR_PURPOSE':continue
        if (access.location==p['site'] and o['start']<=now<o['end'] and a not in acts.get(ref,{})
                and eligible(actor['body'],p['activity'])[0]):out.append((p['activity'],ref,None))
        if now<o['end'] and eligible(actor['body'],CANCEL)[0]:out.append((CANCEL,ref,None))
    return out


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
        if p is None or a not in p['participants'] or other not in p['participants'] or other==a:continue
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
                choices.append((ref,None))
        for ref,target in sorted(set(choices)):
            row=copy(base);row.update(grounds_status='ACTOR_LOCAL_ORDINARY_OCCASION_COURSE',binding_status='OWN_SITUATED_COURSE_NOT_ASSENT_OR_SUCCESS',
                option_id=stable_id('occasion_option',{'base':base['option_id'],'ref':ref,'clock':now}),
                world_request={'operation':op,'addressed_party_ref':target,'material_object_ref':ref})
            terms=offer_terms(ps,ref) if op==OFFER else None
            terms=({'activity':terms[0]['activity'],'start':terms[1],'end':terms[2]} if terms else
                   {k:offers[ref][k] for k in ('activity','start','end')})
            row['occasion_terms']=terms
            out.append(row)
    # BG21: actual company may precede a matching motive. Refine only a
    # presently recruited unbound exploratory course; do not revive an
    # inhibited operation or insert a project.
    bases=[b for b in option.get('practical_alternatives',[])
           if b.get('project_id') is None and b.get('binding_status')=='UNATTRIBUTED_OPERATION']
    if len(bases)==1:
        base=bases[0]
        for action,ref,target in received_ordinary_occasion_choices(world,actor,access):
            if action!=op:continue
            row=copy(base);row.update(grounds_status='ACTOR_LOCAL_ORDINARY_OCCASION_COURSE',
                binding_status='OWN_SITUATED_COURSE_NOT_ASSENT_OR_SUCCESS',
                option_id=stable_id('occasion_option',{'base':base['option_id'],'ref':ref,'clock':now}),
                world_request={'operation':op,'addressed_party_ref':target,'material_object_ref':ref},
                occasion_terms={k:offers[ref][k] for k in ('activity','start','end')})
            out.append(row)
    return out[:24]
