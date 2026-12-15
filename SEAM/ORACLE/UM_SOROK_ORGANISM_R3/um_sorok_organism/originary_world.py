"""Explicit fictional worldly entrance using the incumbent material owners.

The original sites and institutions are still the same world machinery. A
source can give them nondefault opening conditions, add particular places,
routes, objects and public opportunities, and locate independently
constituted adults. Historical antecedents are premises, not reconstructed
private respondent experience or automatically acquired organizations.
"""
from .types import blank_world,copy,digest,stable_id,GRADE
import math

POLICY='SOURCEFREE_ORIGINARY_MATERIAL_SETTING_R1'
SOURCE_CATEGORY='FICTIONAL_ORIGINARY_MATERIAL_SETTING'
SEAL_ID='originary_material_setting'
REQUIRED={'policy','source_ref','sites','adult_locations'}
OPTIONAL={'ordinary_route_network','ordinary_objects','public_notices','ordinary_occasions',
          'dependent_care_programs','institutions','institutional_lifecycle_charters',
          'opening_holdings','opening_accounts','institutional_supply_contracts'}
SITE_FIELDS={'food','stock','access','admitted','shared_household_food','mutual_aid_food',
             'provisioning_rule','food_price','ordinary_environment','ordinary_surfaces',
             'ordinary_surface_limits','ordinary_surface_orientation','ordinary_lived_course',
             'ordinary_product_forms',
             'controllerless_stock_production','stock_production_input','controllerless_stock_input_notice_ref'}


def _text(x,limit=160):
    return type(x) is str and bool(x.strip()) and len(x)<=limit


def _quantity(x):
    return type(x) in (int,float) and math.isfinite(x) and 0<=x<=1000000


def _mapping(x,maximum):
    return type(x) is dict and len(x)<=maximum and all(_text(k) for k in x)


def _unique_text(xs,allowed=None):
    return (type(xs) is list and all(_text(x) and (allowed is None or x in allowed) for x in xs)
            and len(set(xs))==len(xs))


def _site(world,key,row,adult_ids):
    from .world import _site_environment_contract
    from .ambient_sensory import SURFACE_ORIENTATION_POLICY
    from .ordinary_life import LIVED_COURSE_POLICY
    if (type(row) is not dict or set(row)!={'source_ref','historical_premise','opening'}
            or not _text(row['source_ref']) or not _text(row['historical_premise'],1000)
            or type(row['opening']) is not dict or not {'food','stock','access'}<=set(row['opening'])<=SITE_FIELDS):
        raise ValueError('ORIGINARY_SITE_UNQUALIFIED')
    q=copy(row['opening'])
    if (not all(_quantity(q[k]) for k in ('food','stock')) or q['access'] not in ('public','controlled')
            or not _unique_text(q.get('admitted',[]),adult_ids)
            or ('shared_household_food' in q and type(q['shared_household_food']) is not bool)
            or any(not _quantity(q[k]) for k in ('mutual_aid_food','food_price') if k in q)
            or ('ordinary_surfaces' in q and (not q['ordinary_surfaces'] or not _unique_text(q['ordinary_surfaces'])))
            or q.get('ordinary_surface_orientation') not in (None,SURFACE_ORIENTATION_POLICY)
            or q.get('ordinary_lived_course') not in (None,LIVED_COURSE_POLICY)
            or ('provisioning_rule' in q and q['provisioning_rule']!='PROPORTIONAL_DECLARED_CLAIMS_R1')):
        raise ValueError('ORIGINARY_SITE_INVALID_OPENING')
    prior=world['sites'].get(key,{})
    world['sites'][key]={**prior,**q}
    _site_environment_contract(world,key)
    from .material_provisioning import controllerless_stock_contract
    controllerless_stock_contract(world,key)


def _institution(world,ident,row,adult_ids):
    fields={'source_ref','historical_premise','controls','wage','claims_output','opening_cash'}
    if (type(row) is not dict or set(row)!=fields or not _text(row['source_ref'])
            or not _text(row['historical_premise'],1000) or row['controls'] not in world['sites']
            or not _quantity(row['wage']) or not _quantity(row['opening_cash'])
            or type(row['claims_output']) is not bool or ident in adult_ids):
        raise ValueError('ORIGINARY_INSTITUTION_UNQUALIFIED')
    prior=world['institutions'].get(ident,{})
    if prior and prior.get('controls')!=row['controls']:raise ValueError('ORIGINARY_INSTITUTION_REBIND')
    if any(k!=ident and v.get('controls')==row['controls'] for k,v in world['institutions'].items()):
        raise ValueError('ORIGINARY_INSTITUTION_AMBIGUOUS_CONTROL')
    world['institutions'][ident]={**prior,'controls':row['controls'],'wage':row['wage'],'claims_output':row['claims_output']}
    world['sites'][row['controls']]['controller']=ident
    world['accounts'][ident]=row['opening_cash']


def prepare_originary_world(world_id,spec,adult_ids):
    """Build the same world state before the first actor transaction.

    The supplied setting is not a developmental prediction. Roster checks
    use a temporary initial location map and remove it before ledger.initialize,
    whose existing authority admits the actual constructed adults.
    """
    if (not _text(world_id) or type(spec) is not dict or not REQUIRED<=set(spec)<=REQUIRED|OPTIONAL
            or spec['policy']!=POLICY or not _text(spec['source_ref'])
            or not _mapping(spec['sites'],48) or not spec['sites']
            or not _mapping(spec['adult_locations'],48) or not adult_ids
            or any(not _text(a) for a in adult_ids) or len(set(adult_ids))!=len(adult_ids)
            or set(spec['adult_locations'])!=set(adult_ids)):
        raise ValueError('ORIGINARY_SETTING_UNQUALIFIED')
    adult_ids=set(adult_ids)
    world=blank_world(world_id)
    if adult_ids&set(world['institutions']):raise ValueError('ORIGINARY_ADULT_INSTITUTION_COLLISION')
    for key,row in spec['sites'].items():_site(world,key,row,adult_ids)
    # A circulation contract can refer to another authored setting; validate
    # against the complete site roster, not insertion order.
    from .material_objects import ordinary_product_forms
    for key in sorted(world['sites']):
        if 'ordinary_product_forms' in world['sites'][key]:ordinary_product_forms(world,key)
    institutions=spec.get('institutions',{})
    if not _mapping(institutions,32):raise ValueError('ORIGINARY_INSTITUTIONS_UNQUALIFIED')
    for ident,row in institutions.items():_institution(world,ident,row,adult_ids)
    from .material_provisioning import controllerless_stock_contract
    from .world import _effective_material_controller
    for loc in sorted(world['sites']):
        if controllerless_stock_contract(world,loc) is not None:
            controller,error=_effective_material_controller(world,loc,world['sites'][loc])
            if error or controller is not None:raise ValueError('ORIGINARY_STOCK_CONTROL_CONFLICT')
            contract=world['sites'][loc]['controllerless_stock_production']
            row={'location':loc,'contract':copy(contract),'contract_digest':digest(contract),
                 'origin_spec_digest':digest({'category':SOURCE_CATEGORY,'content':spec}),
                 'opening_input':world['sites'][loc]['stock_production_input'],'opening_stock':world['sites'][loc]['stock'],
                 'not_actor_experience_or_empirical_law':True,'grade':GRADE}
            row['id']=stable_id('originary_controllerless_stock',row)
            world.setdefault('originary_controllerless_stock_sources',[]).append(row)
    positions=spec['adult_locations']
    for aid,site in positions.items():
        if (not _text(site) or site not in world['sites']
                or (world['sites'][site]['access']!='public' and aid not in world['sites'][site].get('admitted',[]))):
            raise ValueError('ORIGINARY_ADULT_LOCATION_UNQUALIFIED')
    world['positions']=copy(positions)
    for field,target in (('opening_holdings','holdings'),('opening_accounts','accounts')):
        rows=spec.get(field,{})
        if (not _mapping(rows,48) or not set(rows)<=adult_ids or not all(_quantity(v) for v in rows.values())):
            raise ValueError('ORIGINARY_ADULT_MATERIAL_ENDOWMENT_UNQUALIFIED')
        world.setdefault(target,{}).update({aid:({'food':v} if field=='opening_holdings' else v) for aid,v in rows.items()})
    if 'ordinary_route_network' in spec:
        from .ordinary_mobility import _network
        world['ordinary_route_network']=copy(spec['ordinary_route_network']);_network(world)
        # Reject simultaneous competing route assertions at construction.
        edges=world['ordinary_route_network']['edges']
        for i,a in enumerate(edges):
            for b in edges[:i]:
                if (a['origin']==b['origin'] and a['destination']==b['destination']
                        and set(a['modes'])&set(b['modes'])
                        and max(a['first_clock'],b['first_clock'])<=min(a['last_clock'],b['last_clock'])):
                    raise ValueError('ORIGINARY_AMBIGUOUS_ROUTE')
    objects=spec.get('ordinary_objects',{})
    if not _mapping(objects,128):raise ValueError('ORIGINARY_OBJECTS_UNQUALIFIED')
    allowed={'id','kind','location','visible','grade','condition','owner','ordinary_handling','ordinary_sound'}
    for ident,obj in objects.items():
        if (type(obj) is not dict or not allowed-{'ordinary_sound'}<=set(obj)<=allowed
                or obj['id']!=ident or obj['kind']!='ORDINARY_MATERIAL_OBJECT'
                or type(obj['visible']) is not bool or obj['grade']!=GRADE or not _quantity(obj['condition'])
                or obj['condition']>1 or not _text(obj['owner']) or obj['location'] not in world['sites']
                or type(obj['ordinary_handling']) is not dict
                or not _unique_text(obj['ordinary_handling'].get('participants'),adult_ids)):
            raise ValueError('ORIGINARY_OBJECT_UNQUALIFIED')
    world['material_objects']=copy(objects)
    from .material_objects import ordinary_object_state,ordinary_sound_contract,ordinary_layout
    for obj in world['material_objects'].values():
        ordinary_object_state(world,obj);ordinary_sound_contract(obj)
    ordinary_layout(world)
    notices=spec.get('public_notices',[])
    if type(notices) is not list or len(notices)>128:raise ValueError('ORIGINARY_NOTICES_UNQUALIFIED')
    seen=set()
    for n in notices:
        if (type(n) is not dict or not {'id','location','public','public_text','effective_from','effective_until'}<=set(n)
                <={'id','location','public','public_text','effective_from','effective_until','public_terms','ordinary_occasion_terms'}
                or not _text(n['id']) or n['id'] in seen or n['location'] not in world['sites']
                or n['public'] is not True or not _text(n['public_text'],500)
                or type(n['effective_from']) is not int or n['effective_from']!=0
                or (n['effective_until'] is not None and (type(n['effective_until']) is not int or n['effective_until']<0))
                or not _unique_text(n.get('public_terms',[]))):
            raise ValueError('ORIGINARY_NOTICE_UNQUALIFIED')
        seen.add(n['id'])
    world['public_notices']=copy(notices)
    from .material_provisioning import stock_input_desk
    for loc in world['sites']:stock_input_desk(world,loc)
    if 'ordinary_occasions' in spec:
        from .ordinary_occasions import charters,drop_in_publication,DROP_IN_POLICIES
        if not _mapping(spec['ordinary_occasions'],64):raise ValueError('ORIGINARY_OCCASIONS_UNQUALIFIED')
        world['ordinary_occasion_charters']=copy(spec['ordinary_occasions'])
        for p in charters(world).values():
            if p['policy'] in DROP_IN_POLICIES and drop_in_publication(world,p,0) is None:
                raise ValueError('ORIGINARY_DROP_IN_UNPUBLISHED')
    if 'dependent_care_programs' in spec:
        from .dependent_care import programs
        if not _mapping(spec['dependent_care_programs'],48):raise ValueError('ORIGINARY_CARE_PROGRAMS_UNQUALIFIED')
        world['dependent_care_programs']=copy(spec['dependent_care_programs']);programs(world)
    if 'institutional_lifecycle_charters' in spec:
        from .institutional_lifecycle import charters
        if not _mapping(spec['institutional_lifecycle_charters'],48):raise ValueError('ORIGINARY_LIFECYCLE_UNQUALIFIED')
        world['institutional_lifecycle_charters']=copy(spec['institutional_lifecycle_charters']);charters(world)
    if 'institutional_supply_contracts' in spec:
        from .material_provisioning import institutional_supply_contracts
        world['institutional_supply_contracts']=copy(spec['institutional_supply_contracts'])
        institutional_supply_contracts(world)
    # This is a source locator for the objective beginning, not the current
    # state after use, expenditure, change or actual institutional history.
    world['positions']={}
    origin={'source_ref':spec['source_ref'],'source_seal_id':SEAL_ID,
            'source_digest':digest({'category':SOURCE_CATEGORY,'content':spec}),
            'initial_world_digest':digest(world),'not_observed_history_or_actor_experience':True,
            'no_reconstructed_consent_or_shared_motive':True,'grade':GRADE}
    origin['id']=stable_id('originary_material_setting',origin)
    world['originary_material_setting']=origin
    return world


def originary_adult_context(world,spec,actor_id):
    """Qualified own material entrance for historical psychological abduction.

    The adult constructor may hypothesize organizations fitted to these
    material conditions; it does not assert that the adult saw the complete
    objective setting. No other survey, biography, resources, private roster
    or psychic state is supplied. No new motives or autobiographical episodes
    are issued here.
    """
    origin=world.get('originary_material_setting',{})
    if (world['clock']!=0 or world.get('public_history') or world.get('historical_periods')
            or origin.get('source_digest')!=digest({'category':SOURCE_CATEGORY,'content':spec})
            or actor_id not in spec['adult_locations']):
        raise ValueError('ORIGINARY_CONTEXT_SOURCE_MISMATCH')
    # Reproduce the initial material cut, rather than trusting a caller's
    # matching source digest after silent changes. Separately authored
    # structural-history fields may have been added to the same opening.
    expected=prepare_originary_world(world['id'],spec,list(spec['adult_locations']))
    for k in ('sites','institutions','accounts','holdings','material_objects','public_notices',
              'ordinary_route_network','ordinary_occasion_charters','dependent_care_programs','institutional_lifecycle_charters','institutional_supply_contracts','originary_controllerless_stock_sources'):
        actual=world.get(k);initial=expected.get(k)
        if k=='sites':
            if set(actual)!=set(initial):raise ValueError('ORIGINARY_CONTEXT_SETTING_DIVERGENCE')
            for site,row in initial.items():
                if any(actual[site].get(key)!=v for key,v in row.items()):
                    raise ValueError('ORIGINARY_CONTEXT_SETTING_DIVERGENCE')
        elif actual!=initial:raise ValueError('ORIGINARY_CONTEXT_SETTING_DIVERGENCE')
    if origin!=expected['originary_material_setting']:raise ValueError('ORIGINARY_CONTEXT_ORIGIN_DIVERGENCE')
    loc=spec['adult_locations'][actor_id];site=world['sites'][loc]
    # Exclude all private admitted/participant/guardian rosters. The model
    # may construct a possible adult psychology from an objective entrance,
    # not from direct keys to other persons' hidden histories.
    row=spec['sites'].get(loc)
    own_material={k:copy(site[k]) for k in ('food','stock','access','food_price','shared_household_food',
                    'mutual_aid_food','ordinary_environment','controllerless_stock_production','stock_production_input') if k in site}
    work=[{'institution_ref':k,'wage':v.get('wage'),'claims_output':v.get('claims_output')}
        for k,v in world['institutions'].items() if v.get('controls')==loc]
    routes=[{'route_ref':e['id'],'destination':e['destination'],'last_clock':e['last_clock']}
        for e in world.get('ordinary_route_network',{}).get('edges',[])
        if e['origin']==loc and e['first_clock']==0 and 'ACTOR' in e['modes']]
    positions=[copy(q) for q in world.get('positioned_material_records',[])
        if q.get('actor')==actor_id and q.get('effective_from',1)<=0
        and (q.get('effective_until') is None or q['effective_until']>=0)]
    out={'actor':actor_id,'opening_site':loc,'origin_ref':origin['id'],'source_digest':origin['source_digest'],
        'own_material_opening':own_material,
        'own_opening_cash':world.get('accounts',{}).get(actor_id,0.),
        'own_opening_food':world.get('holdings',{}).get(actor_id,{}).get('food',0),
        'local_institutional_conditions':work,'opening_route_conditions':routes,
        'own_recorded_positions':positions,
        'local_historical_premise':copy(row) if row is not None else None,
        'not_personal_memory_or_past_experience':True,'not_complete_actual_world_knowledge':True,
        'not_other_private_constitution_or_empirical_causal_law':True,'grade':GRADE}
    if out['local_historical_premise'] is not None:
        # Only authored premise and source, not the whole private opening.
        out['local_historical_premise'].pop('opening')
    out['id']=stable_id('originary_adult_material_context',out)
    return out


def locate_originary_adults(people,spec,world):
    """Same constructed adult psyche; explicit initial location only."""
    ids=[a['id'] for a in people]
    if len(ids)!=len(set(ids)) or set(ids)!=set(spec['adult_locations']) or any(a.get('role')!='adult' for a in people):
        raise ValueError('ORIGINARY_ADULT_ROSTER_MISMATCH')
    origin=world.get('originary_material_setting',{})
    if origin.get('source_digest')!=digest({'category':SOURCE_CATEGORY,'content':spec}):
        raise ValueError('ORIGINARY_SOURCE_DIVERGENCE')
    out=copy(people)
    for a in out:a['location']=spec['adult_locations'][a['id']]
    return out


def initialize_originary_antecedent(runtime,entries,spec,authored_structural_history=None):
    """One original world transaction through the incumbent constructor/ledger.

    The authored objective setting is validated before invoking the model.
    No new persistence store, no precreated child, no answer-key injection
    into the setting; original adult inputs retain independent source seals.
    """
    from .parents import construct_parent
    from .material_conjunction import admit_authored_structural_history
    entries=list(entries);ids=[a for a,_,_ in entries]
    world=prepare_originary_world(runtime.world_id,spec,ids)
    seals=[(SEAL_ID,SOURCE_CATEGORY,copy(spec))]
    if authored_structural_history is not None:
        admit_authored_structural_history(world,set(ids),authored_structural_history)
        seals.append(('authored_structural_history','FICTIONAL_WORLD_CONDITIONING',authored_structural_history))
    people=locate_originary_adults([construct_parent(a,n,p,runtime.semantic,
        originary_context=originary_adult_context(world,spec,a)) for a,n,p in entries],spec,world)
    seals.extend(('fictional_source:'+a,'CONDITIONING_NOT_REAL_PERSON',p) for a,_,p in entries)
    runtime.ledger.initialize(world,people,source_seals=seals)
    return {'world':runtime.world_id,'actors':ids,'originary_source_ref':world['originary_material_setting']['id'],'grade':GRADE}
