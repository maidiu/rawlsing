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
