"""H67: conserve actual received modality without inventing sensory history."""
from collections import Counter
from .types import stable_id
MODES=frozenset(('auditory','visual','tactile','olfactory','present'))
FIELD='received_sensory_modalities_analytic_only'

def conserve_received_modalities(actor,experience,event,path):
    # The atomic runtime writer supplies the freshly appended path. No
    # repeated full-history discovery or retrospective reconstruction.
    if (actor['id']!=experience.get('actor') or path.get('event')!=event
            or path.get('experience_ref')!=experience.get('ref')):
        raise ValueError('SENSORY_RECEIPT_SOURCE_MISMATCH')
    source={}
    for cue in experience.get('perceived_cues',[]):
        ref=cue.get('id');mode=cue.get('modality')
        if type(ref) is str and ref in path.get('received_cue_refs',[]) and type(mode) is str and mode in MODES:
            if ref in source and source[ref]!=mode:raise ValueError('SENSORY_RECEIPT_CONTRADICTORY_MODALITY')
            source[ref]=mode
    if not source:return None
    witness={'actor':actor['id'],'event':event,'experience_ref':experience['ref'],
             'received_sign_modalities':[list(x) for x in sorted(source.items())],
             'not_attention_or_novelty_report':True}
    witness['id']=stable_id('received_sensory_modalities',witness)
    if FIELD in path and path[FIELD]!=witness:raise ValueError('SENSORY_RECEIPT_CONFLICT')
    path[FIELD]=witness
    return witness

def qualified_modalities(actor_id,path):
    r=path.get(FIELD)
    if (not isinstance(r,dict) or r.get('actor')!=actor_id
            or type(path.get('event')) is not str or type(path.get('experience_ref')) is not str
            or r.get('event')!=path.get('event') or r.get('experience_ref')!=path.get('experience_ref')):return set()
    if r.get('id')!=stable_id('received_sensory_modalities',{k:v for k,v in r.items() if k!='id'}):return set()
    pairs=r.get('received_sign_modalities')
    if type(pairs) is not list or any(type(x) is not list or len(x)!=2 or type(x[0]) is not str or type(x[1]) is not str or x[1] not in MODES or x[0] not in path.get('received_cue_refs',[]) for x in pairs):return set()
    if len({x[0] for x in pairs})!=len(pairs):return set()
    return {x[1] for x in pairs}

def exposure_counter(constitution,language):
    exposure=Counter();seen=set()
    for ep in constitution.evidence_paths[-256:]:
        if language>=.25:
            for tag in set(ep.get('received_cue_tags',[])):
                if type(tag) is str:exposure[tag.casefold()]+=1
            continue
        for mode in qualified_modalities(constitution.actor,ep):
            key=(ep.get('event'),mode)
            if key not in seen:exposure['sensory:'+mode]+=1;seen.add(key)
    return exposure

# Particular receipt, not a competing sound memory or acquired interval.
SOUND_FIELD='received_oriented_material_sound_analytic_only'

def conserve_oriented_material_sound(actor,experience,event,path,world):
    from .ambient_sensory import qualified_material_sound_orientation_sign
    if (actor['id']!=experience.get('actor') or path.get('event')!=event
            or path.get('experience_ref')!=experience.get('ref')):
        raise ValueError('ORIENTED_SOUND_RECEIPT_SOURCE_MISMATCH')
    if (experience.get('own_action')!='ORIENT' or experience.get('status')!='PERFORMED'
            or experience.get('participated') is not True):return None
    cues=[q for q in experience.get('perceived_cues',[]) if q.get('kind')=='performed_orient'
          and q.get('material_sound_cue_ref') is not None]
    if len(cues)!=1:return None
    q=cues[0];aid=actor['id'];loc=experience.get('location')
    if (q.get('id') not in path.get('received_cue_refs',[])
            or not qualified_material_sound_orientation_sign(world,actor,q,loc)):return None
    witness={'actor':aid,'event':event,'experience_ref':experience['ref'],'location':loc,
             'clock':experience['clock'],'received_sign_ref':q['id'],
             'ambient_feature_ref':q['ambient_feature_ref'],'ambient_quality':q['ambient_quality'],
             'material_sound_cue_ref':q['material_sound_cue_ref'],'modality':'auditory',
             'source_identity_not_received':True,'not_cause_or_value_inference':True}
    witness['id']=stable_id('received_oriented_material_sound',witness)
    if SOUND_FIELD in path and path[SOUND_FIELD]!=witness:raise ValueError('ORIENTED_SOUND_RECEIPT_CONFLICT')
    path[SOUND_FIELD]=witness
    return witness


def qualified_oriented_material_sound(world,actor,path):
    """Historical analytic join to actual world occurrence, not actor knowledge.

    This read does not reconstruct an unreceived sound from a world event.
    Explicitly selected orientation is required for the exercised source;
    research-requested orientations still conserve their personal receipt.
    A future acquired relation may distinguish these sources without giving
    the actor the hidden emitter identity or knowledge of physical causation.
    """
    from .material_objects import qualified_ordinary_sound
    from .historical_symbolic_means import performed_episode
    r=path.get(SOUND_FIELD);aid=actor['id']
    if (not isinstance(r,dict) or r.get('actor')!=aid or r.get('event')!=path.get('event')
            or r.get('experience_ref')!=path.get('experience_ref') or path.get('own_action')!='ORIENT'
            or r.get('modality')!='auditory' or r.get('source_identity_not_received') is not True
            or r.get('not_cause_or_value_inference') is not True
            or r.get('id')!=stable_id('received_oriented_material_sound',{k:v for k,v in r.items() if k!='id'})):return None
    paths=[p for p in actor.get('evidence_paths',[]) if p.get('event')==r['event'] and p.get('experience_ref')==r['experience_ref']]
    if paths!=[path]:return None
    eps=[e for e in actor.get('lived_genesis_episodes',[]) if e.get('event_ref')==r['event'] and e.get('experience_ref')==r['experience_ref']]
    if (len(eps)!=1 or eps[0].get('actor')!=aid or eps[0].get('clock')!=r.get('clock')
            or eps[0].get('location')!=r.get('location') or eps[0].get('actor_felt_attempt')!='ORIENT'
            or eps[0].get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            or not path.get('practical_option_ref') or eps[0].get('selected_practical_option_ref')!=path['practical_option_ref']
            or not performed_episode(actor,eps[0])):return None
    sign=r.get('received_sign_ref')
    if (sign not in path.get('received_cue_refs',[]) or sign not in eps[0].get('received_sign_refs',[])
            or 'auditory' not in qualified_modalities(aid,path)):return None
    sign_rows=[s for s in path.get('lived_affect_signs_analytic_only',[]) if s.get('ref')==sign]
    if (len(sign_rows)!=1 or sign_rows[0].get('kind')!='performed_orient' or sign_rows[0].get('source_actor')!=aid):return None
    oc=[c for c in world.get('cues',[]) if c.get('id')==sign]
    if len(oc)!=1:return None
    c=oc[0];loc=r.get('location');clock=r.get('clock')
    if (type(clock) is not int or clock>world['clock'] or c.get('clock')!=clock or c.get('location')!=loc
            or c.get('kind')!='performed_orient' or c.get('modality')!='auditory'
            or c.get('source_actor')!=aid or c.get('private_to')!=aid
            or any(c.get(k)!=r.get(k) for k in ('ambient_feature_ref','ambient_quality','material_sound_cue_ref'))):return None
    ev=[e for e in world.get('public_history',[]) if e.get('primary_occurrence_cue_ref')==sign]
    if (len(ev)!=1 or ev[0].get('actor')!=aid or ev[0].get('action')!='ORIENT' or ev[0].get('status')!='PERFORMED'
            or ev[0].get('clock')!=clock or ev[0].get('object_ref')!=r['ambient_feature_ref']
            or ev[0].get('oriented_material_sound_cue_ref')!=r['material_sound_cue_ref']):return None
    raw=[q for q in world.get('cues',[]) if q.get('id')==r['material_sound_cue_ref']]
    if len(raw)!=1:return None
    try:src=qualified_ordinary_sound(world,raw[0],loc,clock)
    except ValueError:return None # severed underlying material history
    if (src is None or src['quality']!=r['ambient_quality'] or c.get('threshold')!=src['threshold']
            or r['ambient_feature_ref']!=stable_id('ambient_feature',{'world':world['id'],'site':loc,
                'material_sound_cue':raw[0]['id'],'policy':src['policy_digest'],'quality':src['quality']})):return None
    return {'receipt_ref':r['id'],'received_sign_ref':sign,'clock':clock,'location':loc,
            'ambient_feature_ref':r['ambient_feature_ref'],'ambient_quality':r['ambient_quality'],
            'emission_cue_ref':raw[0]['id'],'emission_clock':src['clock'],
            'emission_act_ref_analytic_only':src['act_ref'],
            'source_configuration_analytic_only':('OWN_ACTUAL_EMISSION' if src['source_actor']==aid else 'INDEPENDENT_OTHER_EMISSION'),
            'source_identity_not_received':True,'not_cause_or_value_inference':True}

# Preserve the actor's own particular surface receipt, not a second visual
# memory or an assertion of recognition. Distinguish receipt from present access.
SURFACE_FIELD='received_oriented_material_surface_analytic_only'


def conserve_oriented_material_surface(actor,experience,event,path,world):
    from .ambient_sensory import qualified_surface_orientation_sign
    from .types import copy
    if (actor['id']!=experience.get('actor') or path.get('event')!=event or path.get('experience_ref')!=experience.get('ref')):
        raise ValueError('ORIENTED_SURFACE_RECEIPT_SOURCE_MISMATCH')
    if experience.get('own_action')!='ORIENT' or experience.get('status')!='PERFORMED' or experience.get('participated') is not True:return None
    cues=[q for q in experience.get('perceived_cues',[]) if q.get('kind')=='performed_orient' and q.get('ordinary_surface_object_ref') is not None]
    if len(cues)!=1:return None
    q=cues[0];loc=experience.get('location')
    if q.get('id') not in path.get('received_cue_refs',[]) or not qualified_surface_orientation_sign(world,actor,q,loc):return None
    r={'actor':actor['id'],'event':event,'experience_ref':experience['ref'],'location':loc,'clock':experience['clock'],
       'received_sign_ref':q['id'],'ambient_feature_ref':q['ambient_feature_ref'],'ordinary_surface_object_ref':q['ordinary_surface_object_ref'],
       'ordinary_surface_features':copy(q['ordinary_surface_features']),'ambient_quality':q['ambient_quality'],'modality':'visual',
       'not_recognition_or_object_history_known':True}
    r['id']=stable_id('received_oriented_material_surface',r)
    if SURFACE_FIELD in path and path[SURFACE_FIELD]!=r:raise ValueError('ORIENTED_SURFACE_RECEIPT_CONFLICT')
    path[SURFACE_FIELD]=r
    return r


def qualified_oriented_material_surface(world,actor,path):
    """An earlier actual receipt stands even if the current face changed.

    Read the earlier validated ordinary material acts, not today's surface.
    A later actor-local read does not assert past body/geometry independently
    of the native contemporaneous sign. No new current access is granted.
    """
    from .historical_symbolic_means import performed_episode
    from .material_objects import ordinary_object_state,_ordinary_initial,_ordinary_contract,_visible_face,ordinary_surface_text
    from .ambient_sensory import SURFACE_ORIENTATION_POLICY
    from .types import copy
    try:
        r=path.get(SURFACE_FIELD);aid=actor['id']
        if (not isinstance(r,dict) or r.get('actor')!=aid or r.get('event')!=path.get('event') or r.get('experience_ref')!=path.get('experience_ref')
                or path.get('own_action')!='ORIENT' or r.get('modality')!='visual' or r.get('not_recognition_or_object_history_known') is not True
                or r.get('id')!=stable_id('received_oriented_material_surface',{k:v for k,v in r.items() if k!='id'})):return None
        paths=[p for p in actor.get('evidence_paths',[]) if p.get('event')==r['event'] and p.get('experience_ref')==r['experience_ref']]
        if paths!=[path]:return None
        es=[e for e in actor.get('lived_genesis_episodes',[]) if e.get('event_ref')==r['event'] and e.get('experience_ref')==r['experience_ref']]
        if len(es)!=1:return None
        e=es[0];sign=r['received_sign_ref'];loc=r['location'];clock=r['clock'];objref=r['ordinary_surface_object_ref']
        if (type(clock) is not int or clock>world['clock'] or (e.get('actor'),e.get('clock'),e.get('location'),e.get('actor_felt_attempt'))!=(aid,clock,loc,'ORIENT')
                or e.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE' or not path.get('practical_option_ref') or e.get('selected_practical_option_ref')!=path['practical_option_ref']
                or sign not in path.get('received_cue_refs',[]) or sign not in e.get('received_sign_refs',[]) or 'visual' not in qualified_modalities(aid,path) or not performed_episode(actor,e)):return None
        if path['practical_option_ref']!=stable_id('ambient_orientation_option',{'actor':aid,'clock':clock-1,'cue':stable_id('ambient_access',{'actor':aid,'clock':clock-1,'feature':r['ambient_feature_ref']})}):return None
        parts=[p for p in actor.get('participation_history',[]) if p.get('event_ref')==r['event'] and p.get('experience_ref')==r['experience_ref'] and p.get('actor')==aid and p.get('own_attempted_operation')=='ORIENT' and p.get('own_status')=='PERFORMED']
        if len(parts)!=1 or sign not in parts[0].get('received_cue_refs',[]) or [sign,'visual'] not in path.get(FIELD,{}).get('received_sign_modalities',[]):return None
        if not any(q.get('ref')==sign and q.get('kind')=='performed_orient' and q.get('source_actor')==aid for q in path.get('lived_affect_signs_analytic_only',[])):return None
        cues=[c for c in world.get('cues',[]) if c.get('id')==sign]
        if len(cues)!=1:return None
        c=cues[0]
        if (c.get('clock'),c.get('location'),c.get('kind'),c.get('modality'),c.get('source_actor'),c.get('private_to'),c.get('threshold'))!=(clock,loc,'performed_orient','visual',aid,aid,.05):return None
        if any(c.get(k)!=r[k] for k in ('ambient_feature_ref','ambient_quality','ordinary_surface_object_ref','ordinary_surface_features')):return None
        ev=[q for q in world.get('public_history',[]) if q.get('primary_occurrence_cue_ref')==sign and (q.get('actor'),q.get('clock'),q.get('action'),q.get('status'),q.get('ordinary_surface_object_ref'),q.get('object_ref'))==(aid,clock,'ORIENT','PERFORMED',objref,r['ambient_feature_ref'])]
        if len(ev)!=1:return None
        obj=world.get('material_objects',{}).get(objref);policy=world['sites'][loc].get('ordinary_surface_orientation')
        if not obj or policy!=SURFACE_ORIENTATION_POLICY or ordinary_object_state(world,obj) is None:return None
        contract=_ordinary_contract(world,obj);state=_ordinary_initial(contract);last=None
        for act in obj.get('ordinary_handling_history',[]):
            if act['clock']>clock:break
            state=act['after'];last=act['id']
        features=_visible_face(contract,state,close=False)
        if state['location']!=loc or features!=r['ordinary_surface_features'] or ordinary_surface_text(features)!=r['ambient_quality'] or r['ambient_feature_ref']!=stable_id('ambient_feature',{'world':world['id'],'site':loc,'policy':policy,'object':objref,'visible_features':features}):return None
        return {'receipt_ref':r['id'],'received_sign_ref':sign,'clock':clock,'location':loc,'object_ref':objref,'received_surface':copy(features),'material_state_act_ref_analytic_only':last,'not_recognition_or_current_permission':True}
    except (KeyError,TypeError,ValueError):return None


# Exact words from the existing contemporaneous sensory projection. This is
# a receipt on the incumbent path, never a second autobiographical store.
LEXICAL_FIELD='received_lexical_articulations_analytic_only'

def conserve_received_lexical_articulations(actor,experience,event,path,world):
    from .types import digest
    aid=actor['id']
    if (experience.get('actor')!=aid or path.get('event')!=event
            or path.get('experience_ref')!=experience.get('ref')):
        raise ValueError('LEXICAL_RECEIPT_SOURCE_MISMATCH')
    if (experience.get('status')!='OBSERVED' or experience.get('participated') is not False
            or experience.get('own_action') is not None):return
    rows=[]
    for c in experience.get('perceived_cues',[]):
        words=c.get('spoken_text');source=c.get('source_actor');ref=c.get('id')
        if (c.get('kind')!='performed_speak' or not isinstance(source,str) or source==aid
                or c.get('clock')!=experience.get('clock') or c.get('location')!=experience.get('location')
                or c.get('utterance_grade')!='SOURCEFREE_REALIZED_LEXICAL_OCCURRENCE'
                or c.get('lexical_comprehension')!='SOURCEFREE_CAPACITY_ELIGIBLE'
                or not isinstance(words,str) or not words.strip() or len(words)>500
                or c.get('utterance_text_hash')!=digest(words)
                or 'auditory' not in qualified_modalities(aid,path)
                or [ref,'auditory'] not in path[FIELD]['received_sign_modalities']):continue
        actual=[q for q in world.get('public_history',[]) if q.get('utterance_cue_ref')==ref
                and q.get('actor')==source and q.get('clock')==c['clock']
                and q.get('action')=='SPEAK' and q.get('status')=='PERFORMED'
                and q.get('utterance_text_hash')==digest(words)]
        if len(actual)!=1:continue
        row={'actor':aid,'event_ref':event,'experience_ref':experience['ref'],
            'clock':c['clock'],'location':c['location'],'received_cue_ref':ref,
            'source_actor':source,'words':words,'words_digest':digest(words),
            'route':c.get('lexical_acquisition_route','IDENTIFIABLE_HEARD_SPEECH'),
            'not_assent_truth_or_comprehension':True}
        row['id']=stable_id('received_lexical_articulation',row);rows.append(row)
    if rows:
        if len({q['received_cue_ref'] for q in rows})!=len(rows):raise ValueError('LEXICAL_RECEIPT_DUPLICATE')
        path[LEXICAL_FIELD]=rows

def qualified_received_lexical_articulation(actor,path,row):
    from .types import digest
    aid=actor['id'];ref=row.get('received_cue_ref');words=row.get('words')
    if (row.get('actor')!=aid or row.get('event_ref')!=path.get('event')
            or row.get('experience_ref')!=path.get('experience_ref')
            or path.get('own_action') is not None or path.get('purpose_status')!='NO_ACTOR_AUTHORED_ATTEMPT'
            or not isinstance(words,str) or not words.strip() or len(words)>500
            or row.get('words_digest')!=digest(words)
            or not isinstance(row.get('source_actor'),str) or row['source_actor']==aid
            or row.get('not_assent_truth_or_comprehension') is not True
            or row.get('id')!=stable_id('received_lexical_articulation',{k:v for k,v in row.items() if k!='id'})
            or 'auditory' not in qualified_modalities(aid,path)
            or [ref,'auditory'] not in path[FIELD]['received_sign_modalities']):return False
    reception=path.get('received_event_source_analytic_only') or {}
    if (reception.get('actor')!=aid or reception.get('event_ref')!=row['event_ref']
            or reception.get('experience_ref')!=row['experience_ref'] or reception.get('clock')!=row.get('clock')
            or reception.get('location')!=row.get('location')):return False
    signs=[q for q in reception.get('signs',[]) if q.get('ref')==ref]
    native=[q for q in path.get('lived_affect_signs_analytic_only',[]) if q.get('ref')==ref]
    return (len(signs)==1 and signs==native and signs[0].get('source_actor')==row['source_actor']
            and signs[0].get('kind')=='performed_speak')
