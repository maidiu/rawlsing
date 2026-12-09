"""Personally selected acoustic reception and optional existing-form formation.

A source-bound sensory discriminator, not a claim about words, source identity,
causation understood by an infant, or an empirically calibrated learning rule.
Historical evidence remains inside the actor's existing evidence paths.
"""
from .types import copy,stable_id,GRADE
from .ambient_sensory import qualified_material_sound_orientation_sign

PREFIX='material_sound_quality_'

def sound_quality_ref(quality):
    if type(quality) is not str or not quality.strip():
        raise ValueError('UNQUALIFIED_SOUND_QUALITY')
    return stable_id('material_sound_quality',{'quality':quality})


def selected_sound_reception(world,actor,experience,event_ref):
    aid=actor['id'];sel=experience.get('own_practical_selection') or {}
    if (experience.get('actor')!=aid or experience.get('own_action')!='ORIENT'
            or experience.get('status')!='PERFORMED' or experience.get('participated') is not True
            or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
            or sel.get('actor')!=aid or sel.get('selected_project_refs')!=[]
            or sel.get('possible_end_trial') is not None or type(sel.get('option_id')) is not str):
        return None
    loc=experience['location']
    rows=[c for c in experience.get('perceived_cues',[])
          if c.get('material_sound_cue_ref') is not None and c.get('kind')=='performed_orient'
          and c.get('modality')=='auditory' and c.get('private_to')==aid
          and qualified_material_sound_orientation_sign(world,actor,c,loc)]
    if len(rows)!=1:return None
    cue=rows[0];request=sel.get('world_request') or {}
    if request.get('operation')!='ORIENT' or request.get('material_object_ref')!=cue['ambient_feature_ref']:
        return None
    basis={'actor':aid,'event_ref':event_ref,'experience_ref':experience['ref'],
           'clock':experience['clock'],'location':loc,'received_sign_ref':cue['id'],
           'sound_occurrence_ref':cue['material_sound_cue_ref'],
           'quality':cue['ambient_quality'],'quality_ref':sound_quality_ref(cue['ambient_quality']),
           'source_identity_not_inferred':True,'grade':GRADE}
    return {**basis,'id':stable_id('own_selected_sound_reception',basis)}


def sound_formation_candidates(actor,experience,event_ref):
    paths=actor.get('evidence_paths',[])
    current=[p for p in paths if p.get('event')==event_ref and p.get('experience_ref')==experience.get('ref')]
    if len(current)!=1:return []
    newest=current[0].get('own_selected_sound_reception')
    if not isinstance(newest,dict):return []
    rows=[];seen=set()
    for path in reversed(paths):
        q=path.get('own_selected_sound_reception')
        if not isinstance(q,dict):continue
        if (q.get('actor')!=actor['id'] or q.get('event_ref')!=path.get('event')
                or q.get('experience_ref')!=path.get('experience_ref')
                or q.get('received_sign_ref') not in path.get('received_cue_refs',[])
                or q.get('quality_ref')!=newest['quality_ref'] or q.get('quality')!=newest['quality']
                or q.get('location')!=newest['location'] or q.get('clock',-1)>newest['clock']
                or q.get('source_identity_not_inferred') is not True
                or q.get('id')!=stable_id('own_selected_sound_reception',{k:v for k,v in q.items() if k!='id'})):
            continue
        if q['sound_occurrence_ref'] in seen:continue
        seen.add(q['sound_occurrence_ref']);rows.append(q)
        if len(rows)==8:break
    if len(rows)<2 or rows[0]!=newest:return []
    if any(f.get('material_sound_basis',{}).get('quality_ref')==newest['quality_ref']
           and f.get('material_sound_basis',{}).get('location')==newest['location']
           for f in actor.get('forms',{}).values()):return []
    basis={'actor':actor['id'],'event_ref':event_ref,'experience_ref':experience['ref'],
           'quality_ref':newest['quality_ref'],'quality':newest['quality'],'location':newest['location'],
           'own_reception_refs':[q['id'] for q in reversed(rows)],
           'source_identity_not_inferred':True,'grade':GRADE}
    return [{**basis,'id':stable_id('possible_sound_discrimination',basis)}]


def qualify_sound_form(actor,experience,event_ref,candidate,form):
    cues=form.get('cues',[])
    reserved=any(isinstance(x,str) and x.lower().startswith(PREFIX) for x in cues)
    basis=candidate.get('material_sound_basis')
    if not reserved and basis is None:return
    matches=[q for q in sound_formation_candidates(actor,experience,event_ref) if q==basis]
    if (len(matches)!=1 or cues!=[basis['quality_ref']] or form.get('kind')!='DISCRIMINATION'
            or form.get('scope')!={'locations':[basis['location']]}
            or form.get('enables')!=['ORIENT'] or form.get('always_recruitable')
            or form.get('material_sound_basis') is not None):
        raise ValueError('SOUND_FORM_UNQUALIFIED_PERSONAL_COURSE')
    form['material_sound_basis']=copy(basis)
