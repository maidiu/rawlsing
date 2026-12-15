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
    if target!=project.get('addressed_party_ref') or (operation in ('WORK','SING') and target is not None):return None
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
    if operation=='SING':
        from .expectation_afterlife import _singing_path,received_contribution_amounts
        ctx=path.get('singing_course_context')
        if not isinstance(ctx,dict) or ctx.get('kind')!='REMUNERATED_SINGING' or not _singing_path(owner,path,ids[0],ctx):return None
        received=received_contribution_amounts(owner,path)
        if not received:return None
        row.update(singing_course_context=copy(ctx),received_payment_amounts=received)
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
    if (not work or not care or work['clock']==care['clock'] or work['location']!=care['location']
            or work['project_ref']==care['project_ref']):return None
    reverse=work['clock']>care['clock']
    # Reverse entrance initially limited to the trained remunerated course.
    # Preserve the entire old WORK/CARE source and identity shape.
    if reverse and work['operation']!='SING':return None
    b={'actor':aid,'work':work,'care':care,'not_objective_tradeoff_or_subjective_motive':True,'grade':GRADE,
       **({'sequence':'CARE_THEN_REMUNERATED_SINGING'} if reverse else {})}
    return {'id':stable_id('historical_work_care_concern',b),**b}


def _possible(actor,experience,event_ref):
    op=experience.get('own_action')
    if (experience.get('actor')!=actor['id'] or op not in ('CARE','SING')
            or experience.get('status')!='PERFORMED' or experience.get('participated') is not True):return []
    eps=actor.get('lived_genesis_episodes',[])
    now=_one([e for e in eps if e.get('event_ref')==event_ref and e.get('experience_ref')==experience['ref']])
    if op=='SING':
        work=_source(actor,now,'SING') if now else None
        if not work:return []
        signs={q['id'] for q in experience.get('perceived_cues',[])}
        if work['own_sign_ref'] not in signs:return []
        for e in reversed(eps):
            if e.get('actor_felt_attempt')!='CARE' or e.get('clock',-1)>=work['clock'] or e.get('location')!=work['location']:continue
            care=_source(actor,e,'CARE')
            b=_basis(actor['id'],work,care)
            if not b:continue
            present=_one([q for q in experience.get('perceived_cues',[]) if q.get('kind')=='coactor_present' and q.get('source_actor')==care['target']])
            if not present:continue
            if any((f.get('historical_formation') or {}).get('work_care_basis',{}).get('id')==b['id'] for f in actor['forms'].values()):return []
            return [b]
        return []
    care=_source(actor,now,'CARE') if now else None
    if not care:return []
    if not {care['own_sign_ref'],care['presence_ref']}<={c['id'] for c in experience.get('perceived_cues',[])}:return []
    # One exact most recent qualified earlier work occurrence, not frequency,
    # compressed labor hours, wage accounts, or an invented conflict event.
    for e in reversed(eps):
        op=e.get('actor_felt_attempt')
        if op not in ('WORK','SING') or e.get('clock',-1)>=care['clock'] or e.get('location')!=care['location']:continue
        b=_basis(actor['id'],_source(actor,e,op),care)
        if b:
            if any((f.get('historical_formation') or {}).get('work_care_basis',{}).get('id')==b['id'] for f in actor['forms'].values()):return []
            return [b]
    return []


def possible_work_care_concerns(actor,experience,event_ref):
    # Only personal source handles, never body deltas or institution accounts.
    return [{'id':b['id'],'work_episode_ref':b['work']['episode_ref'],'care_sign_ref':b['care']['own_sign_ref'],
        'recipient_presence_ref':b['care']['presence_ref'],'recipient_ref':b['care']['target'],
        'location':b['care']['location'],'project_refs':[b['work']['project_ref'],b['care']['project_ref']],
        **({'remunerated_singing_course':copy(b['work']['singing_course_context'])} if b['work']['operation']=='SING' else {}),
        **({'sequence':b['sequence'],'prior_care_episode_ref':b['care']['episode_ref'],
             'current_work_sign_ref':b['work']['own_sign_ref'],
             'current_recipient_presence_ref':next(q['id'] for q in experience['perceived_cues'] if q.get('kind')=='coactor_present' and q.get('source_actor')==b['care']['target'])} if b.get('sequence') else {}),
        'not_compulsory_conflict_or_resolution':True} for b in _possible(actor,experience,event_ref)]


def qualify_work_care(actor,experience,event_ref,candidate,form,formation):
    b=_one([b for b in _possible(actor,experience,event_ref) if b['id']==candidate.get('work_care_basis_ref')])
    if not b:raise ValueError('WORK_CARE_UNQUALIFIED_SOURCE')
    w,c=b['work'],b['care'];effects={t.get('action') for t in form.get('tendencies',[])}
    means={w['operation'],'CARE'}
    if b.get('sequence'):
        prior=c['episode_ref']
        present=_one([q for q in experience.get('perceived_cues',[]) if q.get('kind')=='coactor_present' and q.get('source_actor')==c['target']])
        if not present:raise ValueError('WORK_CARE_UNQUALIFIED_CURRENT_RECIPIENT')
        required={w['own_sign_ref'],present['id']}
    else:prior=w['episode_ref'];required={c['own_sign_ref'],c['presence_ref']}
    if (form.get('kind') not in ('TENSION','RELATIONAL_INVESTMENT') or set(form.get('enables',[]))!=means
            or form.get('scope')!={'locations':[c['location']],'counterpart':c['target']}
            or form.get('cues')!=[c['target']] or not effects<=means or not effects
            or set(formation['activity_refs'])!={w['project_ref'],c['project_ref']}
            or prior not in {r['ref'] for r in formation['prior_episodes']}
            or not required<={r['ref'] for r in formation['received_signs']}
            or candidate.get('new_undertaking') is not None or candidate.get('source_links') or formation.get('source_form_refs')):
        raise ValueError('WORK_CARE_UNQUALIFIED_SCOPE_OR_MEANS')
    return copy(b)


def work_care_standing(owner,basis):
    if not isinstance(basis,dict) or basis.get('actor')!=_aid(owner):return False
    rows=[]
    work_op=(basis.get('work') or {}).get('operation')
    if work_op not in ('WORK','SING'):return False
    for key,op in (('work',work_op),('care','CARE')):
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
    if w['operation']=='SING':
        # These currents now bind exact alternatives, not an operation.
        # Additional projects do not erase an acquired particular concern.
        if not any(p['id']==w['project_ref'] and p.get('means')==['SING'] for p in projects):return False
        if not any(p['id']==c['project_ref'] and p.get('means')==['CARE'] and p.get('addressed_party_ref')==c['target'] for p in projects):return False
    elif ({p['id'] for p in projects if w['operation'] in p.get('means',[])}!={w['project_ref']}
            or {p['id'] for p in projects if 'CARE' in p.get('means',[])}!={c['project_ref']}):return False
    return any(q.get('kind')=='coactor_present' and q.get('source_actor')==c['target'] for q in access.cues)


def work_care_link_available(owner,access,link):
    form=_get(owner,'forms',{}).get(link.get('source'),{});basis=(form.get('historical_formation') or {}).get('work_care_basis')
    pinned=(link.get('evidence') or {}).get('work_care_basis')
    if basis is None and pinned is None:return True
    return bool(basis and basis==pinned and work_care_available(owner,access,basis)
        and link.get('target') in (basis['work']['project_ref'],basis['care']['project_ref'])
        and link.get('origin')==[basis['work' if basis.get('sequence') else 'care']['event_ref']] and link.get('contexts')==[basis['care']['location']])


def work_care_attention(owner,access,active_forms):
    """Presemantic nomination of a particular present recipient, not notice."""
    rows=[]
    for fid,f in sorted(active_forms.items()):
        b=(f.get('historical_formation') or {}).get('work_care_basis')
        if not b or not work_care_available(owner,access,b):continue
        cue=_one([q for q in access.cues if q.get('kind')=='coactor_present' and q.get('source_actor')==b['care']['target']])
        if cue:rows.append({'form_ref':fid,'basis_ref':b['id'],'cue_ref':cue['id'],'not_actual_attention_or_shared_motive':True})
    return rows

def remunerated_care_current_scope(form,action):
    b=(form.get('historical_formation') or {}).get('work_care_basis') or {}
    w=b.get('work') or {};c=b.get('care') or {}
    if w.get('operation')!='SING':return None
    if action=='SING':return {'project_ref':w['project_ref'],'singing_course_context':copy(w['singing_course_context'])}
    if action=='CARE':return {'project_ref':c['project_ref'],'recipient_ref':c['target']}
    return None


def particular_remunerated_care_currents(situated,operation,project_ref,recipient_ref=None,singing_context=None):
    """One already-recruited scope owner for micro and aggregate elections."""
    rows=[]
    for q in situated.get('currents',[]):
        if q.get('kind')!='ACQUIRED_REMUNERATED_CARE_CURRENT':continue
        sc=q['course_scope']
        if q['action']!=operation or sc['project_ref']!=project_ref:continue
        if operation=='SING' and singing_context!=sc.get('singing_course_context'):continue
        if operation=='CARE' and recipient_ref!=sc.get('recipient_ref'):continue
        rows.append(copy(q))
    return rows


def apply_remunerated_care_currents(situated,options):
    """Do not globally withhold singing or care on the strength of a
    concern of one actual remunerated course and one particular child."""
    currents=[q for q in situated.get('currents',[]) if q.get('kind')=='ACQUIRED_REMUNERATED_CARE_CURRENT']
    if not currents:return
    for o in options:
        retained=[];suspended_projects=set()
        for alt in o.get('practical_alternatives',[]):
            rows=particular_remunerated_care_currents(situated,alt.get('operation'),alt.get('project_id'),
                alt.get('world_request',{}).get('addressed_party_ref'),alt.get('singing_course_context'))
            # The already qualified, separately constituted valuation of
            # this exact paid course also bears on its availability. Never
            # turn a generic project affect or unpaid valuation into a vote.
            affect=[]
            if rows and alt.get('singing_course_context'):
                for q in alt.get('course_affective_organizations',[]):
                    if q.get('basis',{}).get('singing_course_context')!=alt['singing_course_context'] or q.get('project_ref')!=alt.get('project_id'):continue
                    orientation=q.get('course_orientation')
                    if orientation not in ('APPROACH','WITHHOLD'):continue
                    affect.append({'affect_ref':q['id'],'orientation':orientation,'affect_digest':digest(q),
                        'reconstitution_ref':q.get('course_reconstitution_ref')})
            pol={q['polarity'] for q in rows}|{q['orientation'] for q in affect}
            if pol=={'WITHHOLD'}:
                if alt.get('project_id') is not None:suspended_projects.add(alt['project_id'])
                situated.setdefault('particular_remunerated_care_suspended',[]).append({'option_id':alt['option_id'],'currents':rows,'qualified_course_affects':affect,'still_bodily_possible':True})
                continue
            if rows:
                alt.setdefault('course_historical_currents',[]).extend(rows)
                if affect:alt['particular_remunerated_care_affect_sources']=affect
                if pol=={'APPROACH','WITHHOLD'}:
                    alt['particular_remunerated_care_status']='UNRESOLVED_CONTRADICTION'
            retained.append(alt)
        o['practical_alternatives']=retained
        # Keep unqualified project-ID dispatch from recreating a named
        # course whose last exact alternative was suspended. A surviving
        # unpaid alternative still conserves the singing project itself.
        missing=suspended_projects-{a.get('project_id') for a in retained}
        if missing:
            o['project_courses']=[p for p in o.get('project_courses',[]) if p['project_id'] not in missing]
            o['basis']=[b for b in o.get('basis',[]) if not (isinstance(b,str) and b.startswith('project:') and b[8:] in missing)]
