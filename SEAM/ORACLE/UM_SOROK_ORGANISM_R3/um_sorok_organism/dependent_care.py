"""Actual, finite inter-household care arrangements, not inferred kinship.

A site can offer a bounded institution of dependent care. A guardian's
particular offer and another adult's own acceptance confer a narrow power,
not affection, actual supervision, permanent custody or a child's consent.
The world and existing period owner settle conduct and expenditure separately.
"""
from .types import stable_id,digest,GRADE,copy

POLICY='SOURCEFREE_FINITE_DEPENDENT_CARE_R1'
SUPPLEMENTAL_POLICY='SOURCEFREE_SUBSTITUTABLE_GUARDIAN_CARE_R1'
OPERATIONS=frozenset(('OFFER_DEPENDENT_CARE','ACCEPT_DEPENDENT_CARE',
    'DECLINE_DEPENDENT_CARE','END_DEPENDENT_CARE'))

def programs(world):
    rows=world.get('dependent_care_programs',{})
    if type(rows) is not dict:raise ValueError('DEPENDENT_CARE_INVALID_PROGRAMS')
    sites=set()
    for k,p in rows.items():
        if (type(k) is not str or not k or type(p) is not dict or p.get('id')!=k
                or p.get('policy')!=POLICY or type(p.get('source_ref')) is not str or not p['source_ref']
                or p.get('site') not in world['sites'] or p['site'] in sites):
            raise ValueError('DEPENDENT_CARE_INVALID_PROGRAM')
        for field,allowed in (('providers',world['positions']),('permitted_destinations',world['sites'])):
            v=p.get(field)
            if (type(v) is not list or not v or any(type(x) is not str or x not in allowed for x in v)
                    or len(set(v))!=len(v)):raise ValueError('DEPENDENT_CARE_INVALID_'+field.upper())
        for field,upper in (('places',64),('offer_window',30),('duration',365)):
            if type(p.get(field)) is not int or not 1<=p[field]<=upper:
                raise ValueError('DEPENDENT_CARE_INVALID_'+field.upper())
        if 'renewal_window' in p and (type(p['renewal_window']) is not int or not 1<=p['renewal_window']<=p['duration']):
            raise ValueError('DEPENDENT_CARE_INVALID_RENEWAL_WINDOW')
        if 'supplemental_guardian_care' in p:
            m=p['supplemental_guardian_care']
            if (type(m) is not dict or set(m)-{'statement_notice_ref'}!={'policy','pairs'} or m['policy']!=SUPPLEMENTAL_POLICY
                    or type(m['pairs']) is not list or not 1<=len(m['pairs'])<=64):raise ValueError('DEPENDENT_CARE_INVALID_SUPPLEMENTAL_POLICY')
            if 'statement_notice_ref' in m and m['statement_notice_ref']!=care_time_notice_ref(p):raise ValueError('SUPPLEMENTAL_CARE_INVALID_STATEMENT_DESK')
            seen=set()
            for pair in m['pairs']:
                if (type(pair) is not dict or set(pair)!={'guardian','child'} or any(type(v) is not str or v not in world['positions'] for v in pair.values())):
                    raise ValueError('DEPENDENT_CARE_INVALID_SUPPLEMENTAL_PAIR')
                key=(pair['guardian'],pair['child']);base=_base(world,pair['child'])
                if key in seen or base is None or pair['guardian'] not in base['caregivers']:
                    raise ValueError('DEPENDENT_CARE_INVALID_SUPPLEMENTAL_PAIR')
                seen.add(key)
        from .care_compensation import contract as care_compensation_contract
        care_compensation_contract(world,p)
        sites.add(p['site'])
    return rows

def _base(world,child):
    from .ordinary_mobility import _authority
    return _authority(world,child)

def _active(grant,ended,clock):
    return grant['clock']<=clock<grant['end_clock'] and clock<ended.get(grant['id'],grant['end_clock'])

def _renewal_basis(p,base,grants,ended,*,child,guardian,provider,at):
    """Optional new offer of a continuing, not yet expired, particular relation."""
    if 'renewal_window' not in p:return None
    candidates=[g for g in grants.values() if _active(g,ended,at) and g['child']==child
                and g['guardian']==guardian and g['provider']==provider and g['program']==p['id']]
    if len(candidates)>1:raise ValueError('DEPENDENT_CARE_AMBIGUOUS_RENEWAL')
    if not candidates:return None
    g=candidates[0]
    if not 0<g['end_clock']-at<=p['renewal_window'] or min(at+2+p['duration'],base['last_clock']+1)<=g['end_clock']:
        return None
    return {'renews_grant_ref':g['id'],'renewal_previous_end':g['end_clock']}


def _renewal_fields(row):
    keys=('renews_grant_ref','renewal_previous_end')
    return {k:row[k] for k in keys if k in row}


def history(world):
    """Reconstruct historical grants and endings without rewriting earlier rights."""
    ps=programs(world);offers={};grants={};closed={};ended={};seen=set();last=-1
    rows=world.get('dependent_care_history',[])
    if type(rows) is not list:raise ValueError('DEPENDENT_CARE_INVALID_HISTORY')
    for r in rows:
        if type(r) is not dict:raise ValueError('DEPENDENT_CARE_INVALID_RECEIPT')
        p=ps.get(r.get('program'));t=r.get('clock');base=_base(world,r.get('child'))
        if (p is None or base is None or r.get('program_digest')!=digest(p) or r.get('base_authority_digest')!=digest(base)
            or r.get('id')!=stable_id('dependent_care',{k:v for k,v in r.items() if k!='id'})
            or r['id'] in seen or type(t) is not int or not last<=t<=world['clock']+1
            or r.get('guardian') not in base['caregivers'] or r.get('provider') not in p['providers']
            or r['guardian']==r['provider'] or r['provider'] in base['caregivers']):
            raise ValueError('DEPENDENT_CARE_INVALID_RECEIPT')
        seen.add(r['id']);last=t;kind=r['kind']
        # Actual world event is conserved independently of the authorization row.
        if t<=world['clock']:
            obj=r['child'] if kind=='OFFER_DEPENDENT_CARE' else r.get('grant_ref') if kind=='END_DEPENDENT_CARE' else r.get('offer_ref')
            target=r['provider'] if kind=='OFFER_DEPENDENT_CARE' else None if kind=='END_DEPENDENT_CARE' else r['guardian']
            actual=[e for e in world.get('public_history',[]) if e.get('clock')==t and e.get('actor')==r['actor'] and e.get('action')==kind and e.get('status')=='PERFORMED' and e.get('target')==target and e.get('object_ref')==obj]
            if len(actual)!=1:raise ValueError('DEPENDENT_CARE_ACTUAL_OCCURRENCE_MISSING_OR_AMBIGUOUS')
            if actual[0].get('dependent_care_renewal_ref')!=r.get('renews_grant_ref'):raise ValueError('DEPENDENT_CARE_RENEWAL_OCCURRENCE_DIVERGENCE')
        if kind=='OFFER_DEPENDENT_CARE':
            if (r.get('actor')!=r['guardian'] or r.get('location')!=p['site']
                    or not base['first_clock']<=t-1<=base['last_clock']
                    or r.get('offer_until')!=min(t+p['offer_window'],base['last_clock']+1)
                    or r.get('offer_until')<=t):raise ValueError('DEPENDENT_CARE_INVALID_OFFER')
            expected=_renewal_basis(p,base,grants,ended,child=r['child'],guardian=r['guardian'],provider=r['provider'],at=t-1) or {}
            if _renewal_fields(r)!=expected:raise ValueError('DEPENDENT_CARE_INVALID_RENEWAL_OFFER')
            offers[r['id']]=r
        elif kind in ('ACCEPT_DEPENDENT_CARE','DECLINE_DEPENDENT_CARE'):
            o=offers.get(r.get('offer_ref'))
            if (o is None or o['id'] in closed or not o['clock']<=t-1<o['offer_until']
                    or any(r.get(k)!=o.get(k) for k in ('program','child','guardian','provider'))
                    or r.get('actor')!=o['provider'] or r.get('location')!=p['site']):
                raise ValueError('DEPENDENT_CARE_INVALID_RESPONSE')
            if _renewal_fields(r)!=_renewal_fields(o):raise ValueError('DEPENDENT_CARE_RENEWAL_RESPONSE_DIVERGENCE')
            closed[o['id']]=r['id']
            if kind=='ACCEPT_DEPENDENT_CARE':
                prior=grants.get(o.get('renews_grant_ref'))
                if o.get('renews_grant_ref') is not None:
                    if (prior is None or not _active(prior,ended,t-1) or prior['end_clock']!=o['renewal_previous_end']
                            or min(t+p['duration'],base['last_clock']+1)<=prior['end_clock']):
                        raise ValueError('DEPENDENT_CARE_RENEWAL_PREDECESSOR_UNAVAILABLE')
                actives=[g for g in grants.values() if _active(g,ended,t) and g is not prior]
                if (any(g['child']==r['child'] for g in actives)
                    or sum(g['program']==p['id'] for g in actives)>=p['places']
                    or sum(g['provider']==r['provider'] for g in actives)>=p['places']
                    or r.get('end_clock')!=min(t+p['duration'],base['last_clock']+1)
                    or r['end_clock']<=t):raise ValueError('DEPENDENT_CARE_INVALID_GRANT')
                if prior is not None:ended[prior['id']]=t
                grants[r['id']]=r
        elif kind=='END_DEPENDENT_CARE':
            g=grants.get(r.get('grant_ref'))
            if (g is None or not _active(g,ended,t-1) or g['id'] in ended
                    or any(g[k]!=r[k] for k in ('program','child','guardian','provider'))
                    or r.get('actor') not in (g['guardian'],g['provider'])):
                raise ValueError('DEPENDENT_CARE_INVALID_ENDING')
            ended[g['id']]=t
        else:raise ValueError('DEPENDENT_CARE_UNKNOWN_RECEIPT')
    from .care_compensation import validate_history as validate_compensation
    validate_compensation(world,ps,grants,ended)
    return ps,offers,grants,closed,ended

def active_grant(world,provider,child,clock=None):
    _,_,gs,_,ends=history(world);t=world['clock'] if clock is None else clock
    found=[g for g in gs.values() if g['provider']==provider and g['child']==child and _active(g,ends,t)]
    if len(found)>1:raise ValueError('DEPENDENT_CARE_AMBIGUOUS_GRANT')
    return found[0] if found else None

def delegated_crossing_valid(world,provider,child,clock,destination,ref):
    g=active_grant(world,provider,child,clock)
    return bool(g and g['id']==ref and destination in programs(world)[g['program']]['permitted_destinations'])

def managed_care_permission(world,giver,child,site,clock=None):
    """Only the expressly enrolled institutional caregiver role is gated.
    Parent rights and ordinary informal/emergency help outside this role
    are not replaced by the institutional arrangement.
    """
    ps=programs(world);base=_base(world,child)
    if base is None or giver in base['caregivers']:return True,None
    applicable=[p for p in ps.values() if giver in p['providers'] and site in
        [p['site'],*p['permitted_destinations']]]
    if not applicable:return True,None
    g=active_grant(world,giver,child,clock)
    if g is None or g['program'] not in {p['id'] for p in applicable}:return False,None
    return True,g['id']

def next_care_boundary(world,horizon):
    ps,os,gs,closed,ends=history(world);now=world['clock'];candidates=[]
    for g in gs.values():
        if _active(g,ends,now) and now<g['end_clock']<=now+horizon:
            candidates.append((g['end_clock'],g['id']))
    for o in os.values():
        if o['id'] not in closed and now<o['offer_until']<=now+horizon:
            candidates.append((o['offer_until'],o['id']))
    if not candidates:return None
    at,ref=min(candidates);return {'at':at,'kind':'DEPENDENT_CARE_WINDOW_ELAPSES','source_ref':ref,
       'actor':None,'not_child_movement_or_actor_assent':True,'grade':GRADE}

def settle_care_arrangement(world,actors,attempt,location):
    ps,os,gs,closed,ends=history(world);now=world['clock'];t=now+1;a=attempt.actor;op=attempt.action
    def blocked(reason):return {'status':'BLOCKED','outcome':reason}
    if actors[a]['role']!='adult' or op not in OPERATIONS:return blocked('DEPENDENT_CARE_ADULT_ROLE_REQUIRED')
    if op=='OFFER_DEPENDENT_CARE':
        child=attempt.object_ref;provider=attempt.target;base=_base(world,child)
        candidates=[p for p in ps.values() if p['site']==location and provider in p['providers']]
        if (len(candidates)!=1 or child not in actors or actors[child]['role']!='child'
            or provider not in actors or actors[provider]['role']!='adult' or base is None or a not in base['caregivers']
            or provider in base['caregivers'] or not base['first_clock']<=now<=base['last_clock']
            or t>=base['last_clock']+1 or actors[child]['age_days']>base['max_age_days']
            or any(world['positions'].get(x)!=location for x in (child,provider))):
            return blocked('DEPENDENT_CARE_OFFER_UNAVAILABLE')
        p=candidates[0];guardian=a;fields={'offer_until':min(t+p['offer_window'],base['last_clock']+1)}
        fields.update(_renewal_basis(p,base,gs,ends,child=child,guardian=a,provider=provider,at=now) or {})
    elif op in ('ACCEPT_DEPENDENT_CARE','DECLINE_DEPENDENT_CARE'):
        o=os.get(attempt.object_ref)
        if (o is None or o['id'] in closed or o['provider']!=a or attempt.target!=o['guardian']
                or not o['clock']<=now<o['offer_until']):return blocked('DEPENDENT_CARE_RESPONSE_UNAVAILABLE')
        p=ps[o['program']];child=o['child'];provider=a;guardian=o['guardian'];base=_base(world,child)
        if location!=p['site'] or any(world['positions'].get(x)!=location for x in (child,guardian)):
            return blocked('DEPENDENT_CARE_RESPONSE_NOT_COLOCATED')
        fields={'offer_ref':o['id'],**_renewal_fields(o)}
        if op=='ACCEPT_DEPENDENT_CARE':
            prior=gs.get(o.get('renews_grant_ref'))
            if o.get('renews_grant_ref') is not None and (prior is None or not _active(prior,ends,now)
                    or prior['end_clock']!=o['renewal_previous_end'] or min(t+p['duration'],base['last_clock']+1)<=prior['end_clock']):
                return blocked('DEPENDENT_CARE_RENEWAL_PREDECESSOR_UNAVAILABLE')
            active=[g for g in gs.values() if _active(g,ends,t) and g is not prior]
            if (any(g['child']==child for g in active) or sum(g['program']==p['id'] for g in active)>=p['places']
                or sum(g['provider']==provider for g in active)>=p['places'] or t>=base['last_clock']+1
                or actors[child]['age_days']>base['max_age_days']):return blocked('DEPENDENT_CARE_PLACE_UNAVAILABLE')
            fields['end_clock']=min(t+p['duration'],base['last_clock']+1)
    else:
        g=gs.get(attempt.object_ref)
        if (g is None or not _active(g,ends,now) or a not in (g['guardian'],g['provider'])
                or attempt.target is not None):return blocked('DEPENDENT_CARE_END_UNAVAILABLE')
        p=ps[g['program']];child=g['child'];guardian=g['guardian'];provider=g['provider'];base=_base(world,child)
        fields={'grant_ref':g['id']}
    r={'kind':op,'clock':t,'program':p['id'],'program_digest':digest(p),'base_authority_digest':digest(base),
       'actor':a,'guardian':guardian,'provider':provider,'child':child,'location':location,
       'actual_attempt_authority':attempt.intention,'not_actual_care_or_child_assent':True,'grade':GRADE,**fields}
    r['id']=stable_id('dependent_care',r);world.setdefault('dependent_care_history',[]).append(r)
    cue_ref=None
    if op=='OFFER_DEPENDENT_CARE':
        from .world import add_cue
        sign=add_cue(world,'dependent_care_offer',['dependent_care_offer','proposed_care'],location,
            'auditory','A particular care arrangement is offered.',a,provider,clock_offset=1,lasting_ticks=1)
        sign.update(dependent_care_offer_ref=r['id'],care_child_ref=child,care_program_ref=p['id'],care_offer_terms=offer_terms(world,p,r))
        cue_ref=sign['id']
    return {'status':'PERFORMED','outcome':op+'_PERFORMED','receipt_ref':r['id'],**({'offer_cue_ref':cue_ref} if cue_ref else {}),**({'renewal_ref':r['renews_grant_ref']} if 'renews_grant_ref' in r else {})}


def care_arrangement_alternatives(world,actor,access,option):
    """An actor's named undertaking and presently accessible actual offer.
    No invitation supplied by membership, hidden roster or global history alone.
    """
    ps,os,gs,closed,ends=history(world);a=actor['id'];now=world['clock'];op=option['action'];out=[]
    if op not in OPERATIONS or actor['role']!='adult':return out
    present={c.get('source_actor') for c in access.cues if c.get('kind')=='coactor_present'}
    for base in option.get('practical_alternatives',[]):
        project=next((p for p in actor.get('projects',[]) if p['id']==base.get('project_id')),None)
        if project is None or op not in project.get('means',[]) or project.get('status','active')!='active':continue
        p=ps.get(project.get('dependent_care_program_ref'));child=project.get('dependent_care_child_ref');partner=project.get('dependent_care_partner_ref')
        auth=_base(world,child)
        if p is None or auth is None or type(partner) is not str:continue
        refs=[]
        if op=='OFFER_DEPENDENT_CARE':
            if a in auth['caregivers'] and partner in p['providers'] and child in present and partner in present and access.location==p['site']:
                refs=[(child,partner)]
        elif op in ('ACCEPT_DEPENDENT_CARE','DECLINE_DEPENDENT_CARE'):
            if child not in present or partner not in present or access.location!=p['site']:continue
            for c in access.cues:
                o=os.get(c.get('dependent_care_offer_ref'))
                if (c.get('kind')=='dependent_care_offer' and c.get('private_to')==a and c.get('source_actor')==partner
                    and c.get('care_child_ref')==child and c.get('care_program_ref')==p['id'] and o is not None
                    and o['id'] not in closed and o['provider']==a and o['guardian']==partner and o['child']==child
                    and o['program']==p['id'] and o['clock']<=now<o['offer_until']):refs.append((o['id'],partner))
        else:
            refs=[(g['id'],None) for g in gs.values() if _active(g,ends,now) and g['child']==child and g['program']==p['id']
                and {g['guardian'],g['provider']}=={a,partner}]
        for ref,target in sorted(set(refs)):
            row=copy(base);row.update(grounds_status='ACTOR_LOCAL_DEPENDENT_CARE_COURSE',binding_status='OWN_CARE_COURSE_NOT_ASSENT_OR_SUCCESS',
                option_id=stable_id('care_arrangement_option',{'base':base['option_id'],'ref':ref,'clock':now}),
                world_request={'operation':op,'addressed_party_ref':target,'material_object_ref':ref})
            out.append(row)
    return out[:24]



def offer_terms(world,program,offer):
    from .care_compensation import contract
    c=contract(world,program)
    return {'offer_until':offer['offer_until'],'maximum_grant_duration':program['duration'],
        'care_site':program['site'],'permitted_destinations':copy(program['permitted_destinations']),
        'compensation':copy(c) if c is not None else None,'funding_or_future_care_not_guaranteed':True,**_renewal_fields(offer)}


def qualified_offer_sign(world,actor,cue,location):
    """Exact addressed terms, not private institutional resources or uptake."""
    from .world import recursive_encounter_channels
    ps,os,_,closed,_=history(world);a=actor['id'];o=os.get(cue.get('dependent_care_offer_ref'))
    if (o is None or o['id'] in closed or o['provider']!=a or cue.get('private_to')!=a
            or cue.get('source_actor')!=o['guardian'] or cue.get('clock')!=o['clock']
            or cue.get('modality')!='auditory' or cue.get('location')!=location
            or not o['clock']<=world['clock']<o['offer_until'] or actor['body']['language']<.35
            or world['positions'].get(o['guardian'])!=location or o['location']!=location
            or cue.get('care_child_ref')!=o['child'] or cue.get('care_program_ref')!=o['program']):return False
    channels=recursive_encounter_channels(world,a,o['guardian'],location)
    if channels is not None and not(channels['visible'] and channels['audible']):return False
    ev=[e for e in world.get('public_history',[]) if e.get('action')=='OFFER_DEPENDENT_CARE' and e.get('status')=='PERFORMED' and e.get('clock')==o['clock'] and e.get('actor')==o['guardian'] and e.get('target')==a and e.get('object_ref')==o['child']]
    if len(ev)!=1:return False
    # Historical unpriced signs remain usable by their existing named-course
    # consumer, but cannot acquire new terms or project-free standing.
    if 'dependent_care_offer_cue_ref' not in ev[0]:return 'care_offer_terms' not in cue
    return ev[0]['dependent_care_offer_cue_ref']==cue['id'] and cue.get('care_offer_terms')==offer_terms(world,ps[o['program']],o)


def received_care_offer_alternatives(world,actor,access,operation):
    """An independently situated invitation can precede any care project."""
    from .organism import eligible
    a=actor['id'];now=world['clock'];loc=access.location
    if (operation not in ('ACCEPT_DEPENDENT_CARE','DECLINE_DEPENDENT_CARE') or actor['role']!='adult'
            or a!=access.actor or now!=access.world_clock or not eligible(actor['body'],operation)[0]):return []
    present={c.get('source_actor') for c in access.cues if c.get('kind')=='coactor_present'};out=[];seen=set()
    for cue in access.cues:
        if (cue.get('kind')!='dependent_care_offer' or 'care_offer_terms' not in cue or
                cue.get('source_actor') not in present or cue.get('care_child_ref') not in present
                or not qualified_offer_sign(world,actor,cue,loc)):continue
        ref=cue['dependent_care_offer_ref']
        if ref in seen:continue
        seen.add(ref)
        out.append({'option_id':stable_id('received_care_option',{'actor':a,'clock':now,'operation':operation,'cue':cue['id']}),
            'actor':a,'as_of_clock':now,'operation':operation,'project_id':None,
            'grounds_status':'ACTOR_LOCAL_DEPENDENT_CARE_COURSE','binding_status':'RECEIVED_CARE_TERMS_NOT_ASSENT_OR_FUNDING',
            'care_offer_terms':copy(cue['care_offer_terms']),'care_offer_cue_ref':cue['id'],'care_child_ref':cue['care_child_ref'],
            'world_request':{'operation':operation,'addressed_party_ref':cue['source_actor'],'material_object_ref':ref},
            'anticipated_difference':None,'beneficiary_as_apprehended':None,'priority':None,
            'not_actor_self_account':True,'not_world_outcome':True,'source_grade':GRADE})
    return out[:24]



def plan_guardian_care_release(world,allocation,reserve):
    """Only declared substitutable care hours, not all relational caregiving.

    A delegated caregiver's *supported* aggregate labor can displace a
    bounded guardian demand for the same child and site. No invented daily
    sequence, no release from authority alone, no reallocation of free time.
    Cyclic provider/guardian roles are left unchanged by this approximation.
    """
    if not any(isinstance(p,dict) and p.get('supplemental_guardian_care') for p in world.get('dependent_care_programs',{}).values()):return {}
    ps,_,grants,_,ended=history(world)
    return _plan_guardian_care_release(world,allocation,reserve,ps,grants,ended)


def _plan_guardian_care_release(world,allocation,reserve,ps,grants,ended):
    from decimal import Decimal,ROUND_DOWN
    from .period_reserve import claim_key
    from .material_provisioning import _allocate,UNIT
    start=allocation['start_clock'];days=allocation['days'];end=start+days
    care=[p for p in allocation['qualified'] if p['kind']=='QUALIFIED_REPRODUCTIVE_CARE']
    providers={p['actor'] for p in care if p.get('managed_dependent_care_grant_ref')}
    groups={};out={}
    for proc in care:
        g=grants.get(proc.get('managed_dependent_care_grant_ref'))
        if g is None:continue
        p=ps[g['program']];model=p.get('supplemental_guardian_care')
        if model is None:continue
        if (not _active(g,ended,start) or end>min(g['end_clock'],ended.get(g['id'],g['end_clock']))
                or (proc['actor'],proc['recipient'])!=(g['provider'],g['child']) or proc['location'] not in [p['site'],*p['permitted_destinations']]):
            raise ValueError('SUPPLEMENTAL_CARE_PERIOD_AUTHORITY')
        groups.setdefault((g['id'],proc['location']),[]).append(proc)
    for (ref,site),sources in sorted(groups.items()):
        g=grants[ref];p=ps[g['program']];model=p['supplemental_guardian_care'];child=g['child']
        guardian_ids={pair['guardian'] for pair in model['pairs'] if pair['child']==child}-providers
        source_claims=sorted(claim_key(q) for q in sources)
        supported=sum(((Decimal(str(reserve['claims'][k]['modeled_hours']))*Decimal(str(reserve['claims'][k]['reserve_coverage']))).quantize(Decimal('.001'),rounding=ROUND_DOWN) for k in source_claims),Decimal(0))
        if supported<=0:continue
        claims=[]
        for proc in care:
            if proc['actor'] not in guardian_ids or proc['recipient']!=child or proc['location']!=site or proc.get('managed_dependent_care_grant_ref'):continue
            hours=(Decimal(str(proc['hours_per_active_day']))*Decimal(str(proc['provisional_exposure_fraction']))*days).quantize(UNIT,rounding=ROUND_DOWN)
            claims.append({'id':claim_key(proc),'requested_units':str(hours),'guardian':proc['actor']})
        for row,value in _allocate(supported,claims):
            if value<=0:continue
            key=row['id']
            if key in out:raise ValueError('SUPPLEMENTAL_CARE_DUPLICATE_GUARDIAN_RELEASE')
            reserved=Decimal(row['requested_units'])
            q={'grant_ref':ref,'program_digest':digest(p),'start_clock':start,'end_clock':end,
               'guardian':row['guardian'],'child':child,'site':site,'guardian_claim_ref':key,
               'provider_claim_refs':source_claims,'provider_supported_hours':float(supported),
               'reserved_guardian_hours':float(reserved),'released_guardian_hours_not_reallocated':float(value),
               'remaining_guardian_hours':float(reserved-value),'not_actual_daily_acts_or_lost_relationship':True,'grade':GRADE}
            q['id']=stable_id('supplemental_guardian_care_release',q);out[key]=q
    return out



def guardian_care_release_history(world):
    """Reconstruct the release from existing period processes and supported labor.

    Called on completed history, not while a period's boundary is being written.
    A recorded release cannot substitute for actual labor or create extra hours.
    """
    from .period_reserve import claim_key
    ps,_,grants,_,ended=history(world);out={};periods=world.get('historical_periods',[])
    if not any(p.get('supplemental_guardian_care') for p in ps.values()) and not any(a.get('supplemental_guardian_care_releases') for a in world.get('historical_time_allocations',[])):return out
    for alloc in world.get('historical_time_allocations',[]):
        start=alloc['start_clock'];end=alloc['end_clock'];days=end-start
        if end>world['clock']:continue
        matches=[p for p in periods if p.get('qualified_material_time_allocation_ref')==alloc['id'] and (p['start'],p['end'])==(start,end)]
        if len(matches)!=1:raise ValueError('SUPPLEMENTAL_CARE_PERIOD_SOURCE_MISSING_OR_AMBIGUOUS')
        period=matches[0];procs=[p for p in period['processes'] if p.get('kind')=='QUALIFIED_REPRODUCTIVE_CARE']
        claims={c['id']:c for c in alloc['simultaneous_body_reserve_claims']}
        if len(claims)!=len(alloc['simultaneous_body_reserve_claims']):raise ValueError('SUPPLEMENTAL_CARE_DUPLICATE_RESERVE')
        expected=_plan_guardian_care_release(world,{'start_clock':start,'days':days,'qualified':procs},{'claims':claims},ps,grants,ended)
        rows=sorted(expected.values(),key=lambda q:q['id'])
        if alloc.get('supplemental_guardian_care_releases',[])!=rows or period.get('supplemental_guardian_care_release_refs',[])!=[q['id'] for q in rows]:raise ValueError('SUPPLEMENTAL_CARE_RELEASE_HISTORY_DIVERGENCE')
        if not rows:continue
        for q in rows:
            for key in [q['guardian_claim_ref'],*q['provider_claim_refs']]:
                proc=[p for p in procs if claim_key(p)==key];c=claims.get(key)
                if len(proc)!=1 or c is None:raise ValueError('SUPPLEMENTAL_CARE_MISSING_ACTUAL_PROCESS')
                proc=proc[0];ref=stable_id('aggregate_reproductive_care',{'world':world['id'],'giver':proc['actor'],'recipient':proc['recipient'],'source':proc['source_ref'],'start':start,'days':days})
                actual=[r for r in world.get('reproductive_labor_periods',[]) if r.get('id')==ref]
                own=key==q['guardian_claim_ref'];hours=q['remaining_guardian_hours'] if own else round(proc['hours_per_active_day']*proc['provisional_exposure_fraction']*days,5)
                if (len(actual)!=1 or ref not in alloc['care_period_refs'] or ref not in period['care_period_refs']
                        or (c.get('actor'),c.get('source_ref'),c.get('kind'),c.get('modeled_hours'))!=(proc['actor'],proc['source_ref'],'QUALIFIED_REPRODUCTIVE_CARE',hours)
                        or actual[0].get('simultaneous_reserve_claim_ref')!=key or actual[0].get('managed_dependent_care_grant_ref')!=proc.get('managed_dependent_care_grant_ref')
                        or actual[0].get('supplemental_guardian_care_release_ref')!=(q['id'] if own else None)
                        or c.get('supplemental_guardian_care_release_ref')!=(q['id'] if own else None)
                        or abs(actual[0]['modeled_labor_hours']-hours*c['reserve_coverage'])>.000506):raise ValueError('SUPPLEMENTAL_CARE_ACTUAL_LABOR_DIVERGENCE')
            if q['id'] in out:raise ValueError('SUPPLEMENTAL_CARE_DUPLICATE_RELEASE')
            out[q['id']]=q
    actual_refs=[r['supplemental_guardian_care_release_ref'] for r in world.get('reproductive_labor_periods',[]) if r.get('end_clock',0)<=world['clock'] and r.get('supplemental_guardian_care_release_ref')]
    if len(actual_refs)!=len(out) or set(actual_refs)!=set(out):raise ValueError('SUPPLEMENTAL_CARE_ORPHANED_RELEASE')
    return out


def care_time_notice_ref(program):
    return stable_id('posted_private_guardian_care_time_inquiry',{'program':program['id']})


def inspect_own_care_time(world,actor,location,notice,*,at=None):
    from .practical_inquiry import notices_present
    from .material_objects import ordinary_actor_visual_access
    if not any(isinstance(p,dict) and isinstance(p.get('supplemental_guardian_care'),dict) and p['supplemental_guardian_care'].get('statement_notice_ref')==notice.get('id') for p in world.get('dependent_care_programs',{}).values()):return None
    ps=programs(world);clock=world['clock'] if at is None else at;a=actor['id']
    matches=[p for p in ps.values() if p['site']==location and p.get('supplemental_guardian_care',{}).get('statement_notice_ref')==notice.get('id')]
    if len(matches)!=1:return None
    p=matches[0];ref=care_time_notice_ref(p);posted=[n for n in notices_present(world,location,clock) if n['id']==ref]
    if len(posted)!=1 or posted[0]!=notice or notice.get('origin_rule_ref')!=p['id']:raise ValueError('SUPPLEMENTAL_CARE_UNQUALIFIED_STATEMENT_DESK')
    if at is None and (actor['body']['language']<.35 or not ordinary_actor_visual_access(world,actor,location)):return {'status':'BLOCKED','outcome':'CARE_TIME_STATEMENT_NOT_ACCESSIBLE'}
    from .released_care_time import release_time_use_history
    return care_time_statement_from_histories(p,a,clock,guardian_care_release_history(world),release_time_use_history(world))


def care_time_statement_from_histories(p,a,clock,releases,uses):
    """Historical statement at its own cutoff; caller supplies qualified rows."""
    from decimal import Decimal
    ref=care_time_notice_ref(p)
    rows=[q for q in releases.values() if q['guardian']==a and q['program_digest']==digest(p) and q['end_clock']<=clock]
    if not rows:return {'status':'BLOCKED','outcome':'NO_OWN_RELEASED_CARE_TIME_RECORD'}
    totals={k:format(sum((Decimal(str(q[k])) for q in rows),Decimal(0)),'.5f') for k in ('reserved_guardian_hours','released_guardian_hours_not_reallocated','remaining_guardian_hours')}
    own={q['id'] for q in rows}
    uses=[q for q in uses.values() if q['actor']==a and q['end_clock']<=clock and set(q['release_refs'])<=own]
    if uses:
        gross=sum((Decimal(str(q['released_guardian_hours_not_reallocated'])) for q in rows),Decimal(0))
        used=sum((Decimal(str(q['explicit_course_hours'])) for q in uses),Decimal(0))
        if used>gross:raise ValueError('GUARDIAN_TIME_USE_NONCONSERVATION')
        totals.pop('released_guardian_hours_not_reallocated')
        totals.update(gross_released_guardian_hours=format(gross,'.5f'),explicit_course_hours=format(used,'.5f'),unused_released_hours=format(gross-used,'.5f'))
    return {'status':'PERFORMED','outcome':'OWN_CARE_TIME_STATEMENT_INSPECTED','notice_ref':ref,'as_of_clock':clock,'guardian':a,**totals,
            **({'not_actual_daily_schedule_or_proof_of_success':True} if uses else {'not_actual_daily_schedule_or_reallocated_activity':True})}


def care_time_description(q):
    if 'gross_released_guardian_hours' in q:
        return 'Own care time: reserved '+q['reserved_guardian_hours']+' hours; gross release '+q['gross_released_guardian_hours']+'; remaining care '+q['remaining_guardian_hours']+'; separately allocated '+q['explicit_course_hours']+'; unused release '+q['unused_released_hours']+'.'
    return 'Own care time: reserved '+q['reserved_guardian_hours']+' hours; released '+q['released_guardian_hours_not_reallocated']+'; remaining '+q['remaining_guardian_hours']+'.'


def qualified_care_time_sign(world,actor,cue,location):
    from .practical_inquiry import notices_present
    from .material_objects import ordinary_actor_visual_access
    a=actor['id'];t=cue.get('clock');ref=cue.get('public_notice_ref')
    if (type(t) is not int or t!=world['clock'] or cue.get('source_actor')!=a or cue.get('private_to')!=a or cue.get('kind')!='performed_inspect' or cue.get('location')!=location or actor['body']['language']<.35 or not ordinary_actor_visual_access(world,actor,location)):return False
    notices=[n for n in notices_present(world,location,t-1) if n['id']==ref]
    events=[e for e in world.get('public_history',[]) if e.get('actor')==a and e.get('clock')==t and e.get('action')=='INSPECT' and e.get('status')=='PERFORMED' and e.get('inspected_public_notice_ref')==ref and e.get('primary_occurrence_cue_ref')==cue.get('id')]
    if len(notices)!=1 or len(events)!=1:return False
    q=inspect_own_care_time(world,actor,location,notices[0],at=t-1)
    return (q is not None and q['status']=='PERFORMED' and cue.get('own_care_time_statement')==q and cue.get('description')==care_time_description(q) and cue.get('modality')=='visual' and cue.get('tags')==['inspect','public_notice','care_time_inquiry'])
