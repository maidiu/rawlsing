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
    rows=[];by_site={};seen=set()
    for path in reversed(paths):
        q=path.get('own_selected_sound_reception')
        if not isinstance(q,dict):continue
        if (q.get('actor')!=actor['id'] or q.get('event_ref')!=path.get('event')
                or q.get('experience_ref')!=path.get('experience_ref')
                or q.get('received_sign_ref') not in path.get('received_cue_refs',[])
                or q.get('quality_ref')!=newest['quality_ref'] or q.get('quality')!=newest['quality']
                or type(q.get('location')) is not str or q.get('clock',-1)>newest['clock']
                or q.get('source_identity_not_inferred') is not True
                or q.get('id')!=stable_id('own_selected_sound_reception',{k:v for k,v in q.items() if k!='id'})):
            continue
        if q['sound_occurrence_ref'] in seen:continue
        seen.add(q['sound_occurrence_ref'])
        site_rows=by_site.setdefault(q['location'],[])
        if len(site_rows)<8:site_rows.append(q)
    rows=by_site.get(newest['location'],[])
    if len(rows)<2 or rows[0]!=newest:return []
    base={'actor':actor['id'],'event_ref':event_ref,'experience_ref':experience['ref'],
          'quality_ref':newest['quality_ref'],'quality':newest['quality'],'location':newest['location'],
          'source_identity_not_inferred':True,'grade':GRADE}
    prior=[f.get('material_sound_basis',{}) for f in actor.get('forms',{}).values()]
    out=[]
    def offer(receipts,extra):
        basis={**base,**extra,'own_reception_refs':[q['id'] for q in sorted(receipts,key=lambda q:q['clock'])]}
        out.append({**basis,'id':stable_id('possible_sound_discrimination',basis)})
    if not any(b.get('quality_ref')==newest['quality_ref'] and
               newest['location'] in _basis_locations(b) for b in prior):
        offer(rows,{})
    # Offer a separate, optional, bounded inter-context formation. Two
    # personally received occurrences in each site are a provisional
    # engineering qualification, not a universal threshold or abstract
    # identification of the worldly source.
    other=next((site for site,qs in by_site.items()
                if site!=newest['location'] and len(qs)>=2),None)
    if other is not None:
        locations=sorted([newest['location'],other])
        if not any(b.get('quality_ref')==newest['quality_ref'] and
                   set(locations)<=set(_basis_locations(b)) for b in prior):
            offer(rows[:2]+by_site[other][:2],{'received_locations':locations})
    return out

def _basis_locations(basis):
    if not isinstance(basis,dict):return []
    if 'received_locations' not in basis:
        loc=basis.get('location')
        return [loc] if type(loc) is str and loc else []
    locs=basis['received_locations']
    if (type(locs) is not list or len(locs)!=2 or
            any(type(loc) is not str or not loc for loc in locs)
            or locs!=sorted(set(locs)) or basis.get('location') not in locs):return []
    return locs


def qualify_sound_form(actor,experience,event_ref,candidate,form,*,issued_bases=None):
    cues=form.get('cues',[])
    reserved=any(isinstance(x,str) and x.lower().startswith(PREFIX) for x in cues)
    basis=candidate.get('material_sound_basis')
    if not reserved and basis is None and 'material_sound_basis' not in form:return
    matches=[q for q in sound_formation_candidates(actor,experience,event_ref) if q==basis]
    if (len(matches)!=1 or (issued_bases is not None and basis not in issued_bases)
            or cues!=[basis['quality_ref']] or form.get('kind')!='DISCRIMINATION'
            or form.get('scope')!={'locations':_basis_locations(basis)}
            or form.get('enables')!=['ORIENT'] or form.get('always_recruitable')
            or form.get('material_sound_basis') is not None):
        raise ValueError('SOUND_FORM_UNQUALIFIED_PERSONAL_COURSE')
    form['material_sound_basis']=copy(basis)


def sound_form_standing(actor,form,world,cues,events):
    """Recheck historical own receptions, without retesting today's body or
    sensory conditions. Missing source is a hold, not historical erasure."""
    from .material_objects import qualified_ordinary_sound
    b=form.get('material_sound_basis')
    if not isinstance(b,dict):return False
    fields={'actor','event_ref','experience_ref','quality_ref','quality','location',
            'own_reception_refs','source_identity_not_inferred','grade','id'}
    locations=_basis_locations(b)
    if (set(b) not in (fields,fields|{'received_locations'}) or not locations
            or b['actor']!=actor['id'] or b['grade']!=GRADE
            or type(b['quality']) is not str or not b['quality'].strip()
            or b['quality_ref']!=sound_quality_ref(b['quality'])
            or b['source_identity_not_inferred'] is not True
            or b['id']!=stable_id('possible_sound_discrimination',{k:v for k,v in b.items() if k!='id'})
            or form.get('actor')!=actor['id'] or form.get('kind')!='DISCRIMINATION'
            or form.get('cues')!=[b['quality_ref']] or form.get('enables')!=['ORIENT']
            or form.get('scope')!={'locations':locations}
            or form.get('always_recruitable')
            or b['event_ref'] not in form.get('origin',[])
            or (form.get('evidence') or {}).get('experience_ref')!=b['experience_ref']):return False
    refs=b['own_reception_refs']
    if (type(refs) is not list or not 2<=len(refs)<=8
            or any(type(x) is not str for x in refs) or len(set(refs))!=len(refs)):return False
    paths={}
    for path in actor.get('evidence_paths',[]):
        q=path.get('own_selected_sound_reception')
        if not isinstance(q,dict) or q.get('id') not in refs:continue
        if q['id'] in paths:return False
        paths[q['id']]=(path,q)
    if set(paths)!=set(refs):return False
    prior=-1;emissions=set();own_events=set();counts={loc:0 for loc in locations}
    for ref in refs:
        path,q=paths[ref]
        if (q.get('id')!=stable_id('own_selected_sound_reception',{k:v for k,v in q.items() if k!='id'})
                or q.get('actor')!=actor['id'] or q.get('grade')!=GRADE
                or q.get('event_ref')!=path.get('event') or q.get('experience_ref')!=path.get('experience_ref')
                or path.get('own_action')!='ORIENT'
                or path.get('purpose_status')!='ACTOR_POLICY_NO_ATTESTED_PROJECT_PURPOSE'
                or path.get('selected_project_refs')!=[] or type(path.get('practical_option_ref')) is not str
                or q.get('received_sign_ref') not in path.get('received_cue_refs',[])
                or q.get('source_identity_not_inferred') is not True
                or q.get('quality')!=b['quality'] or q.get('quality_ref')!=b['quality_ref']
                or q.get('location') not in locations or type(q.get('clock')) is not int
                or not prior<q['clock']<=world['clock'] or q.get('event_ref') in own_events
                or q.get('sound_occurrence_ref') in emissions):return False
        sign=cues.get(q['received_sign_ref'],{});emission=cues.get(q['sound_occurrence_ref'],{})
        if (sign.get('kind')!='performed_orient' or sign.get('modality')!='auditory'
                or sign.get('private_to')!=actor['id'] or sign.get('source_actor')!=actor['id']
                or sign.get('clock')!=q['clock'] or sign.get('location')!=q['location']
                or sign.get('material_sound_cue_ref')!=q['sound_occurrence_ref']
                or sign.get('ambient_quality')!=q['quality']):return False
        source=qualified_ordinary_sound(world,emission,q['location'],q['clock'])
        if source is None or source['quality']!=q['quality'] or source['threshold']!=sign.get('threshold'):return False
        ambient_ref=stable_id('ambient_feature',{'world':world['id'],'site':q['location'],
            'material_sound_cue':q['sound_occurrence_ref'],'policy':source['policy_digest'],'quality':q['quality']})
        public=events.get(sign['id'],[])
        if (len(public)!=1 or public[0].get('actor')!=actor['id'] or public[0].get('action')!='ORIENT'
                or public[0].get('status')!='PERFORMED' or public[0].get('clock')!=q['clock']
                or public[0].get('ambient_feature_ref')!=ambient_ref
                or public[0].get('object_ref')!=ambient_ref
                or public[0].get('oriented_material_sound_cue_ref')!=q['sound_occurrence_ref']
                or sign.get('ambient_feature_ref')!=ambient_ref):return False
        prior=q['clock'];own_events.add(q['event_ref']);emissions.add(q['sound_occurrence_ref']);counts[q['location']]+=1
    last=paths[refs[-1]][1]
    return (last['event_ref'],last['experience_ref'],last['location'])==(b['event_ref'],b['experience_ref'],b['location']) and all(n>=2 for n in counts.values())


def _sound_source_indexes(world):
    cues={};events={}
    for c in world.get('cues',[]):
        if c['id'] in cues:cues[c['id']]={}
        else:cues[c['id']]=c
    for e in world.get('public_history',[]):
        if e.get('primary_occurrence_cue_ref') is not None:
            events.setdefault(e['primary_occurrence_cue_ref'],[]).append(e)
    return cues,events


def world_qualified_sound_formation_candidates(world,actor,experience,event_ref):
    """The same historical source check before semantic issuance and use.

    A locally consistent retained receipt is not alone an objective material
    source. The disposable shape below exercises the existing standing
    predicate, not a new psyche or actual formed discrimination.
    """
    rows=sound_formation_candidates(actor,experience,event_ref)
    if not rows:return []
    cues,events=_sound_source_indexes(world)
    out=[]
    for b in rows:
        probe={'actor':actor['id'],'kind':'DISCRIMINATION','cues':[b['quality_ref']],
            'enables':['ORIENT'],'scope':{'locations':_basis_locations(b)},
            'origin':[event_ref],'evidence':{'experience_ref':experience['ref']},
            'material_sound_basis':b}
        if sound_form_standing(actor,probe,world,cues,events):out.append(b)
    return out


def projected_sound_forms(world,actor):
    """Only the disposable read withholds an unsupported specialized form.
    Build indexes once, only when this actor has such a form."""
    forms=copy(actor['forms'])
    selected=[f for f in forms.values() if 'material_sound_basis' in f or any(
        isinstance(x,str) and x.lower().startswith(PREFIX) for x in f.get('cues',[]))]
    if not selected:return forms
    cues,events=_sound_source_indexes(world)
    for f in selected:
        if not sound_form_standing(actor,f,world,cues,events):
            f['material_sound_source_unavailable']=True
            f['lifecycle']='DORMANT'
    return forms


def current_sound_matches(form,access):
    """A sensory quality is not a project keyword or generic cue tag.
    Separate acquired associative routes remain available to composition."""
    b=form.get('material_sound_basis')
    if not isinstance(b,dict) or access.location not in _basis_locations(b):return False
    return any(c.get('kind')=='ambient_feature_present'
        and c.get('modality')=='auditory'
        and type(c.get('material_sound_cue_ref')) is str
        and c.get('ambient_quality')==b['quality']
        and b['quality_ref'] in c.get('tags',[])
        for c in access.cues)
