"""M2: a human-authored material change may enter a person's own life.

Qualification is a read of existing physical history and committed contribution,
never a second ledger or an automatic attribution of human identity, feeling,
attention, memory, significance or motive.
"""
from copy import deepcopy as copy
from .types import stable_id
from .material_objects import ordinary_object_state, ordinary_surface, ordinary_actor_visual_access


def human_material_focal_options(actor, access, focal_refs, world, ledger_event):
    if not isinstance(world,dict) or not isinstance(ledger_event,dict):
        return []
    aid=actor['id'];clock=world['clock'];loc=access.location
    env=ledger_event.get('envelope',{});payload=env.get('payload',{})
    if (access.actor!=aid or access.world_clock!=clock
            or ledger_event.get('kind')!='NEIGHBOR_USER_CONTRIBUTION'
            or ledger_event.get('clock')!=clock or env.get('world')!=world['id']
            or payload.get('performed') is not True
            or not ordinary_actor_visual_access(world,actor,loc)):
        return []
    ref=payload.get('user_event_ref');act=payload.get('ordinary_object_act_ref')
    user=payload.get('user')
    if not all(type(x) is str and x for x in (ref,act,user,ledger_event.get('id'))):
        return []
    rows=[e for e in world.get('neighbor_user_events',[]) if e.get('event_ref')==ref]
    if len(rows)!=1 or user in world['positions']:return []
    e=rows[0]
    if (e.get('user')!=user or e.get('status')!='PERFORMED'
            or e.get('clock')!=clock or e.get('ordinary_object_act_ref')!=act
            or e.get('payload_hash')!=payload.get('payload_hash')
            or ref!=stable_id('neighbor_user',{'user':user,
                'request_id':e.get('request_id'),'payload_hash':e.get('payload_hash')})):
        return []
    obj=world.get('material_objects',{}).get(e.get('target_object_ref'))
    if not obj or obj.get('visible') is not True:return []
    state=ordinary_object_state(world,obj)
    if not state or state['location']!=loc:return []
    physical=[q for q in obj.get('ordinary_handling_history',[]) if q.get('id')==act]
    if len(physical)!=1:return []
    q=physical[0]
    if (q['participant_kind']!='HUMAN' or q['participant']!=user
            or q['human_event_ref']!=ref or q['clock']!=clock or q['after']!=state
            or q['operation']!=e.get('operation')):return []
    out=[]
    for cue in access.cues:
        if (cue.get('id') not in focal_refs or cue.get('id') not in payload.get('candidate_cue_refs',[])
                or cue.get('kind')!='visitor_ordinary_object_activity'
                or cue.get('modality')!='visual' or cue.get('private_to')!=aid
                or cue.get('source_actor') is not None or cue.get('visitor_ref') is not None
                or cue.get('location')!=loc or cue.get('clock')!=clock
                or cue.get('visitor_event_ref')!=ref or cue.get('ordinary_object_act_ref')!=act
                or cue.get('material_object_ref')!=obj['id']
                or cue.get('material_surface_features')!=ordinary_surface(world,obj)):
            continue
        candidates=[c for c in e.get('perceptual_candidates',[])
                    if c.get('actor')==aid and c.get('cue_ref')==cue['id']
                    and c.get('event_ref')==ref and c.get('modality')=='visual']
        if len(candidates)!=1:continue
        basis={'actor':aid,'as_of_clock':clock,'location':loc,'cue_ref':cue['id'],
               'counterpart_ref':None,'encounter_kind':'HUMAN_MATERIAL_CHANGE',
               'source_user_event_ref':ref,'source_ledger_ref':ledger_event['id'],
               'source_material_act_ref':act,'material_object_ref':obj['id']}
        out.append({**basis,'attention_id':stable_id('focal_encounter',basis),
                    'operation':'ORIENT','outward_sign':copy(cue),
                    'not_private_mind_or_actual_attention_yet':True})
    return out if len(out)==1 else []


def received_human_material_basis(actor, chosen, cue):
    if (chosen.get('counterpart_ref') is not None
            or cue.get('kind')!='visitor_ordinary_object_activity'
            or cue.get('source_actor') is not None or cue.get('visitor_ref') is not None
            or cue.get('modality')!='visual' or cue.get('private_to')!=actor['id']
            or cue.get('clock')!=chosen.get('as_of_clock')
            or cue.get('location')!=chosen.get('location')):
        return None
    pairs=(('source_user_event_ref','visitor_event_ref'),
           ('source_material_act_ref','ordinary_object_act_ref'),
           ('material_object_ref','material_object_ref'))
    if (type(chosen.get('source_ledger_ref')) is not str
            or any(type(chosen.get(k)) is not str or chosen[k]!=cue.get(c) for k,c in pairs)
            or type(cue.get('material_surface_features')) is not dict):
        return None
    return {'encounter_kind':'HUMAN_MATERIAL_CHANGE',
            'source_ledger_ref':chosen['source_ledger_ref'],
            **{k:chosen[k] for k,c in pairs}}
