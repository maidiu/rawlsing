"""SORACLE R11: structural intersection is an objective conjunction, not score.

Only source-qualified material rules can block a world action. Contradictory or
missing positioned evidence stays unresolved. A blocked actor sees a public
refusal, not the world's privileged administrative explanation.
"""
import math
from .types import GRADE, copy, digest
from .organism import ACTIONS

NUTRITION_SUPPORT_GRADE='EXPLICIT_SOURCEFREE_PRACTICE_NUTRITION_MODEL'


def validate_practice_nutrition_model(model):
    """Bounded authored aggregate practice premise, not measured physiology."""
    if (type(model) is not dict or not {'grade','source_ref','minimum_nutrition'}<=set(model)<=
            {'grade','source_ref','minimum_nutrition','settlement_rhythm'}
            or model['grade']!=NUTRITION_SUPPORT_GRADE
            or type(model['source_ref']) is not str or not model['source_ref'].strip()
            or type(model['minimum_nutrition']) not in (int,float)
            or not math.isfinite(model['minimum_nutrition']) or not 0<model['minimum_nutrition']<=1):
        raise ValueError('PRACTICE_NUTRITION_MODEL_UNQUALIFIED')
    if 'settlement_rhythm' in model:
        rhythm=model['settlement_rhythm']
        if (type(rhythm) is not dict or set(rhythm)!={'from_clock','through_clock','interval_days'}
                or any(type(rhythm[k]) is not int for k in rhythm)
                or not 0<=rhythm['from_clock']<rhythm['through_clock']<=rhythm['from_clock']+3650
                or not 1<=rhythm['interval_days']<=90):
            raise ValueError('REPRODUCTION_SETTLEMENT_RHYTHM_UNQUALIFIED')
    return copy(model)


def practice_nutrition_model(world,site):
    """Read the existing world-authored model, never a person's proposal."""
    local=world['sites'][site]
    pins=world.get('structural_history_origin',{}).get('practice_nutrition_support',{})
    if 'practice_nutrition_support' not in local:
        if site in pins:raise ValueError('PRACTICE_NUTRITION_MODEL_SOURCE_DIVERGENCE')
        return None
    model=validate_practice_nutrition_model(local['practice_nutrition_support'])
    if pins.get(site)!=digest(model):raise ValueError('PRACTICE_NUTRITION_MODEL_SOURCE_DIVERGENCE')
    return model


COMMONS_RESERVE_POLICY='RESERVED_FEED_THEN_PROPORTIONAL_SURPLUS_R1'


def validate_commons_reserve(model):
    """A bounded, authored use rule for one independently contributed pool.

    Neither an inferred moral priority nor a new source of food. A FEED may
    draw the reserve; EAT may draw only surplus. The existing recipient gate
    and actual body/material settlement still govern each contribution.
    """
    if (type(model) is not dict or set(model)!={'source_ref','policy','reserved_units'}
            or type(model['source_ref']) is not str or not model['source_ref'].strip()
            or model['policy']!=COMMONS_RESERVE_POLICY
            or type(model['reserved_units']) not in (int,float)
            or not math.isfinite(model['reserved_units'])
            or not 0<model['reserved_units']<=1000000
            or round(model['reserved_units'],5)!=model['reserved_units']):
        raise ValueError('COMMONS_RESERVE_UNQUALIFIED')
    return copy(model)


def commons_reserve_model(world,site):
    local=world['sites'][site]
    pins=world.get('structural_history_origin',{}).get('commons_reproductive_reserve',{})
    if type(pins) is not dict:raise ValueError('COMMONS_RESERVE_SOURCE_DIVERGENCE')
    if 'commons_reproductive_reserve' not in local:
        if site in pins:raise ValueError('COMMONS_RESERVE_SOURCE_DIVERGENCE')
        return None
    model=validate_commons_reserve(local['commons_reproductive_reserve'])
    if pins.get(site)!=digest(model):raise ValueError('COMMONS_RESERVE_SOURCE_DIVERGENCE')
    return model


def reproduction_settlement_limits(world,processes,clock):
    """Prospective finite boundaries for an existing material supply course.

    No new scheduler, promised meal, stock, recipient benefit or assent.
    The clock owner may cut an unordered period; only its actual independent
    material allocation settles whatever is feasible. Earlier interruptions
    never reset the authored phase. Expiry is itself a boundary.
    """
    kinds={'QUALIFIED_MATERIAL_FEEDING','QUALIFIED_SELF_MEAL','QUALIFIED_FOOD_PURCHASE'}
    sites={p['location'] for p in processes if type(p) is dict and p.get('kind') in kinds
           and p.get('location') in world['sites']}
    result=[]
    for site in sorted(sites):
        model=practice_nutrition_model(world,site)
        if model is None or 'settlement_rhythm' not in model:continue
        rhythm=model['settlement_rhythm'];origin= rhythm['from_clock'];expiry=rhythm['through_clock']
        if clock>=expiry:continue
        boundary=(origin if clock<origin else
                  min(expiry,origin+((clock-origin)//rhythm['interval_days']+1)*rhythm['interval_days']))
        result.append({'location':site,'source_ref':model['source_ref'],'model_digest':digest(model),
            'next_boundary':boundary,'settlement_rhythm':copy(rhythm),
            'material_source_refs':sorted({p['source_ref'] for p in processes
                  if type(p) is dict and p.get('kind') in kinds and p.get('location')==site}),
            'not_actual_delivery_or_personal_experience':True})
    return result


PARTICULAR_OBJECT_RULE_OPERATIONS=frozenset(('INSPECT','REPAIR'))


def _particular_object_rule_pins(world):
    """Keep independently authored object scope exact across later histories.

    A world-level rule may limit deliberate work on a particular object. It
    does not remove visual presence, grant title or imply any person's motive.
    A missing target row is an integrity fault, not a general site rule.
    """
    pins=world.get('structural_history_origin',{}).get('particular_object_rules',{})
    if type(pins) is not dict:raise ValueError('PARTICULAR_OBJECT_RULE_SOURCE_DIVERGENCE')
    all_rows=[r for r in world.get('institutional_access_rules',[]) if type(r) is dict]
    rows=[r for r in all_rows if 'target_object_ref' in r]
    if (len(rows)!=len(pins) or any(type(r.get('id')) is not str for r in rows)
            or len({r['id'] for r in rows})!=len(rows)
            or any(sum(q.get('id')==key for q in all_rows)!=1 for key in pins)
            or any(r['id'] not in pins or pins[r['id']]!=digest(r)
                   or r.get('operation') not in PARTICULAR_OBJECT_RULE_OPERATIONS
                   or type(r.get('target_object_ref')) is not str
                   or not r['target_object_ref'] for r in rows)):
        raise ValueError('PARTICULAR_OBJECT_RULE_SOURCE_DIVERGENCE')
    return copy(pins)


PARTICULAR_RECIPIENT_RULE_OPERATIONS=frozenset(('CARE','FEED'))


def _particular_recipient_rule_pins(world):
    """Conserve the independently authored *recipient*, not a generic care duty."""
    pins=world.get('structural_history_origin',{}).get('particular_recipient_rules',{})
    all_rows=[r for r in world.get('institutional_access_rules',[]) if type(r) is dict]
    rows=[r for r in all_rows if 'target_recipient_ref' in r]
    if (type(pins) is not dict or len(rows)!=len(pins)
            or any(type(r.get('id')) is not str for r in rows)
            or len({r['id'] for r in rows})!=len(rows)
            or any(sum(q.get('id')==key for q in all_rows)!=1 for key in pins)
            or any(r['id'] not in pins or pins[r['id']]!=digest(r)
                   or r.get('operation') not in PARTICULAR_RECIPIENT_RULE_OPERATIONS
                   or 'target_object_ref' in r or type(r.get('target_recipient_ref')) is not str
                   or not r['target_recipient_ref'] for r in rows)):
        raise ValueError('PARTICULAR_RECIPIENT_RULE_SOURCE_DIVERGENCE')
    return copy(pins)


def _target_rule_matches(rule,object_ref,recipient_ref=None):
    return (('target_object_ref' not in rule or rule['target_object_ref']==object_ref)
            and ('target_recipient_ref' not in rule or recipient_ref is None
                 or rule['target_recipient_ref']==recipient_ref))


def admit_authored_structural_history(world, actor_ids, spec):
    """Initialize existing conjunctive material reader from authored inputs.

    No survey answers, psychology proposal, or self-declared scientific
    receipt can issue objective facts. Caller supplies explicit fictional
    world premises. All checks precede mutation of the world.
    """
    required={'grade','source_ref','positions','rules'}
    if (type(spec) is not dict or not required<=set(spec)<=required|{'practice_nutrition_support','commons_reproductive_reserve'}
            or spec['grade']!='EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY'
            or type(spec['source_ref']) is not str or not spec['source_ref'].strip()
            or type(spec['positions']) is not list or type(spec['rules']) is not list
            or len(spec['positions'])>256 or len(spec['rules'])>128):
        raise ValueError('STRUCTURAL_HISTORY_UNQUALIFIED')
    def nonempty(x):return type(x) is str and bool(x.strip())
    def interval(row):
        a,b=row.get('effective_from'),row.get('effective_until')
        return type(a) is int and a>=0 and (b is None or type(b) is int and b>=a)
    nutrition=spec.get('practice_nutrition_support',{})
    if type(nutrition) is not dict or not set(nutrition)<=set(world['sites']):
        raise ValueError('PRACTICE_NUTRITION_MODEL_UNKNOWN_SITE')
    nutrition={site:validate_practice_nutrition_model(model) for site,model in nutrition.items()}
    if any(model.get('settlement_rhythm',{}).get('from_clock',world['clock'])<world['clock']
           for model in nutrition.values()):
        raise ValueError('REPRODUCTION_SETTLEMENT_RHYTHM_RETROACTIVE')
    if any('practice_nutrition_support' in world['sites'][site] for site in nutrition):
        raise ValueError('PRACTICE_NUTRITION_MODEL_ALREADY_CONDITIONED')
    # Independently authored later structural history must not silently erase
    # an earlier site's material premise. Preserve only these verified pins;
    # the existing position/rule authority semantics remain unchanged.
    previous_pins=copy(world.get('structural_history_origin',{}).get('practice_nutrition_support',{}))
    if not set(previous_pins)<=set(world['sites']):
        raise ValueError('PRACTICE_NUTRITION_MODEL_SOURCE_DIVERGENCE')
    for site in previous_pins:practice_nutrition_model(world,site)
    all_pins={**previous_pins,**{site:digest(model) for site,model in sorted(nutrition.items())}}
    reserves=spec.get('commons_reproductive_reserve',{})
    if type(reserves) is not dict or not set(reserves)<=set(world['sites']):
        raise ValueError('COMMONS_RESERVE_UNKNOWN_SITE')
    reserves={site:validate_commons_reserve(model) for site,model in reserves.items()}
    if any(model['source_ref']!=spec['source_ref'] for model in reserves.values()):
        raise ValueError('COMMONS_RESERVE_SOURCE_MISMATCH')
    reserve_pins=copy(world.get('structural_history_origin',{}).get('commons_reproductive_reserve',{}))
    if type(reserve_pins) is not dict or not set(reserve_pins)<=set(world['sites']):
        raise ValueError('COMMONS_RESERVE_SOURCE_DIVERGENCE')
    for site in world['sites']:commons_reserve_model(world,site)
    if set(reserves)&set(reserve_pins):raise ValueError('COMMONS_RESERVE_ALREADY_CONDITIONED')
    reserve_pins.update({site:digest(model) for site,model in reserves.items()})
    object_pins=_particular_object_rule_pins(world)
    recipient_pins=_particular_recipient_rule_pins(world)
    existing_ids={r.get('id') for r in world.get('institutional_access_rules',[]) if type(r) is dict}
    positions=copy(spec['positions']);rules=copy(spec['rules'])
    ids=set()
    for row in positions:
        if (type(row) is not dict or set(row)!={'id','actor','field','value','source_ref',
                                               'effective_from','effective_until'}
                or not all(nonempty(row[k]) for k in ('id','actor','field','value','source_ref'))
                or row['actor'] not in actor_ids or not interval(row)
                or row['id'] in ids):
            raise ValueError('STRUCTURAL_HISTORY_INVALID_POSITION')
        ids.add(row['id'])
    for row in rules:
        required_rule={'id','operation','location','source_ref','all_of','effective_from','effective_until'}
        if (type(row) is not dict or not required_rule<=set(row)<=required_rule|{'target_object_ref','target_recipient_ref'}
                or not all(nonempty(row[k]) for k in ('id','operation','location','source_ref'))
                or row['operation'] not in ACTIONS or
                row['location'] not in (*world['sites'],'*') or not interval(row)
                or row['id'] in ids or type(row['all_of']) is not list
                or not 1<=len(row['all_of'])<=12):
            raise ValueError('STRUCTURAL_HISTORY_INVALID_RULE')
        ids.add(row['id'])
        if row['id'] in object_pins:raise ValueError('PARTICULAR_OBJECT_RULE_ID_REUSE')
        if row['id'] in recipient_pins:raise ValueError('PARTICULAR_RECIPIENT_RULE_ID_REUSE')
        if 'target_recipient_ref' in row:
            ref=row['target_recipient_ref']
            if (row['operation'] not in PARTICULAR_RECIPIENT_RULE_OPERATIONS
                    or 'target_object_ref' in row or not nonempty(ref) or ref not in actor_ids
                    or row['id'] in existing_ids or row['effective_from']<world['clock']):
                raise ValueError('PARTICULAR_RECIPIENT_RULE_UNQUALIFIED')
            recipient_pins[row['id']]=digest(row)
        if 'target_object_ref' in row:
            ref=row['target_object_ref']
            if (row['operation'] not in PARTICULAR_OBJECT_RULE_OPERATIONS or not nonempty(ref)
                    or row['id'] in existing_ids or row['effective_from']<world['clock']
                    or world.get('material_objects',{}).get(ref,{}).get('id')!=ref):
                raise ValueError('PARTICULAR_OBJECT_RULE_UNQUALIFIED')
            from .material_objects import validate_artifact_custody
            validate_artifact_custody(world,world['material_objects'][ref])
            object_pins[row['id']]=digest(row)
        for clause in row['all_of']:

            if type(clause) is not dict:raise ValueError('STRUCTURAL_HISTORY_INVALID_CLAUSE')
            kind=clause.get('kind')
            if kind=='RECORDED_POSITION':
                valid=set(clause)=={'kind','field','equals'} and all(
                    nonempty(clause[k]) for k in ('field','equals'))
            elif kind=='CURRENT_SITE':
                valid=set(clause)=={'kind','equals'} and clause['equals'] in world['sites']
            elif kind=='MATERIAL_OBJECT_CONDITION':
                valid=_valid_material_condition_clause(clause)
            elif kind=='ORDINARY_OBJECT_STATE':
                from .material_objects import ordinary_object_state_clause_valid
                valid=ordinary_object_state_clause_valid(world,clause)
            elif kind=='ORDINARY_OBJECT_ABSENCE':
                from .material_objects import ordinary_object_absence_clause_valid
                valid=ordinary_object_absence_clause_valid(world,clause)
            elif kind=='BORROWED_ARTIFACT_MEANS':
                valid=_valid_borrowed_means_clause(clause,row['operation'],row.get('target_object_ref'))
            elif kind=='INSTITUTIONAL_PRACTICE_OPENING':
                valid=set(clause)=={'kind','procedure_ref'} and nonempty(clause['procedure_ref']) and row['location']=='hall' and row['operation']=='PRACTICE'
            elif kind in ('HAS_SITE_PERMISSION','SHIFT_OCCUPIED'):
                valid=set(clause)=={'kind'}
            else:valid=False
            if not valid:raise ValueError('STRUCTURAL_HISTORY_INVALID_CLAUSE')
    for site,model in nutrition.items():world['sites'][site]['practice_nutrition_support']=model
    for site,model in reserves.items():world['sites'][site]['commons_reproductive_reserve']=model
    world['positioned_material_records'].extend(positions)
    world['institutional_access_rules'].extend(rules)
    world['structural_history_origin']={'source_ref':spec['source_ref'],
            'grade':spec['grade'],'native_structural_authority':False,
            'position_refs':[p['id'] for p in positions],
            'rule_refs':[p['id'] for p in rules],
            **({'practice_nutrition_support':all_pins} if all_pins else {}),
            **({'particular_object_rules':object_pins} if object_pins else {}),
            **({'particular_recipient_rules':recipient_pins} if recipient_pins else {}),
            **({'commons_reproductive_reserve':reserve_pins} if reserve_pins else {})}


def _valid_material_condition_clause(clause):
    return (set(clause)=={'kind','object_ref','minimum_condition'}
            and type(clause['object_ref']) is str and bool(clause['object_ref'])
            and type(clause['minimum_condition']) in (int,float)
            and math.isfinite(clause['minimum_condition'])
            and 0<clause['minimum_condition']<=1)


def _condition_part(clause):
    return {k:v for k,v in clause.items() if k not in ('wear_per_product','wear_per_repair','repair_effectiveness','production_effectiveness')}


def _valid_borrowed_means_clause(clause,operation,target_object_ref=None):
    if operation not in ('PRACTICE','MAKE_OBJECT','REPAIR') or not _valid_material_condition_clause(_condition_part(clause)):
        return False
    # The particular object worked on and the borrowed means of working on
    # it are different material relations. No generic site repair is licensed.
    if operation=='REPAIR' and (not target_object_ref or target_object_ref==clause['object_ref']):
        return False
    wear_keys=set(clause)&{'wear_per_product','wear_per_repair'}
    if 'repair_effectiveness' in clause and (operation!='REPAIR' or wear_keys!={'wear_per_repair'} or clause['repair_effectiveness']!='CONDITION_SCALED_R1'):
        return False
    if 'production_effectiveness' in clause and (operation!='MAKE_OBJECT' or wear_keys!={'wear_per_product'} or clause['production_effectiveness']!='CONDITION_SCALED_R1'):
        return False
    if not wear_keys:return True
    expected={'MAKE_OBJECT':'wear_per_product','REPAIR':'wear_per_repair'}.get(operation)
    if wear_keys!={expected}:return False
    wear=clause[expected]
    return (type(wear) in (int,float) and math.isfinite(wear)
            and 0<wear<=1 and round(wear,5)==wear)


def _material_condition(world,location,p):
    if not _valid_material_condition_clause(p):
        raise ValueError('CONJUNCTION_INVALID_MATERIAL_CONDITION')
    obj=world.get('material_objects',{}).get(p['object_ref'])
    if type(obj) is not dict or obj.get('id')!=p['object_ref']:
        return ('UNKNOWN','NO_QUALIFIED_PARTICULAR_ARTIFACT')
    from .material_objects import validate_artifact_custody
    validate_artifact_custody(world,obj)
    from .material_afterlife import charter,terminal_state
    lifecycle=charter(world,obj)
    if lifecycle and (terminal_state(world,obj,allow_due=True) or world['clock']>=obj['created_clock']+lifecycle['service_ticks']):
        return ('NOT_MET','REQUIRED_ARTIFACT_TERMINATED')
    if obj.get('location')!=location:
        return ('NOT_MET','REQUIRED_ARTIFACT_ELSEWHERE')
    condition=obj.get('condition')
    if type(condition) not in (int,float) or not math.isfinite(condition) or not 0<=condition<=1:
        return ('UNKNOWN','UNQUALIFIED_ARTIFACT_CONDITION')
    return ('MET' if condition>=p['minimum_condition'] else 'NOT_MET',
            'ACTUAL_PARTICULAR_ARTIFACT_CONDITION')


def _predicate(world,actor,location,p,operation=None,target_object_ref=None,*,ordinary_state_world=None):
    kind=p.get('kind')
    if kind=='MATERIAL_OBJECT_CONDITION':
        return _material_condition(world,location,p)
    if kind=='ORDINARY_OBJECT_STATE':
        from .material_objects import ordinary_object_state_condition
        return ordinary_object_state_condition(ordinary_state_world if ordinary_state_world is not None else world,location,p,as_of=world['clock'])
    if kind=='ORDINARY_OBJECT_ABSENCE':
        from .material_objects import ordinary_object_absence_condition
        return ordinary_object_absence_condition(ordinary_state_world if ordinary_state_world is not None else world,location,p)
    if kind=='BORROWED_ARTIFACT_MEANS':
        if not _valid_borrowed_means_clause(p,operation,target_object_ref):
            raise ValueError('CONJUNCTION_INVALID_BORROWED_MEANS')
        from .material_objects import qualified_borrowed_means
        right=qualified_borrowed_means(world,actor,location,p['object_ref'])
        if right[0]!='MET':return right
        condition=_material_condition(world,location,_condition_part(p))
        return (*condition,right[2]) if condition[0]!='MET' else right
    if kind=='INSTITUTIONAL_PRACTICE_OPENING':
        from .institutional_reproduction import practice_opening_predicate
        return practice_opening_predicate(world,actor,location,p)
    if kind=='RECORDED_POSITION':
        field=p.get('field')
        records=[r for r in world.get('positioned_material_records',[])
                 if type(r) is dict and r.get('actor')==actor
                 and r.get('field')==field
                 and type(r.get('source_ref')) is str and r['source_ref']
                 and r.get('effective_from',0)<=world['clock']
                 and (r.get('effective_until') is None or
                      r['effective_until']>=world['clock'])]
        if not records:return ('UNKNOWN','NO_CURRENT_SOURCE_QUALIFIED_POSITION')
        values={str(r.get('value')) for r in records}
        if len(values)!=1:return ('UNKNOWN','CONFLICTING_POSITIONED_RECORDS')
        return ('MET' if str(p.get('equals')) in values else 'NOT_MET',
                'SOURCE_POSITIONED_CONJUNCTION')
    if kind=='CURRENT_SITE':
        return ('MET' if location==p.get('equals') else 'NOT_MET',
                'OBJECTIVE_SITE')
    if kind=='HAS_SITE_PERMISSION':
        site=world.get('sites',{}).get(location,{})
        grants=site.get('admitted',[])
        if type(grants) is not list or any(type(x) is not str or not x for x in grants):return ('UNKNOWN','SITE_REGISTER_UNQUALIFIED')
        public=site.get('access')=='public'
        if location=='hall':
            from .institutional_reproduction import finite_hall_state
            state=finite_hall_state(world)
            if state is not None:
                public=state['active'] is not None
                if public and actor not in grants:return ('MET','EFFECTIVE_COLLECTIVE_PERMISSION',state['active']['id'])
        return ('MET' if public or actor in grants
                else 'NOT_MET','EFFECTIVE_PERMISSION')
    if kind=='SHIFT_OCCUPIED':
        schedule=world.get('ambient',{}).get('work_shifts',{})
        shifts=schedule.get(actor,[]) if type(schedule) is dict else []
        if type(shifts) is not list:return ('UNKNOWN','SHIFT_REGISTER_INVALID')
        active=[s for s in shifts if type(s) is dict
                and type(s.get('start')) is int
                and type(s.get('end')) is int and s.get('source_ref')
                and s['start']<=world['clock']<s['end']]
        if active:return ('MET','OBJECTIVE_ACTIVE_SHIFT')
        if world.get('ambient',{}).get('work_shift_coverage_complete') is True:
            return ('NOT_MET','COMPLETE_SOURCE_SHIFT_REGISTER')
        return ('UNKNOWN','NO_COMPLETE_SHIFT_COVERAGE')
    raise ValueError('CONJUNCTION_UNSUPPORTED_PREDICATE')


def evaluate_material_conjunction(world,actor,location,operation,*,object_ref=None,recipient_ref=None,_ordinary_state_world=None):
    if operation in PARTICULAR_OBJECT_RULE_OPERATIONS:
        _particular_object_rule_pins(world)
    _particular_recipient_rule_pins(world)
    rules=[r for r in world.get('institutional_access_rules',[])
           if type(r) is dict and r.get('status','ACTIVE')=='ACTIVE'
           and r.get('operation')==operation
           and _target_rule_matches(r,object_ref,recipient_ref)
           and r.get('location') in (location,'*')
           and r.get('effective_from',0)<=world['clock']
           and (r.get('effective_until') is None or r['effective_until']>=world['clock'])]
    from .institutional_lifecycle import operation_evaluation
    lifecycle=operation_evaluation(world,location,operation)
    if not rules and lifecycle is None:
        return {'decision':'NO_ADDITIONAL_RULE','readset':[],
                'unknown_not_denial':True,'grade':GRADE}
    evaluations=[lifecycle] if lifecycle is not None else []
    for rule in rules:
        if type(rule.get('source_ref')) is not str or not rule['source_ref']:
            raise ValueError('UNSOURCED_INSTITUTIONAL_RULE')
        clauses=rule.get('all_of')
        if type(clauses) is not list or not clauses:
            raise ValueError('UNQUALIFIED_CONJUNCTIVE_RULE')
        if any(p.get('kind')=='BORROWED_ARTIFACT_MEANS' and not _valid_borrowed_means_clause(p,operation,rule.get('target_object_ref')) for p in clauses):
            raise ValueError('CONJUNCTION_BORROWED_MEANS_WRONG_OPERATION')
        values=([('UNKNOWN','PARTICULAR_RECIPIENT_NOT_RESOLVED')]
                if 'target_recipient_ref' in rule and recipient_ref is None else
                [_predicate(world,actor,location,p,operation,rule.get('target_object_ref'),ordinary_state_world=_ordinary_state_world) for p in clauses])
        decision=('BLOCKED' if any(v[0]=='NOT_MET' for v in values)
                  else 'UNRESOLVED' if any(v[0]=='UNKNOWN' for v in values)
                  else 'PERMITTED_BY_RULE')
        evaluations.append({'rule_ref':rule.get('id',rule['source_ref']),
            'source_ref':rule['source_ref'],'decision':decision,
            **({'target_object_ref':rule['target_object_ref']} if 'target_object_ref' in rule else {}),
            **({'target_recipient_ref':rule['target_recipient_ref']} if 'target_recipient_ref' in rule else {}),
            'clause_outcomes':[{'status':v[0],'basis':v[1],**({'actual_source_ref':v[2]} if len(v)==3 else {})} for v in values]})
    # A single physical tool cannot acquire conflicting use laws merely
    # because several institutions mention it. Refuse an ambiguous dose.
    _productive_means_clauses(rules)
    overall=('BLOCKED' if any(v['decision']=='BLOCKED' for v in evaluations)
             else 'UNRESOLVED' if any(v['decision']=='UNRESOLVED' for v in evaluations)
             else 'PERMITTED_BY_ALL_RULES')
    return {'decision':overall,'evaluations':evaluations,
        'readset':list(dict.fromkeys([v['source_ref'] for v in evaluations]+[c['actual_source_ref'] for v in evaluations for c in v['clause_outcomes'] if 'actual_source_ref' in c])),
        'unknown_not_denial':True,'actor_explanation_not_inferred':True,
        'no_additive_demographic_weights':True,'grade':GRADE}


def _productive_means_clauses(rules):
    """Explicit material expenditure; a mere gate is not a use event."""
    uses={}
    for rule in rules:
        for p in rule['all_of']:
            if p.get('kind')!='BORROWED_ARTIFACT_MEANS':continue
            key={'MAKE_OBJECT':'wear_per_product','REPAIR':'wear_per_repair'}.get(rule['operation'])
            if key is None or key not in p:continue
            ref=p['object_ref'];wear=p[key]
            row=uses.setdefault(ref,{'wear':wear,'rule_refs':set(),'source_refs':set(),'rule_digests':{}})
            for law_key in ('repair_effectiveness','production_effectiveness'):
                if law_key in p:row[law_key]=p[law_key]
            if row['wear']!=wear:raise ValueError('PRODUCTIVE_MEANS_CONFLICTING_WEAR')
            row['rule_refs'].add(rule['id']);row['source_refs'].add(rule['source_ref'])
            prior=row['rule_digests'].setdefault(rule['id'],digest(rule))
            if prior!=digest(rule):raise ValueError('PRODUCTIVE_MEANS_CONFLICTING_RULE_ID')
    if sum('repair_effectiveness' in u for u in uses.values())>1:
        raise ValueError('PRODUCTIVE_MEANS_AMBIGUOUS_REPAIR_EFFECTIVENESS')
    if sum('production_effectiveness' in u for u in uses.values())>1:
        raise ValueError('PRODUCTIVE_MEANS_AMBIGUOUS_PRODUCTION_EFFECTIVENESS')
    return uses


def productive_means_rules(world,actor,location,*,operation='MAKE_OBJECT',object_ref=None):
    """The current particular operation owns its independently qualified means."""
    if operation not in ('MAKE_OBJECT','REPAIR'):raise ValueError('PRODUCTIVE_MEANS_WRONG_OPERATION')
    gate=evaluate_material_conjunction(world,actor,location,operation,object_ref=object_ref)
    if gate['decision'] in ('BLOCKED','UNRESOLVED'):return gate,{}
    rules=[r for r in world.get('institutional_access_rules',[])
           if r.get('status','ACTIVE')=='ACTIVE' and r.get('operation')==operation
           and _target_rule_matches(r,object_ref)
           and r.get('location') in (location,'*') and r.get('effective_from',0)<=world['clock']
           and (r.get('effective_until') is None or r['effective_until']>=world['clock'])]
    return gate,_productive_means_clauses(rules)


def temporal_material_gate_boundaries(world,actor,location,operation,start,end,*,object_ref=None,recipient_ref=None):
    """Read actual source-qualified changes in the existing gate, not psyche.

    Time interval (start,end]; authored effective_until is inclusive.
    Only the existing relevant rule predicates and clocks are considered;
    compare exactly the same gate that settles a high-resolution attempt.
    This does not claim the actor sees the gate or its source.
    """
    if type(start) is not int or type(end) is not int or not 0<=start<=end:
        raise ValueError('STRUCTURAL_GATE_INVALID_INTERVAL')
    if operation in PARTICULAR_OBJECT_RULE_OPERATIONS:
        _particular_object_rule_pins(world)
    _particular_recipient_rule_pins(world)
    rules=[r for r in world.get('institutional_access_rules',[])
           if type(r) is dict and r.get('status','ACTIVE')=='ACTIVE'
           and r.get('operation')==operation and _target_rule_matches(r,object_ref,recipient_ref)
           and r.get('location') in (location,'*')]
    if not rules:return []
    times=set()
    def add(t):
        if type(t) is int and start<t<=end:times.add(t)
    def interval(r):
        add(r.get('effective_from',0))
        until=r.get('effective_until')
        if type(until) is int:add(until+1)
    fields=set();shift=False;object_refs=set()
    if location=='hall' and any(p.get('kind')=='HAS_SITE_PERMISSION' for r in rules for p in r.get('all_of',[])):
        from .institutional_reproduction import finite_hall_state
        state=finite_hall_state(world)
        if state is not None and state['active']:add(state['active']['effective_until']+1)
    # These forecasts concern compressed passage under the very same wear
    # law as the material owner, never a conjectured intervening repair.
    from .material_objects import projected_material_condition
    def wear_view(t):
        if not object_refs:return {**world,'clock':t}
        objects=dict(world.get('material_objects',{}))
        for ref in object_refs:
            obj=objects.get(ref)
            if type(obj) is dict and type(obj.get('condition')) in (int,float):
                objects[ref]={**obj,'condition':projected_material_condition(
                    obj['condition'],max(0,t-world['clock']))}
        return {**world,'clock':t,'material_objects':objects}
    def add_wear_boundary(p):
        if not _valid_material_condition_clause(p):
            raise ValueError('CONJUNCTION_INVALID_MATERIAL_CONDITION')
        ref=p['object_ref'];obj=world.get('material_objects',{}).get(ref)
        if (type(obj) is not dict or obj.get('id')!=ref or obj.get('location')!=location
                or type(obj.get('condition')) not in (int,float)
                or not math.isfinite(obj['condition']) or not 0<=obj['condition']<=1):return
        from .material_afterlife import charter,terminal_state
        lifecycle=charter(world,obj)
        if lifecycle:
            if terminal_state(world,obj):return
            add(obj['created_clock']+lifecycle['service_ticks'])
        object_refs.add(ref)
        def met(t):return projected_material_condition(obj['condition'],
                    max(0,t-world['clock']))>=p['minimum_condition']
        if not met(start) or met(end):return
        lo=start;hi=end
        while hi-lo>1:
            mid=(lo+hi)//2
            if met(mid):lo=mid
            else:hi=mid
        add(hi)
    for r in rules:
        interval(r)
        for p in r.get('all_of',[]):
            if p.get('kind')=='RECORDED_POSITION':fields.add(p.get('field'))
            if p.get('kind')=='INSTITUTIONAL_PRACTICE_OPENING':
                from .institutional_reproduction import PRACTICE_OPENING_FIELD, practice_opening_station_conditions
                fields.add(PRACTICE_OPENING_FIELD)
                for station in practice_opening_station_conditions(world,actor,p):add_wear_boundary(station)
            if p.get('kind')=='SHIFT_OCCUPIED':shift=True
            if p.get('kind')=='MATERIAL_OBJECT_CONDITION':add_wear_boundary(p)
            if p.get('kind')=='ORDINARY_OBJECT_STATE':
                from .material_objects import ordinary_object_state_clause_valid
                from .material_afterlife import charter,terminal_state
                if not ordinary_object_state_clause_valid(world,p):raise ValueError('CONJUNCTION_INVALID_ORDINARY_OBJECT_STATE')
                obj=world['material_objects'][p['object_ref']];lifecycle=charter(world,obj)
                if lifecycle and not terminal_state(world,obj):add(obj['created_clock']+lifecycle['service_ticks'])
            if p.get('kind')=='BORROWED_ARTIFACT_MEANS':
                from .material_objects import borrowed_means_boundaries
                for t in borrowed_means_boundaries(world,p['object_ref'],start,end):add(t)
                add_wear_boundary(_condition_part(p))
    for row in world.get('positioned_material_records',[]):
        if type(row) is dict and row.get('actor')==actor and row.get('field') in fields:
            interval(row)
    if shift:
        schedule=world.get('ambient',{}).get('work_shifts',{})
        if type(schedule) is dict:
            shifts=schedule.get(actor,[])
            if type(shifts) is list:
                for s in shifts:
                    if type(s) is dict and s.get('source_ref'):
                        add(s.get('start'));add(s.get('end'))
    out=[]
    for t in sorted(times):
        before=evaluate_material_conjunction(wear_view(t-1),actor,location,operation,object_ref=object_ref,recipient_ref=recipient_ref,_ordinary_state_world=world)
        after=evaluate_material_conjunction(wear_view(t),actor,location,operation,object_ref=object_ref,recipient_ref=recipient_ref,_ordinary_state_world=world)
        if before!=after:
            out.append({'at':t,'kind':'STRUCTURAL_GATE_TRANSITION',
                        'actor':actor,'location':location,'operation':operation,
                        **({'target_object_ref':object_ref} if object_ref is not None else {}),
                        **({'target_recipient_ref':recipient_ref} if recipient_ref is not None else {}),
                        'source_refs':sorted(set(before['readset']+after['readset'])),
                        'before_decision':before['decision'],'after_decision':after['decision'],
                        'objective_clock_not_actor_experience':True,'grade':GRADE})
    return out


def next_material_gate_discontinuity(world,actors,horizon):
    """Find the earliest currently situated gate transition, without an act."""
    start=world['clock'];end=start+horizon
    best=None
    for actor in sorted(actors):
        location=world.get('positions',{}).get(actor)
        if location not in world.get('sites',{}):continue
        ops=sorted({r['operation'] for r in world.get('institutional_access_rules',[])
                    if type(r) is dict and r.get('status','ACTIVE')=='ACTIVE'
                    and r.get('location') in (location,'*') and r.get('operation') in ACTIONS})
        _particular_object_rule_pins(world)
        _particular_recipient_rule_pins(world)
        for op in ops:
            scoped=[r for r in world.get('institutional_access_rules',[])
                    if type(r) is dict and r.get('operation')==op and r.get('location') in (location,'*')]
            targets=sorted({r['target_object_ref'] for r in scoped if 'target_object_ref' in r})
            # Actual co-situated distinct recipients, not generic missing addresses.
            recipients=(sorted(a for a in actors if a!=actor and world['positions'].get(a)==location)
                        if op in PARTICULAR_RECIPIENT_RULE_OPERATIONS and any('target_recipient_ref' in r for r in scoped)
                        else [None])
            if not recipients and any('target_recipient_ref' not in r for r in scoped):
                recipients=[None]
            for ref in (None,*targets):
                for recipient in recipients:
                    rows=temporal_material_gate_boundaries(world,actor,location,op,start,end,
                        object_ref=ref,recipient_ref=recipient)
                    if rows and (best is None or rows[0]['at']<best['at']):
                        best=rows[0];end=best['at']
    return best


def qualify_aggregate_material_gate(world,actor,location,operation,start,days,*,recipient_ref=None):
    """Do not let compressed exposure bypass the high-resolution rule.

    A transition inside the interval requires a split; a boundary exactly
    at the end is lawful. A wholly denied/unknown modeled interval may
    proceed in time but cannot materialize that proposed participation.
    """
    if operation not in ACTIONS:return None
    if temporal_material_gate_boundaries(world,actor,location,operation,
                                         start,start+days-1,recipient_ref=recipient_ref):
        raise ValueError('HISTORICAL_TIME_SPLIT_AT_STRUCTURAL_GATE')
    return evaluate_material_conjunction({**world,'clock':start},actor,location,operation,recipient_ref=recipient_ref,_ordinary_state_world=world)
