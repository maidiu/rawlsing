"""SORACLE R12 — a material object has a history independent of its meaning.

One actor can produce, inspect, later repair, remember, dislike or forget the
same artifact. The world retains its objective maker, site, material provenance,
controller and changes; nobody's current narration becomes the canonical
object. Producing labor does not automatically convey ownership, wages, love
or recognition. A subsequent actor can encounter an object made before them.
These operations are sourcefree bounded material approximations.
"""
import math
from .types import stable_id, GRADE, copy, digest
from .organism import eligible
from .practical_powers import active_repair_technique


def earned_material_use_balance(world, location, actor):
    """Opt-in, nontransferable use allowance earned by actual local WORK.

    The institution continues to own stock and products. Wages, physical
    availability and permission to spend material are independent. Replay
    existing work claims and artifact labor, not a second mutable account.
    Only micro work participates in this provisional charter.
    """
    from .world import _effective_material_controller
    site=world.get('sites',{}).get(location,{})
    c=site.get('earned_material_use')
    past=[(ref,lab) for ref,obj in world.get('material_objects',{}).items()
          for lab in obj.get('objective_labor_history',[])
          if lab.get('actor')==actor and (lab.get('earned_material_use') or {}).get('site')==location]
    claims=world.get('material_claims',[])
    spent=[row for row in claims if row.get('worker')==actor
           and (row.get('earned_material_use') or {}).get('site')==location]
    if c is None:
        if past or spent:raise ValueError('MATERIAL_USE_CHARTER_HISTORY_MISSING')
        return None
    controller,invalid=_effective_material_controller(world,location,site)
    if (type(c) is not dict or set(c)!={'id','source_ref','controller','effective_from','workers'}
            or invalid or controller is None or c.get('controller')!=controller
            or any(type(c.get(k)) is not str or not c[k] for k in ('id','source_ref'))
            or type(c.get('effective_from')) is not int or not 0<=c['effective_from']<=world['clock']
            or type(c.get('workers')) is not list or any(type(x) is not str or not x for x in c['workers'])
            or len(set(c['workers']))!=len(c['workers'])):
        raise ValueError('MATERIAL_USE_UNQUALIFIED_EARNED_CHARTER')
    if any(lab['earned_material_use'].get('charter')!=c for _,lab in past):
        raise ValueError('MATERIAL_USE_CHARTER_HISTORY_MISMATCH')
    if actor not in c['workers']:return None
    if actor in site.get('material_use_grants',[]):
        raise ValueError('MATERIAL_USE_OVERLAPPING_GRANT')
    events=world.get('public_history',[])
    # A claim's index is the incumbent WORK owner's actual occurrence pointer.
    by_claim={}; by_clock={}
    for e in events:
        if e.get('action')=='WORK' and e.get('status')=='PERFORMED' and e.get('material_claim_ref') is not None:
            by_claim.setdefault(e['material_claim_ref'],[]).append(e)
        if e.get('action') in ('MAKE_OBJECT','REPAIR') and e.get('status')=='PERFORMED':
            by_clock.setdefault((e.get('clock'),e.get('actor'),e.get('worked_material_object_ref'),e['action']),[]).append(e)
    timeline=[]
    for idx,row in enumerate(claims,1):
        if (row.get('worker')!=actor or row.get('site')!=location or 'goods_produced' not in row):continue
        clock=row.get('clock')
        if type(clock) is not int:raise ValueError('MATERIAL_USE_INVALID_WORK_CLOCK')
        if clock<c['effective_from']:continue
        if (row.get('controller')!=controller or row.get('worker_control_of_output') is not False
                or row.get('goods_produced')!=2 or clock>=world['clock']):
            raise ValueError('MATERIAL_USE_UNQUALIFIED_WORK_CLAIM')
        es=by_claim.get(idx,[])
        if len(es)!=1 or (es[0].get('actor'),es[0].get('clock'),es[0].get('outcome'))!=(actor,clock+1,'PRODUCED_GOODS_CONTROLLED_BY_OTHER'):
            raise ValueError('MATERIAL_USE_NO_EXACT_WORK_OCCURRENCE')
        timeline.append((clock+1,2,idx))
    spend_matches=[]
    for ref,obj in world.get('material_objects',{}).items():
        for labor in obj.get('objective_labor_history',[]):
            use=labor.get('earned_material_use')
            if labor.get('actor')!=actor or labor.get('site')!=location or labor.get('clock',-1)<=c['effective_from']:continue
            if type(use) is not dict or use.get('site')!=location:
                raise ValueError('MATERIAL_USE_MISSING_EXPENDITURE')
            operation=labor.get('operation');units={'MAKE_OBJECT':2,'REPAIR':1}.get(operation)
            clock=labor.get('clock')
            if (units is None or type(clock) is not int or not c['effective_from']<clock<=world['clock']
                    or use.get('charter')!=c or use.get('units')!=units
                    or labor.get('material_stock_units')!=units
                    or type(labor.get('stock_before')) not in (int,float)
                    or type(labor.get('stock_after')) not in (int,float)
                    or labor['stock_before']-labor['stock_after']!=units
                    or len(by_clock.get((clock,actor,ref,operation),[]))!=1):
                raise ValueError('MATERIAL_USE_UNQUALIFIED_EXPENDITURE')
            matches=[i for i,row in enumerate(spent) if row.get('clock')==clock
                     and row.get('object_ref')==ref and row.get('material_used')==units
                     and row.get('earned_material_use')==use
                     and row.get('kind') in (('OBJECT_PRODUCED',) if operation=='MAKE_OBJECT'
                         else ('OBJECT_REPAIRED_WITH_BORROWED_MEANS','OBJECT_REPAIRED_WITH_EARNED_USE'))]
            if len(matches)!=1 or matches[0] in spend_matches:
                raise ValueError('MATERIAL_USE_NO_EXACT_EXPENDITURE_CLAIM')
            spend_matches.extend(matches)
            timeline.append((clock,-units,use))
    if len(spend_matches)!=len(spent):raise ValueError('MATERIAL_USE_ORPHAN_EXPENDITURE_CLAIM')
    balance=0;earned=[];seen=set()
    for clock,delta,receipt in sorted(timeline,key=lambda x:x[0]):
        if clock in seen:raise ValueError('MATERIAL_USE_DUPLICATE_OCCURRENCE')
        seen.add(clock)
        if delta>0:earned.append(receipt)
        elif (receipt.get('prior_balance')!=balance or receipt.get('work_claim_refs')!=earned):
            raise ValueError('MATERIAL_USE_EXPENDITURE_HISTORY_MISMATCH')
        balance+=delta
        if balance<0:raise ValueError('MATERIAL_USE_OVERDRAWN')
    return {'site':location,'charter':copy(c),'balance':balance,'work_claim_refs':earned}


def _material_right(world, location, actor, units=1):
    """Independent controller or earned permission, never mere possession."""
    from .world import _effective_material_controller, _qualified_members
    site=world.get('sites',{}).get(location)
    if type(site) is not dict:return False,None
    controller,unqualified=_effective_material_controller(world,location,site)
    grants=_qualified_members(site,'material_use_grants','OBJECT_INVALID_MATERIAL_RIGHTS')
    if unqualified:return False,controller
    earned=earned_material_use_balance(world,location,actor)
    if controller is None or actor in grants:return True,controller
    return earned is not None and earned['balance']>=units,controller


def _earned_expenditure(world,location,actor,units):
    """Capture the independently borne expenditure on the actual labor row."""
    if actor in world['sites'][location].get('material_use_grants',[]):return {}
    basis=earned_material_use_balance(world,location,actor)
    if basis is None:return {}
    if basis['balance']<units:raise ValueError('MATERIAL_USE_OVERDRAWN')
    return {'earned_material_use':{'site':location,'charter':basis['charter'],
        'units':units,'prior_balance':basis['balance'],'work_claim_refs':basis['work_claim_refs']}}


def _stock(site):
    value=site.get('stock',0)
    if type(value) not in (int,float) or not math.isfinite(value) or value<0:
        raise ValueError('OBJECT_INVALID_MATERIAL_STOCK')
    return value


def can_make(world,actor,location):
    site=world.get('sites',{}).get(location)
    return (type(site) is dict and _material_right(world,location,actor,2)[0]
            and _stock(site)>=2)


def produce_artifact(world,actor_id,location,product_form_ref=None):
    """Actually consume available material and preserve unequal ownership."""
    site=world.get('sites',{}).get(location)
    allowed,controller=_material_right(world,location,actor_id,2)
    if not allowed:
        return {'status':'BLOCKED','outcome':'MATERIAL_USE_NOT_AUTHORIZED'}
    if _stock(site)<2:
        return {'status':'BLOCKED','outcome':'INSUFFICIENT_ARTIFACT_MATERIAL'}
    from .material_conjunction import productive_means_rules
    gate,uses=productive_means_rules(world,actor_id,location)
    if gate['decision'] in ('BLOCKED','UNRESOLVED'):
        return {'status':'BLOCKED','outcome':'PRODUCTIVE_MEANS_NOT_AUTHORIZED'}
    before=_stock(site)
    expenditure=_earned_expenditure(world,location,actor_id,2)
    from .world import _exact_material_delta
    remaining=_exact_material_delta(before,-2,'INVALID_ARTIFACT_STOCK_DELTA')
    owner=controller if type(controller) is str and controller else actor_id
    ref=stable_id('material_artifact',{
        'actor':actor_id,'world':world['id'],'clock':world['clock']+1,
        'count':len(world.get('material_objects',{}))})
    form=None;origin=None;handling=None
    if product_form_ref is not None and site.get('ordinary_product_forms') is not None:
        forms=ordinary_product_forms(world,location)
        form=forms.get(product_form_ref)
        if form is None or form['controller']!=owner:
            return {'status':'BLOCKED','outcome':'ORDINARY_PRODUCT_FORM_UNAVAILABLE'}
        handling=_product_handling(form,location)
        if not ordinary_surface_room(world,location,form['surface']):
            return {'status':'BLOCKED','outcome':'ORDINARY_SURFACE_FULL'}
        origin={'form_ref':form['id'],'form_digest':digest(form),'site':location,
                'clock':world['clock']+1,'maker':actor_id,'owner':owner,'object_ref':ref}
        origin['id']=stable_id('ordinary_product_origin',origin)
    from .material_provisioning import controllerless_material_use_basis
    pool_basis=controllerless_material_use_basis(world,actor_id,location,'MAKE_OBJECT',ref,2)
    # All current rights and material changes are qualified before mutation.
    applications=_plan_productive_means(world,actor_id,location,ref,uses)
    # Same pre-use material condition operator as repair, but production
    # creates a distinct object rather than improving an existing target.
    # This opt-in fictional law does not change inherited unscaled outputs.
    scaled=[row for row in applications if 'production_effectiveness' in uses[row['object_ref']]]
    effect={}
    output_condition=.56
    if scaled:
        if len(scaled)!=1:raise ValueError('PRODUCTIVE_MEANS_AMBIGUOUS_PRODUCTION_EFFECTIVENESS')
        row=scaled[0]
        output_condition=round(.56*row['condition_prior'],5)
        effect={'law':'CONDITION_SCALED_R1','base_condition':.56,
                'output_condition':output_condition,'tool_ref':row['object_ref']}
        row['production_effectiveness']=copy(effect)
        row['id']=_productive_application_id(row)
    refs=[r['id'] for r in applications]
    obj={
        'id':ref,'kind':'WORKED_MATERIAL_ARTIFACT',
        'location':location,'created_clock':world['clock']+1,
        'maker':actor_id,'owner':owner,'possessor':owner,
        'condition':output_condition,'visible':True,
        'objective_labor_history':[{
            'clock':world['clock']+1,'actor':actor_id,
            'operation':'MAKE_OBJECT','material_stock_units':2,
            'site':location,'status':'PERFORMED',
            'recipient_of_output':owner,
            'effective_material_controller':controller,
            'stock_before':before,'stock_after':remaining,
            **({'controllerless_pool_use_basis':copy(pool_basis)} if pool_basis is not None else {}),
            **expenditure,
            **({'productive_means_application_refs':refs} if refs else {}),
            **({'production_effectiveness':copy(effect)} if effect else {}),
            'consent_or_affection':'NOT_INFERRED','grade':GRADE}],
        'material_source_location':location,
        'condition_not_actor_belief':True,
        'actor_meanings':'EACH_ACTOR_OWNS_OWN_INTERPRETATION',
        'grade':GRADE,
    }
    if origin is not None:
        obj['ordinary_handling']=handling
        obj['ordinary_product_origin']=copy(origin)
        from .material_afterlife import charter as lifecycle_charter
        lifecycle=lifecycle_charter(world,obj)
        if lifecycle:obj['ordinary_lifecycle_digest']=digest(lifecycle)
        obj['objective_labor_history'][0]['ordinary_product_origin']=copy(origin)
    site['stock']=remaining
    world.setdefault('material_objects',{})[ref]=obj
    for row in applications:
        tool=world['material_objects'][row['object_ref']]
        tool['condition']=row['condition_after']
        tool.setdefault('objective_condition_history',[]).append(row)
    world.setdefault('material_claims',[]).append({
        'clock':world['clock']+1,'kind':'OBJECT_PRODUCED',
        'object_ref':ref,'worker':actor_id,'actual_owner':owner,
        'material_used':2,
        **({'controllerless_pool_use_basis':copy(pool_basis)} if pool_basis is not None else {}),
        **({'ordinary_product_origin':copy(origin)} if origin is not None else {}),
        **copy(expenditure),
        **({'productive_means_application_refs':refs} if refs else {}),
        **({'production_effectiveness':copy(effect)} if effect else {}),
        'wage_entitlement':'NOT_INFERRED_FROM_PRODUCTION_ALONE',
        'owner_not_identical_with_maker':owner!=actor_id,
        'grade':GRADE})
    return {'status':'PERFORMED','outcome':'MATERIAL_ARTIFACT_PRODUCED',
            'object_ref':ref,'real_maker':actor_id,'objective_owner':owner,
            'material_consumed':2,**({'ordinary_product_origin_ref':origin['id']} if origin is not None else {}),**({'productive_means_application_refs':refs} if refs else {}),'grade':GRADE}


def _productive_application_id(row):
    return stable_id('actual_productive_means_application',{k:v for k,v in row.items() if k!='id'})


def _plan_productive_means(world,actor,location,product_ref,uses,*,operation='MAKE_OBJECT'):
    """Actual productive use changes the independently held means itself.

    Explicit fictional law, discrete successful making or particular repair. No aggregate
    daily acts, inferred recognition, automatic transfer or empirical wear law.
    """
    if operation not in ('MAKE_OBJECT','REPAIR'):raise ValueError('PRODUCTIVE_MEANS_WRONG_OPERATION')
    rows=[]
    for ref,use in sorted(uses.items()):
        if ref==product_ref:raise ValueError('PRODUCTIVE_MEANS_TARGET_IS_MEANS')
        right=qualified_borrowed_means(world,actor,location,ref)
        if right[0]!='MET':raise ValueError('PRODUCTIVE_MEANS_RIGHT_CHANGED')
        obj=world['material_objects'][ref];prior=obj['condition']
        if type(prior) not in (int,float) or not math.isfinite(prior) or not 0<=prior<=1:
            raise ValueError('PRODUCTIVE_MEANS_INVALID_CONDITION')
        after=round(max(0,prior-use['wear']),5)
        row={'world_ref':world['id'],'object_ref':ref,'product_ref':product_ref,
             'actor':actor,'location':location,'clock':world['clock']+1,
             'gate_clock':world['clock'],'accepted_loan_ref':right[2],
             'rule_refs':sorted(use['rule_refs']),'source_refs':sorted(use['source_refs']),
             'rule_digests':dict(sorted(use['rule_digests'].items())),
             'condition_prior':prior,'condition_after':after,
             **({'provisional_wear_per_product':use['wear']} if operation=='MAKE_OBJECT' else
                {'operation':'REPAIR','provisional_wear_per_repair':use['wear']}),
             'cause_class':'ACTUAL_QUALIFIED_PRODUCTIVE_USE',
             'owner_unchanged':True,'personally_observed_by_actors':'NOT_INFERRED',
             'grade':GRADE}
        row['id']=_productive_application_id(row);rows.append(row)
    return rows


def resolve_productive_means_application(world,application_ref):
    """Objective source-qualified material afterlife, NOT actor access/uptake."""
    rows=[(obj,r) for obj in world.get('material_objects',{}).values()
          for r in obj.get('objective_condition_history',[]) if r.get('id')==application_ref]
    if len(rows)!=1:raise ValueError('PRODUCTIVE_MEANS_APPLICATION_NOT_UNIQUE')
    obj,row=rows[0]
    operation=row.get('operation','MAKE_OBJECT')
    wear_key={'MAKE_OBJECT':'provisional_wear_per_product','REPAIR':'provisional_wear_per_repair'}.get(operation)
    if (wear_key is None or wear_key not in row or row.get('product_ref')==obj['id']
            or row.get('cause_class')!='ACTUAL_QUALIFIED_PRODUCTIVE_USE'
            or row['id']!=_productive_application_id(row) or row['world_ref']!=world['id']
            or row['object_ref']!=obj['id'] or row['clock']!=row['gate_clock']+1
            or row['condition_after']!=round(max(0,row['condition_prior']-row[wear_key]),5)):
        raise ValueError('PRODUCTIVE_MEANS_APPLICATION_DRIFT')
    # The actual accepted custody occurrence remains required after return.
    _loan_state(world,obj)
    accepted=[r for r in obj.get('custody_history',[]) if r['id']==row['accepted_loan_ref']
              and r['kind']=='ACCEPT_ARTIFACT_LOAN' and r['borrower']==row['actor']
              and r['clock']<=row['gate_clock']<=r['deadline']]
    prior=[r for r in obj.get('custody_history',[]) if r['clock']<=row['gate_clock']]
    latest=prior[-1] if prior else {}
    accepted_still_active=(len(accepted)==1 and latest.get('kind') in ('ACCEPT_ARTIFACT_LOAN','CARRY_ARTIFACT')
        and latest.get('borrower')==row['actor'] and latest.get('to_site')==row['location']
        and not any(r['clock']>accepted[0]['clock'] and r['kind']=='RETURN_ARTIFACT_LOAN' for r in prior)
        and _loan_charter(world,obj,row['gate_clock'])==accepted[0]['charter_basis'])
    audits=[r['objective_rule_evaluation'] for r in world.get('material_gate_audit',[])
            if r.get('clock')==row['clock'] and r.get('actor')==row['actor'] and r.get('operation')==operation]
    gated=(len(audits)==1 and audits[0].get('decision')=='PERMITTED_BY_ALL_RULES'
           and row['accepted_loan_ref'] in audits[0].get('readset',[])
           and all(any(x['rule_ref']==ref and x['decision']=='PERMITTED_BY_RULE'
                       and (operation!='REPAIR' or x.get('target_object_ref')==row['product_ref'])
                       and any(c.get('actual_source_ref')==row['accepted_loan_ref'] and c['status']=='MET'
                               for c in x['clause_outcomes']) for x in audits[0]['evaluations'])
                   for ref in row['rule_refs']))
    product=world.get('material_objects',{}).get(row['product_ref'],{})
    labor=[r for r in product.get('objective_labor_history',[]) if r.get('operation')==operation
           and r.get('actor')==row['actor'] and r.get('clock')==row['clock']
           and r.get('site')==row['location'] and application_ref in r.get('productive_means_application_refs',[])]
    claims=[r for r in world.get('material_claims',[]) if r.get('kind')==('OBJECT_PRODUCED' if operation=='MAKE_OBJECT' else 'OBJECT_REPAIRED_WITH_BORROWED_MEANS')
            and r.get('object_ref')==row['product_ref'] and r.get('worker')==row['actor']
            and r.get('clock')==row['clock'] and application_ref in r.get('productive_means_application_refs',[])]
    events=[r for r in world.get('public_history',[]) if r.get('action')==operation
            and r.get('status')=='PERFORMED' and r.get('actor')==row['actor']
            and r.get('clock')==row['clock'] and r.get('worked_material_object_ref')==row['product_ref']]
    rules=[r for r in world.get('institutional_access_rules',[]) if r.get('id') in row['rule_refs']
           and r.get('operation')==operation and r.get('location') in (row['location'],'*')
           and (operation!='REPAIR' or r.get('target_object_ref')==row['product_ref'])
           and r.get('effective_from',0)<=row['gate_clock']
           and (r.get('effective_until') is None or r['effective_until']>=row['gate_clock'])
           and any(p.get('kind')=='BORROWED_ARTIFACT_MEANS' and p.get('object_ref')==obj['id']
                   and p.get('wear_per_product' if operation=='MAKE_OBJECT' else 'wear_per_repair')==row[wear_key] for p in r.get('all_of',[]))]
    if (not accepted_still_active or not gated or not all(len(x)==1 for x in (accepted,labor,claims,events))
            or (operation=='MAKE_OBJECT' and (product.get('maker')!=row['actor'] or product.get('created_clock')!=row['clock']))
            or (operation=='REPAIR' and (product.get('created_clock',row['clock'])>=row['clock']
                or labor[0].get('material_stock_units')!=1 or claims[0].get('material_used')!=1
                or labor[0].get('stock_before')-labor[0].get('stock_after')!=1
                or claims[0].get('condition_before')!=labor[0].get('condition_before')
                or claims[0].get('condition_after')!=labor[0].get('condition_after')
                or claims[0].get('condition_after')<=claims[0].get('condition_before')
                or claims[0].get('actual_owner')!=labor[0].get('owner_before')))
            or sorted(r['id'] for r in rules)!=row['rule_refs']
            or sorted({r['source_ref'] for r in rules})!=row['source_refs']
            or {r['id']:digest(r) for r in rules}!=row['rule_digests']):
        raise ValueError('PRODUCTIVE_MEANS_APPLICATION_UNBOUND')
    scaled=any(p.get('repair_effectiveness')=='CONDITION_SCALED_R1' and p.get('object_ref')==obj['id']
               for r in rules for p in r['all_of'])
    if scaled:
        e=row.get('repair_effectiveness');base=e.get('base_increment') if isinstance(e,dict) else None
        if (operation!='REPAIR' or type(base) not in (int,float) or not math.isfinite(base) or not 0<base<=1
                or e!={'law':'CONDITION_SCALED_R1','base_increment':base,
                       'effective_increment':round(base*row['condition_prior'],5),
                       'target_condition_prior':labor[0]['condition_before'],
                       'target_condition_after':labor[0]['condition_after'],'tool_ref':obj['id'],
                       'technique_ref':labor[0].get('acquired_component_technique_ref')}
                or (e['technique_ref'] is None and base!=.24)
                or labor[0].get('repair_effectiveness')!=e or claims[0].get('repair_effectiveness')!=e
                or e['target_condition_after']!=round(min(1,e['target_condition_prior']+e['effective_increment']),5)):
            raise ValueError('PRODUCTIVE_MEANS_APPLICATION_EFFECTIVENESS_DRIFT')
    elif 'repair_effectiveness' in row:
        raise ValueError('PRODUCTIVE_MEANS_APPLICATION_EFFECTIVENESS_UNSOURCED')
    production_scaled=any(p.get('production_effectiveness')=='CONDITION_SCALED_R1' and p.get('object_ref')==obj['id']
                          for r in rules for p in r['all_of'])
    if production_scaled:
        expected={'law':'CONDITION_SCALED_R1','base_condition':.56,
                  'output_condition':round(.56*row['condition_prior'],5),'tool_ref':obj['id']}
        if (operation!='MAKE_OBJECT' or row.get('production_effectiveness')!=expected
                or labor[0].get('production_effectiveness')!=expected or claims[0].get('production_effectiveness')!=expected
                or labor[0].get('material_stock_units')!=2 or claims[0].get('material_used')!=2
                or labor[0].get('stock_before',0)-labor[0].get('stock_after',0)!=2
                or claims[0].get('actual_owner')!=labor[0].get('recipient_of_output')):
            raise ValueError('PRODUCTIVE_MEANS_APPLICATION_PRODUCTION_DRIFT')
    elif 'production_effectiveness' in row:
        raise ValueError('PRODUCTIVE_MEANS_APPLICATION_PRODUCTION_UNSOURCED')
    return copy(row)


def material_objects_present(world,location):
    if world.get('sites',{}).get(location,{}).get('ordinary_surface_limits') is not None:
        ordinary_layout(world)
    # Hidden terminal objects remain source-checkable, not publicly visible.
    from .material_afterlife import terminal_state
    for x in world.get('material_objects',{}).values():
        if type(x) is dict and x.get('location')==location and ('ordinary_product_origin' in x or 'ordinary_terminal_record' in x):
            terminal_state(world,x)
    objects=[x for x in world.get('material_objects',{}).values()
        if type(x) is dict and x.get('location')==location
        and x.get('visible') is True and type(x.get('id')) is str]
    for obj in objects:
        validate_artifact_custody(world,obj)
        if 'ordinary_handling' in obj:ordinary_object_state(world,obj)
    return sorted(objects,key=lambda x:x['id'])


def repair_artifact(world,actor_id,location,object_ref,*,actor_state=None):
    """The real same object's condition can change across distinct workers."""
    obj=world.get('material_objects',{}).get(object_ref)
    if type(obj) is not dict or obj.get('location')!=location:
        return {'status':'BLOCKED','outcome':'MATERIAL_OBJECT_NOT_PRESENT'}
    validate_artifact_custody(world,obj)
    from .material_succession import use_authorized
    if not use_authorized(world,obj,actor_id):return {'status':'BLOCKED','outcome':'TITLE_USE_NOT_AUTHORIZED'}
    site=world.get('sites',{}).get(location,{})
    if not _material_right(world,location,actor_id)[0]:
        return {'status':'BLOCKED','outcome':'REPAIR_MATERIAL_USE_NOT_AUTHORIZED'}
    if _stock(site)<1:
        return {'status':'BLOCKED','outcome':'REPAIR_MATERIAL_NOT_AVAILABLE'}
    from .material_conjunction import productive_means_rules
    gate,uses=productive_means_rules(world,actor_id,location,operation='REPAIR',object_ref=object_ref)
    if gate['decision'] in ('BLOCKED','UNRESOLVED'):
        return {'status':'BLOCKED','outcome':'REPAIR_MEANS_NOT_AUTHORIZED'}
    prior=obj.get('condition')
    if type(prior) not in (int,float) or not 0<=prior<=1:
        raise ValueError('OBJECT_INVALID_CONDITION')
    if prior>=.98:
        return {'status':'PARTIAL','outcome':'ARTIFACT_ALREADY_IN_GOOD_CONDITION'}
    from .world import _exact_material_delta
    remaining=_exact_material_delta(_stock(site),-1,'INVALID_REPAIR_STOCK_DELTA')
    technique=None
    if actor_state is not None and actor_state.get('id')==actor_id:
        technique=active_repair_technique(actor_state,location)
    increment=technique['basis']['provisional_condition_increment'] if technique else .24
    applications=_plan_productive_means(world,actor_id,location,object_ref,uses,operation='REPAIR')
    # Independently qualified means can affect efficacy, not just access.
    # Explicit fictional law uses pre-use condition, never after-use wear.
    # Preserve the inherited technique increment as the independent base.
    scaled=[row for row in applications if 'repair_effectiveness' in uses[row['object_ref']]]
    effect={}
    if scaled:
        if len(scaled)!=1:raise ValueError('PRODUCTIVE_MEANS_AMBIGUOUS_REPAIR_EFFECTIVENESS')
        row=scaled[0]
        effective=round(increment*row['condition_prior'],5)
        updated=round(min(1,prior+effective),5)
        if updated<=prior:return {'status':'PARTIAL','outcome':'REPAIR_MEANS_NO_RESOLVABLE_GAIN'}
        effect={'law':'CONDITION_SCALED_R1','base_increment':increment,
                'effective_increment':effective,'target_condition_prior':prior,
                'target_condition_after':updated,'tool_ref':row['object_ref'],
                'technique_ref':technique['id'] if technique else None}
        row['repair_effectiveness']=copy(effect)
        row['id']=_productive_application_id(row)
    else:
        updated=round(min(1,prior+increment),5)
    refs=[r['id'] for r in applications]
    before=_stock(site)
    expenditure=_earned_expenditure(world,location,actor_id,1)
    from .material_provisioning import controllerless_material_use_basis
    pool_basis=controllerless_material_use_basis(world,actor_id,location,'REPAIR',object_ref,1)
    site['stock']=remaining
    obj['condition']=updated
    obj.setdefault('objective_labor_history',[]).append({
        'clock':world['clock']+1,'actor':actor_id,
        'operation':'REPAIR','material_stock_units':1,
        'condition_before':prior,'condition_after':updated,
        'owner_before':obj.get('owner'),
        'recipient_of_repaired_output':obj.get('owner'),
        'stock_after':remaining,
        **({'site':location,'stock_before':before,'controllerless_pool_use_basis':copy(pool_basis)} if pool_basis is not None else {}),
        **({'site':location,'stock_before':before} if expenditure else {}),
        **expenditure,
        **({'site':location,'stock_before':before,'productive_means_application_refs':refs} if refs else {}),
        **({'acquired_component_technique_ref':technique['id']} if technique else {}),
        **({'repair_effectiveness':copy(effect)} if effect else {}),
        'ownership_not_transferred_by_repair':True,
        'grade':GRADE})
    for row in applications:
        tool=world['material_objects'][row['object_ref']]
        tool['condition']=row['condition_after']
        tool.setdefault('objective_condition_history',[]).append(row)
    if refs or expenditure or pool_basis is not None:
        world.setdefault('material_claims',[]).append({'clock':world['clock']+1,
            'kind':('OBJECT_REPAIRED_WITH_BORROWED_MEANS' if refs else 'OBJECT_REPAIRED_WITH_EARNED_USE' if expenditure else 'OBJECT_REPAIRED_WITH_CONTROLLERLESS_POOL'),'object_ref':object_ref,
            'worker':actor_id,'actual_owner':obj['owner'],'material_used':1,
            'condition_before':prior,'condition_after':updated,
            **({'controllerless_pool_use_basis':copy(pool_basis)} if pool_basis is not None else {}),
            **({'productive_means_application_refs':refs} if refs else {}),
            **copy(expenditure),
            **({'repair_effectiveness':copy(effect)} if effect else {}),'grade':GRADE})
    return {'status':'PERFORMED','outcome':'MATERIAL_ARTIFACT_REPAIRED',
            'object_ref':object_ref,'condition_prior':prior,
            'condition_after':updated,'owner':obj.get('owner'),
            'source_labor_event_clock':world['clock']+1,
            **({'productive_means_application_refs':refs} if refs else {}),
            **({'acquired_component_technique_ref':technique['id']} if technique else {}),
            'grade':GRADE}


def adult_object_expression_sources(owner,clock):
    """An adult's own actual material encounter, not title or a teaching motive.

    This bounded reader reuses the native object encounter, personal path and
    participation owners. Its clock is the present settled world cut.
    """
    aid=owner['id'] if isinstance(owner,dict) else owner.actor
    role=owner.get('role') if isinstance(owner,dict) else owner.role
    def rows(k):return owner.get(k,[]) if isinstance(owner,dict) else getattr(owner,k,[])
    if role!='adult':return []
    operations={'INSPECT','MAKE_OBJECT','REPAIR','CARRY_ARTIFACT'}
    encounters=rows('object_encounters')
    candidates=encounters[-128:]
    event_keys={(q.get('event_ref'),q.get('experience_ref')) for q in candidates
        if q.get('personally_attempted_operation') in operations}
    if not event_keys:return []
    # Index relevant prior receipts once, rather than repeatedly scanning
    # the person's increasing lifetime archive per visible object.
    counts={};paths_by={};participation_by={}
    for q in encounters:counts[q.get('id')]=counts.get(q.get('id'),0)+1
    for p in rows('evidence_paths'):
        key=(p.get('event'),p.get('experience_ref'))
        if key in event_keys:paths_by.setdefault(key,[]).append(p)
    for p in rows('participation_history'):
        key=(p.get('event_ref'),p.get('experience_ref'))
        if key in event_keys and p.get('actor')==aid and p.get('own_status')=='PERFORMED':
            participation_by.setdefault(key,[]).append(p)
    out=[];seen=set()
    for q in reversed(candidates):
        obj=q.get('material_object_ref');ev=q.get('event_ref');ex=q.get('experience_ref');cue=q.get('perceived_cue_ref')
        op=q.get('personally_attempted_operation')
        if (q.get('actor')!=aid or type(obj) is not str or obj in seen
                or any(type(x) is not str for x in (ev,ex,cue)) or op not in operations
                or q.get('source_kind')!='performed_'+op.lower()
                or q.get('id')!=stable_id('object_experience',{'actor':aid,'event':ev,'cue':cue,'object':obj})):
            continue
        if counts.get(q['id'])!=1:continue
        paths=paths_by.get((ev,ex),[])
        ps=[x for x in participation_by.get((ev,ex),[]) if x.get('own_attempted_operation')==op]
        if len(paths)!=1 or len(ps)!=1 or cue not in paths[0].get('received_cue_refs',[]) or cue not in ps[0].get('received_cue_refs',[]):continue
        p=ps[0];t=p.get('experienced_clock')
        if (type(t) is not int or not 0<t<=clock or p.get('id')!=stable_id('participation',
                {'actor':aid,'event':ev,'experience':ex,'operation':op})):continue
        seen.add(obj);out.append({'object_ref':obj,'encounter_ref':q['id'],'event_ref':ev,
            'experience_ref':ex,'cue_ref':cue,'operation':op,'clock':t})
    return out


def adult_object_speech_alternatives(constitution,access):
    """A present object and person may solicit optional ordinary adult speech.

    No private Other state, lexical competence increment, ownership, conscious
    motive, educational role, project, or obligation is created by this read.
    """
    if constitution.actor!=access.actor or not eligible(constitution.body,'SPEAK')[0]:return []
    aid=constitution.actor;now=access.world_clock
    if constitution.clock!=now:return []
    objects={q.get('material_object_ref'):q['id'] for q in access.cues
        if q.get('kind')=='material_object_present' and q.get('clock')==now
        and q.get('location')==access.location and type(q.get('material_object_ref')) is str}
    peers={q.get('source_actor'):q['id'] for q in access.cues
        if q.get('kind')=='coactor_present' and q.get('clock')==now and q.get('location')==access.location
        and type(q.get('source_actor')) is str and q['source_actor']!=aid}
    if not objects or not peers:return []
    out=[]
    for source in adult_object_expression_sources(constitution,now):
        obj=source['object_ref']
        if obj not in objects:continue
        for other,presence in sorted(peers.items()):
            basis={'actor':aid,'clock':now,'location':access.location,'object':obj,'recipient':other,
                'object_presence':objects[obj],'recipient_presence':presence,'source':source}
            out.append({'option_id':stable_id('adult_material_reference_speech',basis),'actor':aid,
                'as_of_clock':now,'operation':'SPEAK','project_id':None,
                'grounds_status':'OWN_LIVED_OBJECT_MEETS_PRESENT_OTHER',
                'binding_status':'EXACT_CURRENT_VOLUNTARY_SPEECH_ADDRESS',
                'world_request':{'operation':'SPEAK','addressed_party_ref':other,'material_object_ref':obj},
                'speech_address_presence_ref':presence,'adult_material_reference_basis':basis,
                'anticipated_difference':None,'beneficiary_as_apprehended':None,
                'not_teaching_motive_or_recipient_reception':True,'source_grade':GRADE})
            if len(out)>=8:return out
    return out


def actual_adult_object_speech_standing(world,actor,basis,option_ref):
    """World-side requalification of the exact actor-owned selection."""
    if type(basis) is not dict or basis.get('actor')!=actor['id'] or basis.get('clock')!=world['clock']:return False
    aid=actor['id'];now=world['clock'];obj=basis.get('object');other=basis.get('recipient');loc=world['positions'].get(aid)
    if (type(obj) is not str or type(other) is not str or aid==other
            or loc!=basis.get('location') or world['positions'].get(other)!=loc
            or basis.get('object_presence')!='material_object_visible:'+obj+':'+str(now)
            or basis.get('recipient_presence')!='presence:'+other+':'+str(now)
            or option_ref!=stable_id('adult_material_reference_speech',basis)
            or not ordinary_actor_visual_access(world,actor,loc)
            or not any(x.get('id')==obj for x in material_objects_present(world,loc))):return False
    source=basis.get('source')
    if source not in adult_object_expression_sources(actor,now) or source.get('object_ref')!=obj:return False
    signs=[q for q in world.get('cues',[]) if q.get('id')==source['cue_ref'] and q.get('source_actor')==aid
        and q.get('kind')=='performed_'+source['operation'].lower() and q.get('clock')==source['clock']
        and q.get('material_object_ref')==obj]
    events=[e for e in world.get('public_history',[]) if e.get('primary_occurrence_cue_ref')==source['cue_ref']
        and e.get('actor')==aid and e.get('clock')==source['clock'] and e.get('action')==source['operation']
        and e.get('status')=='PERFORMED']
    return len(signs)==len(events)==1


def object_bound_alternatives(constitution,access,action):
    """A perceived object is a material prospective target, not a learned end."""
    if action not in ('INSPECT','REPAIR'):
        return []
    visible=sorted({c.get('material_object_ref') for c in access.cues
         if isinstance(c,dict) and c.get('kind')=='material_object_present'
         and type(c.get('material_object_ref')) is str})
    alternatives=[]
    for ref in visible[:24]:
        alternatives.append({
            'option_id':stable_id('object_practical_option',{
                'actor':constitution.actor,'clock':constitution.clock,
                'operation':action,'object':ref}),
            'actor':constitution.actor,'as_of_clock':constitution.clock,
            'operation':action,'project_id':None,
            'grounds_status':'PRESENT_MATERIAL_OBJECT_NOT_ASSUMED_MOTIVE',
            'world_request':{
                'operation':action,'addressed_party_ref':None,
                'material_object_ref':ref},
            'anticipated_difference':None,
            'binding_status':'OBJECT_CURRENTLY_VISIBLE_NOT_EVIDENCE_OF_RIGHTS',
            'objective_ownership':'WORLD_OWNED_NOT_ACTOR_INFERRED',
            'source_grade':GRADE,'not_a_conscious_plan':True,
        })
    return alternatives


def material_opportunity_from_history(constitution,access):
    """An earlier actually exercised repair may prompt a MAKING attempt.

    This is one sourcefree hypothesized generalization of available means,
    not independently demonstrated craft competence.
    """
    histories=getattr(constitution,'power_exercises',[])
    practiced=[h for h in histories
               if isinstance(h,dict) and h.get('operation')=='REPAIR'
               and h.get('attempt_status_analyst_receipt')=='PERFORMED'
               and h.get('encounter_location')==access.location]
    if not practiced or 'MAKE_OBJECT' not in access.affordances:
        return {'offers':[],'readset':[],'grade':GRADE}
    allowed,_=eligible(constitution.body,'MAKE_OBJECT')
    if not allowed:
        return {'offers':[],'readset':[],'grade':GRADE}
    return {'offers':[{
        'action':'MAKE_OBJECT','score':.095,
        'basis':['HISTORICALLY_EXERCISED_MATERIAL_REPAIR']+
                ['exercise:'+h['experience_ref'] for h in practiced[-12:]],
        'opportunity':'PROSPECTIVE_MATERIAL_COMPOSITION_NOT_ACQUIRED_MASTERY',
        'object_to_be_generated_by_world':True,
        'material_right_not_granted_by_history':True,
        'grade':GRADE}],
        'readset':[h['event_ref'] for h in practiced[-12:]],
        'grade':GRADE}


def projected_material_condition(condition,days):
    """Same bounded wear law used by the continuing material owner."""
    if (type(condition) not in (int,float) or not math.isfinite(condition)
            or not 0<=condition<=1 or type(days) is not int or days<0):
        raise ValueError('MATERIAL_AGING_INVALID_CONDITION')
    return round(max(0,condition-.0005*days),5)


# Bounded objective visual qualities of ordinary objects. These are not
# semantic labels, personal valuations, or automatically recognized kinds.
_SURFACE_DOMAINS={
    'hue':frozenset(('red','yellow','blue','green','brown','grey','white','black')),
    'contour':frozenset(('round','angular','elongated','irregular')),
    'pattern':frozenset(('plain','striped','spotted','mottled')),
}

MARK_ACTIONS=frozenset(('MARK_OBJECT','ERASE_OBJECT_MARK'))
MARK_FORMS=frozenset(('circle','cross','line','wave','triangle','dot'))
ORDINARY_OBJECT_ACTIONS=frozenset(('TURN_OBJECT','PLACE_OBJECT','CARRY_OBJECT')) | MARK_ACTIONS


def _marking_contract(c):
    m=c.get('marking')
    if m is None:return None
    if (type(m) is not dict or set(m)!={'markers','erasers','forms','capacity','budget'}
            or type(m['capacity']) is not int or not 1<=m['capacity']<=8
            or type(m['budget']) is not int or not 0<=m['budget']<=1000):
        raise ValueError('INVALID_MATERIAL_MARKING_CONTRACT')
    for k in ('markers','erasers','forms'):
        v=m[k]
        if (type(v) is not list or any(type(x) is not str for x in v)
                or len(set(v))!=len(v) or not set(v)<=set(MARK_FORMS if k=='forms' else c['participants'])):
            raise ValueError('INVALID_MATERIAL_MARKING_CONTRACT')
    if not m['forms']:raise ValueError('INVALID_MATERIAL_MARKING_CONTRACT')
    return m


def _ordinary_initial(c):
    state=copy(c['initial'])
    if _marking_contract(c) is not None:
        state['marks']=[[] for _ in c['faces']];state['mark_budget']=c['marking']['budget']
    return state


def _mark_authorized(c,participant,operation):
    if operation not in MARK_ACTIONS:return True
    m=_marking_contract(c)
    return m is not None and participant in m['markers' if operation=='MARK_OBJECT' else 'erasers']


def ordinary_glance_features(features):
    return {k:v for k,v in features.items() if k!='pattern' and not k.startswith('mark_')}



def _surface_features(features):
    if (type(features) is not dict or not features or set(features)-set(_SURFACE_DOMAINS)
            or any(type(v) is not str or v not in _SURFACE_DOMAINS[k] for k,v in features.items())):
        raise ValueError('INVALID_ORDINARY_MATERIAL_SURFACE')
    return features


def _ordinary_surfaces(world,site):
    rows=world.get('sites',{}).get(site,{}).get('ordinary_surfaces',[])
    if (type(rows) is not list or any(type(x) is not str or not x or len(x)>80 for x in rows)
            or len(set(rows))!=len(rows)):
        raise ValueError('INVALID_ORDINARY_SITE_SURFACES')
    return rows


PRODUCT_FORM_POLICY='SOURCEFREE_ORDINARY_PRODUCT_FORM_R1'


def _product_handling(form,site):
    return {'source_ref':form['source_ref'],'initial':{'location':site,'surface':form['surface'],'face':0},
            'faces':copy(form['faces']),'participants':copy(form['participants']),
            'destinations':copy(form['destinations']),
            **({'handling_policy':form['handling_policy']} if 'handling_policy' in form else {}),
            **({'marking':copy(form['marking'])} if 'marking' in form else {})}


def ordinary_product_forms(world,site):
    """Authored concrete productive possibilities, not automatically selected ends.

    Existing material control and the two-unit productive expenditure remain
    authoritative. No portable object is installed until actual MAKE_OBJECT.
    """
    rows=world['sites'][site].get('ordinary_product_forms',{})
    if type(rows) is not dict or len(rows)>32:raise ValueError('ORDINARY_PRODUCT_INVALID_FORMS')
    required={'id','source_ref','policy','controller','surface','faces','participants','destinations'}
    for key,form in rows.items():
        if (type(key) is not str or not key or type(form) is not dict or not required<=set(form)
                or set(form)-required-{'marking','handling_policy'} or form['id']!=key or form['policy']!=PRODUCT_FORM_POLICY
                or any(type(form[k]) is not str or not form[k] for k in ('source_ref','controller','surface'))
                or ('handling_policy' in form and (form['handling_policy'] not in (OPEN_EXPLORATION_POLICY,OPEN_SHARED_USE_POLICY)
                    or form['participants'] or 'marking' in form or not form['destinations']
                    or (form['handling_policy']==OPEN_EXPLORATION_POLICY and len(form['destinations'])!=1)))):
            raise ValueError('ORDINARY_PRODUCT_INVALID_FORM')
        # The same ordinary material contract validates the physically possible form.
        _ordinary_contract(world,{'kind':'WORKED_MATERIAL_ARTIFACT','grade':GRADE,'owner':form['controller'],
            'ordinary_product_origin':{'form_ref':key},'ordinary_handling':_product_handling(form,site)})
    return rows


def validate_ordinary_product(world,obj):
    """The actual produced material form cannot be replaced by an authored prop.

    A moved cultural object remains the same worked artifact. Its original
    title and labor are not inferred from its visible marks or current user.
    """
    origin=obj.get('ordinary_product_origin');ref=obj.get('id')
    claims=[r for r in world.get('material_claims',[]) if r.get('kind')=='OBJECT_PRODUCED'
            and r.get('object_ref')==ref and 'ordinary_product_origin' in r]
    if origin is None and not claims:return
    if (type(origin) is not dict or len(claims)!=1 or claims[0].get('ordinary_product_origin')!=origin
            or origin.get('id')!=stable_id('ordinary_product_origin',{k:v for k,v in origin.items() if k!='id'})
            or origin.get('object_ref')!=ref or origin.get('maker')!=obj.get('maker')
            or origin.get('clock')!=obj.get('created_clock') or origin.get('site')!=obj.get('material_source_location')
            or obj.get('kind')!='WORKED_MATERIAL_ARTIFACT' or 'custody_history' in obj):
        raise ValueError('ORDINARY_PRODUCT_ORIGIN_MISMATCH')
    site=origin['site'];form=ordinary_product_forms(world,site).get(origin['form_ref'])
    if (form is None or digest(form)!=origin['form_digest'] or form['controller']!=origin['owner']
            or obj.get('ordinary_handling')!=_product_handling(form,site)):
        raise ValueError('ORDINARY_PRODUCT_FORM_SOURCE_DRIFT')
    claim=claims[0];labor=[r for r in obj.get('objective_labor_history',[]) if r.get('operation')=='MAKE_OBJECT'
        and r.get('clock')==origin['clock'] and r.get('actor')==origin['maker'] and r.get('site')==site
        and r.get('material_stock_units')==2 and r.get('status')=='PERFORMED' and r.get('recipient_of_output')==origin['owner']
        and r.get('ordinary_product_origin')==origin]
    events=[e for e in world.get('public_history',[]) if e.get('action')=='MAKE_OBJECT' and e.get('status')=='PERFORMED'
        and e.get('clock')==origin['clock'] and e.get('actor')==origin['maker'] and e.get('worked_material_object_ref')==ref
        and e.get('object_ref')==origin['form_ref']]
    if (len(labor)!=1 or len(events)!=1 or claim.get('material_used')!=2 or claim.get('actual_owner')!=origin['owner']
            or claim.get('worker')!=origin['maker'] or claim.get('clock')!=origin['clock']):
        raise ValueError('ORDINARY_PRODUCT_ACTUAL_PRODUCTION_MISSING')
    from .material_succession import title_state
    title_state(world,obj)
    from .material_afterlife import terminal_state
    terminal_state(world,obj)


def ordinary_product_alternatives(world,actor,access,option):
    """Bind a personally named productive form to the actual selected course."""
    if option.get('action')!='MAKE_OBJECT':return []
    site=access.location;forms=ordinary_product_forms(world,site) if site in world['sites'] else {};out=[]
    for base in option.get('practical_alternatives',[]):
        p=next((p for p in actor.get('projects',[]) if p['id']==base.get('project_id')),None)
        if p is None or 'MAKE_OBJECT' not in p.get('means',[]) or p.get('status','active')!='active':continue
        name=p.get('material_product_form_ref')
        if name is None:
            out.append(copy(base));continue
        if type(name) is not str or name not in forms:continue
        row=copy(base);row.update(grounds_status='ACTOR_LOCAL_NAMED_PRODUCTIVE_FORM',
            binding_status='OWN_NAMED_FORM_NOT_MATERIAL_SUCCESS_OR_OWNERSHIP',
            option_id=stable_id('ordinary_product_option',{'base':base['option_id'],'form':name,'clock':world['clock']}),
            world_request={'operation':'MAKE_OBJECT','addressed_party_ref':None,'material_object_ref':name})
        out.append(row)
    return out[:24]


OPEN_EXPLORATION_POLICY='ACTUAL_ACTOR_LOCAL_NONDESTRUCTIVE_EXPLORATION'
OPEN_SHARED_USE_POLICY='ACTUAL_ACTOR_LOCAL_OPEN_SHARED_USE_AND_CIRCULATION'


def _ordinary_contract(world,obj):
    """An optional physical object constitution, independent of the visitor.

    Fixed faces and initial arrangement are authored material premises. A
    visible face is not the whole object. This is not a grant of title or
    mastery, and an ordinary object is never substituted for a loan artifact.
    """
    c=obj.get('ordinary_handling')
    if c is None:return None
    if (type(c) is not dict or set(c)-{'marking','handling_policy'}!={'source_ref','initial','faces','participants','destinations'}
            or (obj.get('kind')!='ORDINARY_MATERIAL_OBJECT' and not (obj.get('kind')=='WORKED_MATERIAL_ARTIFACT' and 'ordinary_product_origin' in obj)) or obj.get('grade')!=GRADE
            or type(obj.get('owner')) is not str or 'custody_history' in obj
            or 'surface_features' in obj or type(c['source_ref']) is not str or not c['source_ref']
            or type(c['faces']) is not list or not 2<=len(c['faces'])<=8
            or type(c['participants']) is not list or type(c['destinations']) is not list):
        raise ValueError('INVALID_ORDINARY_OBJECT_CONTRACT')
    for key in ('participants','destinations'):
        vals=c[key]
        if any(type(x) is not str or not x for x in vals) or len(vals)!=len(set(vals)):
            raise ValueError('INVALID_ORDINARY_OBJECT_CONTRACT')
    if 'handling_policy' in c and (c['handling_policy'] not in (OPEN_EXPLORATION_POLICY,OPEN_SHARED_USE_POLICY)
            or c['participants'] or 'marking' in c
            or not (obj.get('kind')=='ORDINARY_MATERIAL_OBJECT'
                or (obj.get('kind')=='WORKED_MATERIAL_ARTIFACT' and 'ordinary_product_origin' in obj))
            or not c['destinations']
            or (c['handling_policy']==OPEN_EXPLORATION_POLICY and len(c['destinations'])!=1)):
        raise ValueError('INVALID_OPEN_EXPLORATION_CONTRACT')
    _marking_contract(c)
    for face in c['faces']:_surface_features(face)
    if len({digest(face) for face in c['faces']})!=len(c['faces']):
        raise ValueError('DUPLICATE_ORDINARY_OBJECT_FACE')
    for dest in c['destinations']:
        if not _ordinary_surfaces(world,dest):raise ValueError('INVALID_ORDINARY_OBJECT_DESTINATION')
    start=c['initial']
    if (type(start) is not dict or set(start)!={'location','surface','face'}
            or start['location'] not in c['destinations']
            or start['surface'] not in _ordinary_surfaces(world,start['location'])
            or type(start['face']) is not int or not 0<=start['face']<len(c['faces'])):
        raise ValueError('INVALID_ORDINARY_OBJECT_INITIAL_STATE')
    return c


def _ordinary_member(world,c,participant,operation,kind='ACTOR'):
    policy=c.get('handling_policy')
    if policy==OPEN_EXPLORATION_POLICY:
        # Open exploration does not authorize a visitor, removal, marking,
        # ownership or any future person before actual world entrance.
        return (kind=='ACTOR' and participant in world.get('positions',{})
                and operation in ('TURN_OBJECT','PLACE_OBJECT'))
    if policy==OPEN_SHARED_USE_POLICY:
        return (kind=='ACTOR' and participant in world.get('positions',{})
                and operation in ('TURN_OBJECT','PLACE_OBJECT','CARRY_OBJECT'))
    return participant in c['participants']


def _ordinary_next(world,c,prior,operation,target):
    state=copy(prior)
    if operation=='TURN_OBJECT' and target is None:
        state['face']=(state['face']+1)%len(c['faces'])
    elif operation=='PLACE_OBJECT' and target in _ordinary_surfaces(world,state['location']) and target!=state['surface']:
        state['surface']=target
    elif operation=='CARRY_OBJECT' and target in c['destinations'] and target!=state['location']:
        state['location']=target;state['surface']=_ordinary_surfaces(world,target)[0]
    elif operation in MARK_ACTIONS:
        m=_marking_contract(c)
        if m is None:return None
        marks=state['marks'][state['face']]
        if operation=='MARK_OBJECT' and target in m['forms'] and len(marks)<m['capacity'] and state['mark_budget']>0:
            marks.append(target);state['mark_budget']-=1
        elif operation=='ERASE_OBJECT_MARK' and target is None and marks:marks.pop()
        else:return None
    else:return None
    return state


def ordinary_object_state(world,obj):
    """Replay the existing object-local material history and exact occurrences.

    No new ledger/store. Current state is a cache, not an authority. Previously
    recorded acts are distinct from current access, and passive weathering is
    left with the incumbent material wear owner.
    """
    c=_ordinary_contract(world,obj)
    if c is None:return None
    validate_ordinary_product(world,obj)
    if world.get('material_objects',{}).get(obj.get('id'))!=obj:
        raise ValueError('ORDINARY_OBJECT_IDENTITY_MISMATCH')
    from .material_succession import use_authorized
    prior=_ordinary_initial(c);clock=obj.get('created_clock',-1) if 'ordinary_product_origin' in obj else -1;seen=set()
    rows=obj.get('ordinary_handling_history',[])
    if type(rows) is not list:raise ValueError('INVALID_ORDINARY_OBJECT_HISTORY')
    for row in rows:
        if (type(row) is not dict or set(row)!={'id','clock','participant','participant_kind','object_ref',
                'operation','target','contract_digest','before','after','human_event_ref'}):
            raise ValueError('INVALID_ORDINARY_OBJECT_HISTORY')
        ident=row['id'];body={k:v for k,v in row.items() if k!='id'}
        if (type(row['clock']) is not int or not clock<row['clock']<=world['clock'] or ident in seen
                or ident!=stable_id('ordinary_object_act',body) or row['object_ref']!=obj['id']
                or row['contract_digest']!=digest(c) or not _ordinary_member(world,c,row['participant'],row['operation'],row['participant_kind'])
                or not use_authorized(world,obj,row['participant'],through=row['clock']-1)
                or row['before']!=prior or row['operation'] not in ORDINARY_OBJECT_ACTIONS
                or not _mark_authorized(c,row['participant'],row['operation'])
                or _ordinary_next(world,c,prior,row['operation'],row['target'])!=row['after']):
            raise ValueError('INVALID_ORDINARY_OBJECT_HISTORY')
        if row['participant_kind']=='ACTOR':
            actual=[e for e in world.get('public_history',[]) if e.get('ordinary_object_act_ref')==ident
                and e.get('actor')==row['participant'] and e.get('action')==row['operation']
                and e.get('target')==row['target'] and e.get('object_ref')==obj['id']
                and e.get('clock')==row['clock'] and e.get('status')=='PERFORMED']
            if row['human_event_ref'] is not None or len(actual)!=1:
                raise ValueError('ORDINARY_OBJECT_ACTUAL_SOURCE_MISSING')
        elif row['participant_kind']=='HUMAN':
            actual=[e for e in world.get('neighbor_user_events',[]) if e.get('ordinary_object_act_ref')==ident
                and e.get('user')==row['participant'] and e.get('operation')==row['operation']
                and e.get('target_object_ref')==obj['id'] and e.get('event_ref')==row['human_event_ref']
                and e.get('clock')==row['clock'] and e.get('status')=='PERFORMED'
                and e.get('ordinary_object_target')==row['target']]
            if type(row['human_event_ref']) is not str or len(actual)!=1:
                raise ValueError('ORDINARY_OBJECT_ACTUAL_SOURCE_MISSING')
        else:raise ValueError('INVALID_ORDINARY_OBJECT_PARTICIPANT_KIND')
        prior=copy(row['after']);clock=row['clock'];seen.add(ident)
    if obj.get('ordinary_state',_ordinary_initial(c))!=prior or obj.get('location')!=prior['location']:
        raise ValueError('ORDINARY_OBJECT_STATE_CACHE_MISMATCH')
    return prior


def ordinary_object_state_at(world,obj,clock):
    """Replay one already committed ordinary state at an earlier clock.

    Used only to requalify an exact historical material opening receipt.
    The complete object history remains validated by ordinary_object_state;
    no parallel cache or alternate history is introduced.
    """
    if type(clock) is not int or not -1<=clock<=world['clock']:
        raise ValueError('INVALID_ORDINARY_OBJECT_HISTORY_CLOCK')
    if ordinary_object_state(world,obj) is None:return None
    c=_ordinary_contract(world,obj)
    start=obj.get('created_clock',-1) if 'ordinary_product_origin' in obj else -1
    if clock<start:return None
    state=_ordinary_initial(c)
    for row in obj.get('ordinary_handling_history',[]):
        if row['clock']>clock:break
        state=copy(row['after'])
    return state


ORDINARY_STATE_CONSTRAINTS=frozenset(('location','surface','face','marked','mark_form'))


def ordinary_object_state_matches(state,clause):
    """Pure predicate over one already replayed ordinary object state.

    This is the same local state comparison used for current action-site
    feasibility and for conserving an exact historical opening snapshot.
    It does not identify who changed the object or infer any actor's knowledge.
    """
    if (type(state) is not dict or type(clause) is not dict
            or not all(k in state for k in ('location','surface','face'))):return False
    if 'location' in clause and state['location']!=clause['location']:return False
    if 'surface' in clause and state['surface']!=clause['surface']:return False
    if 'face' in clause and state['face']!=clause['face']:return False
    marks=state.get('marks')
    if marks is None:mark_list=[]
    elif (type(marks) is not list or type(state.get('face')) is not int
            or not 0<=state['face']<len(marks) or any(type(x) is not list for x in marks)):
        return False
    else:mark_list=marks[state['face']]
    if 'marked' in clause and bool(mark_list)!=clause['marked']:return False
    if 'mark_form' in clause and clause['mark_form'] not in mark_list:return False
    return True


def ordinary_object_state_clause_valid(world,clause):
    """Validate an authored material condition on one ordinary object's state.

    This is a world premise about a particular physical arrangement, not a
    person's belief, motive, permission or knowledge. The current object state
    is always replayed from the incumbent ordinary-object history owner.
    """
    if type(clause) is not dict or clause.get('kind')!='ORDINARY_OBJECT_STATE':
        return False
    if (not {'kind','object_ref'}<=set(clause)
            or set(clause)-{'kind','object_ref'}-ORDINARY_STATE_CONSTRAINTS
            or not any(k in clause for k in ORDINARY_STATE_CONSTRAINTS)):
        return False
    ref=clause.get('object_ref')
    if type(ref) is not str or not ref:return False
    obj=world.get('material_objects',{}).get(ref)
    if type(obj) is not dict or obj.get('id')!=ref or 'ordinary_handling' not in obj:return False
    try:
        c=_ordinary_contract(world,obj)
        state=ordinary_object_state(world,obj)
    except (ValueError,KeyError,TypeError):
        return False
    if c is None or state is None:return False
    if 'location' in clause and (type(clause['location']) is not str or clause['location'] not in world['sites']):return False
    if 'surface' in clause and (type(clause['surface']) is not str or not clause['surface'] or len(clause['surface'])>80):return False
    if 'surface' in clause:
        sites=[clause['location']] if 'location' in clause else sorted(world['sites'])
        if not any(clause['surface'] in _ordinary_surfaces(world,site) for site in sites):return False
    if 'face' in clause and (type(clause['face']) is not int or isinstance(clause['face'],bool)
            or not 0<=clause['face']<len(c['faces'])):return False
    if 'marked' in clause and type(clause['marked']) is not bool:return False
    if 'mark_form' in clause:
        m=_marking_contract(c)
        if m is None or type(clause['mark_form']) is not str or clause['mark_form'] not in m['forms']:return False
    return True


def ordinary_object_state_condition(world,location,clause):
    """Actual particular ordinary-object state at the actor's action site.

    Missing/elsewhere objects are NOT_MET; malformed, forged or drifted state
    history is an integrity fault, never silently treated as an absent object.
    No actor is told who changed the object or why.
    """
    if not ordinary_object_state_clause_valid(world,clause):
        raise ValueError('CONJUNCTION_INVALID_ORDINARY_OBJECT_STATE')
    obj=world['material_objects'][clause['object_ref']]
    state=ordinary_object_state(world,obj)
    if state is None:return ('UNKNOWN','NO_QUALIFIED_ORDINARY_OBJECT')
    if state['location']!=location:return ('NOT_MET','REQUIRED_ORDINARY_OBJECT_ELSEWHERE')
    if not ordinary_object_state_matches(state,clause):
        return ('NOT_MET','ORDINARY_OBJECT_STATE_MISMATCH')
    return ('MET','ACTUAL_ORDINARY_OBJECT_STATE')



def ordinary_object_absence_clause_valid(world,clause):
    """Validate a condition on one existing ordinary object being away from site.

    This is the strict complement of ORDINARY_OBJECT_STATE presence at the
    action site. The named object must exist and replay cleanly; no second
    absence store or inferred cause is introduced.
    """
    if type(clause) is not dict or clause.get('kind')!='ORDINARY_OBJECT_ABSENCE':
        return False
    if set(clause)!={'kind','object_ref'}:return False
    ref=clause.get('object_ref')
    if type(ref) is not str or not ref:return False
    obj=world.get('material_objects',{}).get(ref)
    if type(obj) is not dict or obj.get('id')!=ref or 'ordinary_handling' not in obj:return False
    try:
        c=_ordinary_contract(world,obj)
        state=ordinary_object_state(world,obj)
    except (ValueError,KeyError,TypeError):
        return False
    return c is not None and state is not None


def ordinary_object_absence_condition(world,location,clause):
    """Actual particular ordinary object is not at the action site.

    Present elsewhere is MET; at this site is NOT_MET; malformed or drifted
    object history is an integrity fault. No actor is told where it is or why.
    """
    if not ordinary_object_absence_clause_valid(world,clause):
        raise ValueError('CONJUNCTION_INVALID_ORDINARY_OBJECT_ABSENCE')
    obj=world['material_objects'][clause['object_ref']]
    state=ordinary_object_state(world,obj)
    if state is None:return ('UNKNOWN','NO_QUALIFIED_ORDINARY_OBJECT')
    if state['location']==location:return ('NOT_MET','ORDINARY_OBJECT_PRESENT_AT_SITE')
    return ('MET','ACTUAL_ORDINARY_OBJECT_ABSENCE')


def ordinary_erased_mark_origin(world,object_ref,erasure_act_ref):
    """Reconstruct the exact material trace an actual erasure removed.

    Marks are ordered within a face by the incumbent push/pop transition.
    Two identical forms have different act ancestry. Replaying these origins
    does not add a second material state, infer a person's knowledge, or
    attribute the eraser's intention to the author of the erased mark.
    """
    obj=world.get('material_objects',{}).get(object_ref)
    if obj is None or ordinary_object_state(world,obj) is None:return None
    contract=_ordinary_contract(world,obj)
    if _marking_contract(contract) is None:return None
    stacks=[[] for _ in contract['faces']]
    for row in obj.get('ordinary_handling_history',[]):
        op=row['operation']
        if op not in MARK_ACTIONS:continue
        face=row['before']['face']
        if op=='MARK_OBJECT':
            stacks[face].append(row)
            continue
        if not stacks[face]:raise ValueError('ORDINARY_MARK_ORIGIN_MISSING')
        origin=stacks[face].pop()
        if origin['target']!=row['before']['marks'][face][-1]:
            raise ValueError('ORDINARY_MARK_ORIGIN_DIVERGENCE')
        if row['id']!=erasure_act_ref:continue
        basis={'object_ref':object_ref,'face_index':face,'erased_form':origin['target'],
            'origin_act_ref':origin['id'],'origin_act_digest':digest(origin),
            'origin_clock':origin['clock'],'origin_participant':origin['participant'],
            'origin_participant_kind':origin['participant_kind'],
            'erasure_act_ref':row['id'],'erasure_act_digest':digest(row),
            'erasure_clock':row['clock'],'erasure_participant':row['participant'],
            'erasure_participant_kind':row['participant_kind'],'erasure_site':row['after']['location'],
            'not_intention_recognition_or_personal_reception':True,'grade':GRADE}
        return {**basis,'id':stable_id('ordinary_erased_mark_origin',basis)}
    return None


def ordinary_surface_limits(world):
    """Authored objective finite capacity of existing ordinary surfaces.

    No new reservation store, property title, social right or subjective value.
    Unconfigured surfaces retain inherited capacity assumptions.
    """
    limits={}
    for site,row in world.get('sites',{}).items():
        spec=row.get('ordinary_surface_limits')
        if spec is None:continue
        if (type(spec) is not dict or not spec or not set(spec)<=set(_ordinary_surfaces(world,site))
                or any(type(v) is not int or not 1<=v<=64 for v in spec.values())):
            raise ValueError('INVALID_ORDINARY_SURFACE_LIMITS')
        limits.update({(site,k):v for k,v in spec.items()})
    return limits


def ordinary_layout(world):
    """Replay actual cross-object occupancy through time, not current caches.

    Existing per-object source validation owns each individual act. The
    merged physical timeline conserves finite shared capacity, including
    production and inter-setting carriage. No artificial collective act.
    """
    limits=ordinary_surface_limits(world)
    if not limits:return {},{}
    from .material_afterlife import terminal_state
    events=[];states={};used={};occupied={}
    for ref,obj in world.get('material_objects',{}).items():
        if 'ordinary_handling' not in obj:continue
        state=ordinary_object_state(world,obj);terminal=terminal_state(world,obj)
        if terminal is None:states[ref]=state
        c=obj['ordinary_handling'];initial=_ordinary_initial(c)
        clock=obj.get('created_clock',-1) if 'ordinary_product_origin' in obj else -1
        events.append((clock,ref,None,initial))
        for row in obj.get('ordinary_handling_history',[]):
            before,after=row['before'],row['after']
            if (before['location'],before['surface'])!=(after['location'],after['surface']):
                events.append((row['clock'],ref,before,after))
        if terminal:events.append((terminal['clock'],ref,state,None))
    # Expiry follows actual physical acts at the same closing clock.
    events.sort(key=lambda e:(e[0],e[3] is None,e[1]));clocks=set()
    for clock,ref,before,after in events:
        # Only initial fictional placements can share a clock. Actual
        # independent physical changes each belong to one transaction.
        if after is not None and clock>=0 and clock in clocks:raise ValueError('ORDINARY_LAYOUT_AMBIGUOUS_TIME')
        if after is not None and clock>=0:clocks.add(clock)
        if before is not None:
            key=(before['location'],before['surface'])
            if occupied.get(ref)!=key:raise ValueError('ORDINARY_LAYOUT_SOURCE_MISMATCH')
            used[key]-=1
        if after is None:
            occupied.pop(ref);continue
        key=(after['location'],after['surface']);occupied[ref]=key
        used[key]=used.get(key,0)+1
        if key in limits and used[key]>limits[key]:raise ValueError('ORDINARY_LAYOUT_CAPACITY_EXCEEDED')
    return states,used


def ordinary_surface_room(world,site,surface,exclude=None):
    limits=ordinary_surface_limits(world);key=(site,surface)
    if key not in limits:return True
    states,used=ordinary_layout(world)
    old=states.get(exclude,{})
    return used.get(key,0)-(1 if (old.get('location'),old.get('surface'))==key else 0)<limits[key]


def ordinary_arrangement(world,obj,*,close=False):
    """Actual presently visible co-surface composition, never owner history.

    A finite physical arrangement can have its own acquired significance.
    Counts and feature multiplicity are material relations, not a common
    interpretation or a claim that every member was individually attended.
    """
    limits=ordinary_surface_limits(world)
    if not limits or 'ordinary_handling' not in obj:return {}
    states,_=ordinary_layout(world);state=states.get(obj.get('id'))
    if state is None:return {}
    key=(state['location'],state['surface'])
    if key not in limits:return {}
    faces=[]
    for ref,x in states.items():
        if (x['location'],x['surface'])!=key:continue
        member=world['material_objects'][ref]
        if member.get('visible') is not True:continue
        faces.append(_visible_face(member['ordinary_handling'],x,close=close))
    counts={}
    for face in faces:
        for k in ('hue','contour'):
            if k in face:
                tag=k+':'+face[k];counts[tag]=counts.get(tag,0)+1
        if close and face.get('marked')=='yes':counts['marked:yes']=counts.get('marked:yes',0)+1
    return {'visible_count':len(faces),'feature_counts':dict(sorted(counts.items()))}


def ordinary_arrangement_tags(arrangement):
    if not arrangement:return []
    return ['ordinary_arrangement:count:'+str(arrangement['visible_count'])]+[
        'ordinary_arrangement:'+k+':'+str(v) for k,v in arrangement['feature_counts'].items()]


def ordinary_arrangement_text(arrangement):
    if not arrangement:return ''
    return (' Visible arrangement: '+str(arrangement['visible_count'])+' objects; '+
        ', '.join(k.replace(':',' ')+' '+str(v) for k,v in arrangement['feature_counts'].items())+'.')

def ordinary_object_options(world,obj,participant,location,*,known_sites=()):
    """Current bounded opportunities, not an automatic motive or permission elsewhere."""
    c=_ordinary_contract(world,obj)
    if c is None:return []
    state=ordinary_object_state(world,obj)
    from .material_succession import use_authorized
    if (state['location']!=location or obj.get('visible') is not True
            or not _ordinary_member(world,c,participant,'TURN_OBJECT') or not use_authorized(world,obj,participant)):return []
    options=[('TURN_OBJECT',None)]+[('PLACE_OBJECT',x) for x in _ordinary_surfaces(world,location)
            if x!=state['surface'] and ordinary_surface_room(world,location,x,obj['id'])]+[('CARRY_OBJECT',x) for x in c['destinations']
            if x!=location and x in known_sites and ordinary_surface_room(world,x,_ordinary_surfaces(world,x)[0],obj['id'])]
    m=_marking_contract(c)
    if m is not None:
        marks=state['marks'][state['face']]
        if participant in m['markers'] and len(marks)<m['capacity'] and state['mark_budget']>0:
            options.extend(('MARK_OBJECT',x) for x in m['forms'])
        if participant in m['erasers'] and marks:options.append(('ERASE_OBJECT_MARK',None))
    return options


ORDINARY_SOUND_POLICY='SOURCEFREE_ACTOR_ORDINARY_MATERIAL_SOUND_R1'
AUTHORED_SOUND_POLICY='SOURCEFREE_ORDINARY_MATERIAL_SOUND_R2'
SOUND_ACTIONS=frozenset(('TURN_OBJECT','PLACE_OBJECT','MARK_OBJECT','ERASE_OBJECT_MARK'))


def ordinary_sound_contract(obj):
    """Optional physical response of an ordinary object, not an affect label."""
    policy=obj.get('ordinary_sound')
    if policy is None:return None
    if type(policy) is not dict:raise ValueError('INVALID_ORDINARY_SOUND_CONTRACT')
    kind=policy.get('policy')
    fields={'policy','source_ref','operations'}
    if kind==AUTHORED_SOUND_POLICY:
        fields.add('participant_kinds')
        kinds=policy.get('participant_kinds')
        if (type(kinds) is not list or not kinds or any(k not in ('ACTOR','HUMAN') for k in kinds)
                or len(set(kinds))!=len(kinds)):
            raise ValueError('INVALID_ORDINARY_SOUND_PARTICIPANT_KINDS')
    if (set(policy)!=fields or kind not in (ORDINARY_SOUND_POLICY,AUTHORED_SOUND_POLICY)
            or type(policy['source_ref']) is not str
            or not policy['source_ref'].strip() or type(policy['operations']) is not dict
            or not policy['operations'] or not set(policy['operations'])<=SOUND_ACTIONS):
        raise ValueError('INVALID_ORDINARY_SOUND_CONTRACT')
    for q in policy['operations'].values():
        if (type(q) is not dict or set(q)!={'quality','threshold','lasting_ticks'}
                or type(q['quality']) is not str or not q['quality'].strip() or len(q['quality'])>120
                or type(q['threshold']) not in (int,float) or not math.isfinite(q['threshold']) or not .05<=q['threshold']<=1
                or type(q['lasting_ticks']) is not int or not 0<=q['lasting_ticks']<=2):
            raise ValueError('INVALID_ORDINARY_SOUND_QUALITY')
    return policy


def ordinary_sound_for_act(world,obj,act_ref):
    """Exact existing material-act history, independently of observation."""
    policy=ordinary_sound_contract(obj)
    if policy is None:return None
    if ordinary_object_state(world,obj) is None:return None
    rows=[q for q in obj.get('ordinary_handling_history',[]) if q['id']==act_ref]
    if len(rows)!=1:return None
    row=rows[0]
    kinds=policy.get('participant_kinds',['ACTOR'])
    if row['participant_kind'] not in kinds or row['operation'] not in policy['operations']:return None
    q=policy['operations'][row['operation']]
    return {'object_ref':obj['id'],'act_ref':row['id'],'source_actor':row['participant'],
        'location':row['after']['location'],'clock':row['clock'],'policy_digest':digest(policy),
        'quality':q['quality'],'threshold':q['threshold'],'lasting_ticks':q['lasting_ticks'],
        **({'human_event_ref':row['human_event_ref']} if row['participant_kind']=='HUMAN' else {})}


def qualified_ordinary_sound(world,cue,location,clock):
    """World-only sound emission, linked to actual mutation and event.

    A past emitted sound may still be present for its bounded authored
    lifetime; the current face is not back-projected as an old sound.
    """
    if (cue.get('kind')!='ordinary_material_sound' or cue.get('modality')!='auditory'
            or cue.get('location')!=location or cue.get('private_to') is not None
            or not (type(cue.get('clock')) is int and type(cue.get('last_access_clock')) is int
                    and cue['clock']<=clock<=cue['last_access_clock'])):return None
    obj=world.get('material_objects',{}).get(cue.get('material_sound_object_ref'))
    if not isinstance(obj,dict):return None
    q=ordinary_sound_for_act(world,obj,cue.get('material_sound_act_ref'))
    if q is None:return None
    if (q['location']!=location or q['clock']!=cue['clock'] or q['source_actor']!=cue.get('source_actor')
            or q['policy_digest']!=cue.get('material_sound_policy_digest')
            or q['quality']!=cue.get('material_sound_quality') or q['threshold']!=cue.get('threshold')
            or q['clock']+q['lasting_ticks']!=cue['last_access_clock']):return None
    human=q.get('human_event_ref')
    if human is not None:
        if cue.get('material_sound_human_event_ref')!=human:return None
        events=[e for e in world.get('neighbor_user_events',[]) if e.get('event_ref')==human
            and e.get('user')==q['source_actor'] and e.get('ordinary_object_act_ref')==q['act_ref']
            and e.get('material_sound_cue_ref')==cue.get('id') and e.get('status')=='PERFORMED'
            and e.get('clock')==q['clock']]
    else:
        if 'material_sound_human_event_ref' in cue:return None
        events=[e for e in world.get('public_history',[]) if e.get('ordinary_object_act_ref')==q['act_ref']
            and e.get('material_sound_cue_ref')==cue.get('id') and e.get('status')=='PERFORMED'
            and e.get('clock')==q['clock'] and e.get('actor')==q['source_actor']]
    if len(events)!=1:return None
    return q


def emit_ordinary_material_sound(world,obj,act_ref):
    """One emission from an already settled actual object act and event.

    The same existing physical consequence works for an independently acting
    computational person and an actually authoring human visitor. Neither
    receives credit for the other's action. No audience perception is issued.
    """
    sound=ordinary_sound_for_act(world,obj,act_ref)
    if sound is None:return None
    if sound['clock']!=world['clock'] or any(
            c.get('material_sound_act_ref')==act_ref for c in world.get('cues',[])):
        raise ValueError('ORDINARY_SOUND_NONCURRENT_OR_DUPLICATE_ACT')
    from .world import add_cue
    acoustic=add_cue(world,'ordinary_material_sound',['ordinary_material_sound'],
        location=sound['location'],modality='auditory',description=sound['quality'],
        source_actor=sound['source_actor'],threshold=sound['threshold'],lasting_ticks=sound['lasting_ticks'])
    acoustic.update(material_sound_object_ref=sound['object_ref'],material_sound_act_ref=sound['act_ref'],
        material_sound_policy_digest=sound['policy_digest'],material_sound_quality=sound['quality'])
    if 'human_event_ref' in sound:acoustic['material_sound_human_event_ref']=sound['human_event_ref']
    return acoustic


def settle_ordinary_object(world,participant,kind,location,operation,object_ref,target,*,human_event_ref=None):
    """Actual finite physical change; all effects in the incumbent transaction.

    The caller separately owns bodily eligibility, human authorship, sensory
    access, site ingress and structural material restrictions. This owner
    qualifies the object, current location, granted use and real state change.
    """
    def blocked(reason):return {'status':'BLOCKED','outcome':reason,'receipt':None}
    obj=world.get('material_objects',{}).get(object_ref)
    if type(obj) is not dict or operation not in ORDINARY_OBJECT_ACTIONS:return blocked('NO_ORDINARY_OBJECT')
    c=_ordinary_contract(world,obj)
    if c is None:return blocked('NO_ORDINARY_OBJECT_CONTRACT')
    prior=ordinary_object_state(world,obj)
    from .material_succession import use_authorized
    if (prior['location']!=location or obj.get('visible') is not True
            or not _ordinary_member(world,c,participant,operation,kind) or not use_authorized(world,obj,participant)):return blocked('ORDINARY_OBJECT_USE_NOT_AVAILABLE')
    if kind=='ACTOR':
        if world.get('positions',{}).get(participant)!=location or human_event_ref is not None:
            raise ValueError('INVALID_ORDINARY_OBJECT_ACTOR')
    elif kind=='HUMAN':
        row=world.get('neighbor_users',{}).get(participant,{})
        if row.get('present') is not True or row.get('location')!=location or type(human_event_ref) is not str:
            raise ValueError('INVALID_ORDINARY_OBJECT_HUMAN')
    else:raise ValueError('INVALID_ORDINARY_OBJECT_PARTICIPANT_KIND')
    # Validate optional physical response before mutating the object.
    # R1 stays actor-only; an explicit R2 charter can cover human authorship.
    sound_policy=obj.get('ordinary_sound')
    if kind=='ACTOR' or (isinstance(sound_policy,dict) and sound_policy.get('policy')==AUTHORED_SOUND_POLICY):
        ordinary_sound_contract(obj)
    if not _mark_authorized(c,participant,operation):return blocked('MATERIAL_MARKING_NOT_AUTHORIZED')
    after=_ordinary_next(world,c,prior,operation,target)
    if after is None:return blocked('NO_ORDINARY_OBJECT_CHANGE_AVAILABLE')
    if not ordinary_surface_room(world,after['location'],after['surface'],object_ref):
        return blocked('ORDINARY_SURFACE_FULL')
    row={'clock':world['clock']+1,'participant':participant,'participant_kind':kind,
         'object_ref':object_ref,'operation':operation,'target':target,'contract_digest':digest(c),
         'before':prior,'after':after,'human_event_ref':human_event_ref}
    row['id']=stable_id('ordinary_object_act',row)
    obj.setdefault('ordinary_handling_history',[]).append(row)
    obj['ordinary_state']=copy(after);obj['location']=after['location']
    return {'status':'PERFORMED','outcome':'ORDINARY_OBJECT_CHANGED','receipt':copy(row),
            'visible_features':_visible_face(c,after,close=True),'visible_surface':after['surface']}


def _visible_face(c,state,*,close):
    features={k:c['faces'][state['face']][k] for k in ('hue','contour','pattern') if k in c['faces'][state['face']]}
    if 'marks' in state:
        marks=state['marks'][state['face']]
        # The close appearance gives material shapes, never the author,
        # purpose or presumed reading. Removed marks remain in act history.
        features['marked']='yes' if marks else 'no'
        if close:
            for i,mark in enumerate(marks,1):features['mark_'+str(i)]=mark
    return features if close else ordinary_glance_features(features)


def ordinary_surface(world,obj,*,close=False):
    """One material surface read by both participants; no invented object.

    The optional authored physical tuple belongs to the existing material
    object, not a scenario-specific stimulus or actor memory. A glance
    distinguishes hue/contour; close inspection also distinguishes pattern.
    Unspecified qualities stay unknown. No automatic recognition/pleasure.
    """
    if 'ordinary_handling' in obj:
        state=ordinary_object_state(world,obj)
        if obj.get('visible') is not True:return {}
        features=obj['ordinary_handling']['faces'][state['face']]
    elif 'surface_features' in obj:features=obj['surface_features']
    else:return {}
    ref=obj.get('id')
    if (type(ref) is not str or world.get('material_objects',{}).get(ref)!=obj
            or obj.get('visible') is not True or obj.get('grade')!=GRADE
            or type(obj.get('condition')) not in (int,float) or not 0<=obj['condition']<=1
            or obj.get('kind') not in ('WORKED_MATERIAL_ARTIFACT','ORDINARY_MATERIAL_OBJECT')
            or type(features) is not dict or not features or set(features)-set(_SURFACE_DOMAINS)
            or any(type(v) is not str or v not in _SURFACE_DOMAINS[k] for k,v in features.items())):
        raise ValueError('INVALID_ORDINARY_MATERIAL_SURFACE')
    if 'ordinary_handling' in obj:return _visible_face(obj['ordinary_handling'],state,close=close)
    return {k:features[k] for k in ('hue','contour','pattern') if k in features and (close or k!='pattern')}

def ordinary_surface_tags(features):
    return ['material_surface:'+k+':'+v for k,v in features.items()]

def ordinary_surface_text(features):
    return ', '.join(k+' '+v for k,v in features.items())

def ordinary_actor_visual_access(world,actor,location):
    """Use existing sourcefree geometry if present; retain legacy local access otherwise."""
    if actor['body']['sensor']<.05 or world.get('positions',{}).get(actor['id'])!=location:return False
    from .world import site_environment_at,effective_site_sensory_conditions
    environment=site_environment_at(world,location)
    if environment is not None and environment['light']!='lit':return False
    source=world.get('neighbor_sensory_source')
    if source is None:return True
    row=effective_site_sensory_conditions(world,location,source.get('actor_conditions',{}).get(actor['id'],{}))
    return (source.get('grade')=='SOURCEFREE_TEST_ONLY' and row.get('visual') is True
            and row.get('light')=='lit' and row.get('sightline')=='unobstructed')


def apparent_material_condition(condition):
    """Outward appearance only; no technical expertise or property title."""
    return ('visibly_worn' if condition<.65 else
            'apparently_repaired' if condition<.95 else 'apparently_sound')


def advance_material_wear(world,days,start_clock):
    """Objective material aging during compressed periods, not narrated scenes.

    Weathering can change a durable artifact without a deliberate encounter
    or a user's request. One aggregate sourcefree receipt replaces invented
    daily scratches. The object's actual past makers and ownership survive.
    This rate is an illustrative simulation rule, NOT a calibrated material
    law or evidence of how a particular historical artifact deteriorated.
    """
    if type(days) is not int or days<1 or type(start_clock) is not int:
        raise ValueError('MATERIAL_AGING_UNQUALIFIED_PERIOD')
    receipts=[]
    for obj in world.get('material_objects',{}).values():
        if type(obj) is not dict or type(obj.get('id')) is not str:
            continue
        if obj.get('ordinary_terminal_record') is not None:continue
        old=obj.get('condition')
        if type(old) not in (float,int) or not 0<=old<=1:
            raise ValueError('MATERIAL_AGING_INVALID_CONDITION')
        # Physical aging is separate from voluntary care and skilled repair.
        # Never insert a fictional worker's action to explain passive wear.
        new=projected_material_condition(old,days)
        if new==old:continue
        obj['condition']=new
        rid=stable_id('ambient_object_change',{
            'object':obj['id'],'start':start_clock,'end':start_clock+days,
            'before':old,'after':new})
        effect={
            'id':rid,'object_ref':obj['id'],
            'start_clock':start_clock,'end_clock':start_clock+days,
            'condition_prior':old,'condition_after':new,
            'cause_class':'ILLUSTRATIVE_AMBIENT_MATERIAL_WEAR',
            'specific_unseen_microevents':'NOT_GENERATED',
            'owner_unchanged':True,'maker_history_unchanged':True,
            'personally_observed_by_actors':'NOT_INFERRED',
            'sourcefree_unvalidated_rate':.0005,'grade':GRADE,
        }
        obj.setdefault('objective_condition_history',[]).append(effect)
        receipts.append(effect)
    return receipts


# A sourcefree institution can put its actual artifacts into circulation. The
# existing artifact, actual claims and public occurrences are the sole owners.
# Title, custody, location, subjective meaning and practical mastery are distinct.
ARTIFACT_LOAN_ACTIONS=frozenset({'OFFER_ARTIFACT_LOAN','ACCEPT_ARTIFACT_LOAN',
                                 'CARRY_ARTIFACT','RETURN_ARTIFACT_LOAN'})

def _validate_loan_charter(world, origin, c):
    from .world import _qualified_members
    if (type(c) is not dict or set(c)!={'id','source_ref','duration_ticks','lenders','destinations'}
            or any(type(c[k]) is not str or not c[k] for k in ('id','source_ref'))
            or type(c['duration_ticks']) is not int or not 1<=c['duration_ticks']<=3650):
        raise ValueError('ARTIFACT_LOAN_UNQUALIFIED_CHARTER')
    lenders=_qualified_members(c,'lenders','ARTIFACT_LOAN_INVALID_LENDERS')
    destinations=_qualified_members(c,'destinations','ARTIFACT_LOAN_INVALID_DESTINATIONS')
    if (len(set(lenders))!=len(lenders) or len(set(destinations))!=len(destinations)
            or origin not in destinations or any(x not in world['sites'] for x in destinations)):
        raise ValueError('ARTIFACT_LOAN_INVALID_DESTINATIONS')
    return c


def _loan_charter(world,obj,clock=None):
    """Resolve a sourcefree authored institutional history, not an actor's belief.

    Optional succession is independently conditioned in the initial world. It
    uses the incumbent clock; no timer, auto-return, or new power store. Each
    successor has a distinct source and exact digest of its predecessor, and
    may withdraw future lending entirely. Old custody rows are never rewritten.
    """
    if 'ordinary_product_origin' in obj:
        validate_ordinary_product(world,obj);return None
    owner=obj.get('owner'); origin=obj.get('material_source_location')
    if type(owner) is not str or type(origin) is not str:return None
    institution=world.get('institutions',{}).get(owner,{})
    c=institution.get('artifact_loan_charter')
    history=institution.get('artifact_loan_charter_successions')
    if c is None and history is None:return None
    from .world import _effective_material_controller
    actual,ambiguous=_effective_material_controller(world,origin,world['sites'].get(origin,{}))
    if ambiguous or actual!=owner:raise ValueError('ARTIFACT_LOAN_UNQUALIFIED_CHARTER')
    if c is not None:_validate_loan_charter(world,origin,c)
    if history is None:return c
    if type(history) is not list or not history or c is None:
        raise ValueError('ARTIFACT_LOAN_INVALID_CHARTER_SUCCESSION')
    moment=world['clock'] if clock is None else clock
    if type(moment) is not int or not 0<=moment<=world['clock']+1:
        raise ValueError('ARTIFACT_LOAN_INVALID_POLICY_CLOCK')
    selected=c; prior=c; previous=0; sources={c['source_ref']}; ids={c['id']}
    for row in history:
        if (type(row) is not dict or set(row)!={'effective_from','source_ref','prior_charter_digest','charter'}
                or type(row['effective_from']) is not int or row['effective_from']<=previous
                or type(row['source_ref']) is not str or not row['source_ref'] or row['source_ref'] in sources
                or row['prior_charter_digest']!=digest(prior)):
            raise ValueError('ARTIFACT_LOAN_INVALID_CHARTER_SUCCESSION')
        successor=row['charter']
        if successor is not None:
            _validate_loan_charter(world,origin,successor)
            if successor['id'] in ids or successor['source_ref']!=row['source_ref']:
                raise ValueError('ARTIFACT_LOAN_INVALID_CHARTER_SUCCESSION')
            ids.add(successor['id'])
        elif prior is None:
            raise ValueError('ARTIFACT_LOAN_INVALID_CHARTER_SUCCESSION')
        previous=row['effective_from'];sources.add(row['source_ref']);prior=successor
        if previous<=moment:selected=successor
    return selected


def _has_loan_succession(world,obj):
    return 'ordinary_product_origin' not in obj and 'artifact_loan_charter_successions' in world.get('institutions',{}).get(obj.get('owner'),{})


def artifact_return_only(world,obj,active,clock=None):
    """A previously accepted obligation survives qualified policy replacement.

    Call with the active row from _loan_state. Old outbound permission does
    not survive; only return to the original deposit site can be attempted.
    The ordinary independent bodily, entry and structural gates still decide.
    """
    current=_loan_charter(world,obj,clock)
    return bool(active and _has_loan_succession(world,obj) and current!=active['charter_basis'])


def _loan_policy_source(world,obj):
    if not _has_loan_succession(world,obj):return None
    institution=world['institutions'][obj['owner']]
    return digest({'world':world['id'],'owner':obj['owner'],'origin':obj['material_source_location'],
        'initial':institution.get('artifact_loan_charter'),
        'successions':institution['artifact_loan_charter_successions']})


def _custody_id(world,obj,row):
    return stable_id('actual_artifact_custody',{'world':world['id'],'artifact':obj['id'],
        'kind':row['kind'],'clock':row['clock'],'actor':row['actor'],
        'target':row['target'],'prior_ref':row['prior_ref'],
        'from_site':row['from_site'],'to_site':row['to_site'],
        'charter_ref':row['charter_ref'],'charter_source':row['charter_source'],
        'charter_basis':row['charter_basis'],
        'borrower':row['borrower'],'lender':row['lender'],'deadline':row['deadline'],
        **({'policy_history_digest':row['policy_history_digest']} if 'policy_history_digest' in row else {})})

def _loan_state(world,obj):
    # Check actual material production and every subsequent custody occurrence;
    # a nominated holder, duplicate history or rewritten location grants nothing.
    origin=obj.get('material_source_location'); owner=obj.get('owner'); maker=obj.get('maker');created=obj.get('created_clock')
    produced=[r for r in world.get('material_claims',[]) if r.get('kind')=='OBJECT_PRODUCED'
              and r.get('object_ref')==obj['id'] and r.get('actual_owner')==owner
              and r.get('worker')==maker and r.get('clock')==created and r.get('material_used')==2]
    made=[r for r in world.get('public_history',[]) if r.get('action')=='MAKE_OBJECT'
          and r.get('status')=='PERFORMED' and r.get('worked_material_object_ref')==obj['id']
          and r.get('clock')==created and r.get('actor')==maker]
    if len(produced)!=1 or len(made)!=1 or type(created) is not int:
        raise ValueError('ARTIFACT_LOAN_NO_ACTUAL_PRODUCTION')
    rows=obj.get('custody_history',[])
    if type(rows) is not list:raise ValueError('ARTIFACT_LOAN_INVALID_HISTORY')
    offer=None;active=None;last=None;location=origin;holder=owner;at=created
    succession=_has_loan_succession(world,obj)
    if succession:_loan_charter(world,obj)  # validate the whole authored chain, including future rows
    policy_source=_loan_policy_source(world,obj)
    for row in rows:
        if (type(row) is not dict or type(row.get('clock')) is not int or not at<row['clock']<=world['clock']
                or row.get('kind') not in ARTIFACT_LOAN_ACTIONS or row.get('prior_ref')!=(last['id'] if last else None)
                or row.get('from_site')!=location or row.get('id')!=_custody_id(world,obj,row)):
            raise ValueError('ARTIFACT_LOAN_INVALID_HISTORY')
        if row.get('policy_history_digest')!=policy_source:
            raise ValueError('ARTIFACT_LOAN_POLICY_HISTORY_SOURCE_DRIFT')
        event=[e for e in world.get('public_history',[]) if e.get('clock')==row['clock']
               and e.get('action')==row['kind'] and e.get('actor')==row['actor']
               and e.get('target')==row['target'] and e.get('object_ref')==obj['id']
               and e.get('status')=='PERFORMED' and e.get('artifact_custody_ref')==row['id']]
        claims=[c for c in world.get('material_claims',[]) if c.get('kind')=='ARTIFACT_CUSTODY'
                and c.get('object_ref')==obj['id'] and c.get('actual_owner')==owner
                and c.get('custody')==row]
        if len(event)!=1 or len(claims)!=1:raise ValueError('ARTIFACT_LOAN_NO_EXACT_OCCURRENCE')
        op=row['kind']
        policy=_loan_charter(world,obj,row['clock']) if succession else None
        if op=='OFFER_ARTIFACT_LOAN':
            if ((succession and row['charter_basis']!=policy) or active
                    or (offer and row['clock']<=offer['deadline'] and (not succession or offer['charter_basis']==policy))
                    or holder!=owner or location!=origin):
                raise ValueError('ARTIFACT_LOAN_INVALID_TRANSITION')
            charter=row['charter_basis']
            if (type(charter) is not dict or row['charter_ref']!=charter.get('id')
                    or row['charter_source']!=charter.get('source_ref')
                    or type(charter.get('duration_ticks')) is not int or not 1<=charter['duration_ticks']<=3650
                    or type(charter.get('lenders')) is not list or row['lender'] not in charter['lenders']
                    or type(charter.get('destinations')) is not list or origin not in charter['destinations']
                    or row['deadline']!=row['clock']+charter['duration_ticks']
                    or row['actor']!=row['lender'] or row['target']!=row['borrower'] or row['borrower']==row['lender']):
                raise ValueError('ARTIFACT_LOAN_INVALID_TRANSITION')
            offer=row
        else:
            basis=offer if op=='ACCEPT_ARTIFACT_LOAN' else active
            if not basis or any(row.get(k)!=basis.get(k) for k in ('borrower','lender','deadline','charter_ref','charter_source','charter_basis')) or row['actor']!=basis['borrower']:
                raise ValueError('ARTIFACT_LOAN_INVALID_TRANSITION')
            if op=='ACCEPT_ARTIFACT_LOAN':
                if ((succession and policy!=basis['charter_basis']) or active or row['target']!=basis['lender']
                        or row['clock']>basis['deadline'] or row['to_site']!=origin):
                    raise ValueError('ARTIFACT_LOAN_INVALID_TRANSITION')
                holder=row['borrower'];active=row;offer=None
            elif op=='CARRY_ARTIFACT':
                if (row['target']!=row['to_site'] or row['to_site'] not in basis['charter_basis']['destinations']
                        or ((row['clock']>basis['deadline'] or (succession and policy!=basis['charter_basis'])) and row['to_site']!=origin)):
                    raise ValueError('ARTIFACT_LOAN_INVALID_TRANSITION')
                location=row['to_site']
            else:
                if row['target']!=basis['lender'] or location!=origin:raise ValueError('ARTIFACT_LOAN_INVALID_TRANSITION')
                holder=owner;active=None
        if row['to_site']!=location:raise ValueError('ARTIFACT_LOAN_INVALID_TRANSITION')
        at=row['clock'];last=row
    if obj.get('possessor')!=holder or obj.get('location')!=location:
        raise ValueError('ARTIFACT_LOAN_UNQUALIFIED_CUSTODY_STATE')
    return offer,active,last

def validate_artifact_custody(world,obj):
    # Existing stationary artifacts do not need a new loan protocol. Any
    # circulated artifact must keep the exact material history available to
    # first consumers of its presence, condition and repair.
    validate_ordinary_product(world,obj)
    if 'ordinary_product_origin' in obj:return
    if ('custody_history' in obj or (obj.get('material_source_location') is not None
            and world.get('institutions',{}).get(obj.get('owner'),{}).get('artifact_loan_charter') is not None
            and (obj.get('location')!=obj['material_source_location']
                 or obj.get('possessor')!=obj.get('owner')))):
        _loan_state(world,obj)

def qualified_borrowed_means(world, actor, location, object_ref):
    """A particular accepted loan is a potential material means, not a motive.

    This reader is used only by an explicit authored institutional use rule.
    Ordinary circulation alone does not grant any new operation. Reuse exact
    production/custody/occurrence and current charter owners. A retained
    return obligation is not retained permission to use the object.
    """
    obj=world.get('material_objects',{}).get(object_ref)
    if type(obj) is not dict or obj.get('id')!=object_ref:
        return ('UNKNOWN','NO_QUALIFIED_PARTICULAR_ARTIFACT')
    if 'ordinary_product_origin' in obj:return ('NOT_MET','ORDINARY_PRODUCT_NOT_BORROWED_MEANS')
    _,active,last=_loan_state(world,obj)
    if active is None:
        return ('NOT_MET','NO_ACCEPTED_ARTIFACT_MEANS')
    ref=active['id']
    if actor!=active['borrower'] or obj.get('possessor')!=actor:
        return ('NOT_MET','ARTIFACT_MEANS_HELD_BY_OTHER',ref)
    if obj.get('location')!=location or world.get('positions',{}).get(actor)!=location:
        return ('NOT_MET','ARTIFACT_MEANS_NOT_PERSONALLY_SITUATED',ref)
    if world['clock']>active['deadline']:
        return ('NOT_MET','ARTIFACT_MEANS_LOAN_EXPIRED',ref)
    if _loan_charter(world,obj)!=active['charter_basis']:
        return ('NOT_MET','ARTIFACT_MEANS_CHARTER_NO_LONGER_OPERATIVE',ref)
    return ('MET','ACTUAL_PERSONAL_BORROWED_MEANS',ref)


def borrowed_means_boundaries(world, object_ref, start, end):
    """Only actual retained loan and authored charter clocks; no future acts."""
    obj=world.get('material_objects',{}).get(object_ref)
    if type(obj) is not dict or obj.get('id')!=object_ref:return []
    _,active,_=_loan_state(world,obj)
    if active is None:return []
    times={active['deadline']+1}
    institution=world['institutions'].get(obj['owner'],{})
    times.update(r['effective_from'] for r in institution.get('artifact_loan_charter_successions',[]))
    return sorted(t for t in times if start<t<=end)


def settle_artifact_custody(world,actors,attempt,location):
    """Offer, accept, carry and deposit are distinct actual bodily acts.

    An expired offer cannot be accepted; an overdue artifact does not teleport
    home. Its custodian may return it, or leave it where it really is. Ordinary
    MOVE does not move an object. No actor or institution is assumed to consent.
    """
    from .world import _qualified_members
    from .material_conjunction import evaluate_material_conjunction
    def denied(reason):return {'status':'BLOCKED','outcome':reason}
    aid=attempt.actor;op=attempt.action;target=attempt.target;ref=attempt.object_ref
    obj=world.get('material_objects',{}).get(ref)
    if type(obj) is not dict or obj.get('id')!=ref or obj.get('location')!=location or obj.get('visible') is not True:
        return denied('ARTIFACT_NOT_PRESENT')
    if 'ordinary_product_origin' in obj:
        validate_ordinary_product(world,obj);return denied('ORDINARY_PRODUCT_USES_ITS_OWN_CIRCULATION_CONTRACT')
    now=world['clock']+1;origin=obj['material_source_location'];dest=location
    c=_loan_charter(world,obj,now)
    succession=_has_loan_succession(world,obj)
    if c is None and not succession:return denied('NO_ARTIFACT_LOAN_CHARTER')
    offer,active,last=_loan_state(world,obj)
    if op=='OFFER_ARTIFACT_LOAN':
        if (c is None or active or (offer and now<=offer['deadline'] and (not succession or offer['charter_basis']==c))
                or location!=origin or aid not in c['lenders'] or target not in actors or target==aid
                or world['positions'].get(target)!=location):return denied('ARTIFACT_OFFER_NOT_AUTHORIZED')
        lender=aid;borrower=target;deadline=now+c['duration_ticks']
        contractual=c
    else:
        b=offer if op=='ACCEPT_ARTIFACT_LOAN' else active
        if not b or aid!=b['borrower']:return denied('NO_OWN_QUALIFIED_ARTIFACT_LOAN')
        return_only=bool(succession and active and b is active and b['charter_basis']!=c)
        if b['charter_basis']!=c and not return_only:return denied('NO_OWN_QUALIFIED_ARTIFACT_LOAN')
        contractual=b['charter_basis']  # conserve the actual accepted terms, not the new policy
        lender=b['lender'];borrower=b['borrower'];deadline=b['deadline']
        if op=='ACCEPT_ARTIFACT_LOAN':
            if active or target!=lender or location!=origin or now>deadline:return denied('ARTIFACT_OFFER_NO_LONGER_AVAILABLE')
        elif op=='CARRY_ARTIFACT':
            if target==location or target not in contractual['destinations'] or ((now>deadline or return_only) and target!=origin):
                return denied('ARTIFACT_DESTINATION_NOT_AUTHORIZED')
            from .ordinary_mobility import route_available,route_fare_plan,departure_release
            from .residential_tenure import residence_entry_allowed
            if not residence_entry_allowed(world,aid,target):return denied('INSTITUTIONAL_ACCESS_DENIED')
            route_open,edge=route_available(world,location,target,'OBJECT')
            if not route_open:return denied('OBJECTIVE_ROUTE_UNAVAILABLE')
            release=departure_release(world,actors,aid,target)
            if release is None:return denied('DEPENDENT_ACTUAL_CARE_HANDOFF_UNAVAILABLE')
            if route_fare_plan(world,aid,edge) is None:return denied('MOBILITY_FARE_UNAFFORDABLE')
            if evaluate_material_conjunction(world,aid,location,'MOVE')['decision'] in ('BLOCKED','UNRESOLVED'):
                return denied('ARTIFACT_CARRIER_CANNOT_MOVE')
            site=world['sites'][target]
            if site['access']!='public' and aid not in _qualified_members(site,'admitted','INVALID_SITE_ADMISSION'):
                return denied('ARTIFACT_DESTINATION_ACCESS_DENIED')
            dest=target
        elif op=='RETURN_ARTIFACT_LOAN':
            if target!=lender or location!=origin:return denied('ARTIFACT_RETURN_REQUIRES_ACTUAL_DEPOSIT')
        else:raise ValueError('ARTIFACT_LOAN_UNKNOWN_OPERATION')
    row={'kind':op,'clock':now,'actor':aid,'target':target,'prior_ref':last['id'] if last else None,
         'from_site':location,'to_site':dest,'charter_ref':contractual['id'],'charter_source':contractual['source_ref'],'charter_basis':copy(contractual),
         'borrower':borrower,'lender':lender,'deadline':deadline}
    if succession:row['policy_history_digest']=_loan_policy_source(world,obj)
    row['id']=_custody_id(world,obj,row)
    obj.setdefault('custody_history',[]).append(row)
    mobility_ref=None
    if op=='ACCEPT_ARTIFACT_LOAN':obj['possessor']=borrower
    elif op=='CARRY_ARTIFACT':
        from .ordinary_mobility import record_crossing
        if edge is not None:mobility_ref=record_crossing(world,aid,location,dest,'OBJECT',edge,care_release=release)
        obj['location']=dest;world['positions'][aid]=dest;actors[aid]['location']=dest
    elif op=='RETURN_ARTIFACT_LOAN':obj['possessor']=obj['owner']
    world.setdefault('material_claims',[]).append({'kind':'ARTIFACT_CUSTODY','clock':now,
        'object_ref':ref,'actual_owner':obj['owner'],'custody':copy(row),
        'title_transferred':False,'grade':GRADE})
    return {'status':'PERFORMED','outcome':op+'_PERFORMED','object_ref':ref,'custody_ref':row['id'],
            **({'mobility_ref':mobility_ref} if mobility_ref is not None else {})}
