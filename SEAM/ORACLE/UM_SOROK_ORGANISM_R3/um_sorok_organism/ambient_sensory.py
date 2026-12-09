"""Particular independent physical qualities on the existing environment clock.

These are sourcefree material affordances, not fabricated perceptual episodes,
subjective values, a new scheduler or calibrated human sensory psychophysics.
"""
import math
from .types import GRADE,stable_id

MODALITIES=frozenset(('visual','auditory','tactile','olfactory'))
SURFACE_ORIENTATION_POLICY='SOURCEFREE_VISIBLE_SURFACE_ORIENTATION_R1'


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


def ordinary_surface_rows(world,location,environment):
    """Read the current material owner's glance, not an authored stimulus.

    Opt-in preserves legacy projections and does not change rights to use an
    object. A visible surface can be a nonlexical orienting opportunity even
    when handling, speech or close inspection is not available. No maker,
    concealed face, close pattern, material title, liking or recognition is
    inferred. Identity includes the actual object and its current public
    qualities, not the viewer, a supposed developmental end or a tick.
    """
    policy=world.get('sites',{}).get(location,{}).get('ordinary_surface_orientation')
    if policy is None:return []
    if policy!=SURFACE_ORIENTATION_POLICY:raise ValueError('INVALID_SURFACE_ORIENTATION_POLICY')
    if environment is not None and environment['light']!='lit':return []
    from .material_objects import material_objects_present,ordinary_surface,ordinary_surface_text
    out=[]
    for obj in material_objects_present(world,location):
        features=ordinary_surface(world,obj,close=False)
        if not features:continue
        ref=stable_id('ambient_feature',{'world':world['id'],'site':location,
            'policy':policy,'object':obj['id'],'visible_features':features})
        out.append({'ambient_feature_ref':ref,'modality':'visual',
            'ambient_quality':ordinary_surface_text(features),'threshold':.05,
            'ordinary_surface_object_ref':obj['id'],'ordinary_surface_features':features})
    return out


def ambient_rows(world,location,clock=None):
    from .world import site_environment_at
    clock=world['clock'] if clock is None else clock
    current=site_environment_at(world,location,clock)
    out=[]
    for row in (current or {}).get('ambient_features',[]):
        mode=row['modality']
        if ((mode=='visual' and current['light']!='lit') or (mode=='auditory' and current['sound_path']!='audible')):continue
        ref=stable_id('ambient_feature',{'world':world['id'],'site':location,'source':current['source_digest'],
            'phase':current['phase_index'],'feature':row['id']})
        out.append({'ambient_feature_ref':ref,'modality':mode,'ambient_quality':row['quality'],'threshold':row['threshold']})
    # Actual emitted material sounds, not a periodically authored feature.
    # Retain one native acoustic opportunity per exact source occurrence.
    if clock>=world['clock'] and clock<=world['clock']+1 and (current is None or current['sound_path']=='audible'):
        from .material_objects import qualified_ordinary_sound
        for cue in world.get('cues',[]):
            if cue.get('kind')!='ordinary_material_sound':continue
            q=qualified_ordinary_sound(world,cue,location,clock)
            if q is None:continue
            ref=stable_id('ambient_feature',{'world':world['id'],'site':location,'material_sound_cue':cue['id'],
                'policy':q['policy_digest'],'quality':q['quality']})
            out.append({'ambient_feature_ref':ref,'modality':'auditory','ambient_quality':q['quality'],
                'threshold':q['threshold'],'material_sound_cue_ref':cue['id']})
    # Retain existing ambient feature order and all separately present sources.
    # The incumbent option/attention ceiling still applies; no extra capacity.
    # Only current state, or the immediately prospective beat conditional on
    # no intervening material change. Never reconstruct old surfaces from now.
    if clock in (world['clock'],world['clock']+1):
        out.extend(ordinary_surface_rows(world,location,current))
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
            'tags':['ambient_condition','ambient_'+mode]+(
                [stable_id('material_sound_quality',{'quality':row['ambient_quality']})]
                if row.get('material_sound_cue_ref') is not None else []),'description':row['ambient_quality'],
            'not_lexical_comprehension_or_subjective_value':True,'not_a_performed_experience':True,'grade':GRADE})
    return out


def qualified_surface_orientation_sign(world,actor,cue,location):
    """Current personally addressed receipt of the exact actual ORIENT."""
    aid=actor['id']
    if (cue.get('kind')!='performed_orient' or cue.get('clock')!=world['clock']
            or cue.get('location')!=location or cue.get('source_actor')!=aid
            or cue.get('private_to')!=aid or cue.get('modality')!='visual'
            or world['positions'].get(aid)!=location):
        return False
    rows=[q for q in actor_ambient_access(world,actor,location)
        if q.get('ambient_feature_ref')==cue.get('ambient_feature_ref') and 'ordinary_surface_object_ref' in q]
    if len(rows)!=1:return False
    row=rows[0]
    if (cue.get('ordinary_surface_object_ref')!=row['ordinary_surface_object_ref']
            or cue.get('ordinary_surface_features')!=row['ordinary_surface_features']
            or cue.get('ambient_quality')!=row['ambient_quality']
            or cue.get('threshold')!=row['threshold']
            or cue.get('tags')!=['orient','ambient_condition','ambient_visual']):
        return False
    events=[e for e in world.get('public_history',[])
        if e.get('primary_occurrence_cue_ref')==cue.get('id') and e.get('clock')==world['clock']
        and e.get('actor')==aid and e.get('status')=='PERFORMED' and e.get('action')=='ORIENT'
        and e.get('ambient_feature_ref')==row['ambient_feature_ref']
        and e.get('object_ref')==row['ambient_feature_ref']
        and e.get('ordinary_surface_object_ref')==row['ordinary_surface_object_ref']]
    return len(events)==1


def qualified_material_sound_orientation_sign(world,actor,cue,location):
    """Private orientation of a still-present actual emitted sound."""
    aid=actor['id']
    if (cue.get('kind')!='performed_orient' or cue.get('clock')!=world['clock']
            or cue.get('location')!=location or cue.get('source_actor')!=aid
            or cue.get('private_to')!=aid or cue.get('modality')!='auditory'):
        return False
    rows=[r for r in actor_ambient_access(world,actor,location) if r.get('ambient_feature_ref')==cue.get('ambient_feature_ref')
        and r.get('material_sound_cue_ref')==cue.get('material_sound_cue_ref')]
    if len(rows)!=1:return False
    row=rows[0]
    if (row.get('material_sound_cue_ref') is None or cue.get('ambient_quality')!=row['ambient_quality']
            or cue.get('threshold')!=row['threshold'] or cue.get('tags')!=['orient','ambient_condition','ambient_auditory']):return False
    events=[e for e in world.get('public_history',[]) if e.get('primary_occurrence_cue_ref')==cue.get('id')
        and e.get('clock')==world['clock'] and e.get('actor')==aid and e.get('action')=='ORIENT'
        and e.get('status')=='PERFORMED' and e.get('ambient_feature_ref')==row['ambient_feature_ref']
        and e.get('object_ref')==row['ambient_feature_ref'] and e.get('oriented_material_sound_cue_ref')==row['material_sound_cue_ref']]
    return len(events)==1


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
