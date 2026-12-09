"""SORACLE R12 — material things are historically real and personally plural.

One object can materially persist while distinct actors acquire incompatible
investments in it. A real person-specific encounter supports a semantic
hypothesis, but no objective maker/owner record proves pride, affection, shame
or a conscious reason. Invested meaning belongs to the existing actor
development owner. Once admitted, it changes later qualified *attempts*,
never the object owner's rights, production history or physical condition.
"""
from .types import stable_id, copy, GRADE
from .organism import eligible

ORIENTATIONS=frozenset({'SUSTAIN','WITHHOLD','UNRESOLVED'})


def retain_personal_object_encounter(actor,experience,event_ref):
    if actor.get('id')!=experience.get('actor') or not event_ref:
        raise ValueError('OBJECT_ENCOUNTER_FOREIGN_ACTOR')
    signs=[x for x in experience.get('perceived_cues',[])
           if isinstance(x,dict) and type(x.get('material_object_ref')) is str]
    receipts=[]
    for cue in signs:
        obj=cue['material_object_ref']
        rid=stable_id('object_experience',{
            'actor':actor['id'],'event':event_ref,
            'cue':cue.get('id'),'object':obj})
        if any(x.get('id')==rid for x in actor.get('object_encounters',[])):
            continue
        attempted=(experience.get('felt_enactment') or {}).get(
            'attempted_operation')
        row={
            'id':rid,'actor':actor['id'],
            'material_object_ref':obj,'event_ref':event_ref,
            'experience_ref':experience.get('ref'),
            'perceived_cue_ref':cue.get('id'),
            'personally_attempted_operation':attempted,
            'received_public_description':cue.get('description'),
            'source_kind':cue.get('kind'),
            'objective_owner':'NOT_INFERRED_FROM_RECEPTION',
            'other_people_meaning':'UNKNOWN_NOT_OBSERVED',
            'actor_love_shame_valuation':'NOT_ESTABLISHED',
            'grade':GRADE,
        }
        if cue.get('kind') in ('performed_accept_artifact_loan','performed_return_artifact_loan'):
            # Actual received outward source only, not complete custody history.
            row.update(received_source_actor=cue.get('source_actor'),
                       received_clock=cue.get('clock'),received_location=cue.get('location'))
        actor.setdefault('object_encounters',[]).append(row)
        receipts.append({'kind':'RETAIN_OBJECT_ENCOUNTER','ref':rid,
                         'material_object_ref':obj,'grade':GRADE})
    return receipts


def possible_object_investments(actor,experience):
    """An LLM may abduce, select none, or preserve opposed interpretations."""
    if actor.get('id')!=experience.get('actor'):
        raise ValueError('OBJECT_PROPOSAL_FOREIGN_ACTOR')
    received={c.get('material_object_ref') for c in
              experience.get('perceived_cues',[])
              if isinstance(c,dict) and
              type(c.get('material_object_ref')) is str}
    proposals=[]
    for obj in sorted(received):
        episodes=[x for x in actor.get('object_encounters',[])
                  if x.get('material_object_ref')==obj]
        if not episodes:continue
        proposals.append({
            'material_object_ref':obj,
            'first_person_source_refs':[x['id'] for x in episodes[-12:]],
            'actual_first_person_operations':[
                x.get('personally_attempted_operation') for x in episodes[-12:]],
            'candidate_meanings':['SUSTAIN','WITHHOLD','UNRESOLVED',
                                  'NO_DURABLE_ACQUISITION'],
            'recipient_not_required_to_love_own_work':True,
            'producer_not_assumed_owner':True,
            'inferences_about_past_causes':'UNRESOLVED',
            'scientific_rule':'NOT_ESTABLISHED',
            'grade':GRADE,
        })
    return proposals[:6]


def _revisable_material_basis(record):
    b=record.get('material_revision_basis',record.get('open_material_basis'))
    if not isinstance(b,dict):return None
    t=b.get('later_inspection') or {};clock=t.get('clock');site=b.get('location')
    return (site,clock) if isinstance(site,str) and type(clock) is int else None


def _revision_exercise(orientation):
    return {'SUSTAIN':'REPAIR','WITHHOLD':'INSPECT','UNRESOLVED':'INSPECT'}.get(orientation)


def freeze_open_material_exercise(actor,alternative,location,clock):
    """An exact selected material exercise can retain a standing particular investment.

    Availability at selection is not a report of why the actor chose it.
    """
    from .types import digest
    refs=alternative.get('source_investment_refs',[])
    directions=alternative.get('acquired_object_orientations',[]);operation=alternative.get('operation')
    if (len(directions)!=1 or operation!=_revision_exercise(directions[0]) or operation not in ('REPAIR','INSPECT')
            or alternative.get('project_id') is not None
            or alternative.get('grounds_status')!='PRESENT_MATERIAL_OBJECT_NOT_ASSUMED_MOTIVE' or len(refs)!=1):return None
    rows=[r for r in actor.get('material_investments',[]) if r.get('id')==refs[0]]
    if len(rows)!=1:return None
    r=rows[0];obj=alternative['world_request'].get('material_object_ref')
    scope=_revisable_material_basis(r)
    if (not scope or r.get('material_object_ref')!=obj or r.get('orientation')!=directions[0]
            or scope[0]!=location or scope[1]>clock or not material_investment_standing(actor,r)):return None
    b={'actor':actor['id'],'object_ref':obj,'location':location,'as_of_clock':clock,
       'option_ref':alternative['option_id'],'investment_ref':r['id'],'investment_digest':digest(r),
       **({'operation':operation} if operation!='REPAIR' else {}),
       'not_a_causal_self_explanation':True}
    return {'id':stable_id('selected_open_material_exercise',b),**b}


def open_material_revision_sources(owner,event_ref,experience_ref,*,investment_ref=None,_seen=frozenset()):
    """A later selected inspection can reconstitute one earlier investment.

    Earlier actual repair or inspection and later perception are distinct. A replacement
    does not overwrite the old meaning, nor extinguish other investments.
    """
    from .historical_new_direction import _view,_occurrence,_one
    from .types import digest
    a=_view(owner);aid=a['id'];records=owner.get('material_investments',[]) if isinstance(owner,dict) else owner.material_investments
    q=_one([r for r in a['object_encounters'] if r.get('actor')==aid and r.get('event_ref')==event_ref
            and r.get('experience_ref')==experience_ref and r.get('source_kind')=='performed_inspect'])
    if not q:return []
    obj=q['material_object_ref'];later=_occurrence(a,event_ref,experience_ref,'INSPECT',obj,q['perceived_cue_ref'])
    if not later:return []
    out=[]
    for p in a['evidence_paths']:
        b=p.get('selected_open_material_exercise_analytic_only')
        if (not isinstance(b,dict) or b.get('id')!=stable_id('selected_open_material_exercise',{k:v for k,v in b.items() if k!='id'})
                or b.get('actor')!=aid or b.get('object_ref')!=obj or b.get('location')!=later['location']
                or (investment_ref is not None and b.get('investment_ref')!=investment_ref)):continue
        r=_one([r for r in records if r.get('id')==b.get('investment_ref')])
        scope=_revisable_material_basis(r) if r else None;operation=b.get('operation','REPAIR')
        if (not scope or r['id'] in _seen or operation!=_revision_exercise(r.get('orientation'))
                or operation not in ('REPAIR','INSPECT') or r.get('material_object_ref')!=obj
                or scope[0]!=later['location'] or type(b.get('as_of_clock')) is not int
                or not scope[1]<=b['as_of_clock']<later['clock']-1
                or digest(r)!=b.get('investment_digest') or not material_investment_standing(owner,r,_seen=_seen)):continue
        seen=_one([q for q in a['object_encounters'] if q.get('actor')==aid and q.get('event_ref')==p.get('event')
                and q.get('experience_ref')==p.get('experience_ref') and q.get('material_object_ref')==obj
                and q.get('source_kind')=='performed_'+operation.lower()])
        if not seen:continue
        exercise=_occurrence(a,p['event'],p['experience_ref'],operation,obj,seen['perceived_cue_ref'])
        if (not exercise or exercise['option_ref']!=b.get('option_ref') or exercise['location']!=later['location']
                or exercise['clock']!=b['as_of_clock']+1
                or not scope[1]<exercise['clock']<later['clock']):continue
        x={'actor':aid,'material_object_ref':obj,'location':later['location'],'prior_investment_ref':r['id'],
           'prior_investment_digest':digest(r),'selected_exercise':copy(b),
           ('actual_repair' if operation=='REPAIR' else 'actual_inspection_exercise'):exercise,'later_inspection':later,
           'not_automatic_satisfaction_or_verified_causal_explanation':True,'grade':GRADE}
        out.append({'id':stable_id('open_material_revision_basis',x),**x})
    return out


def possible_open_material_revisions(actor,experience,event_ref):
    if experience.get('actor')!=actor['id'] or experience.get('status')!='PERFORMED':return []
    replaced={r['material_revision_basis']['prior_investment_ref'] for r in actor.get('material_investments',[])
              if 'material_revision_basis' in r and material_investment_standing(actor,r)}
    return [{'basis_ref':b['id'],'material_object_ref':b['material_object_ref'],'prior_investment_ref':b['prior_investment_ref'],
             'possible_orientations':sorted(ORIENTATIONS),'not_required_change_or_erasure':True}
            for b in open_material_revision_sources(actor,event_ref,experience['ref']) if b['prior_investment_ref'] not in replaced][-4:]


def qualify_open_material_revision(actor,experience,event_ref,candidate):
    from .historical_new_direction import _one
    if set(candidate)!={'kind','material_object_ref','orientation','personal_meaning','material_revision_basis_ref'}:
        raise ValueError('OPEN_MATERIAL_REVISION_FIELDS')
    offered=possible_open_material_revisions(actor,experience,event_ref)
    ref=candidate.get('material_revision_basis_ref');obj=candidate.get('material_object_ref');meaning=candidate.get('personal_meaning')
    if (not any(b['basis_ref']==ref and b['material_object_ref']==obj for b in offered)
            or not isinstance(meaning,str) or not meaning.strip() or len(meaning)>1000):raise ValueError('OPEN_MATERIAL_REVISION_UNQUALIFIED')
    b=_one([b for b in open_material_revision_sources(actor,event_ref,experience['ref']) if b['id']==ref])
    if not b:raise ValueError('OPEN_MATERIAL_REVISION_UNQUALIFIED')
    return b


def admit_material_investment(actor,experience,event_ref,candidate):
    if experience.get('actor')!=actor.get('id') or not event_ref:
        raise ValueError('OBJECT_INVESTMENT_FOREIGN_ACTOR')
    obj=candidate.get('material_object_ref')
    orientation=candidate.get('orientation')
    if type(obj) is not str or orientation not in ORIENTATIONS:
        raise ValueError('OBJECT_INVESTMENT_UNQUALIFIED')
    valid_cues=[x for x in experience.get('perceived_cues',[])
                if isinstance(x,dict) and
                x.get('material_object_ref')==obj and x.get('id')]
    if not valid_cues:
        raise ValueError('OBJECT_INVESTMENT_NOT_ACTOR_EXPERIENCED')
    prior=[x for x in actor.get('object_encounters',[])
           if x.get('material_object_ref')==obj and
           x.get('event_ref')==event_ref]
    if not prior:
        raise ValueError('OBJECT_INVESTMENT_NO_ACTUAL_PERSONAL_SOURCE')
    reciprocal=None;open_basis=None;revision=None
    if 'material_revision_basis_ref' in candidate:
        revision=qualify_open_material_revision(actor,experience,event_ref,candidate)
    elif 'open_material_basis_ref' in candidate:
        from .functional_correspondence import qualify_open_material_meaning
        open_basis=qualify_open_material_meaning(actor,experience,event_ref,candidate)
    elif 'reciprocal_material_basis_ref' in candidate or 'personal_meaning' in candidate:
        from .historical_productive_reciprocity import qualify_reciprocal_material_meaning
        reciprocal=qualify_reciprocal_material_meaning(actor,experience,event_ref,candidate)
    # Admit incompatible affects separately; no forced coherent 'true attitude'.
    record={
        'id':stable_id('material_investment',{'actor':actor['id'],
              'event':event_ref,'object':obj,'orientation':orientation,
              'source':prior[-1]['id']}),
        'actor':actor['id'],'material_object_ref':obj,
        'orientation':orientation,'origin_event':event_ref,
        'experience_ref':experience.get('ref'),
        'source_personal_encounter_refs':[x['id'] for x in prior],
        'self_understanding':'NOT_IMPUTED_BY_ANALYST',
        'actual_object_ownership':'WORLD_FACT_NOT_MODIFIED',
        'other_actor_investment':'UNKNOWN_AND_INDEPENDENT',
        'material_protection_right':'NOT_CONFERRED_BY_VALUE',
        'status':'ACTIVE','sourcefree_semantic_hypothesis':True,
        'grade':GRADE,
    }
    if reciprocal is not None:
        record.update(reciprocal_material_basis=reciprocal,personal_meaning=candidate['personal_meaning'],
                      personal_meaning_not_verified_explanation=True)
    if open_basis is not None:
        record.update(open_material_basis=open_basis,personal_meaning=candidate['personal_meaning'],
                      personal_meaning_not_verified_explanation=True)
    if revision is not None:
        record.update(material_revision_basis=revision,personal_meaning=candidate['personal_meaning'],
                      personal_meaning_not_verified_explanation=True)
    if any(x.get('id')==record['id'] for x in actor.get('material_investments',[])):
        raise ValueError('OBJECT_DUPLICATE_INVESTMENT')
    actor.setdefault('material_investments',[]).append(record)
    return {'kind':'INVEST_MATERIAL_OBJECT',
            'investment_ref':record['id'],
            'material_object_ref':obj,
            'not_a_public_description':True,'grade':GRADE}


def material_investment_standing(owner,record,*,_seen=frozenset()):
    """Requalify explicit open-material ancestry, retaining incumbent scope.

    Ordinary and reciprocal records have the existing independent branches;
    the new branch cannot recruit from only the current visible object.
    """
    get=lambda k,default=None:owner.get(k,default) if isinstance(owner,dict) else getattr(owner,k,default)
    aid=get('id',get('actor'));obj=record.get('material_object_ref')
    if record.get('id') in _seen or record.get('actor')!=aid:return False
    if 'material_revision_basis' in record:
        b=record['material_revision_basis'];meaning=record.get('personal_meaning')
        ev,ex=record.get('origin_event'),record.get('experience_ref')
        if (not isinstance(b,dict) or 'open_material_basis' in record or 'reciprocal_material_basis' in record
                or not isinstance(meaning,str) or not meaning.strip() or b.get('material_object_ref')!=obj
                or b.get('later_inspection',{}).get('event_ref')!=ev
                or b.get('later_inspection',{}).get('experience_ref')!=ex):return False
        refs=record.get('source_personal_encounter_refs',[])
        rows=[r for r in get('object_encounters',[]) if r.get('id') in refs]
        if (not refs or len(rows)!=len(refs) or len(set(refs))!=len(refs)
                or any(r.get('actor')!=aid or r.get('material_object_ref')!=obj
                       or r.get('event_ref')!=ev or r.get('experience_ref')!=ex for r in rows)
                or b['later_inspection']['encounter_ref'] not in refs):return False
        return b in open_material_revision_sources(owner,ev,ex,investment_ref=b.get('prior_investment_ref'),_seen=_seen|{record['id']})
    if 'open_material_basis' in record:
        from .functional_correspondence import open_material_meaning_standing
        b=record['open_material_basis'];meaning=record.get('personal_meaning')
        if ('reciprocal_material_basis' in record or not isinstance(b,dict) or not isinstance(meaning,str)
                or not meaning.strip() or b.get('material_object_ref')!=obj
                or b.get('later_inspection',{}).get('event_ref')!=record.get('origin_event')
                or b.get('later_inspection',{}).get('experience_ref')!=record.get('experience_ref')):return False
        refs=record.get('source_personal_encounter_refs',[])
        rows=[r for r in get('object_encounters',[]) if r.get('id') in refs]
        if (not refs or len(rows)!=len(refs) or len(set(refs))!=len(refs)
                or any(r.get('actor')!=aid or r.get('material_object_ref')!=obj
                       or r.get('event_ref')!=record.get('origin_event')
                       or r.get('experience_ref')!=record.get('experience_ref') for r in rows)
                or b['later_inspection']['encounter_ref'] not in refs):return False
        return open_material_meaning_standing(owner,b)
    if 'reciprocal_material_basis' in record or 'personal_meaning' in record:
        from .historical_productive_reciprocity import reciprocal_basis_standing
        b=record.get('reciprocal_material_basis');meaning=record.get('personal_meaning')
        return isinstance(b,dict) and isinstance(meaning,str) and bool(meaning.strip()) and b.get('material_object_ref')==obj and reciprocal_basis_standing(owner,b)
    return True


def recruit_material_investments(constitution,access):
    if constitution.actor!=access.actor:
        raise ValueError('OBJECT_INVESTMENT_COMPOSITION_FOREIGN_ACTOR')
    present={c.get('material_object_ref') for c in access.cues
             if isinstance(c,dict) and
             c.get('kind')=='material_object_present'}
    admitted=[x for x in getattr(constitution,'material_investments',[])
              if x.get('material_object_ref') in present
              and x.get('status')=='ACTIVE']
    admitted=[x for x in admitted if material_investment_standing(constitution,x)
              and ('reciprocal_material_basis' not in x or x['reciprocal_material_basis'].get('location')==access.location)
              and ('open_material_basis' not in x or x['open_material_basis'].get('location')==access.location)
              and ('material_revision_basis' not in x or x['material_revision_basis'].get('location')==access.location)]
    replaced={r['material_revision_basis']['prior_investment_ref'] for r in admitted if 'material_revision_basis' in r}
    admitted=[r for r in admitted if r['id'] not in replaced]
    groups={}
    for x in admitted:
        groups.setdefault(x['material_object_ref'],[]).append(x)
    currents=[]
    for obj,rows in sorted(groups.items()):
        directions={x['orientation'] for x in rows}
        currents.append({
            'kind':'MATERIAL_OBJECT_HISTORICAL_INVESTMENT_RECRUITED',
            'material_object_ref':obj,
            'admitted_investment_refs':[r['id'] for r in rows],
            'concurrent_orientations':sorted(directions),
            'unresolved_competition':(
                'SUSTAIN' in directions and 'WITHHOLD' in directions),
            'world_object_owner_and_condition_not_modified':True,
            'conscious_attitude_not_necessarily_available':True,
            'grade':GRADE})
    return {'currents':currents,
            'readset':[r['id'] for r in admitted],
            'grouped':groups,'grade':GRADE}


def invested_material_action_options(constitution,access):
    recruited=recruit_material_investments(constitution,access)
    out=[]
    if not eligible(constitution.body,'REPAIR')[0]:
        return {'proposals':[],'recruitment':recruited}
    for obj,rows in sorted(recruited['grouped'].items()):
        directions={r['orientation'] for r in rows}
        if 'SUSTAIN' not in directions:continue
        out.append({
            'action':'REPAIR','score':.19,
            'object_ref':obj,
            'basis':['historical_object_investment:'+r['id'] for r in rows],
            'competing_actor_orientations':sorted(directions),
            'unresolved_conflict':('WITHHOLD' in directions),
            'object_affect_not_world_right':True,
            'grade':GRADE})
    return {'proposals':out,'recruitment':recruited}


def annotate_material_alternatives(option,invested):
    """Retain opposing investments at the PARTICULAR object alternative."""
    for alt in option.get('practical_alternatives',[]):
        ref=alt.get('world_request',{}).get('material_object_ref')
        rows=invested['recruitment']['grouped'].get(ref,[])
        if not rows:continue
        alt['acquired_object_orientations']=sorted(
            set(x['orientation'] for x in rows))
        alt['source_investment_refs']=[x['id'] for x in rows]
        alt['opposed_object_orientation_unresolved']=(
            'SUSTAIN' in alt['acquired_object_orientations'] and
            'WITHHOLD' in alt['acquired_object_orientations'])
        alt['not_a_world_permission_or_actor_self_report']=True
        meanings=[{'investment_ref':r['id'],'personal_meaning':r['personal_meaning'],
                   'orientation':r['orientation'],'not_verified_causal_explanation':True}
                  for r in rows if 'reciprocal_material_basis' in r]
        if meanings:alt['acquired_reciprocal_material_meanings']=meanings
        open_meanings=[{'investment_ref':r['id'],'personal_meaning':r['personal_meaning'],
                        'orientation':r['orientation'],'not_verified_causal_explanation':True}
                       for r in rows if 'open_material_basis' in r]
        if open_meanings:alt['acquired_open_material_meanings']=open_meanings
        revised=[{'investment_ref':r['id'],'prior_investment_ref':r['material_revision_basis']['prior_investment_ref'],
                  'personal_meaning':r['personal_meaning'],'orientation':r['orientation'],'not_verified_causal_explanation':True}
                 for r in rows if 'material_revision_basis' in r]
        if revised:alt['acquired_revised_material_meanings']=revised
    return option


def choose_qualified_material_care(options):
    """One unopposed recruited object, not a universal care/ownership reflex."""
    if any(o.get('project_courses') for o in options):
        return None
    candidates=[a for o in options if o.get('action')=='REPAIR'
                for a in o.get('practical_alternatives',[])
                if a.get('acquired_object_orientations')==['SUSTAIN']
                and not a.get('opposed_object_orientation_unresolved')]
    if len({x['option_id'] for x in candidates})!=1:
        return None
    a=candidates[0]
    return {'action':'REPAIR','practical_option_id':a['option_id'],
            'project_id':None,
            'semantic_grade':'SOURCEFREE_ACQUIRED_OBJECT_MEANING_TRIAL',
            'no_conscious_reason_or_material_ownership_inferred':True}
