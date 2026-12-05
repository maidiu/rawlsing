"""SORACLE R12 — a material object has a history independent of its meaning.

One actor can produce, inspect, later repair, remember, dislike or forget the
same artifact. The world retains its objective maker, site, material provenance,
controller and changes; nobody's current narration becomes the canonical
object. Producing labor does not automatically convey ownership, wages, love
or recognition. A subsequent actor can encounter an object made before them.
These operations are sourcefree bounded material approximations.
"""
import math
from .types import stable_id, GRADE
from .organism import eligible
from .practical_powers import active_repair_technique


def _material_right(world, location, actor):
    """Use the incumbent objective controller, not a denormalized site label.

    Import lazily: world imports this owner for its actual operation dispatch.
    Entry, visibility and possession of a skill do not convey material rights.
    """
    from .world import _effective_material_controller, _qualified_members
    site=world.get('sites',{}).get(location)
    if type(site) is not dict:
        return False,None
    controller,unqualified=_effective_material_controller(world,location,site)
    grants=_qualified_members(site,'material_use_grants','OBJECT_INVALID_MATERIAL_RIGHTS')
    return (not unqualified and (controller is None or actor in grants)),controller


def _stock(site):
    value=site.get('stock',0)
    if type(value) not in (int,float) or not math.isfinite(value) or value<0:
        raise ValueError('OBJECT_INVALID_MATERIAL_STOCK')
    return value


def can_make(world,actor,location):
    site=world.get('sites',{}).get(location)
    return (type(site) is dict and _material_right(world,location,actor)[0]
            and _stock(site)>=2)


def produce_artifact(world,actor_id,location):
    """Actually consume available material and preserve unequal ownership."""
    site=world.get('sites',{}).get(location)
    allowed,controller=_material_right(world,location,actor_id)
    if not allowed:
        return {'status':'BLOCKED','outcome':'MATERIAL_USE_NOT_AUTHORIZED'}
    if _stock(site)<2:
        return {'status':'BLOCKED','outcome':'INSUFFICIENT_ARTIFACT_MATERIAL'}
    before=_stock(site)
    from .world import _exact_material_delta
    site['stock']=_exact_material_delta(before,-2,'INVALID_ARTIFACT_STOCK_DELTA')
    owner=controller if type(controller) is str and controller else actor_id
    ref=stable_id('material_artifact',{
        'actor':actor_id,'world':world['id'],'clock':world['clock']+1,
        'count':len(world.setdefault('material_objects',{}))})
    obj={
        'id':ref,'kind':'WORKED_MATERIAL_ARTIFACT',
        'location':location,'created_clock':world['clock']+1,
        'maker':actor_id,'owner':owner,'possessor':owner,
        'condition':.56,'visible':True,
        'objective_labor_history':[{
            'clock':world['clock']+1,'actor':actor_id,
            'operation':'MAKE_OBJECT','material_stock_units':2,
            'site':location,'status':'PERFORMED',
            'recipient_of_output':owner,
            'effective_material_controller':controller,
            'stock_before':before,'stock_after':site['stock'],
            'consent_or_affection':'NOT_INFERRED','grade':GRADE}],
        'material_source_location':location,
        'condition_not_actor_belief':True,
        'actor_meanings':'EACH_ACTOR_OWNS_OWN_INTERPRETATION',
        'grade':GRADE,
    }
    world['material_objects'][ref]=obj
    world.setdefault('material_claims',[]).append({
        'clock':world['clock']+1,'kind':'OBJECT_PRODUCED',
        'object_ref':ref,'worker':actor_id,'actual_owner':owner,
        'material_used':2,
        'wage_entitlement':'NOT_INFERRED_FROM_PRODUCTION_ALONE',
        'owner_not_identical_with_maker':owner!=actor_id,
        'grade':GRADE})
    return {'status':'PERFORMED','outcome':'MATERIAL_ARTIFACT_PRODUCED',
            'object_ref':ref,'real_maker':actor_id,'objective_owner':owner,
            'material_consumed':2,'grade':GRADE}


def material_objects_present(world,location):
    return sorted([
        x for x in world.get('material_objects',{}).values()
        if type(x) is dict and x.get('location')==location
        and x.get('visible') is True and type(x.get('id')) is str],
        key=lambda x:x['id'])


def repair_artifact(world,actor_id,location,object_ref,*,actor_state=None):
    """The real same object's condition can change across distinct workers."""
    obj=world.get('material_objects',{}).get(object_ref)
    if type(obj) is not dict or obj.get('location')!=location:
        return {'status':'BLOCKED','outcome':'MATERIAL_OBJECT_NOT_PRESENT'}
    site=world.get('sites',{}).get(location,{})
    if not _material_right(world,location,actor_id)[0]:
        return {'status':'BLOCKED','outcome':'REPAIR_MATERIAL_USE_NOT_AUTHORIZED'}
    if _stock(site)<1:
        return {'status':'BLOCKED','outcome':'REPAIR_MATERIAL_NOT_AVAILABLE'}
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
    updated=round(min(1,prior+increment),5)
    site['stock']=remaining
    obj['condition']=updated
    obj.setdefault('objective_labor_history',[]).append({
        'clock':world['clock']+1,'actor':actor_id,
        'operation':'REPAIR','material_stock_units':1,
        'condition_before':prior,'condition_after':updated,
        'owner_before':obj.get('owner'),
        'recipient_of_repaired_output':obj.get('owner'),
        'stock_after':remaining,
        **({'acquired_component_technique_ref':technique['id']} if technique else {}),
        'ownership_not_transferred_by_repair':True,
        'grade':GRADE})
    return {'status':'PERFORMED','outcome':'MATERIAL_ARTIFACT_REPAIRED',
            'object_ref':object_ref,'condition_prior':prior,
            'condition_after':updated,'owner':obj.get('owner'),
            'source_labor_event_clock':world['clock']+1,
            **({'acquired_component_technique_ref':technique['id']} if technique else {}),
            'grade':GRADE}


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
