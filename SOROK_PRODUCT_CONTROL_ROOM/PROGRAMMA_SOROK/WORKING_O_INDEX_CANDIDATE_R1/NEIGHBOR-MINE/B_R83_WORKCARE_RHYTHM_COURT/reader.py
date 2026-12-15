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
