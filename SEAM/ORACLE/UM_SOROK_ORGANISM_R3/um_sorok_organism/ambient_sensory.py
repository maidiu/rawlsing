"""Particular independent physical qualities on the existing environment clock.

These are sourcefree material affordances, not fabricated perceptual episodes,
subjective values, a new scheduler or calibrated human sensory psychophysics.
"""
import math
from .types import GRADE,stable_id

MODALITIES=frozenset(('visual','auditory','tactile','olfactory'))


def validate_features(rows):
    if type(rows) is not list or len(rows)>8:raise ValueError('INVALID_AMBIENT_FEATURES')
    seen=set()
    for row in rows:
        if (type(row) is not dict or set(row)!={'id','modality','quality','threshold'}
                or type(row['id']) is not str or not row['id'] or len(row['id'])>80 or row['id'] in seen
                or type(row['modality']) is not str or row['modality'] not in MODALITIES or type(row['quality']) is not str
                or not row['quality'].strip() or len(row['quality'])>160
                or type(row['threshold']) not in (int,float) or not math.isfinite(row['threshold'])
                or not .05<=row['threshold']<=1):raise ValueError('INVALID_AMBIENT_FEATURE')
        seen.add(row['id'])


def is_ambient_ref(ref):return isinstance(ref,str) and ref.startswith('ambient_feature_')


def ambient_rows(world,location,clock=None):
    from .world import site_environment_at
    clock=world['clock'] if clock is None else clock
    current=site_environment_at(world,location,clock)
    if current is None:return []
    out=[]
    for row in current.get('ambient_features',[]):
        mode=row['modality']
        if ((mode=='visual' and current['light']!='lit') or (mode=='auditory' and current['sound_path']!='audible')):continue
        ref=stable_id('ambient_feature',{'world':world['id'],'site':location,'source':current['source_digest'],
            'phase':current['phase_index'],'feature':row['id']})
        out.append({'ambient_feature_ref':ref,'modality':mode,'ambient_quality':row['quality'],'threshold':row['threshold']})
    return out


def actor_ambient_access(world,actor,location,clock=None):
    if world['positions'].get(actor['id'])!=location:return []
    from .material_objects import ordinary_actor_visual_access
    clock=world['clock'] if clock is None else clock
    out=[];source=world.get('neighbor_sensory_source')
    for row in ambient_rows(world,location,clock):
        mode=row['modality']
        if actor['body']['sensor']<row['threshold']:continue
        if mode=='visual' and not ordinary_actor_visual_access(world,actor,location):continue
        if mode=='auditory' and source is not None:
            conditions=source.get('actor_conditions',{}).get(actor['id'],{})
            if source.get('grade')!='SOURCEFREE_TEST_ONLY' or conditions.get('hearing') is not True or conditions.get('sound_path')!='audible':continue
        out.append({**row,'id':stable_id('ambient_access',{'actor':actor['id'],'clock':clock,'feature':row['ambient_feature_ref']}),
            'kind':'ambient_feature_present','clock':clock,'location':location,'source_actor':None,
            'tags':['ambient_condition','ambient_'+mode],'description':row['ambient_quality'],
            'not_lexical_comprehension_or_subjective_value':True,'not_a_performed_experience':True,'grade':GRADE})
    return out


def orientation_alternatives(constitution,access):
    if constitution.actor!=access.actor or constitution.clock!=access.world_clock:return []
    out=[]
    for cue in access.cues:
        if cue.get('kind')!='ambient_feature_present' or not is_ambient_ref(cue.get('ambient_feature_ref')):continue
        ref=cue['ambient_feature_ref']
        out.append({'option_id':stable_id('ambient_orientation_option',{'actor':access.actor,'clock':access.world_clock,'cue':cue['id']}),
            'actor':access.actor,'as_of_clock':access.world_clock,'operation':'ORIENT','project_id':None,
            'grounds_status':'ACTOR_ACCESSIBLE_AMBIENT_ORIENTATION','binding_status':'PRESENT_PHYSICAL_FEATURE_NOT_ASSUMED_MOTIVE',
            'ambient_feature_ref':ref,'ambient_quality':cue['ambient_quality'],'modality':cue['modality'],
            'world_request':{'operation':'ORIENT','addressed_party_ref':None,'material_object_ref':ref},
            'anticipated_difference':None,'beneficiary_as_apprehended':None,'priority':None,
            'source_grade':GRADE,'not_actor_self_account':True,'not_world_outcome':True})
    return out[:8]


def qualify_orientation(world,actor,attempt,location):
    """Require the same physical feature across the attempted orienting beat."""
    if attempt.action!='ORIENT' or attempt.target is not None or attempt.actor!=actor['id']:return None
    before=[r for r in actor_ambient_access(world,actor,location) if r['ambient_feature_ref']==attempt.object_ref]
    after=[r for r in ambient_rows(world,location,world['clock']+1) if r['ambient_feature_ref']==attempt.object_ref]
    if len(before)!=1 or len(after)!=1:return None
    return after[0]
