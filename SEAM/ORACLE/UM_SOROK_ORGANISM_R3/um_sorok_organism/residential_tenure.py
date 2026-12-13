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
RENT_TRANSFER_POLICY='SOURCEFREE_ALL_OR_NOTHING_ACTUAL_RENT_TRANSFER_R1'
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
        if 'rent_transfer_basis' in r:
            if k not in ('TAKE_RESIDENCE','RENT_PAID','RENT_UNFUNDED'):
                raise ValueError('RESIDENCE_TRANSFER_BASIS_ON_NONPAYMENT')
            q=r['rent_transfer_basis']
            if type(q) is not dict:raise ValueError('RESIDENCE_INVALID_TRANSFER_BASIS')
            expected=_rent_transfer_basis(h,c,q.get('payer_opening'),q.get('provider_opening'))
            if q!=expected or r['rent_paid']!=q['rent_paid'] or r['rent_unfunded']!=q['rent_unfunded']:
                raise ValueError('RESIDENCE_RENT_TRANSFER_DIVERGENCE')
        clock=t;seen.add(ident)
    return cs,state


def _rent_transfer_basis(h,c,payer_opening,provider_opening):
    from .world import _exact_material_delta
    amount=_quantity(c['rent'],'RESIDENCE_RENT',positive=True)
    cash=_quantity(payer_opening,'RESIDENCE_PAYER_CASH')
    provider=_quantity(provider_opening,'RESIDENCE_PROVIDER_CASH')
    paid=amount if cash>=amount else _quantity(0,'RESIDENCE_NO_PAYMENT')
    return {'policy':RENT_TRANSFER_POLICY,'payer':h['purse'],'provider':c['provider'],
            'payer_opening':float(cash),'provider_opening':float(provider),
            'payer_closing':_exact_material_delta(float(cash),-paid,'RESIDENCE_RENT_DEBIT'),
            'provider_closing':_exact_material_delta(float(provider),paid,'RESIDENCE_RENT_CREDIT'),
            'rent_paid':float(paid),'rent_unfunded':float(amount-paid),
            'not_actor_assent_or_future_debt':True}


def _pay(world,h,c):
    payer=h['purse'];payee=c['provider']
    q=_rent_transfer_basis(h,c,world['accounts'][payer],world['accounts'][payee])
    if q['rent_paid']>0:world['accounts'].update({payer:q['payer_closing'],payee:q['provider_closing']})
    return q


def actual_residential_rent_boundary(world,terms_ref,rent_ref):
    """Exact funded or unfunded due boundary; no eviction or personal receipt.

    A finite entitlement may be materially retained or lost without changing
    anyone's physical position. Old receipts lacking the opening cash basis
    do not acquire the new allocation grade retrospectively.
    """
    cs,_=residence_history(world);c=cs.get(terms_ref)
    if c is None:return None
    rows=[r for r in world.get('residential_tenure_history',[]) if r['id']==rent_ref
          and r['terms_ref']==terms_ref and r['kind'] in ('RENT_PAID','RENT_UNFUNDED')]
    if not rows:return None
    if len(rows)!=1:raise ValueError('RESIDENCE_RENT_BOUNDARY_AMBIGUOUS')
    row=rows[0];q=row.get('rent_transfer_basis')
    if q is None:return None
    basis={'terms_ref':terms_ref,'household_ref':row['household'],'site':row['site'],
           'clock':row['clock'],'lease_ref':row['lease_ref'],'rent_ref':rent_ref,
           'rent_digest':digest(row),'kind':row['kind'],'rent_required':float(c['rent']),
           'actual_transfer_analyst_only':copy(q),
           'material_entitlement_after_boundary':('ACTIVE' if row['kind']=='RENT_PAID' else 'UNFUNDED_LAPSE'),
           'not_current_entitlement_or_eviction_or_personal_knowledge':True,'grade':GRADE}
    return {**basis,'id':stable_id('actual_residential_rent_boundary',basis)}


def same_boundary_standing_support_and_rent(world,terms_ref,rent_ref,standing_ref):
    """Actual household allocation precedes rent in the existing clock hook.

    Holding the actual opening and finite rent terms fixed, calculate the
    consequence of subtracting one actual standing transfer from the purse.
    This is local cash qualification, not traced money or a person's life
    under a counterfactual history. Subsequent physical reentry is independent.
    """
    from .household_reproduction import actual_household_standing_settlement
    rent=actual_residential_rent_boundary(world,terms_ref,rent_ref)
    if rent is None:return None
    support=actual_household_standing_settlement(world,rent['household_ref'],standing_ref)
    if support is None or support['clock']!=rent['clock']:return None
    actual=rent['actual_transfer_analyst_only']
    opening=_quantity(actual['payer_opening'],'RESIDENCE_STANDING_OPENING')
    contribution=_quantity(support['cash_paid'],'RESIDENCE_STANDING_PAID')
    if contribution>opening:raise ValueError('RESIDENCE_STANDING_EXCEEDS_OPENING')
    due=_quantity(rent['rent_required'],'RESIDENCE_RENT')
    lesser=due if opening-contribution>=due else 0
    paid=_quantity(actual['rent_paid'],'RESIDENCE_ACTUAL_RENT')
    if lesser>paid:raise ValueError('RESIDENCE_STANDING_EFFECT_DIVERGENCE')
    basis={'terms_ref':terms_ref,'household_ref':rent['household_ref'],'site':rent['site'],'clock':rent['clock'],
           'actual_standing_support':support,'actual_rent_boundary':rent,
           'fixed_purse_minus_this_transfer':float(opening-contribution),
           'fixed_rent_payment_minus_this_transfer':float(lesser),
           'local_rent_payment_difference':float(paid-lesser),
           'not_exclusive_cause_or_traced_coins_or_alternate_life':True,
           'not_current_entitlement_actual_eviction_or_actor_knowledge':True,'grade':GRADE}
    return {**basis,'id':stable_id('same_boundary_standing_support_and_rent',basis)}


def _residential_application_opening(world,actor,location,c,h,s):
    """The same qualified opening for actual finite residence acceptance."""
    def blocked(reason):return {'status':'BLOCKED','outcome':reason}
    if (actor['role']!='adult' or actor['id'] not in h['contributors'] or location!=c['office']
            or s and s['status']=='ACTIVE' or not c['application_from']<=world['clock']<=c['application_through']):
        return blocked('RESIDENTIAL_TERMS_NOT_AVAILABLE')
    if 'terms_notice_ref' in c:
        from .labor_dependency import _was_inspected
        if not _was_inspected(actor,c['terms_notice_ref'],world['clock']):
            return blocked('RESIDENTIAL_TERMS_NOT_PERSONALLY_INSPECTED')
    transfer=_rent_transfer_basis(h,c,world['accounts'][h['purse']],world['accounts'][c['provider']])
    if not transfer['rent_paid']:return blocked('RESIDENTIAL_INITIAL_RENT_UNFUNDED')
    return {'status':'QUALIFIED','transfer':transfer}


def feasible_residential_application(world,actors,location,actor_ref,terms_ref):
    """Present particular material opening, not authority to choose an end."""
    from .organism import eligible
    from .material_conjunction import evaluate_material_conjunction
    cs,state=residence_history(world);c=cs.get(terms_ref);actor=actors.get(actor_ref)
    if (c is None or actor is None or actor.get('id')!=actor_ref
            or actor.get('location')!=location or world['positions'].get(actor_ref)!=location
            or not eligible(actor['body'],'TAKE_RESIDENCE')[0]):return None
    gate=evaluate_material_conjunction(world,actor_ref,location,'TAKE_RESIDENCE',
                                       object_ref=terms_ref,recipient_ref=None)
    if gate['decision'] in ('BLOCKED','UNRESOLVED'):return None
    s=state.get(terms_ref);h=_charters(world)[c['household']]
    opening=_residential_application_opening(world,actor,location,c,h,s)
    if opening['status']!='QUALIFIED':return None
    basis={'actor_ref':actor_ref,'terms_ref':terms_ref,'terms_digest':digest(c),
           'household_ref':h['id'],'office':location,'residence_site':c['site'],
           'opening_clock':world['clock'],'prior_entitlement_status':s['status'] if s else 'NOT_ESTABLISHED',
           'rent_transfer_opening_analyst_only':opening['transfer'],
           'structural_gate_decision':gate['decision'],'structural_gate_readset':copy(gate['readset']),
           'not_allocated_or_accepted_or_relocated_or_actor_intention':True,'grade':GRADE}
    return {**basis,'id':stable_id('feasible_residential_application',basis)}


def actual_residential_reentry_after_lapse(world,terms_ref,lapse_ref,new_lease_ref,actor_ref,failed_clock,reentry_clock):
    """Exact independent restoration and actual movement, not felt eviction.

    A blocked MOVE can coincide with an actual loss of rights. A later
    qualified new authorization and actual reentry does not establish the
    person's causal explanation, continuing motive or future security.
    """
    cs,_=residence_history(world);c=cs.get(terms_ref)
    if (c is None or type(failed_clock) is not int or type(reentry_clock) is not int
            or not 1<=failed_clock<reentry_clock<=world['clock']):return None
    h=_charters(world)[c['household']]
    if actor_ref not in h['members']+c['visitors']:return None
    rows=[r for r in world.get('residential_tenure_history',[]) if r['terms_ref']==terms_ref]
    lapses=[r for r in rows if r['id']==lapse_ref and r['kind']=='RENT_UNFUNDED']
    leases=[r for r in rows if r['id']==new_lease_ref and r['kind']=='TAKE_RESIDENCE']
    if not lapses or not leases:return None
    if len(lapses)!=1 or len(leases)!=1:raise ValueError('RESIDENCE_REENTRY_SOURCE_AMBIGUOUS')
    lapse=lapses[0];lease=leases[0]
    if not lapse['clock']<failed_clock<lease['clock']<reentry_clock<=lease['end_clock']:return None
    if any(r['kind']=='TAKE_RESIDENCE' and lapse['clock']<r['clock']<lease['clock'] for r in rows):return None
    # At opening, rather than at the end of the MOVE interval, the new
    # lease must still be active. A same-beat later lapse cannot evict.
    if any(r.get('lease_ref')==new_lease_ref and r['kind'] in ('RENT_UNFUNDED','TENURE_EXPIRED','RELEASE_RESIDENCE')
           and r['clock']<reentry_clock for r in rows):return None
    def events(clock,status):
        return [e for e in world.get('public_history',[]) if e.get('actor')==actor_ref
                and e.get('clock')==clock and e.get('action')=='MOVE' and e.get('object_ref')==c['site']
                and e.get('status')==status]
    blocked=events(failed_clock,'BLOCKED');entered=events(reentry_clock,'PERFORMED')
    if not blocked or not entered:return None
    if len(blocked)!=1 or len(entered)!=1:raise ValueError('RESIDENCE_REENTRY_OCCURRENCE_AMBIGUOUS')
    basis={'terms_ref':terms_ref,'household_ref':h['id'],'site':c['site'],'actor_ref':actor_ref,
           'actual_lapse_ref':lapse_ref,'actual_lapse_digest':digest(lapse),
           'failed_move_clock':failed_clock,'failed_move_digest':digest(blocked[0]),
           'actual_new_lease_ref':new_lease_ref,'actual_new_lease_digest':digest(lease),
           'new_lease_authorizing_actor_ref':lease['actor'],'reentry_clock':reentry_clock,
           'reentry_move_digest':digest(entered[0]),
           'not_eviction_or_exclusive_cause_or_current_entitlement':True,
           'not_actor_motive_or_personal_knowledge':True,'grade':GRADE}
    return {**basis,'id':stable_id('actual_residential_reentry_after_lapse',basis)}


def read_lived_residential_reentry(ledger,terms_ref,lapse_ref,new_lease_ref,actor_ref,failed_clock,reentry_clock,*,world_id='w1'):
    """Retain the actual actor's qualified MOVE receipts; no shared biography."""
    from .ordinary_life import read_actor_lived_course
    version,world=ledger.world(world_id)
    actual=actual_residential_reentry_after_lapse(world,terms_ref,lapse_ref,new_lease_ref,actor_ref,failed_clock,reentry_clock)
    if actual is None:return None
    course=read_actor_lived_course(ledger,actor_ref,failed_clock-1,reentry_clock,world_id=world_id)
    if ledger.world(world_id)[0]!=version:raise ValueError('RESIDENCE_REENTRY_READ_CUT_CHANGED')
    own=[{'receipt_ref':r['id'],'experience_ref':r['experience_ref'],'clock':r['end_clock'],
          'own_operation':r['own_attempted_operation'],'own_status':r['own_status']}
         for r in course['timeline'] if r['kind']=='OWN_DETAILED_RECEIPT' and r['own_attempted_operation']=='MOVE'
         and (r['end_clock'],r['own_status']) in ((failed_clock,'BLOCKED'),(reentry_clock,'PERFORMED'))]
    basis={'actor':actor_ref,'actual_world_course_analyst_only':actual,'qualified_own_movement_receipts':own,
           'ledger_cut':course['ledger_cut'],'not_knowledge_of_others_finance_or_acquired_orientation':True,'grade':GRADE}
    return {**basis,'id':stable_id('lived_residential_reentry',basis)}


def settle_residential_action(world,actors,attempt,location):
    cs,state=residence_history(world);c=cs.get(attempt.object_ref);actor=attempt.actor
    def blocked(reason):return {'status':'BLOCKED','outcome':reason}
    if c is None or attempt.action not in OPERATIONS or attempt.target is not None or actors[actor]['role']!='adult':
        return blocked('NO_QUALIFIED_RESIDENTIAL_TERMS')
    h=_charters(world)[c['household']];s=state.get(c['id']);t=world['clock']+1
    if attempt.action=='TAKE_RESIDENCE':
        opening=_residential_application_opening(world,actors[actor],location,c,h,s)
        if opening['status']!='QUALIFIED':return opening
        transfer=opening['transfer']
        world['accounts'].update({h['purse']:transfer['payer_closing'],c['provider']:transfer['provider_closing']})
        r=_receipt(c,h,attempt.action,t,actor=actor,application_site=location,end_clock=t+c['duration'],
            rent_paid=float(c['rent']),rent_unfunded=0,rent_transfer_basis=transfer,actual_attempt_authority=attempt.intention)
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
        transfer=None
        if now==lease['end_clock']:kind='TENURE_EXPIRED';paid=unfunded=0
        else:
            transfer=_pay(world,h,c);paid=transfer['rent_paid'];unfunded=transfer['rent_unfunded']
            kind='RENT_PAID' if paid else 'RENT_UNFUNDED'
        out.append(_receipt(c,h,kind,now,lease_ref=lease['id'],rent_paid=paid,rent_unfunded=unfunded,
            **({'rent_transfer_basis':transfer} if transfer else {}),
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
