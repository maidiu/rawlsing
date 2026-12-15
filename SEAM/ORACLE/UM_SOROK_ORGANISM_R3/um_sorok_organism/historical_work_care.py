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


def _source(owner,ep,operation):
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
    if not performed_episode(view,ep):return None
    project=_one([p for p in _get(owner,'projects',[]) if p.get('id')==ids[0]])
    if not project or project.get('means')!=[operation]:return None
    target=ep.get('selected_addressed_party_ref')
    if target!=project.get('addressed_party_ref') or (operation=='WORK' and target is not None):return None
    action=_one([a for a in project.get('operational_history',[]) if a.get('event')==ev and a.get('project')==ids[0]
        and a.get('operation')==operation and a.get('performed_status')=='PERFORMED'
        and a.get('selected_at_actor_attempt') is True and a.get('intent_attribution')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE'])
    if not action:return None
    signs=ep.get('personally_perceived_sign_sources',[])
    own=_one([s for s in signs if s.get('kind')=='performed_'+operation.lower() and s.get('source_actor')==aid])
    if not own or own.get('cue_ref') not in path.get('received_cue_refs',[]) or own['cue_ref'] not in ep.get('received_sign_refs',[]):return None
    part=_one([p for p in _get(owner,'participation_history',[]) if p.get('actor')==aid and p.get('event_ref')==ev
        and p.get('experience_ref')==ex and p.get('own_attempted_operation')==operation and p.get('own_status')=='PERFORMED'])
    if not part:return None
    cost=_one([b for b in part.get('bodily_differences_objective_analytic_not_actor_beliefs',[]) if b.get('feature')=='rest'])
    if not cost or not cost['prior']>cost['after']:return None
    row={'episode_ref':ep['id'],'event_ref':ev,'experience_ref':ex,'clock':ep['clock'],'location':ep['location'],
         'project_ref':ids[0],'operation':operation,'own_sign_ref':own['cue_ref'],'target':target,
         'episode_digest':digest(ep),'participation_digest':digest(part),'activity_digest':digest(action)}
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


def _repeated_work_care_basis(owner,event_ref,experience_ref):
    """Three actual non-overlapping work/care courses, not elapsed time.

    Retain the incumbent H13 actor-local episode, project, cost, performed
    participation and particular care-recipient qualifications for each
    occurrence. Other activities may intervene, but an unqualified or
    differently bound WORK/CARE breaks this particular recurrent course.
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
        pair=_basis(_aid(owner),_source(owner,relevant[n],'WORK'),_source(owner,relevant[n+1],'CARE'))
        if not pair:return None
        p,q=pair['work'],pair['care']
        if (q['target']!=care['target'] or q['project_ref']!=care['project_ref']
                or q['location']!=care['location']
                or (rows and (p['project_ref']!=rows[0]['work']['project_ref']
                              or p['clock']<=rows[-1]['care']['clock']))):return None
        rows.append(pair)
    ids=[v[k]['episode_ref'] for v in rows for k in ('work','care')]
    events=[v[k]['event_ref'] for v in rows for k in ('work','care')]
    if len(set(ids))!=6 or len(set(events))!=6 or rows[-1]['care']!=care:return None
    fields={k:copy(v) for k,v in rows[-1].items() if k!='id'}
    fields['recurrent_work_care_courses']=rows
    fields['prior_episode_refs']=ids[:-1]
    fields['not_inferred_wages_attachment_or_cumulative_bodily_cost']=True
    return {'id':stable_id('recurrent_historical_work_care_concern',fields),**fields}


def _recurrent_possible(actor,experience,event_ref):
    if (experience.get('actor')!=actor['id'] or experience.get('own_action')!='CARE'
            or experience.get('status')!='PERFORMED' or experience.get('participated') is not True):return []
    b=_repeated_work_care_basis(actor,event_ref,experience['ref'])
    if not b:return []
    c=b['care']
    if not {c['own_sign_ref'],c['presence_ref']}<={q['id'] for q in experience.get('perceived_cues',[])}:return []
    if any((f.get('historical_formation') or {}).get('work_care_basis',{}).get('id')==b['id']
           for f in actor.get('forms',{}).values()):return []
    return [b]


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
            for k,src in (('WORK',work),('CARE',care)):
                q=_one([q for q in world['public_history'] if q.get('primary_occurrence_cue_ref')==src['own_sign_ref']])
                if (not q or (q.get('actor'),q.get('action'),q.get('status'),q.get('clock'),q.get('target'))!=
                        (aid,k,'PERFORMED',src['clock'],src['target'])):return None
                occ[k]=q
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
        return {'id':stable_id('recurrent_work_care_world_receipt',b),**b}
    except (KeyError,TypeError,ValueError,ArithmeticError):return None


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
                                'work_clock':p['work']['clock'],'care_clock':p['care']['clock']}
                               for p in b['recurrent_work_care_courses']],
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
    if (form.get('kind') not in ('TENSION','RELATIONAL_INVESTMENT') or set(form.get('enables',[]))!={'WORK','CARE'}
            or form.get('scope')!={'locations':[c['location']],'counterpart':c['target']}
            or form.get('cues')!=[c['target']] or not effects<={'WORK','CARE'} or not effects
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
    return all(isinstance(row,dict) and row.get('work_event_ref')==p['work']['event_ref']
               and row.get('care_event_ref')==p['care']['event_ref']
               and type(row.get('material_claim_ref')) is int and row['material_claim_ref']>0
               and row.get('settlement_kind') in ('PAID','UNPAID','PARTIAL_PAYMENT')
               and all(isinstance(row.get(k),str) and row[k] for k in
                       ('work_occurrence_digest','care_occurrence_digest','material_claim_digest'))
               for row,p in zip(rows,basis['recurrent_work_care_courses']))


def work_care_formation_standing(owner,form,formation):
    """Retain the particular acquired meaning's actual recurrent roots."""
    b=formation.get('work_care_basis')
    if not work_care_standing(owner,b):return False
    if 'recurrent_work_care_courses' not in b:return True
    w,c=b['work'],b['care']
    return (formation.get('event')==c['event_ref'] and formation.get('experience_ref')==c['experience_ref']
            and [q.get('ref') for q in formation.get('prior_episodes',[])]==b['prior_episode_refs']
            and formation.get('retained_prior_episode_dependency') is True
            and formation.get('retained_current_receipt_dependency') is True
            and set(formation.get('activity_refs',[]))=={w['project_ref'],c['project_ref']}
            and set(formation.get('qualified_operations',[]))=={'WORK','CARE'}
            and not formation.get('source_form_refs')
            and {c['own_sign_ref'],c['presence_ref']}<={q.get('ref') for q in formation.get('received_signs',[])}
            and form.get('kind') in ('TENSION','RELATIONAL_INVESTMENT')
            and set(form.get('enables',[]))=={'WORK','CARE'}
            and bool(form.get('tendencies'))
            and {q.get('action') for q in form['tendencies']}<={'WORK','CARE'}
            and form.get('scope')=={'locations':[c['location']],'counterpart':c['target']}
            and form.get('cues')==[c['target']])


def work_care_standing(owner,basis):
    if not isinstance(basis,dict) or basis.get('actor')!=_aid(owner):return False
    if 'recurrent_work_care_courses' in basis:
        c=basis.get('care') or {}
        local={k:v for k,v in basis.items() if k!='objective_settlements'}
        world_refs=_get(owner,'qualified_recurrent_work_care_refs')
        return (_repeated_work_care_basis(owner,c.get('event_ref'),c.get('experience_ref'))==local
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
