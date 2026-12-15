"""H13: personally exercised work and care may constitute a contradictory concern.

Bounded same-site work/care course. Reuse actual episode, participation, project
and care-contribution owners. No inference of hidden earnings, need, attachment,
priority or a compulsory resolution. Scope-specific historical recruitment
precedes focal nomination; nomination never constitutes reception.
"""
from .types import stable_id, copy, digest, GRADE
from .historical_symbolic_means import performed_episode

CHOSEN='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'


def _get(owner,k,default=None):
    return owner.get(k,default) if isinstance(owner,dict) else getattr(owner,k,default)


def _aid(owner):return _get(owner,'id',_get(owner,'actor'))


def _one(rows):return rows[0] if len(rows)==1 else None


def _source(owner,ep,operation,*,allow_unfinished_work=False):
    aid=_aid(owner);ev=ep.get('event_ref');ex=ep.get('experience_ref');ids=ep.get('selected_project_refs')
    if (ep.get('actor')!=aid or ep.get('actor_felt_attempt')!=operation or ep.get('selection_source')!=CHOSEN
            or ep.get('selected_possible_end_trial_ref') is not None or not isinstance(ids,list) or len(ids)!=1
            or type(ep.get('clock')) is not int or not isinstance(ep.get('location'),str)
            or ep.get('id')!=stable_id('personally_lived_genesis_episode',{'actor':aid,'event':ev,'experience':ex})):return None
    path=_one([p for p in _get(owner,'evidence_paths',[]) if p.get('event')==ev and p.get('experience_ref')==ex])
    if (not path or path.get('purpose_status')!='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
            or path.get('selected_project_refs')!=ids or not isinstance(path.get('practical_option_ref'),str)
            or ep.get('selected_practical_option_ref')!=path['practical_option_ref']):return None
    view={'id':aid,'evidence_paths':_get(owner,'evidence_paths',[]),'participation_history':_get(owner,'participation_history',[])}
    unfinished=(allow_unfinished_work and operation=='WORK'
                and ep.get('unfinished_own_activity') is True)
    status='BLOCKED' if unfinished else 'PERFORMED'
    if not unfinished and not performed_episode(view,ep):return None
    project=_one([p for p in _get(owner,'projects',[]) if p.get('id')==ids[0]])
    if not project or project.get('means')!=[operation]:return None
    target=ep.get('selected_addressed_party_ref')
    if target!=project.get('addressed_party_ref') or (operation=='WORK' and target is not None):return None
    action=_one([a for a in project.get('operational_history',[]) if a.get('event')==ev and a.get('project')==ids[0]
        and a.get('operation')==operation and a.get('performed_status')==status
        and a.get('selected_at_actor_attempt') is True and a.get('intent_attribution')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE'])
    if not action:return None
    signs=ep.get('personally_perceived_sign_sources',[])
    own=_one([s for s in signs if s.get('kind')=='performed_'+operation.lower() and s.get('source_actor')==aid])
    if not own or own.get('cue_ref') not in path.get('received_cue_refs',[]) or own['cue_ref'] not in ep.get('received_sign_refs',[]):return None
    part=_one([p for p in _get(owner,'participation_history',[]) if p.get('actor')==aid and p.get('event_ref')==ev
        and p.get('experience_ref')==ex and p.get('own_attempted_operation')==operation and p.get('own_status')==status])
    if not part:return None
    cost=_one([b for b in part.get('bodily_differences_objective_analytic_not_actor_beliefs',[]) if b.get('feature')=='rest'])
    if not unfinished and (not cost or not cost['prior']>cost['after']):return None
    row={'episode_ref':ep['id'],'event_ref':ev,'experience_ref':ex,'clock':ep['clock'],'location':ep['location'],
         'project_ref':ids[0],'operation':operation,'own_sign_ref':own['cue_ref'],'target':target,
         'episode_digest':digest(ep),'participation_digest':digest(part),'activity_digest':digest(action)}
    if unfinished:
        # A blocked attempt is not a performed power or fabricated bodily
        # expenditure. Join the incumbent personally sensed R19 history
        # before the independent H264 institutional reader can qualify it.
        f=_one([f for f in _get(owner,'labor_dependency_encounters',[])
                if f.get('actor')==aid and f.get('world_event_ref')==ev
                and f.get('experience_ref')==ex and f.get('clock')==ep['clock']
                and f.get('location')==ep['location'] and f.get('own_attempted_work')=='WORK'
                and f.get('received_unfinished_sign_ref')==own['cue_ref']])
        if (not f or f.get('id')!=stable_id('lived_unfinished_wage_activity',{
                    'actor':aid,'event':ev,'cue':own['cue_ref']})
                or f.get('reason_employer_or_body_or_structural')!='NOT_INFERRED'
                or path.get('own_action')!='WORK' or action.get('operation_course')!='INTERRUPTED_ATTEMPT'
                or action.get('objective_outcome_access')!='WORLD_AUDIT_NOT_ACTOR_KNOWLEDGE'
                or own['cue_ref'] not in part.get('received_cue_refs',[])):return None
        row.update(unfinished_work_ref=f['id'],unfinished_work_digest=digest(f),
                   work_outcome='OWN_ATTEMPT_UNFINISHED')
    if operation=='CARE':
        if not isinstance(target,str) or target==aid or part.get('own_selected_addressed_party_ref')!=target:return None
        presence=_one([s for s in signs if s.get('kind')=='coactor_present' and s.get('source_actor')==target])
        if not presence or presence.get('cue_ref') not in path.get('received_cue_refs',[]) or presence['cue_ref'] not in ep.get('received_sign_refs',[]):return None
        care=_one([c for c in _get(owner,'care_contribution_episodes',[]) if c.get('actor')==aid and c.get('event_ref')==ev
            and c.get('experience_ref')==ex and c.get('recipient_ref')==target and c.get('operation')=='CARE'
            and c.get('selection_source')==CHOSEN and c.get('location')==ep['location'] and c.get('clock')==ep['clock']
            and c.get('bodily_cost_rest_delta',0)>0 and c.get('id')==stable_id('costly_personally_offered_care',{
                'actor':aid,'target':target,'event':ev,'operation':'CARE'})])
        if not care:return None
        row.update(presence_ref=presence['cue_ref'],care_ref=care['id'],care_digest=digest(care))
    return row


def _basis(aid,work,care):
    if (not work or not care or work['clock']>=care['clock'] or work['location']!=care['location']
            or work['project_ref']==care['project_ref']):return None
    b={'actor':aid,'work':work,'care':care,'not_objective_tradeoff_or_subjective_motive':True,'grade':GRADE}
    return {'id':stable_id('historical_work_care_concern',b),**b}


def _possible(actor,experience,event_ref):
    if (experience.get('actor')!=actor['id'] or experience.get('own_action')!='CARE'
            or experience.get('status')!='PERFORMED' or experience.get('participated') is not True):return []
    eps=actor.get('lived_genesis_episodes',[])
    now=_one([e for e in eps if e.get('event_ref')==event_ref and e.get('experience_ref')==experience['ref']])
    care=_source(actor,now,'CARE') if now else None
    if not care:return []
    if not {care['own_sign_ref'],care['presence_ref']}<={c['id'] for c in experience.get('perceived_cues',[])}:return []
    # One exact most recent qualified earlier work occurrence, not frequency,
    # compressed labor hours, wage accounts, or an invented conflict event.
    for e in reversed(eps):
        if e.get('actor_felt_attempt')!='WORK' or e.get('clock',-1)>=care['clock'] or e.get('location')!=care['location']:continue
        b=_basis(actor['id'],_source(actor,e,'WORK'),care)
        if b:
            if any((f.get('historical_formation') or {}).get('work_care_basis',{}).get('id')==b['id'] for f in actor['forms'].values()):return []
            return [b]
    return []


RELIEF='DRAW_WAGE_RELIEF'


def _personal_relief_source(owner,ep,work,care):
    """An actual, separately selected alternative operation, not pool access."""
    aid=_aid(owner);ev=ep.get('event_ref');ex=ep.get('experience_ref')
    if (ep.get('actor')!=aid or ep.get('actor_felt_attempt')!=RELIEF
            or ep.get('selection_source')!=CHOSEN or ep.get('selected_project_refs')!=[]
            or ep.get('selected_addressed_party_ref') is not None
            or ep.get('selected_possible_end_trial_ref') is not None
            or ep.get('location')!=work['location'] or type(ep.get('clock')) is not int
            or not work['clock']<ep['clock']<care['clock']
            or ep.get('id')!=stable_id('personally_lived_genesis_episode',{'actor':aid,'event':ev,'experience':ex})):return None
    path=_one([p for p in _get(owner,'evidence_paths',[]) if p.get('event')==ev and p.get('experience_ref')==ex])
    if (not path or path.get('own_action')!=RELIEF or path.get('selected_project_refs')!=[]
            or path.get('purpose_status')!='ACTOR_POLICY_NO_ATTESTED_PROJECT_PURPOSE'
            or not isinstance(path.get('practical_option_ref'),str)
            or path['practical_option_ref']!=ep.get('selected_practical_option_ref')):return None
    parts=_get(owner,'participation_history',[])
    if not performed_episode({'id':aid,'evidence_paths':_get(owner,'evidence_paths',[]),'participation_history':parts},ep):return None
    part=_one([p for p in parts if p.get('actor')==aid and p.get('event_ref')==ev
              and p.get('experience_ref')==ex and p.get('own_attempted_operation')==RELIEF])
    sign=_one([s for s in ep.get('personally_perceived_sign_sources',[])
               if s.get('kind')=='performed_draw_wage_relief' and s.get('source_actor')==aid])
    if (not sign or not part or sign.get('cue_ref') not in part.get('received_cue_refs',[])
            or sign['cue_ref'] not in ep.get('received_sign_refs',[])
            or sign['cue_ref'] not in path.get('received_cue_refs',[])
            or 'real_wage_relief_transferred' not in ep.get('received_sign_tags',[])):return None
    return {'episode_ref':ep['id'],'event_ref':ev,'experience_ref':ex,'clock':ep['clock'],
            'location':ep['location'],'own_sign_ref':sign['cue_ref'],'operation':RELIEF,
            'unfinished_work_ref':work['unfinished_work_ref'],
            'episode_digest':digest(ep),'path_digest':digest(path),'participation_digest':digest(part)}


def _repeated_work_care_basis(owner,event_ref,experience_ref,*,with_relief=False):
    """Three actual non-overlapping work/care courses, not elapsed time.

    Retain the incumbent H13 actor-local episode, project, cost, performed
    participation and particular care-recipient qualifications for each
    occurrence. One independently qualified institutional denial after
    completed work may become part of the course rather than erasing it.
    Other activities may intervene, but an unqualified or differently
    bound WORK/CARE breaks this particular recurrent course.
    No extrapolation from frequency, employment labels or a shared address.
    """
    eps=_get(owner,'lived_genesis_episodes',[])
    matches=[n for n,e in enumerate(eps) if e.get('event_ref')==event_ref
             and e.get('experience_ref')==experience_ref and e.get('actor')==_aid(owner)]
    if len(matches)!=1:return None
    end=matches[0];care=_source(owner,eps[end],'CARE')
    if not care:return None
    # Sample the retained actual history at the acquisition cut, not today's
    # latest roster. Three pairs suffice for a provisional opportunity only.
    relevant=[]
    for ep in reversed(eps[max(0,end-63):end+1]):
        if ep.get('actor_felt_attempt') not in ('WORK','CARE'):continue
        relevant.append(ep)
        if len(relevant)==6:break
    if len(relevant)!=6:return None
    relevant.reverse()
    if [e.get('actor_felt_attempt') for e in relevant]!=['WORK','CARE']*3:return None
    rows=[]
    for n in range(0,6,2):
        pair=_basis(_aid(owner),_source(owner,relevant[n],'WORK',allow_unfinished_work=n>0),
                    _source(owner,relevant[n+1],'CARE'))
        if not pair:return None
        p,q=pair['work'],pair['care']
        if (q['target']!=care['target'] or q['project_ref']!=care['project_ref']
                or q['location']!=care['location']
                or (rows and (p['project_ref']!=rows[0]['work']['project_ref']
                              or p['clock']<=rows[-1]['care']['clock']))):return None
        rows.append(pair)
    # Keep this first changed-condition contrast bounded: two completed
    # work occurrences and at most one personally unfinished later one.
    # The latter never licenses WORK by itself.
    if sum('unfinished_work_ref' in p['work'] for p in rows)>1:return None
    ids=[v[k]['episode_ref'] for v in rows for k in ('work','care')]
    events=[v[k]['event_ref'] for v in rows for k in ('work','care')]
    if len(set(ids))!=6 or len(set(events))!=6 or rows[-1]['care']!=care:return None
    fields={k:copy(v) for k,v in rows[-1].items() if k!='id'}
    fields['recurrent_work_care_courses']=rows
    fields['prior_episode_refs']=ids[:-1]
    fields['not_inferred_wages_attachment_or_cumulative_bodily_cost']=True
    if with_relief:
        interrupted=_one([p for p in rows if 'unfinished_work_ref' in p['work']])
        if not interrupted:return None
        work,care_row=interrupted['work'],interrupted['care']
        # Do not silently cherry-pick a successful draw among repeated
        # intervening attempts. This first route is one actual local draw.
        attempts=[e for e in eps[max(0,end-63):end+1]
                  if e.get('actor_felt_attempt')==RELIEF
                  and type(e.get('clock')) is int and work['clock']<e['clock']<care_row['clock']]
        ep=_one(attempts)
        relief=_personal_relief_source(owner,ep,work,care_row) if ep else None
        if not relief or relief['episode_ref'] in ids or relief['event_ref'] in events:return None
        fields['relief_source']=relief
        ordered=[v[k] for v in rows for k in ('work','care')]+[relief]
        fields['prior_episode_refs']=[q['episode_ref'] for q in sorted(ordered,key=lambda q:q['clock'])
                                      if q['episode_ref']!=rows[-1]['care']['episode_ref']]
    return {'id':stable_id('recurrent_historical_work_care_concern',fields),**fields}


def _recurrent_possible(actor,experience,event_ref):
    if (experience.get('actor')!=actor['id'] or experience.get('own_action')!='CARE'
            or experience.get('status')!='PERFORMED' or experience.get('participated') is not True):return []
    b=_repeated_work_care_basis(actor,event_ref,experience['ref'])
    if not b:return []
    c=b['care']
    if not {c['own_sign_ref'],c['presence_ref']}<={q['id'] for q in experience.get('perceived_cues',[])}:return []
    # Preserve the ordinary interrupted concern; a richer source is an
    # independent optional interpretation, not an inevitable replacement.
    richer=_repeated_work_care_basis(actor,event_ref,experience['ref'],with_relief=True)
    used={(f.get('historical_formation') or {}).get('work_care_basis',{}).get('id')
          for f in actor.get('forms',{}).values()}
    return [q for q in (b,richer) if q and q['id'] not in used]


def _world_relief_source(world,aid,basis,settlements):
    """Retain independently settled transfer, not inferred permanent support.

    The actual draw owner validates the pool and current exclusion at
    settlement. Historical requalification joins its exact public event,
    transfer and the earlier H264 suspension. It does not earmark fungible
    money to a particular donor or assert consent, knowledge or wage loss.
    """
    from .labor_dependency import RELIEF_UNIT, qualified_work_obstruction, qualified_elected_relief_transfer
    src=basis['relief_source']
    pair=_one([p for p in basis['recurrent_work_care_courses']
               if p['work'].get('unfinished_work_ref')==src['unfinished_work_ref']])
    if not pair:return None
    work=pair['work'];site=src['location'];clock=src['clock']
    obs=qualified_work_obstruction(world,aid,site,work['clock'],work['own_sign_ref'])
    if not obs or not any(s['start_clock']<=clock-1<=s['through_clock']
                          for s in obs['opening']['active_suspensions']):return None
    regime=world['work_regimes'][site]
    if regime['id']!=obs['opening']['regime_ref']:return None
    event=_one([e for e in world['public_history'] if e.get('actor')==aid
               and e.get('action')==RELIEF and e.get('clock')==clock])
    cue=_one([q for q in world['cues'] if q.get('id')==src['own_sign_ref']])
    if (not event or not cue or event.get('status')!='PERFORMED'
            or event.get('outcome')!='REAL_WAGE_RELIEF_TRANSFERRED'
            or event.get('primary_occurrence_cue_ref')!=src['own_sign_ref']
            or (cue.get('source_actor'),cue.get('location'),cue.get('clock'),cue.get('kind'),cue.get('description'))!=
               (aid,site,clock,'performed_draw_wage_relief','REAL_WAGE_RELIEF_TRANSFERRED')):return None
    pool=regime['relief_pool_ref']
    claims=[q for q in world['material_claims'] if q.get('kind')=='TEMPORARY_WORKER_RELIEF_DRAW'
            and q.get('recipient')==aid and q.get('clock')==clock]
    claim=_one(claims)
    ref=stable_id('sourcefree_labor_account_transfer',{'payer':pool,'receiver':aid,'clock':clock,
                    'amount':RELIEF_UNIT,'kind':'TEMPORARY_WORKER_RELIEF_DRAW'})
    if (not claim or claim.get('payer')!=pool or claim.get('source_ref')!=regime['id']
            or claim.get('amount')!=RELIEF_UNIT or claim.get('actor_selection_source')!=CHOSEN
            or event.get('institutional_policy_ref')!=ref
            or not any(r.get('obstruction_ref')==obs['id'] for r in settlements)
            or not qualified_elected_relief_transfer(world,aid,site,clock,src['own_sign_ref'])):return None
    return {'transfer_ref':ref,'relief_event_ref':src['event_ref'],'obstruction_ref':obs['id'],
            'event_digest':digest(event),'cue_digest':digest(cue),'transfer_digest':digest(claim),
            'not_guaranteed_future_relief_or_earmarked_donor':True}


def _world_recurrent_work_care_receipt(world,actor,basis):
    """Exact objective work settlements and actual care occurrences.

    Use the existing world claims/occurrences, not an imputed wage
    understanding or the current employer's funds. Paid, partly paid and
    entirely unpaid externally controlled work are distinct valid cases.
    Never expose these analyst-side receipts to the semantic constructor.
    """
    from math import isfinite
    try:
        aid=_aid(actor)
        if basis.get('actor')!=aid:return None
        pairs=basis['recurrent_work_care_courses']
        if len(pairs)!=3:return None
        rows=[];seen=set()
        for p in pairs:
            work,care=p['work'],p['care'];occ={}
            unfinished='unfinished_work_ref' in work
            for k,src in (('WORK',work),('CARE',care)):
                status='BLOCKED' if k=='WORK' and unfinished else 'PERFORMED'
                q=_one([q for q in world['public_history'] if q.get('primary_occurrence_cue_ref')==src['own_sign_ref']])
                if (not q or (q.get('actor'),q.get('action'),q.get('status'),q.get('clock'),q.get('target'))!=
                        (aid,k,status,src['clock'],src['target'])):return None
                occ[k]=q
            if unfinished:
                from .labor_dependency import qualified_work_obstruction
                obstruction=qualified_work_obstruction(world,aid,work['location'],work['clock'],work['own_sign_ref'])
                if not obstruction or occ['WORK'].get('material_claim_ref') is not None:return None
                if obstruction['public_event_digest']!=digest(occ['WORK']):return None
                rows.append({'work_event_ref':work['event_ref'],'care_event_ref':care['event_ref'],
                             'work_occurrence_digest':digest(occ['WORK']),'care_occurrence_digest':digest(occ['CARE']),
                             'obstruction_ref':obstruction['id'],'obstruction_digest':digest(obstruction),
                             'settlement_kind':'INSTITUTIONALLY_BLOCKED'})
                continue
            idx=occ['WORK'].get('material_claim_ref')
            claims=world['material_claims']
            if type(idx) is not int or not 1<=idx<=len(claims) or idx in seen:return None
            seen.add(idx);claim=claims[idx-1]
            if (claim.get('worker'),claim.get('site'),claim.get('clock'))!=(aid,work['location'],work['clock']-1):return None
            if sum((q.get('worker'),q.get('clock'))==(aid,claim['clock']) for q in claims)!=1:return None
            paid,due,unpaid=[claim[k] for k in ('wage','wage_due','wage_unpaid')]
            if (not isinstance(claim.get('controller'),str) or claim['controller']==aid
                    or claim.get('worker_control_of_output') is not False
                    or not all(type(x) in (int,float) and isfinite(x) and x>=0 for x in (paid,due,unpaid))
                    or due<=0 or paid>due or round(paid+unpaid,5)!=due):return None
            rows.append({'work_event_ref':work['event_ref'],'care_event_ref':care['event_ref'],
                         'work_occurrence_digest':digest(occ['WORK']),'care_occurrence_digest':digest(occ['CARE']),
                         'material_claim_ref':idx,'material_claim_digest':digest(claim),
                         'settlement_kind':'PAID' if unpaid==0 else 'UNPAID' if paid==0 else 'PARTIAL_PAYMENT'})
        b={'actor':aid,'source_ref':basis['id'],'settlements':rows,
           'not_actor_accessible_account_or_current_work_permission':True}
        if 'relief_source' in basis:
            relief=_world_relief_source(world,aid,basis,rows)
            if relief is None:return None
            b['relief_transfer']=relief
        return {'id':stable_id('recurrent_work_care_world_receipt',b),**b}
    except (KeyError,TypeError,ValueError,ArithmeticError):return None


def project_recurrent_work_care_semantic_packet(value):
    """Exclude objective work/care settlements from the model-side view.

    A native form may carry its full world receipt for exact standing, but
    the semantic constructor only receives the local history and opaque
    source identity. Apply this to nested copies as well (recruited forms,
    earlier source links, and development read models). No actor, world,
    receipt, offer identity or admission input is changed.
    """
    if isinstance(value,dict):
        # The receipt can also be copied as a standalone audit object.
        if value.get('not_actor_accessible_account_or_current_work_permission') is True:
            return {'id':value.get('id'),'source_ref':value.get('source_ref'),
                    'objective_work_care_receipt_not_semantic_evidence':True}
        is_recurrent_basis='recurrent_work_care_courses' in value
        return {k:project_recurrent_work_care_semantic_packet(v) for k,v in value.items()
                if not (is_recurrent_basis and k=='objective_settlements')}
    if isinstance(value,list):
        return [project_recurrent_work_care_semantic_packet(v) for v in value]
    return value


def issue_world_recurrent_work_care(world,actor,experience,event_ref):
    out=[]
    for b in _recurrent_possible(actor,experience,event_ref):
        receipt=_world_recurrent_work_care_receipt(world,actor,b)
        if receipt:out.append({**b,'objective_settlements':receipt})
    return out


def qualified_recurrent_work_care_refs(world,actor):
    out=set()
    for f in actor.get('forms',{}).values():
        b=(f.get('historical_formation') or {}).get('work_care_basis') or {}
        if 'recurrent_work_care_courses' not in b:continue
        if (work_care_standing(actor,b) and _world_recurrent_work_care_receipt(world,actor,b)==b.get('objective_settlements')):
            out.add(b['id'])
    return sorted(out)


def possible_recurrent_work_care_concerns(actor,experience,event_ref,*,world=None):
    """Personal handles only; no objective body deltas or institution books."""
    out=[]
    bases=issue_world_recurrent_work_care(world,actor,experience,event_ref) if world is not None else []
    for b in bases:
        w,c=b['work'],b['care']
        out.append({'id':b['id'],'location':c['location'],'recipient_ref':c['target'],
                    'project_refs':[w['project_ref'],c['project_ref']],
                    'care_sign_ref':c['own_sign_ref'],'recipient_presence_ref':c['presence_ref'],
                    'prior_episode_refs':copy(b['prior_episode_refs']),
                    'courses':[{'work_episode_ref':p['work']['episode_ref'],
                                'care_episode_ref':p['care']['episode_ref'],
                                'work_clock':p['work']['clock'],'care_clock':p['care']['clock'],
                                **({'work_outcome':'OWN_ATTEMPT_UNFINISHED',
                                    'unfinished_work_sign_ref':p['work']['own_sign_ref']}
                                   if 'unfinished_work_ref' in p['work'] else {})}
                               for p in b['recurrent_work_care_courses']],
                    **({'received_alternative':{k:b['relief_source'][k] for k in
                        ('episode_ref','clock','own_sign_ref','operation')},
                        'qualified_operations':['WORK','CARE',RELIEF]}
                       if 'relief_source' in b else {}),
                    'not_compulsory_conflict_or_resolution':True})
    return out


def possible_work_care_concerns(actor,experience,event_ref):
    # Only personal source handles, never body deltas or institution accounts.
    return [{'id':b['id'],'work_episode_ref':b['work']['episode_ref'],'care_sign_ref':b['care']['own_sign_ref'],
        'recipient_presence_ref':b['care']['presence_ref'],'recipient_ref':b['care']['target'],
        'location':b['care']['location'],'project_refs':[b['work']['project_ref'],b['care']['project_ref']],
        'not_compulsory_conflict_or_resolution':True} for b in _possible(actor,experience,event_ref)]


def qualify_work_care(actor,experience,event_ref,candidate,form,formation,*,issued_recurrent_work_care=()):
    b=_one([b for b in _possible(actor,experience,event_ref)+_recurrent_possible(actor,experience,event_ref)
            if b['id']==candidate.get('work_care_basis_ref')])
    if not b:raise ValueError('WORK_CARE_UNQUALIFIED_SOURCE')
    w,c=b['work'],b['care'];effects={t.get('action') for t in form.get('tendencies',[])}
    means={'WORK','CARE'}|({RELIEF} if 'relief_source' in b else set())
    if (form.get('kind') not in ('TENSION','RELATIONAL_INVESTMENT') or set(form.get('enables',[]))!=means
            or form.get('scope')!={'locations':[c['location']],'counterpart':c['target']}
            or form.get('cues')!=[c['target']] or not effects<=means or not effects
            or ('relief_source' in b and RELIEF not in effects)
            or set(formation['activity_refs'])!={w['project_ref'],c['project_ref']}
            or w['episode_ref'] not in {r['ref'] for r in formation['prior_episodes']}
            or not {c['own_sign_ref'],c['presence_ref']}<={r['ref'] for r in formation['received_signs']}
            or candidate.get('new_undertaking') is not None or candidate.get('source_links') or formation.get('source_form_refs')):
        raise ValueError('WORK_CARE_UNQUALIFIED_SCOPE_OR_MEANS')
    if 'recurrent_work_care_courses' in b:
        issued=_one([q for q in issued_recurrent_work_care if isinstance(q,dict)
                     and {k:v for k,v in q.items() if k!='objective_settlements'}==b
                     and _world_receipt_shape(q.get('objective_settlements'),b)])
        if not issued:raise ValueError('UNISSUED_WORLD_BACKED_RECURRENT_WORK_CARE')
        if (candidate.get('kind')!='ADD_FORM'
                or set(candidate)!={'kind','form','formation_basis','activity_refs','work_care_basis_ref'}
                or [q['ref'] for q in formation['prior_episodes']]!=b['prior_episode_refs']
                or formation.get('retained_prior_episode_dependency') is not True
                or formation.get('retained_current_receipt_dependency') is not True):
            raise ValueError('RECURRENT_WORK_CARE_REQUIRES_ALL_ACTUAL_COURSES')
        b=issued
    return copy(b)


def _world_receipt_shape(receipt,basis):
    if (not isinstance(receipt,dict) or receipt.get('actor')!=basis.get('actor')
            or receipt.get('source_ref')!=basis.get('id')
            or receipt.get('not_actor_accessible_account_or_current_work_permission') is not True
            or receipt.get('id')!=stable_id('recurrent_work_care_world_receipt',{k:v for k,v in receipt.items() if k!='id'})):return False
    rows=receipt.get('settlements')
    if not isinstance(rows,list) or len(rows)!=3:return False
    common={'work_event_ref','care_event_ref','work_occurrence_digest','care_occurrence_digest','settlement_kind'}
    for row,p in zip(rows,basis['recurrent_work_care_courses']):
        if (not isinstance(row,dict) or row.get('work_event_ref')!=p['work']['event_ref']
                or row.get('care_event_ref')!=p['care']['event_ref']
                or any(not isinstance(row.get(k),str) or not row[k] for k in
                       ('work_occurrence_digest','care_occurrence_digest'))):return False
        if 'unfinished_work_ref' in p['work']:
            if (set(row)!=common|{'obstruction_ref','obstruction_digest'}
                    or row['settlement_kind']!='INSTITUTIONALLY_BLOCKED'
                    or any(not isinstance(row.get(k),str) or not row[k] for k in
                           ('obstruction_ref','obstruction_digest'))):return False
        elif (set(row)!=common|{'material_claim_ref','material_claim_digest'}
                or type(row['material_claim_ref']) is not int or row['material_claim_ref']<=0
                or row['settlement_kind'] not in ('PAID','UNPAID','PARTIAL_PAYMENT')
                or not isinstance(row['material_claim_digest'],str) or not row['material_claim_digest']):return False
    if 'relief_source' in basis:
        r=receipt.get('relief_transfer')
        if (not isinstance(r,dict) or r.get('relief_event_ref')!=basis['relief_source']['event_ref']
                or r.get('obstruction_ref') not in {q.get('obstruction_ref') for q in rows}
                or r.get('not_guaranteed_future_relief_or_earmarked_donor') is not True
                or any(not isinstance(r.get(k),str) or not r[k] for k in
                       ('transfer_ref','event_digest','cue_digest','transfer_digest'))):return False
    elif 'relief_transfer' in receipt:return False
    return True


def work_care_formation_standing(owner,form,formation):
    """Retain the particular acquired meaning's actual recurrent roots."""
    b=formation.get('work_care_basis')
    if not work_care_standing(owner,b):return False
    if 'recurrent_work_care_courses' not in b:return True
    w,c=b['work'],b['care']
    means={'WORK','CARE'}|({RELIEF} if 'relief_source' in b else set())
    return (formation.get('event')==c['event_ref'] and formation.get('experience_ref')==c['experience_ref']
            and [q.get('ref') for q in formation.get('prior_episodes',[])]==b['prior_episode_refs']
            and formation.get('retained_prior_episode_dependency') is True
            and formation.get('retained_current_receipt_dependency') is True
            and set(formation.get('activity_refs',[]))=={w['project_ref'],c['project_ref']}
            and set(formation.get('qualified_operations',[]))==means
            and not formation.get('source_form_refs')
            and {c['own_sign_ref'],c['presence_ref']}<={q.get('ref') for q in formation.get('received_signs',[])}
            and form.get('kind') in ('TENSION','RELATIONAL_INVESTMENT')
            and set(form.get('enables',[]))==means
            and bool(form.get('tendencies'))
            and {q.get('action') for q in form['tendencies']}<=means
            and ('relief_source' not in b or RELIEF in {q.get('action') for q in form['tendencies']})
            and form.get('scope')=={'locations':[c['location']],'counterpart':c['target']}
            and form.get('cues')==[c['target']])


def work_care_standing(owner,basis):
    if not isinstance(basis,dict) or basis.get('actor')!=_aid(owner):return False
    if 'recurrent_work_care_courses' in basis:
        c=basis.get('care') or {}
        local={k:v for k,v in basis.items() if k!='objective_settlements'}
        world_refs=_get(owner,'qualified_recurrent_work_care_refs')
        return (_repeated_work_care_basis(owner,c.get('event_ref'),c.get('experience_ref'),
                                         with_relief='relief_source' in basis)==local
                and _world_receipt_shape(basis.get('objective_settlements'),local)
                and (world_refs is None or basis['id'] in world_refs))
    rows=[]
    for key,op in (('work','WORK'),('care','CARE')):
        r=basis.get(key) or {}
        ep=_one([e for e in _get(owner,'lived_genesis_episodes',[]) if e.get('id')==r.get('episode_ref')])
        fresh=_source(owner,ep,op) if ep else None
        if not fresh or fresh!=r:return False
        rows.append(fresh)
    return _basis(_aid(owner),*rows)==basis


def work_care_available(owner,access,basis):
    if basis is None:return True
    if (access.actor!=_aid(owner) or basis.get('care',{}).get('location')!=access.location
            or not work_care_standing(owner,basis)):return False
    c=basis['care'];w=basis['work']
    # Keep this provisional operation-level conflict particular: no pressure
    # projected onto unrelated simultaneously active work or care courses.
    projects=[p for p in _get(owner,'projects',[]) if p.get('status','active')=='active']
    if ({p['id'] for p in projects if 'WORK' in p.get('means',[])}!={w['project_ref']}
            or {p['id'] for p in projects if 'CARE' in p.get('means',[])}!={c['project_ref']}):return False
    return any(q.get('kind')=='coactor_present' and q.get('source_actor')==c['target'] for q in access.cues)


def work_care_link_available(owner,access,link):
    form=_get(owner,'forms',{}).get(link.get('source'),{});basis=(form.get('historical_formation') or {}).get('work_care_basis')
    pinned=(link.get('evidence') or {}).get('work_care_basis')
    if basis is None and pinned is None:return True
    return bool(basis and basis==pinned and work_care_available(owner,access,basis)
        and link.get('target') in (basis['work']['project_ref'],basis['care']['project_ref'])
        and link.get('origin')==[basis['care']['event_ref']] and link.get('contexts')==[basis['care']['location']])


def work_care_attention(owner,access,active_forms):
    """Presemantic nomination of a particular present recipient, not notice."""
    rows=[]
    for fid,f in sorted(active_forms.items()):
        b=(f.get('historical_formation') or {}).get('work_care_basis')
        if not b or not work_care_available(owner,access,b):continue
        cue=_one([q for q in access.cues if q.get('kind')=='coactor_present' and q.get('source_actor')==b['care']['target']])
        if cue:rows.append({'form_ref':fid,'basis_ref':b['id'],'cue_ref':cue['id'],'not_actual_attention_or_shared_motive':True})
    return rows
