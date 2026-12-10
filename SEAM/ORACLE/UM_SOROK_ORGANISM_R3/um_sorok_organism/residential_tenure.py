"""Provisional objective housing arrangements in the existing world.

A household's material title to food, its personal commitments, the right to
reenter a dwelling, and actual whereabouts are distinct. An independently
paid finite tenure is not a common psyche, real tenancy law, forced eviction,
or permission to infer all members' assent. The existing clock/ledger alone
settles the accepted arrangement and its later material consequences.
"""
from .types import GRADE,copy,digest,stable_id
from .household_reproduction import _charters
from .material_provisioning import _quantity

POLICY='SOURCEFREE_FINITE_RESIDENTIAL_TENURE_R1'
OPERATIONS=frozenset(('TAKE_RESIDENCE','RELEASE_RESIDENCE'))


def terms(world):
    rows=world.get('residential_tenure_terms',{})
    if type(rows) is not dict:raise ValueError('RESIDENCE_INVALID_TERMS')
    if not rows:return rows
    households=_charters(world);sites=set();used_households=set()
    required={'id','policy','source_ref','household','site','office','provider','visitors',
              'application_from','application_through','duration','interval','rent'}
    for key,c in rows.items():
        if (type(key) is not str or not key or type(c) is not dict or not required<=set(c)
                or set(c)-required-{'terms_notice_ref'} or c['id']!=key or c['policy']!=POLICY
                or type(c['source_ref']) is not str or not c['source_ref']
                or c['household'] not in households or c['household'] in used_households
                or c['site']!=households[c['household']]['site'] or c['site'] in sites
                or c['office'] not in world['sites'] or c['provider'] not in world['accounts']
                or c['provider']==households[c['household']]['purse']
                or c['site'] not in world.get('institutions',{}).get(c['provider'],{}).get('residential_sites',[])
                or type(c['visitors']) is not list or any(type(x) is not str or not x for x in c['visitors'])
                or len(c['visitors'])!=len(set(c['visitors']))):raise ValueError('RESIDENCE_INVALID_TERMS')
        for k in ('application_from','application_through','duration','interval'):
            if type(c[k]) is not int or c[k]<0:raise ValueError('RESIDENCE_INVALID_WINDOW')
        if (c['application_from']>c['application_through'] or not 1<=c['interval']<=c['duration']<=3650
                or c['duration']%c['interval']):raise ValueError('RESIDENCE_INVALID_WINDOW')
        if 'terms_notice_ref' in c and (type(c['terms_notice_ref']) is not str or not c['terms_notice_ref']):
            raise ValueError('RESIDENCE_INVALID_NOTICE')
        _quantity(c['rent'],'RESIDENCE_RENT',positive=True)
        _quantity(world['accounts'][c['provider']],'RESIDENCE_PROVIDER_ACCOUNT')
        sites.add(c['site']);used_households.add(c['household'])
    return rows


def _receipt(c,h,kind,clock,**kw):
    r={'terms_ref':c['id'],'terms_digest':digest(c),'household':h['id'],'payer':h['purse'],
       'provider':c['provider'],'site':c['site'],'kind':kind,'clock':clock,
       'not_all_member_assent_or_actual_eviction':True,'grade':GRADE,**kw}
    r['id']=stable_id('residential_tenure',r);return r


def residence_history(world):
    cs=terms(world);rows=world.get('residential_tenure_history',[])
    if type(rows) is not list:raise ValueError('RESIDENCE_INVALID_HISTORY')
    if not cs and not rows:return {},{}
    hs=_charters(world);state={};seen=set();clock=-1
    for r in rows:
        if type(r) is not dict:raise ValueError('RESIDENCE_INVALID_HISTORY')
        c=cs.get(r.get('terms_ref'));k=r.get('kind');t=r.get('clock');ident=r.get('id')
        if (c is None or r.get('terms_digest')!=digest(c) or type(t) is not int or not clock<=t<=world['clock']
                or ident in seen or ident!=stable_id('residential_tenure',{a:b for a,b in r.items() if a!='id'})
                or r.get('grade')!=GRADE or r.get('not_all_member_assent_or_actual_eviction') is not True):
            raise ValueError('RESIDENCE_INVALID_HISTORY')
        h=hs[c['household']];rent=float(_quantity(c['rent'],'RESIDENCE_RENT',positive=True));s=state.get(c['id'])
        if (r.get('household')!=h['id'] or r.get('payer')!=h['purse'] or r.get('provider')!=c['provider'] or r.get('site')!=c['site']):
            raise ValueError('RESIDENCE_INVALID_ACCOUNT_SOURCE')
        if k in OPERATIONS:
            actual=[e for e in world.get('public_history',[]) if e.get('residential_tenure_ref')==ident
                and e.get('actor')==r.get('actor') and e.get('action')==k and e.get('object_ref')==c['id']
                and e.get('clock')==t and e.get('status')=='PERFORMED']
            if len(actual)!=1 or r.get('actor') not in h['contributors']:
                raise ValueError('RESIDENCE_ACTUAL_AUTHORIZATION_MISSING')
        if k=='TAKE_RESIDENCE':
            if (s and s['status']=='ACTIVE' or not c['application_from']<=t-1<=c['application_through']
                    or r.get('application_site')!=c['office'] or r.get('end_clock')!=t+c['duration']
                    or r.get('rent_paid')!=rent or r.get('rent_unfunded')!=0):raise ValueError('RESIDENCE_INVALID_ACCEPTANCE')
            state[c['id']]={'lease':r,'status':'ACTIVE','next_due':t+c['interval']}
        elif k=='RELEASE_RESIDENCE':
            if (s is None or s['status']!='ACTIVE' or r.get('lease_ref')!=s['lease']['id']
                    or r.get('actor')!=s['lease']['actor'] or t>s['next_due']):raise ValueError('RESIDENCE_INVALID_RELEASE')
            s.update(status='RELEASED',ended_clock=t)
        elif k in ('RENT_PAID','RENT_UNFUNDED','TENURE_EXPIRED'):
            if (s is None or s['status']!='ACTIVE' or r.get('lease_ref')!=s['lease']['id']
                    or t!=s['next_due'] or 'actor' in r):raise ValueError('RESIDENCE_INVALID_BOUNDARY')
            if k=='TENURE_EXPIRED':
                if t!=s['lease']['end_clock'] or r.get('rent_paid')!=0 or r.get('rent_unfunded')!=0:raise ValueError('RESIDENCE_INVALID_EXPIRY')
                s.update(status='EXPIRED',ended_clock=t)
            elif t>=s['lease']['end_clock']:raise ValueError('RESIDENCE_POST_TERM_RENT')
            elif k=='RENT_PAID':
                if r.get('rent_paid')!=rent or r.get('rent_unfunded')!=0:raise ValueError('RESIDENCE_INVALID_RENT')
                s['next_due']=t+c['interval']
            else:
                if r.get('rent_paid')!=0 or r.get('rent_unfunded')!=rent:raise ValueError('RESIDENCE_INVALID_RENT_SHORTFALL')
                s.update(status='UNFUNDED_LAPSE',ended_clock=t)
        else:raise ValueError('RESIDENCE_UNKNOWN_RECEIPT')
        clock=t;seen.add(ident)
    return cs,state


def _pay(world,h,c):
    amount=_quantity(c['rent'],'RESIDENCE_RENT',positive=True)
    payer=h['purse'];payee=c['provider'];cash=_quantity(world['accounts'][payer],'RESIDENCE_PAYER_CASH')
    if cash<amount:return False
    from .world import _exact_material_delta
    a=_exact_material_delta(float(cash),-amount,'RESIDENCE_RENT_DEBIT')
    b=_exact_material_delta(world['accounts'][payee],amount,'RESIDENCE_RENT_CREDIT')
    world['accounts'].update({payer:a,payee:b});return True


def settle_residential_action(world,actors,attempt,location):
    cs,state=residence_history(world);c=cs.get(attempt.object_ref);actor=attempt.actor
    def blocked(reason):return {'status':'BLOCKED','outcome':reason}
    if c is None or attempt.action not in OPERATIONS or attempt.target is not None or actors[actor]['role']!='adult':
        return blocked('NO_QUALIFIED_RESIDENTIAL_TERMS')
    h=_charters(world)[c['household']];s=state.get(c['id']);t=world['clock']+1
    if attempt.action=='TAKE_RESIDENCE':
        if (actor not in h['contributors'] or location!=c['office'] or s and s['status']=='ACTIVE'
                or not c['application_from']<=t-1<=c['application_through']):return blocked('RESIDENTIAL_TERMS_NOT_AVAILABLE')
        if 'terms_notice_ref' in c:
            from .labor_dependency import _was_inspected
            if not _was_inspected(actors[actor],c['terms_notice_ref'],world['clock']):return blocked('RESIDENTIAL_TERMS_NOT_PERSONALLY_INSPECTED')
        if not _pay(world,h,c):return blocked('RESIDENTIAL_INITIAL_RENT_UNFUNDED')
        r=_receipt(c,h,attempt.action,t,actor=actor,application_site=location,end_clock=t+c['duration'],
            rent_paid=float(c['rent']),rent_unfunded=0,actual_attempt_authority=attempt.intention)
    else:
        if s is None or s['status']!='ACTIVE' or s['lease']['actor']!=actor:return blocked('NO_ACTIVE_OWN_RESIDENTIAL_AUTHORIZATION')
        r=_receipt(c,h,attempt.action,t,actor=actor,lease_ref=s['lease']['id'],actual_attempt_authority=attempt.intention)
    world.setdefault('residential_tenure_history',[]).append(r)
    return {'status':'PERFORMED','outcome':attempt.action+'_PERFORMED','receipt_ref':r['id']}


def next_residential_boundary(world,horizon):
    _,state=residence_history(world);now=world['clock'];due=[(s['next_due'],s['lease']['id']) for s in state.values() if s['status']=='ACTIVE']
    if any(t<=now for t,_ in due):raise ValueError('RESIDENCE_MISSED_BOUNDARY')
    choices=[x for x in due if x[0]<=now+horizon]
    if not choices:return None
    t,ref=min(choices);return {'at':t,'kind':'RESIDENCE_SETTLEMENT_DUE','source_ref':ref,'actor':None,'grade':GRADE}


def settle_residential_boundary(world):
    cs,state=residence_history(world);now=world['clock'];out=[]
    if any(s['status']=='ACTIVE' and s['next_due']<now for s in state.values()):raise ValueError('RESIDENCE_MISSED_BOUNDARY')
    for ref,s in sorted(state.items()):
        if s['status']!='ACTIVE' or s['next_due']!=now:continue
        c=cs[ref];h=_charters(world)[c['household']];rent=float(c['rent']);lease=s['lease']
        if now==lease['end_clock']:kind='TENURE_EXPIRED';paid=unfunded=0
        elif _pay(world,h,c):kind='RENT_PAID';paid=rent;unfunded=0
        else:kind='RENT_UNFUNDED';paid=0;unfunded=rent
        out.append(_receipt(c,h,kind,now,lease_ref=lease['id'],rent_paid=paid,rent_unfunded=unfunded,
            no_daily_actor_act_or_debt_inferred=True))
    if out:world.setdefault('residential_tenure_history',[]).extend(out)
    return out


def residence_entry_allowed(world,participant,site):
    """Only a conjunctive material permission; never changes actual locations."""
    cs,state=residence_history(world)
    rows=[c for c in cs.values() if c['site']==site]
    if not rows:return True
    c=rows[0];s=state.get(c['id']);h=_charters(world)[c['household']]
    return bool(s and s['status']=='ACTIVE' and s['lease']['clock']<=world['clock']<s['lease']['end_clock']
                and participant in h['members']+c['visitors'])


def residence_practical_alternatives(world,actor,access,option):
    """M1 consumer seam: actual project explicitly names terms, not purse omniscience."""
    cs,state=residence_history(world);op=option['action'];out=[]
    if op not in OPERATIONS:return out
    for base in option.get('practical_alternatives',[]):
        p=next((p for p in actor.get('projects',[]) if p['id']==base.get('project_id')),None)
        if p is None or op not in p.get('means',[]) or p.get('status','active')!='active':continue
        ref=p.get('residential_tenure_ref');c=cs.get(ref);s=state.get(ref)
        if c is None or actor['role']!='adult' or actor['id'] not in _charters(world)[c['household']]['contributors']:continue
        if op=='TAKE_RESIDENCE' and (access.location!=c['office'] or s and s['status']=='ACTIVE' or not c['application_from']<=world['clock']<=c['application_through']):continue
        if op=='RELEASE_RESIDENCE' and (s is None or s['status']!='ACTIVE' or s['lease']['actor']!=actor['id']):continue
        row=copy(base);row.update(grounds_status='ACTOR_LOCAL_NAMED_RESIDENTIAL_COURSE',
            binding_status='OWN_HOUSING_UNDERTAKING_NOT_MATERIAL_SUCCESS_OR_SHARED_ASSENT',
            option_id=stable_id('residence_practical_course',{'base':base['option_id'],'terms':ref,'clock':world['clock']}),
            world_request={'operation':op,'addressed_party_ref':None,'material_object_ref':ref});out.append(row)
    return out[:24]
