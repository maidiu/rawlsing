"""An institution's objective historical cessation, succession of phases and
public trace in the existing world. No automatic disappearance of occupants,
retrospective undoing of material history, new assent, or actor knowledge.

Authored phase changes are provisional independent world facts, not claims of
empirical historical calibration or autonomous administrative negotiation.
"""
from .types import GRADE, copy, digest, stable_id
from .organism import ACTIONS

POLICY='SOURCEFREE_INSTITUTIONAL_LIFECYCLE_R1'
STATES=frozenset(('OPERATING','SUSPENDED','ENDED'))


def _food_price(raw):
    # Reuse the actual purchase owner's monetary representation guard.
    from .world import _cash_amount
    return _cash_amount(raw,'LIFECYCLE_INVALID_FOOD_PRICE')


def _wage_rate(raw):
    from .world import _cash_amount
    rate=_cash_amount(raw,'LIFECYCLE_INVALID_WAGE_RATE')
    if rate<=0:raise ValueError('LIFECYCLE_WAGE_RATE_NOT_POSITIVE')
    return rate


def charters(world):
    rows=world.get('institutional_lifecycle_charters',{})
    if type(rows) is not dict:raise ValueError('LIFECYCLE_INVALID_CHARTERS')
    result={};ids=set()
    for site,c in rows.items():
        required={'id','policy','source_ref','controller','operations','restrict_entry','restrict_supply','transitions'}
        if (site not in world['sites'] or type(c) is not dict or not required<=set(c)<=required|{'opening_food_price','opening_wage'} or c['policy']!=POLICY
                or type(c['id']) is not str or not c['id'] or c['id'] in ids
                or type(c['source_ref']) is not str or not c['source_ref']
                or world.get('institutions',{}).get(c['controller'],{}).get('controls')!=site
                or world['sites'][site].get('controller',c['controller'])!=c['controller']
                or c['controller'] not in world['accounts']
                or type(c['operations']) is not list or any(type(op) is not str or op not in ACTIONS or op=='MOVE' for op in c['operations'])
                or len(c['operations'])!=len(set(c['operations']))
                or type(c['restrict_entry']) is not bool or type(c['restrict_supply']) is not bool
                or not(c['operations'] or c['restrict_entry'] or c['restrict_supply'] or 'opening_food_price' in c or 'opening_wage' in c)
                or type(c['transitions']) is not list or not 1<=len(c['transitions'])<=64):
            raise ValueError('LIFECYCLE_INVALID_CHARTER')
        ids.add(c['id']);prior='OPERATING';clock=0
        price=None;changed_price=False
        if 'opening_food_price' in c:
            price=_food_price(c['opening_food_price'])
            if 'food_price' not in world['sites'][site]:
                raise ValueError('LIFECYCLE_PRICE_OPENING_UNBOUND')
            if world['clock']==0 and _food_price(world['sites'][site]['food_price'])!=price:
                raise ValueError('LIFECYCLE_PRICE_OPENING_UNBOUND')
        wage=None;changed_wage=False
        if 'opening_wage' in c:
            # A separately accepted contract is not amendable by a world
            # schedule. The current uncontracted wage lane cannot adjudicate
            # future contractual renegotiation.
            if site in world.get('work_regimes',{}):
                raise ValueError('LIFECYCLE_WAGE_CONTRACT_SUCCESSION_REQUIRED')
            wage=_wage_rate(c['opening_wage'])
            institution=world['institutions'][c['controller']]
            if 'wage' not in institution:
                raise ValueError('LIFECYCLE_WAGE_OPENING_UNBOUND')
            if world['clock']==0 and _wage_rate(institution['wage'])!=wage:
                raise ValueError('LIFECYCLE_WAGE_OPENING_UNBOUND')
        for t in c['transitions']:
            if (type(t) is not dict or set(t)-{'id','clock','state','notice','food_price','wage'} or not {'id','clock','state'}<=set(t)
                    or type(t['id']) is not str or not t['id'] or t['id'] in ids
                    or type(t['clock']) is not int or not clock<t['clock']<=1000000
                    or t['state'] not in STATES or prior=='ENDED'):
                raise ValueError('LIFECYCLE_INVALID_PHASE_TRANSITION')
            if 'food_price' in t:
                if price is None:raise ValueError('LIFECYCLE_PRICE_OPENING_UNBOUND')
                new_price=_food_price(t['food_price'])
                if new_price==price:raise ValueError('LIFECYCLE_PRICE_NO_CHANGE')
                price=new_price;changed_price=True
            if 'wage' in t:
                if wage is None:raise ValueError('LIFECYCLE_WAGE_OPENING_UNBOUND')
                new_wage=_wage_rate(t['wage'])
                if new_wage==wage:raise ValueError('LIFECYCLE_WAGE_NO_CHANGE')
                wage=new_wage;changed_wage=True
            if t['state']==prior and not {'food_price','wage'}&set(t):
                raise ValueError('LIFECYCLE_INVALID_PHASE_TRANSITION')
            if 'notice' in t:
                n=t['notice']
                if (type(n) is not dict or not {'location','public_text','visible_days'}<=set(n)<={'location','public_text','visible_days','public_terms'}
                        or n['location'] not in world['sites'] or type(n['public_text']) is not str
                        or not n['public_text'].strip() or len(n['public_text'])>500
                        or type(n['visible_days']) is not int or not 1<=n['visible_days']<=3650
                        or type(n.get('public_terms',[])) is not list or len(n.get('public_terms',[]))>32
                        or any(type(x) is not str or not x.strip() or len(x)>100 for x in n.get('public_terms',[]))):
                    raise ValueError('LIFECYCLE_INVALID_PUBLIC_NOTICE')
            ids.add(t['id']);clock=t['clock'];prior=t['state']
        if 'opening_food_price' in c and not changed_price:
            raise ValueError('LIFECYCLE_PRICE_NO_CHANGE')
        if 'opening_wage' in c and not changed_wage:
            raise ValueError('LIFECYCLE_WAGE_NO_CHANGE')
        result[site]=c
    return result


def phase_at(world,site,clock=None):
    """Source schedule may be read prospectively, never as an actor receipt."""
    c=charters(world).get(site)
    if c is None:return None
    clock=world['clock'] if clock is None else clock
    prior='OPERATING';t=None
    for row in c['transitions']:
        if row['clock']>clock:break
        if row['state']!=prior:prior=row['state'];t=row
    return {'site':site,'charter_ref':c['id'],'source_ref':c['source_ref'],
        'charter_digest':digest(c),'phase':prior,'transition_ref':t['id'] if t else None,
        'operations':c['operations'],'restrict_entry':c['restrict_entry'],'restrict_supply':c['restrict_supply']}


def _receipt(world,site,c,t,prior,prior_price=None,prior_wage=None):
    r={'site':site,'charter_ref':c['id'],'charter_digest':digest(c),'source_ref':c['source_ref'],
       'controller':c['controller'],'transition_ref':t['id'],'clock':t['clock'],'prior_phase':prior,
       'phase':t['state'],'not_actor_consent_knowledge_or_relocation':True,'grade':GRADE}
    if 'food_price' in t:
        r.update(prior_food_price=prior_price,food_price=_food_price(t['food_price']),
                 not_price_knowledge_or_purchased_goods=True)
    if 'wage' in t:
        r.update(prior_wage=prior_wage,wage=_wage_rate(t['wage']),
                 not_worker_consent_paid_or_earned_wage=True)
    r['id']=stable_id('institutional_lifecycle',{'world':world['id'],**r});return r


def _notice(world,r,t):
    n=t.get('notice')
    if n is None:return None
    return {'id':stable_id('institutional_lifecycle_notice',{'world':world['id'],'transition':r['id']}),
        'location':n['location'],'public_text':n['public_text'],'public':True,'effective_from':r['clock'],
        **({'public_terms':copy(n['public_terms'])} if 'public_terms' in n else {}),
        'effective_until':r['clock']+n['visible_days']-1,'source_ref':r['source_ref'],
        'lifecycle_transition_ref':r['id'],'grade':GRADE}


def _expected(world,through):
    expected=[]
    for site,c in charters(world).items():
        prior='OPERATING';price=c.get('opening_food_price');wage=c.get('opening_wage')
        for t in c['transitions']:
            if t['clock']>through:break
            r=_receipt(world,site,c,t,prior,price,wage);expected.append((r,_notice(world,r,t)));prior=t['state']
            if 'food_price' in t:price=_food_price(t['food_price'])
            if 'wage' in t:wage=_wage_rate(t['wage'])
    return sorted(expected,key=lambda x:(x[0]['clock'],x[0]['site'],x[0]['transition_ref']))


def history(world,*,through=None):
    now=world['clock'];through=now if through is None else through
    rows=world.get('institutional_lifecycle_history',[])
    if type(rows) is not list:raise ValueError('LIFECYCLE_INVALID_HISTORY')
    expected=_expected(world,through)
    if rows!=[r for r,_ in expected]:raise ValueError('LIFECYCLE_HISTORY_SOURCE_DIVERGENCE')
    notices=[n for n in world.get('public_notices',[]) if type(n) is dict and 'lifecycle_transition_ref' in n]
    if sorted(notices,key=lambda x:x['id'])!=sorted([n for _,n in expected if n],key=lambda x:x['id']):
        raise ValueError('LIFECYCLE_NOTICE_SOURCE_DIVERGENCE')
    # The mutable site field is the incumbent micro/aggregate purchase input.
    # Its present value must reconstruct from the immutable opening and actual
    # lifecycle prefix, not from an unrecorded account or stock mutation.
    for site,c in charters(world).items():
        price=c.get('opening_food_price');wage=c.get('opening_wage')
        for t in c['transitions']:
            if t['clock']>through:break
            if 'food_price' in t:price=_food_price(t['food_price'])
            if 'wage' in t:wage=_wage_rate(t['wage'])
        if price is not None and _food_price(world['sites'][site]['food_price'])!=price:
            raise ValueError('LIFECYCLE_PRICE_HISTORY_DIVERGENCE')
        if wage is not None and _wage_rate(world['institutions'][c['controller']]['wage'])!=wage:
            raise ValueError('LIFECYCLE_WAGE_HISTORY_DIVERGENCE')
    return rows


def next_boundary(world,horizon):
    history(world);now=world['clock'];rows=[(t['clock'],site,t['id']) for site,c in charters(world).items() for t in c['transitions'] if now<t['clock']<=now+horizon]
    if not rows:return None
    t,site,ref=min(rows);return {'at':t,'kind':'INSTITUTIONAL_LIFECYCLE_BOUNDARY','actor':None,'location':site,'source_ref':ref,'grade':GRADE}


def settle_boundary(world):
    if not world.get('institutional_lifecycle_charters') and not world.get('institutional_lifecycle_history'):return []
    now=world['clock'];expected=_expected(world,now);prior=_expected(world,now-1)
    rows=world.get('institutional_lifecycle_history',[])
    if rows==[r for r,_ in expected]:history(world);return []
    history(world,through=now-1)
    if len(prior)>len(expected):raise ValueError('LIFECYCLE_HISTORY_REWIND')
    new=expected[len(prior):]
    # Qualify all additions before mutating any of these boundary facts.
    existing={x.get('id') for x in world.get('public_notices',[])}
    for r,n in new:
        if n is not None:
            if n['id'] in existing:raise ValueError('LIFECYCLE_NOTICE_ID_REUSE')
            existing.add(n['id'])
        if 'food_price' in r and _food_price(world['sites'][r['site']]['food_price'])!=r['prior_food_price']:
            raise ValueError('LIFECYCLE_PRICE_HISTORY_DIVERGENCE')
        if 'wage' in r and _wage_rate(world['institutions'][r['controller']]['wage'])!=r['prior_wage']:
            raise ValueError('LIFECYCLE_WAGE_HISTORY_DIVERGENCE')
    for r,n in new:
        if 'food_price' in r:
            world['sites'][r['site']]['food_price']=r['food_price']
        if 'wage' in r:
            world['institutions'][r['controller']]['wage']=r['wage']
        if n is not None:world.setdefault('public_notices',[]).append(n)
        world.setdefault('institutional_lifecycle_history',[]).append(r)
    history(world);return [r for r,_ in new]


def entry_allowed(world,site,clock=None):
    q=phase_at(world,site,clock)
    return q is None or q['phase']=='OPERATING' or not q['restrict_entry']


def operation_evaluation(world,site,op):
    q=phase_at(world,site)
    if q is None or op not in q['operations']:return None
    allowed=q['phase']=='OPERATING'
    return {'rule_ref':q['charter_ref'],'source_ref':q['source_ref'],'decision':'PERMITTED_BY_RULE' if allowed else 'BLOCKED',
        'clause_outcomes':[{'status':'MET' if allowed else 'NOT_MET','basis':'OBJECTIVE_INSTITUTIONAL_LIFECYCLE',
            **({'actual_source_ref':q['transition_ref']} if q['transition_ref'] else {})}]}


def supply_withheld(world,c,clock):
    result=[]
    for site in (c['supplier_site'],c['buyer_site']):
        q=phase_at(world,site,clock)
        if q and q['restrict_supply'] and q['phase']!='OPERATING':result.append(q['transition_ref'])
    return sorted(result)
