"""An actual acquired vocal pursuit can become material of a livelihood concern.

This is not remuneration for singing. The later WORK must be a distinct,
independently selected and personally received act. Its material settlement
remains the world owner's business. No occupation, skill or motive is inferred.
"""
from .types import stable_id, digest, copy, GRADE
from .historical_work_care import _source, _get, _aid, _one


def _view(owner):
    return owner if isinstance(owner,dict) else {**vars(owner),'id':owner.actor}


def _work_receipt(owner,event,experience):
    from .historical_formation import _receiving_exercise
    ep=_receiving_exercise(owner,event,experience)
    if (not ep or ep.get('actor_felt_attempt')!='WORK' or type(ep.get('selected_project_refs')) is not list or len(ep['selected_project_refs'])>1
            or ep.get('selected_addressed_party_ref') is not None or type(ep.get('clock')) is not int):return None
    aid=_aid(owner)
    path=_one([p for p in _get(owner,'evidence_paths',[]) if p.get('event')==event and p.get('experience_ref')==experience
              and p.get('practical_option_ref')==ep.get('selected_practical_option_ref') and p.get('own_action')=='WORK'])
    part=_one([p for p in _get(owner,'participation_history',[]) if p.get('actor')==aid and p.get('event_ref')==event
              and p.get('experience_ref')==experience and p.get('own_attempted_operation')=='WORK' and p.get('own_status')=='PERFORMED'])
    sign=_one([s for s in ep.get('personally_perceived_sign_sources',[]) if s.get('kind')=='performed_work'
               and s.get('source_actor')==aid and s.get('cue_ref') in ep.get('received_sign_refs',[])])
    if not path or not part or not sign or sign['cue_ref'] not in path.get('received_cue_refs',[]) or sign['cue_ref'] not in part.get('received_cue_refs',[]):return None
    selected=_source(owner,ep,'WORK') if ep['selected_project_refs'] else None
    if ep['selected_project_refs'] and selected is None:return None
    return {**({'selected_work_course':selected} if selected else {}),'episode_ref':ep['id'],'event_ref':event,'experience_ref':experience,'clock':ep['clock'],'location':ep['location'],
            'sign_ref':sign['cue_ref'],'episode_digest':digest(ep),'path_digest':digest(path),'participation_digest':digest(part)}


def _vocal_receipt(owner,ep):
    from .activity import ordinary_vocal_project_site
    a=_view(owner);row=_source(a,ep,'SING')
    if not row or row['target'] is not None:return None
    p=_one([p for p in a.get('projects',[]) if p.get('id')==row['project_ref']])
    if not p or not p.get('ordinary_vocal_genesis_basis') or not ordinary_vocal_project_site(a,p,row['location'],row['clock']-1):return None
    # Retain the specific genesis, not the present mutable project lifecycle.
    return {**row,'genesis_digest':digest(p['ordinary_vocal_genesis_basis']),
            'takeup_digest':digest(p['takeup_evidence'])}


def vocal_livelihood_sources(owner,event,experience,prior_ref=None):
    work=_work_receipt(owner,event,experience)
    if not work:return []
    out=[];seen=set()
    eps=sorted([e for e in _get(owner,'lived_genesis_episodes',[]) if e.get('actor_felt_attempt')=='SING'
                and type(e.get('clock')) is int and e['clock']<work['clock']
                and (prior_ref is None or e.get('id')==prior_ref)],key=lambda e:(e['clock'],e['id']),reverse=True)
    for ep in eps:
        row=_vocal_receipt(owner,ep)
        if not row or row['project_ref'] in seen:continue
        seen.add(row['project_ref'])
        b={'actor':_aid(owner),'vocal':row,'work':work,'not_paid_singing_or_automatic_motive':True,'grade':GRADE}
        out.append({'id':stable_id('vocal_livelihood_source',b),**b})
        if len(out)==8:break
    return out


def possible_vocal_livelihood_sources(actor,experience,event):
    sel=experience.get('own_practical_selection') or {}
    if (experience.get('actor')!=actor['id'] or experience.get('own_action')!='WORK' or experience.get('status')!='PERFORMED'
            or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
            or sel.get('possible_end_trial')):return []
    return [b for b in vocal_livelihood_sources(actor,event,experience['ref'])
            if b['work']['sign_ref'] in {c['id'] for c in experience.get('perceived_cues',[])}]


def vocal_livelihood_standing(owner,formation):
    b=formation.get('vocal_livelihood_basis');ref=formation.get('vocal_livelihood_source_ref')
    mode=formation.get('vocal_livelihood_recruitment_mode')
    if b is None and ref is None:return mode is None
    if mode not in (None,'SITUATED_SIGN','INHABITED_LOCAL_CONTEXT'):return False
    if not isinstance(b,dict) or ref!=b.get('id'):return False
    refs=_get(owner,'qualified_vocal_livelihood_source_refs')
    if refs is not None and ref not in refs:return False
    vocal=b.get('vocal',{});work=b.get('work',{})
    return (vocal.get('episode_ref') in {p['ref'] for p in formation.get('prior_episodes',[])}
            and work.get('sign_ref') in {s['ref'] for s in formation.get('received_signs',[])}
            and b in vocal_livelihood_sources(owner,formation.get('event'),formation.get('experience_ref'),vocal.get('episode_ref')))


def world_vocal_livelihood_standing(world,actor,basis):
    """Independently qualify settled practice, occurrence and paid work.

    No wage amount is inserted into the actor's psychological source packet.
    Historic settlement does not grant present permission to work.
    """
    from math import isfinite
    from .mediated_efficacy import settled_aggregate_practice_witness
    try:
        if basis['actor']!=actor['id']:return False
        vocal,work=basis['vocal'],basis['work']
        project=_one([p for p in actor['projects'] if p['id']==vocal['project_ref']])
        if not project:return False
        refs=project['ordinary_vocal_genesis_basis']['ordinary_basis_refs']
        if not refs or not all(settled_aggregate_practice_witness(world,actor,r) for r in set(refs)):return False
        def occurrence(source,action,sign):
            r=_one([r for r in world['public_history'] if r.get('primary_occurrence_cue_ref')==sign])
            if not r or (r['actor'],r['action'],r['status'],r['clock'])!=(actor['id'],action,'PERFORMED',source['clock']):return None
            return r
        if not occurrence(vocal,'SING',vocal['own_sign_ref']):return False
        r=occurrence(work,'WORK',work['sign_ref'])
        if not r:return False
        idx=r.get('material_claim_ref');claims=world['material_claims']
        if type(idx) is not int or not 1<=idx<=len(claims):return False
        c=claims[idx-1]
        if (c['worker'],c['site'],c['clock'])!=(actor['id'],work['location'],work['clock']-1):return False
        if sum(1 for q in claims if (q.get('worker'),q.get('clock'))==(actor['id'],c['clock']))!=1:return False
        amounts=[c[k] for k in ('wage','wage_due','wage_unpaid')]
        return (isinstance(c['controller'],str) and c['controller']!=actor['id']
                and c['worker_control_of_output'] is False
                and all(type(x) in (int,float) and isfinite(x) and x>=0 for x in amounts)
                and 0<amounts[0]<=amounts[1] and round(amounts[0]+amounts[2],5)==amounts[1])
    except (KeyError,TypeError,ValueError,ArithmeticError):return False


def qualified_vocal_livelihood_source_refs(world,actor):
    refs=set()
    for f in actor.get('forms',{}).values():
        h=f.get('historical_formation') or {}
        for key,qualify in (('vocal_livelihood_basis',world_vocal_livelihood_standing),('vocal_reproduction_basis',world_vocal_reproduction_standing)):
            b=h.get(key)
            if isinstance(b,dict) and qualify(world,actor,b):refs.add(b['id'])
    return sorted(refs)


def require_vocal_livelihood_ancestry(world,actor,candidates):
    """No raw-local descendant may launder unavailable objective ancestry."""
    from .historical_formation import historical_form_standing
    refs=qualified_vocal_livelihood_source_refs(world,actor)
    projected={**actor,'qualified_vocal_livelihood_source_refs':refs}
    for q in candidates:
        if q.get('kind') not in ('ADD_FORM','DIFFERENTIATE'):continue
        b=q.get('formation_basis')
        if not isinstance(b,dict) or not isinstance(b.get('source_form_refs'),list):continue
        for ref in b['source_form_refs']:
            if not isinstance(ref,str):continue
            f=actor.get('forms',{}).get(ref)
            if f and historical_form_standing(actor,f) and not historical_form_standing(projected,f):
                raise ValueError('VOCAL_LIVELIHOOD_DESCENDANT_UNQUALIFIED_WORLD_SOURCE')


def inhabited_vocal_livelihood_context(form,access):
    """An optional locally acquired soliciting context, not compulsory work."""
    f=form.get('historical_formation') or {}
    b=f.get('vocal_livelihood_basis')
    return bool(b and f.get('vocal_livelihood_recruitment_mode')=='INHABITED_LOCAL_CONTEXT'
                and b['work']['location']==access.location)


def _own_material_episode(owner,ep,operation):
    """Actual personally selected and received material act, no new world fact."""
    from .historical_formation import _receiving_exercise
    aid=_aid(owner);ev,ex=ep.get('event_ref'),ep.get('experience_ref')
    if ep.get('actor_felt_attempt')!=operation or ep!=_receiving_exercise(owner,ev,ex):return None
    path=_one([p for p in _get(owner,'evidence_paths',[]) if p.get('event')==ev and p.get('experience_ref')==ex
               and p.get('own_action')==operation and p.get('practical_option_ref')==ep.get('selected_practical_option_ref')])
    part=_one([p for p in _get(owner,'participation_history',[]) if p.get('actor')==aid and p.get('event_ref')==ev
               and p.get('experience_ref')==ex and p.get('own_attempted_operation')==operation and p.get('own_status')=='PERFORMED'])
    sign=_one([s for s in ep.get('personally_perceived_sign_sources',[]) if s.get('kind')=='performed_'+operation.lower() and s.get('source_actor')==aid])
    if not path or not part or not sign or type(ep.get('clock')) is not int:return None
    ref=sign['cue_ref']
    if ref not in path.get('received_cue_refs',[]) or ref not in part.get('received_cue_refs',[]) or ref not in ep.get('received_sign_refs',[]):return None
    result={'episode_ref':ep['id'],'event_ref':ev,'experience_ref':ex,'clock':ep['clock'],'location':ep['location'],
            'sign_ref':ref,'episode_digest':digest(ep),'path_digest':digest(path),'participation_digest':digest(part)}
    if operation=='BUY_FOOD':
        q=path.get('own_provisioning_receipt_analytic_only') or {}
        if (q.get('actor'),q.get('operation'),q.get('clock'),q.get('site'),q.get('cue_ref'))!=(aid,operation,ep['clock'],ep['location'],ref) or not isinstance(q.get('material_claim_ref'),str):return None
        result['purchase_claim_ref']=q['material_claim_ref']
    if operation=='EAT':
        b=_one([v for v in part.get('bodily_differences_objective_analytic_not_actor_beliefs',[]) if v.get('feature')=='nutrition'])
        if not b or not b['after']>b['prior']:return None
        result['actual_nutrition_increase']=True
    return result


def vocal_reproduction_sources(owner,event,experience):
    """A later own singing course may take up actual material reproduction.

    The originating cultural project and the livelihood formation remain
    distinct. No token tracing, obligation, or assertion that nourishment
    caused the musical act follows from this historically possible source.
    """
    from .historical_formation import _receiving_exercise
    ep=_receiving_exercise(owner,event,experience)
    if not ep or ep.get('actor_felt_attempt')!='SING':return []
    vocal=_vocal_receipt(owner,ep)
    if not vocal:return []
    prior=[e for e in _get(owner,'lived_genesis_episodes',[]) if type(e.get('clock')) is int and e['clock']<vocal['clock']]
    out=[]
    for fid,f in _get(owner,'forms',{}).items():
        formation=f.get('historical_formation') or {};original=formation.get('vocal_livelihood_basis')
        if not original or original['vocal']['project_ref']!=vocal['project_ref'] or not vocal_livelihood_standing(owner,formation):continue
        p=_one([p for p in _get(owner,'projects',[]) if (p.get('historical_undertaking_basis') or {}).get('form_ref')==fid
                and (p.get('historical_undertaking_basis') or {}).get('vocal_livelihood_basis')==original])
        if not p:continue
        local=original['work']['location'];start=original['work']['clock']
        works=[r for e in prior if e.get('actor_felt_attempt')=='WORK' and e.get('selected_project_refs')==[p['id']]
               and e.get('location')==local and e['clock']>start and (r:=_work_receipt(owner,e['event_ref'],e['experience_ref']))]
        buys=[r for e in prior if e.get('location')==local and e['clock']>start and (r:=_own_material_episode(owner,e,'BUY_FOOD'))]
        meals=[r for e in prior if e.get('location')==local and e['clock']>start and (r:=_own_material_episode(owner,e,'EAT'))]
        # Latest completed ordered sequence; linear in retained occurrences.
        ordered=sorted([(q['clock'],q['episode_ref'],kind,q) for kind,rows in (('work',works),('buy',buys),('meal',meals)) for q in rows])
        last_work=pair=triple=None
        for _,_,kind,q in ordered:
            if kind=='work':last_work=q
            elif kind=='buy' and last_work and last_work['clock']<q['clock']:pair=(last_work,q)
            elif kind=='meal' and pair and pair[1]['clock']<q['clock']:triple=(*pair,q)
        if not triple:continue
        w,b,m=triple
        row={'actor':_aid(owner),'livelihood_form_ref':fid,'livelihood_source_ref':original['id'],'work':w,'purchase':b,'meal':m,'vocal':vocal,
             'not_token_earmarking_or_causal_claim_about_music':True,'grade':GRADE}
        out.append({'id':stable_id('vocal_material_reproduction_source',row),**row})
        if len(out)==8:break
    return out


def possible_vocal_reproduction_sources(actor,experience,event):
    if (experience.get('actor')!=actor['id'] or experience.get('own_action')!='SING' or experience.get('status')!='PERFORMED'
            or (experience.get('own_practical_selection') or {}).get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'):return []
    return [b for b in vocal_reproduction_sources(actor,event,experience['ref'])
            if b['vocal']['own_sign_ref'] in {c['id'] for c in experience.get('perceived_cues',[])}]


def world_vocal_reproduction_standing(world,actor,b):
    """Reuse existing actual wage, transfer, and bodily-event owners."""
    try:
        if b['actor']!=actor['id']:return False
        original=actor['forms'][b['livelihood_form_ref']]['historical_formation']['vocal_livelihood_basis']
        if original['id']!=b['livelihood_source_ref'] or not world_vocal_livelihood_standing(world,actor,original):return False
        if not world_vocal_livelihood_standing(world,actor,{'actor':actor['id'],'vocal':b['vocal'],'work':b['work']}):return False
        p,m=b['purchase'],b['meal']
        def event(q,op):
            return _one([r for r in world['public_history'] if r.get('primary_occurrence_cue_ref')==q['sign_ref']
                         and (r.get('actor'),r.get('action'),r.get('clock'),r.get('status'))==(actor['id'],op,q['clock'],'PERFORMED')])
        if not event(p,'BUY_FOOD'):return False
        meal=event(m,'EAT')
        if not meal or meal.get('outcome')!='ATE_OWNED_FOOD':return False
        claim=_one([c for c in world['material_claims'] if c.get('kind')=='FOOD_PURCHASE' and c.get('buyer')==actor['id']
                    and c.get('clock')==p['clock']-1 and c.get('site')==p['location']])
        if not claim or stable_id('material_claim_witness',claim)!=p['purchase_claim_ref']:return False
        from math import isfinite
        return (claim.get('seller')!=actor['id'] and claim.get('goods_transferred')==1
                and type(claim.get('price_paid')) in (int,float) and isfinite(claim['price_paid']) and claim['price_paid']>0)
    except (KeyError,TypeError,ValueError,ArithmeticError):return False


def vocal_reproduction_standing(owner,formation):
    b=formation.get('vocal_reproduction_basis');ref=formation.get('vocal_reproduction_source_ref')
    if b is None and ref is None:return True
    if not isinstance(b,dict) or ref!=b.get('id'):return False
    refs=_get(owner,'qualified_vocal_livelihood_source_refs')
    if refs is not None and ref not in refs:return False
    return (formation.get('source_form_refs')==[b['livelihood_form_ref']]
            and {b[k]['episode_ref'] for k in ('work','purchase','meal')}<={p['ref'] for p in formation.get('prior_episodes',[])}
            and b['vocal']['own_sign_ref'] in {s['ref'] for s in formation.get('received_signs',[])}
            and b in vocal_reproduction_sources(owner,formation.get('event'),formation.get('experience_ref')))
