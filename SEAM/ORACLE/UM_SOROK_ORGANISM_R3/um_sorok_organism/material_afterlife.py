"""Finite physical afterlife of produced objects, on the existing material world.

A retired thing is no longer a currently available means. Its maker, title,
material and witnessed history are conserved. A sourcefree lifecycle charter
is a provisional objective premise, not empirical degradation, a person's
valuation, a guarantee of recall, or a command to destroy an actual artifact.
"""
from .types import GRADE, digest, stable_id, copy

POLICY='SOURCEFREE_FINITE_PRODUCT_LIFECYCLE_R1'
RECYCLE='RECYCLE_OBJECT'
EXPIRE='MATERIAL_SERVICE_LIFE_ENDED'


def charter(world,obj):
    table=world.get('ordinary_product_lifecycle_charters',{})
    if type(table) is not dict:raise ValueError('PRODUCT_LIFECYCLE_INVALID_CHARTERS')
    origin=obj.get('ordinary_product_origin')
    c=table.get(origin['form_ref']) if origin else None
    if c is None:return None
    if (type(c) is not dict or set(c)!={'id','source_ref','policy','service_ticks','recovery_sites','recovered_units'}
            or c['policy']!=POLICY or any(type(c[k]) is not str or not c[k] for k in ('id','source_ref'))
            or type(c['service_ticks']) is not int or not 1<=c['service_ticks']<=3650
            or type(c['recovered_units']) is not int or not 0<=c['recovered_units']<=1
            or type(c['recovery_sites']) is not dict or any(type(x) is not str or x not in world['sites'] for x in c['recovery_sites'])):
        raise ValueError('PRODUCT_LIFECYCLE_INVALID_CHARTER')
    for site,r in c['recovery_sites'].items():
        if (type(r) is not dict or set(r)!={'controller','participants'} or r['controller'] not in world['accounts']
                or type(r['participants']) is not list or any(type(a) is not str or a not in world['positions'] for a in r['participants'])
                or len(set(r['participants']))!=len(r['participants'])):raise ValueError('PRODUCT_LIFECYCLE_INVALID_RECOVERY_GRANT')
    return c


def _row(world,obj,c,clock,op,actor,location,**extra):
    body={'object_ref':obj['id'],'origin_ref':obj['ordinary_product_origin']['id'],
          'charter_ref':c['id'],'charter_digest':digest(c),'clock':clock,'operation':op,
          'actor':actor,'location':location,'grade':GRADE,**extra}
    return {**body,'id':stable_id('ordinary_product_terminal',{'world':world['id'],**body})}


def _terminal_owner(world,obj,clock):
    from .material_succession import title_state
    state=title_state(world,obj,through=clock)
    return state['owner'] if state else obj['ordinary_product_origin']['owner']


def _location_before(obj,clock):
    loc=obj['ordinary_handling']['initial']['location']
    for r in obj.get('ordinary_handling_history',[]):
        if r['clock']>=clock:break
        loc=r['after']['location']
    return loc


def _authorized_recycler(world,obj,actor,clock):
    from .material_succession import title_state,_seller_authorized
    state=title_state(world,obj,through=clock)
    if state is None:
        # Nontransferable institutional production still needs explicit local
        # recycling authority. Neither a maker nor a visitor gets title.
        return actor==obj['ordinary_product_origin']['owner']
    return state['offer'] is None and _seller_authorized(state['charter'],state['owner'],actor)


def terminal_state(world,obj,*,through=None,allow_due=False,object_ref=None):
    """Return an exact terminal occurrence, independently of later recollection.

    Historic reads before the occurrence remain possible. Nothing in this
    function licenses the historical consumer to infer a currently existing
    object or a person's recognition of loss.
    """
    from .world import _exact_material_delta
    c=charter(world,obj);row=obj.get('ordinary_terminal_record')
    # The material namespace also contains legacy/opaque fixtures and public
    # notice collisions. They need not have embedded lifecycle identities.
    # At world traversal use the authoritative dictionary key, so an orphan
    # recovery claim or event cannot disappear merely by stripping obj['id'].
    ref=object_ref if object_ref is not None else obj.get('id')
    claims=[x for x in world.get('material_claims',[]) if x.get('kind')=='ORDINARY_PRODUCT_RECOVERY' and x.get('object_ref')==ref]
    events=[x for x in world.get('public_history',[]) if x.get('action')==RECYCLE and x.get('object_ref')==ref and x.get('status')=='PERFORMED']
    if c is None:
        if row or claims or events or obj.get('ordinary_lifecycle_digest'):raise ValueError('PRODUCT_LIFECYCLE_SOURCE_MISSING')
        return None
    if type(ref) is not str or not ref or obj.get('id')!=ref:
        raise ValueError('PRODUCT_LIFECYCLE_OBJECT_ID_DIVERGENCE')
    if obj.get('ordinary_lifecycle_digest')!=digest(c):raise ValueError('PRODUCT_LIFECYCLE_SOURCE_DIVERGENCE')
    due=obj['created_clock']+c['service_ticks'];now=world['clock']
    if row is None:
        if claims or events or obj.get('visible') is not True or (now>=due and not allow_due):raise ValueError('PRODUCT_LIFECYCLE_TERMINAL_MISSING')
        return None
    if (type(row) is not dict or obj.get('visible') is not False or type(row.get('clock')) is not int
            or not obj['created_clock']<row['clock']<=min(now,due)):
        raise ValueError('PRODUCT_LIFECYCLE_INVALID_TERMINAL')
    t=row['clock'];op=row.get('operation');actor=row.get('actor');cut=t if op==EXPIRE else t-1
    loc=_location_before(obj,cut+1);owner=_terminal_owner(world,obj,cut)
    if obj.get('location')!=loc or any(r['clock']>cut for r in obj.get('ordinary_handling_history',[])) or any(r['clock']>cut for r in obj.get('ordinary_title_history',[])):
        raise ValueError('PRODUCT_LIFECYCLE_POST_TERMINAL_ACT')
    if op==EXPIRE:
        expected=_row(world,obj,c,due,EXPIRE,None,loc,owner=owner,recovered_units=0,not_actor_act=True)
        if t!=due or claims or events:raise ValueError('PRODUCT_LIFECYCLE_EXPIRY_DIVERGENCE')
    elif op==RECYCLE:
        if (actor not in world['positions'] or loc not in c['recovery_sites'] or not _authorized_recycler(world,obj,actor,t-1)
                or len(claims)!=1 or len(events)!=1 or events[0].get('clock')!=t or events[0].get('actor')!=actor
                or events[0].get('ordinary_terminal_ref')!=row.get('id')):raise ValueError('PRODUCT_LIFECYCLE_RECOVERY_SOURCE_MISSING')
        grant=c['recovery_sites'][loc]
        if actor!=grant['controller'] and actor not in grant['participants']:raise ValueError('PRODUCT_RECOVERY_UNSOURCED_SITE_RIGHT')
        prior=row.get('stock_before');units=c['recovered_units'];after=_exact_material_delta(prior,units,'PRODUCT_LIFECYCLE_STOCK_INVALID')
        expected=_row(world,obj,c,t,RECYCLE,actor,loc,owner=owner,recovery_controller=grant['controller'],recovered_units=units,stock_before=prior,stock_after=after,not_actor_act=False)
        if claims[0]!={'kind':'ORDINARY_PRODUCT_RECOVERY','object_ref':ref,'clock':t,'terminal':expected,'grade':GRADE}:raise ValueError('PRODUCT_LIFECYCLE_RECOVERY_CLAIM_DIVERGENCE')
    else:raise ValueError('PRODUCT_LIFECYCLE_UNKNOWN_TERMINAL')
    if row!=expected:raise ValueError('PRODUCT_LIFECYCLE_TERMINAL_DIVERGENCE')
    return row if through is None or t<=through else None


def next_boundary(world,horizon):
    now=world['clock'];out=[]
    for ref,obj in world.get('material_objects',{}).items():
        c=charter(world,obj);row=terminal_state(world,obj,object_ref=ref)
        if c and row is None:
            t=obj['created_clock']+c['service_ticks']
            if now<t<=now+horizon:out.append((t,obj['id']))
    if not out:return None
    t,ref=min(out)
    return {'at':t,'kind':'ORDINARY_PRODUCT_LIFE_BOUNDARY','source_ref':ref,'actor':None,'grade':GRADE}


def settle_boundary(world):
    now=world['clock'];out=[]
    for ref,obj in world.get('material_objects',{}).items():
        c=charter(world,obj);row=terminal_state(world,obj,allow_due=True,object_ref=ref)
        if c is None or row is not None:continue
        due=obj['created_clock']+c['service_ticks']
        if now>due:raise ValueError('PRODUCT_LIFECYCLE_SKIPPED_BOUNDARY')
        if now!=due:continue
        # A detailed act completed at this closing clock may legitimately
        # move/transfer the object. Terminal expiry follows that actual act.
        # Retain its post-act location/title without creating a second event.
        loc=obj['location'];owner=_terminal_owner(world,obj,now)
        row=_row(world,obj,c,now,EXPIRE,None,loc,owner=owner,recovered_units=0,not_actor_act=True)
        obj['ordinary_terminal_record']=row;obj['visible']=False;out.append(row)
    return out


def _recovery_authority(world,obj,aid,location):
    """One incumbent objective qualification shared by offer and settlement.

    This is not the actor's valuation, a disclosure of inventory or an
    undertaking to recycle. Recheck it at actual world settlement.
    """
    from .material_objects import ordinary_object_state
    from .world import _effective_material_controller
    c=charter(world,obj)
    if not c:return None,None,'PRODUCT_RECOVERY_NO_CHARTER'
    ordinary_object_state(world,obj)
    if terminal_state(world,obj) or not _authorized_recycler(world,obj,aid,world['clock']):
        return None,None,'PRODUCT_RECOVERY_TITLE_OR_STATE_WITHHELD'
    if location not in c['recovery_sites']:return None,None,'PRODUCT_RECOVERY_NO_SITE'
    controller,error=_effective_material_controller(world,location,world['sites'][location])
    grant=c['recovery_sites'][location]
    if error or controller!=grant['controller'] or (aid!=controller and aid not in grant['participants']):
        return None,None,'PRODUCT_RECOVERY_SITE_RIGHT_WITHHELD'
    return c,controller,None


def projected_recovery_opportunities(actor,world,access):
    """Read only actually visible, presently authorized particular objects.

    Keep the charter, title history, recovery quantity and hidden stock in
    the objective owner. The actor sees a provisional practical possibility,
    not an objective guarantee, a newly acquired motive or compulsory loss.
    """
    from .organism import eligible
    from .material_objects import ordinary_actor_visual_access
    aid=actor['id'];now=world['clock'];loc=access.location
    if (actor['role']!='adult' or aid!=access.actor or now!=access.world_clock
            or world['positions'].get(aid)!=loc or not eligible(actor['body'],RECYCLE)[0]
            or not ordinary_actor_visual_access(world,actor,loc)):return []
    visible={q.get('material_object_ref') for q in access.cues
             if q.get('kind')=='material_object_present'}-{None}
    out=[]
    for ref in sorted(visible):
        obj=world.get('material_objects',{}).get(ref)
        if not isinstance(obj,dict) or obj.get('location')!=loc or obj.get('visible') is not True:continue
        c,controller,error=_recovery_authority(world,obj,aid,loc)
        if error:continue
        identity={'actor':aid,'clock':now,'location':loc,'object_ref':ref}
        out.append({'id':stable_id('actor_recovery_opportunity',identity),
            'kind':'actor_object_recovery_opportunity','clock':now,'location':loc,
            'modality':'practical','tags':['object_recovery_opportunity'],'operation':RECYCLE,
            'material_object_ref':ref,'binding_status':'PRESENT_QUALIFIED_RECOVERY_NOT_ASSENT',
            'not_actor_assent_or_knowledge':True,'grade':GRADE})
        if len(out)>=32:break
    return out


def recovery_alternatives(constitution,access,operation):
    if (operation!=RECYCLE or constitution.actor!=access.actor
            or constitution.clock!=access.world_clock):return []
    return [{'option_id':stable_id('recovery_practical_option',
                {'actor':constitution.actor,'opportunity':q['id']}),
        'actor':constitution.actor,'as_of_clock':constitution.clock,'operation':RECYCLE,
        'project_id':None,'grounds_status':'ACTOR_ACCESSIBLE_OBJECT_RECOVERY_COURSE',
        'world_request':{'operation':RECYCLE,'addressed_party_ref':None,
                         'material_object_ref':q['material_object_ref']},
        'opportunity_ref':q['id'],'binding_status':q['binding_status'],
        'anticipated_difference':None,'not_actor_self_account':True,
        'not_world_outcome':True,'source_grade':GRADE}
        for q in access.cues if q.get('kind')=='actor_object_recovery_opportunity'
        and q.get('operation')==RECYCLE and q.get('clock')==access.world_clock
        and q.get('location')==access.location]


def settle_recovery(world,actors,attempt,location):
    from .material_objects import ordinary_actor_visual_access,_stock
    from .world import _exact_material_delta
    def blocked(reason):return {'status':'BLOCKED','outcome':reason}
    obj=world.get('material_objects',{}).get(attempt.object_ref);aid=attempt.actor
    if (not isinstance(obj,dict) or attempt.target is not None or obj.get('location')!=location
            or actors[aid]['role']!='adult' or not ordinary_actor_visual_access(world,actors[aid],location)):
        return blocked('PRODUCT_RECOVERY_NOT_PRESENT')
    c,controller,error=_recovery_authority(world,obj,aid,location)
    if error:return blocked(error)
    site=world['sites'][location]
    prior=_stock(site);units=c['recovered_units'];after=_exact_material_delta(prior,units,'PRODUCT_RECOVERY_INVALID_STOCK')
    row=_row(world,obj,c,world['clock']+1,RECYCLE,aid,location,owner=_terminal_owner(world,obj,world['clock']),recovery_controller=controller,recovered_units=units,stock_before=prior,stock_after=after,not_actor_act=False)
    site['stock']=after;obj['ordinary_terminal_record']=row;obj['visible']=False
    world.setdefault('material_claims',[]).append({'kind':'ORDINARY_PRODUCT_RECOVERY','object_ref':obj['id'],'clock':row['clock'],'terminal':row,'grade':GRADE})
    return {'status':'PERFORMED','outcome':'ORDINARY_PRODUCT_RECOVERED','receipt_ref':row['id']}
