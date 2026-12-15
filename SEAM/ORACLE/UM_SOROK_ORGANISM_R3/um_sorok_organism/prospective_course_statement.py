"""Optional institutional reporting of one's own settled aggregate courses.

The archive is not an experience. Only an actual qualified inspection opens
an actor-local report, and the report does not assert daily events, a motive,
other people's assent, or a causal explanation for an unmet course.
"""
from .types import copy, stable_id
from .prospective_course_selection import settle_policy_elections

MATERIAL_PROJECTION='OWN_FINITE_DELIVERY_R1'
ORDINARY_MATERIAL_PROJECTION='OWN_FINITE_DELIVERY_R2'
PARTICULAR_CARE_PROJECTION='OWN_FINITE_DELIVERY_R3'


def notice_ref(site):
    return stable_id('posted_own_course_statement',{'site':site})


def _desk(world,site):
    ref=world['sites'].get(site,{}).get('prospective_course_statement_notice_ref')
    if ref is not None and ref!=notice_ref(site):
        raise ValueError('COURSE_STATEMENT_INVALID_DESK')
    return ref


def retain_settled_courses(world,period,receipts,settlements):
    """Existing period transaction calls this after the independent settlement.

    Opt-in institution records exact own-course results; no new public event
    or sensory cue is manufactured here.
    """
    if not any(_desk(world,s) for s in world['sites']):return
    if settlements!=settle_policy_elections(world,period,receipts):
        raise ValueError('COURSE_STATEMENT_SETTLEMENT_DIVERGENCE')
    records=world.setdefault('prospective_policy_period_records',[])
    if any(r['period_ref']==period['id'] for r in records):
        raise ValueError('COURSE_STATEMENT_DUPLICATE_PERIOD')
    row={'period_ref':period['id'],'elections':copy(receipts),'settlements':copy(settlements),
         'material_projection_policy':PARTICULAR_CARE_PROJECTION}
    row['id']=stable_id('prospective_policy_period_record',row);records.append(row)


def own_course_rows(world,actor,site,clock):
    """Reconstruct at the original cutoff, excluding other actors and reasons."""
    out=[];seen=set();last=-1
    for r in world.get('prospective_policy_period_records',[]):
        ps=[p for p in world['historical_periods'] if p['id']==r['period_ref']]
        if (len(ps)!=1 or r['period_ref'] in seen or r['id']!=stable_id('prospective_policy_period_record',{k:v for k,v in r.items() if k!='id'})):
            raise ValueError('COURSE_STATEMENT_RECORD_DIVERGENCE')
        if r.get('material_projection_policy') not in (None,MATERIAL_PROJECTION,ORDINARY_MATERIAL_PROJECTION,PARTICULAR_CARE_PROJECTION):raise ValueError('COURSE_STATEMENT_PROJECTION_POLICY')
        p=ps[0];seen.add(p['id'])
        if p['start']<last or p['end']>world['clock']:raise ValueError('COURSE_STATEMENT_PERIOD_ORDER')
        last=p['end']
        if p['end']>clock:continue
        actual=settle_policy_elections(world,p,r['elections'])
        if actual!=r['settlements']:raise ValueError('COURSE_STATEMENT_SETTLEMENT_DIVERGENCE')
        own=[e for e in r['elections'] if e['actor']==actor]
        if not own:continue
        e,=own;settled,=[s for s in actual if s['actor']==actor]
        options={x['option']['option_id']:x['option'] for x in e['issued_options']}
        for s in settled['outcomes']:
            q=options[s['option_id']]
            if q['location']!=site or s['status']=='NOT_ELECTED':continue
            item={'period_ref':p['id'],'start_clock':p['start'],'end_clock':p['end'],
                  'source_ref':q['source_ref'],'operation':q['operation'],'status':s['status'],
                  'elected_course_ref':s['option_id']}
            if s['status']=='ELECTED_AND_ALLOCATED':
                item['allocated_modeled_hours']=s['effective_modeled_hours']
                if 'supported_practice_hours' in s:item['supported_practice_hours']=s['supported_practice_hours']
                if r.get('material_projection_policy') in (MATERIAL_PROJECTION,ORDINARY_MATERIAL_PROJECTION,PARTICULAR_CARE_PROJECTION):
                    delivery=own_material_delivery(world,p,actor,s,q,ordinary=r['material_projection_policy']!=MATERIAL_PROJECTION)
                    if delivery is not None:
                        item['own_material_delivery']=delivery
                        if q['operation']=='FEED' and r['material_projection_policy']==PARTICULAR_CARE_PROJECTION:
                            item['own_care_recipient_ref']=_own_care_recipient(world,p,actor,q)
            out.append(item)
    return out[-24:]


def inspect_own_courses(world,actor,site,notice,*,at=None):
    from .practical_inquiry import notices_present
    from .material_objects import ordinary_actor_visual_access
    ref=_desk(world,site);clock=world['clock'] if at is None else at
    if ref is None or notice.get('id')!=ref:return None
    posted=[n for n in notices_present(world,site,clock) if n['id']==ref]
    if len(posted)!=1 or posted[0]!=notice or notice.get('origin_rule_ref')!=site:
        raise ValueError('COURSE_STATEMENT_UNQUALIFIED_DESK')
    if at is None and (actor['body']['language']<.35 or not ordinary_actor_visual_access(world,actor,site)):
        return {'status':'BLOCKED','outcome':'COURSE_STATEMENT_NOT_ACCESSIBLE'}
    rows=own_course_rows(world,actor['id'],site,clock)
    if not rows:return {'status':'BLOCKED','outcome':'NO_OWN_ELECTED_COURSE_RECORD'}
    return {'status':'PERFORMED','outcome':'OWN_COURSE_STATEMENT_INSPECTED','notice_ref':ref,
            'actor':actor['id'],'as_of_clock':clock,'courses':rows,
            'not_daily_events_or_causal_explanation':True}


def own_material_delivery(world,period,actor,outcome,option,*,ordinary=False):
    """Use existing owner-validated release uses, not raw accounting forecasts.

    The desk reports own transactional quantities, not bodily gain parameters,
    counterpart balances, priority decisions, or a diagnosis of non-delivery.
    """
    scope={
      'BUY_FOOD':('material_purchase_periods','material_purchase_period_refs','buyer',('requested_food_units','purchased_food_units','actual_paid_model')),
      'EAT':('material_self_meal_periods','material_self_meal_period_refs','giver',('requested_food_units','consumed_food_units')),
      'FEED':('material_provisioning_periods','material_feeding_period_refs','giver',('requested_food_units','consumed_food_units')),
      'WORK':('wage_labor_periods','wage_period_refs','worker',('wage_due_sourcefree_model','actual_paid_model','wage_arrears'))}
    op=option['operation']
    from .material_provisioning import STOCK_KIND,actual_controllerless_stock_period
    if option.get('kind')==STOCK_KIND:
        if not ordinary or outcome['scope']!='ORDINARY_OWN' or op!='WORK':return None
        from .release_course_election import validate_ordinary_own_election
        processes=[p for p in period['processes'] if p.get('ordinary_own_course_option_ref')==option['option_id']
                   and p['actor']==actor and p['source_ref']==option['source_ref']]
        if len(processes)!=1:raise ValueError('COURSE_STATEMENT_STOCK_ELECTION_DIVERGENCE')
        validate_ordinary_own_election(world,processes[0],period['start'],period['end']-period['start'])
        row=actual_controllerless_stock_period(world,period['id'],option['source_ref'])
        if row is None or row['worker']!=actor or row['modeled_labor_hours']!=outcome['effective_modeled_hours']:
            raise ValueError('COURSE_STATEMENT_STOCK_DELIVERY_DIVERGENCE')
        return {'stock_units_produced':row['stock_units_produced'],
                **({'requested_stock_units':row['requested_stock_units']} if 'requested_stock_units' in row else {})}
    if option.get('remunerated_period_basis'):
        if not ordinary or outcome['scope']!='ORDINARY_OWN' or op!='SING':return None
        from .release_course_election import validate_ordinary_own_election
        from .labor_dependency import qualified_aggregate_remunerated_contribution
        processes=[p for p in period['processes'] if p.get('ordinary_own_course_option_ref')==option['option_id']
                   and p['actor']==actor and p['source_ref']==option['source_ref']]
        if len(processes)!=1 or processes[0].get('ordinary_own_course_election_basis')!=option:
            raise ValueError('COURSE_STATEMENT_REMUNERATED_ELECTION_DIVERGENCE')
        validate_ordinary_own_election(world,processes[0],period['start'],period['end']-period['start'])
        rows=[w for w in world.get('wage_labor_periods',[]) if w['id'] in period['wage_period_refs']
              and w.get('worker')==actor and w.get('source_ref')==option['source_ref']]
        if (len(rows)!=1 or rows[0]['modeled_labor_hours']!=outcome['effective_modeled_hours']
                or rows[0].get('remunerated_wage_opening')!=option['remunerated_period_basis']
                or not qualified_aggregate_remunerated_contribution(world,rows[0],period['end'])):
            raise ValueError('COURSE_STATEMENT_REMUNERATED_DELIVERY_DIVERGENCE')
        return {k:rows[0][k] for k in ('wage_due_sourcefree_model','actual_paid_model','wage_arrears')}
    if op not in scope or outcome['scope'] not in ('RELEASE','ORDINARY_OWN'):return None
    from .released_care_time import release_time_use_history
    if outcome['scope']=='RELEASE':
        use=release_time_use_history(world).get(outcome.get('release_time_use_ref'))
        if (not use or (use['actor'],use['source_ref'],use['start_clock'],use['end_clock'])!=(actor,option['source_ref'],period['start'],period['end'])):
            raise ValueError('COURSE_STATEMENT_DELIVERY_USE_DIVERGENCE')
    elif ordinary:
        from .release_course_election import validate_ordinary_own_election
        from .period_reserve import claim_key
        from .released_care_time import _validate_wage_course,_validate_provision_course,_validate_purchase_course
        processes=[p for p in period['processes'] if p.get('ordinary_own_course_option_ref')==option['option_id'] and p['actor']==actor and p['source_ref']==option['source_ref']]
        allocs=[a for a in world['historical_time_allocations'] if a['id']==period['qualified_material_time_allocation_ref']]
        if len(processes)!=1 or len(allocs)!=1:raise ValueError('COURSE_STATEMENT_ORDINARY_DELIVERY_DIVERGENCE')
        p=processes[0];alloc=allocs[0];validate_ordinary_own_election(world,p,period['start'],period['end']-period['start'])
        args=(world,alloc,period,p,claim_key(p),outcome['effective_modeled_hours'])
        if op=='WORK':_validate_wage_course(*args)
        elif op=='BUY_FOOD':_validate_purchase_course(*args,basis_field='ordinary_own_purchase_basis')
        else:_validate_provision_course(*args)
    else:return None
    table,refs,who,fields=scope[op]
    matches=[x for x in world.get(table,[]) if x['id'] in period.get(refs,[]) and x.get(who)==actor
             and x['source_ref']==option['source_ref'] and (x['start_clock'],x['end_clock'])==(period['start'],period['end'])]
    if len(matches)!=1:raise ValueError('COURSE_STATEMENT_DELIVERY_DIVERGENCE')
    q=matches[0]
    return {k:q[k] for k in fields}


def _own_care_recipient(world,period,actor,option):
    """Identify the addressee of this own validated delivery, not their experience."""
    source=world.get('routine_source_registry',{}).get(option['source_ref'],{})
    recipient=source.get('process',{}).get('recipient')
    rows=[q for q in world.get('material_provisioning_periods',[])
        if q['id'] in period.get('material_feeding_period_refs',[]) and q.get('giver')==actor
        and q.get('source_ref')==option['source_ref'] and (q['start_clock'],q['end_clock'])==(period['start'],period['end'])]
    if (type(recipient) is not str or not recipient or recipient==actor
            or len(rows)!=1 or rows[0].get('recipient')!=recipient):
        raise ValueError('COURSE_STATEMENT_PARTICULAR_CARE_DIVERGENCE')
    return recipient


def description(q):
    def text(r):
        s=r['operation']+' '+('not allocated' if r['status']=='ELECTED_BUT_WITHHELD' else
          str(r['allocated_modeled_hours'])+' modeled hours allocated'+
          (', '+str(r['supported_practice_hours'])+' supported practice hours' if 'supported_practice_hours' in r else ''))
        d=r.get('own_material_delivery',{})
        if 'purchased_food_units' in d:s+=f", purchased {d['purchased_food_units']} of {d['requested_food_units']} food units; paid {d['actual_paid_model']} modeled money units"
        elif 'consumed_food_units' in d:
            s+=f", delivered {d['consumed_food_units']} of {d['requested_food_units']} food units"
            if 'own_care_recipient_ref' in r:s+=' for '+r['own_care_recipient_ref']
        elif 'wage_due_sourcefree_model' in d:s+=f", paid {d['actual_paid_model']} of {d['wage_due_sourcefree_model']} modeled wage units; arrears {d['wage_arrears']}"
        elif 'stock_units_produced' in d:s+=f", produced {d['stock_units_produced']} modeled stock units"
        return s+' ('+str(r['start_clock'])+'–'+str(r['end_clock'])+')'
    return 'Own aggregate course statement: '+ '; '.join(text(r) for r in q['courses'])+'.'


def qualified_course_sign(world,actor,cue,site):
    from .practical_inquiry import notices_present
    from .material_objects import ordinary_actor_visual_access
    a=actor['id'];t=cue.get('clock');ref=cue.get('public_notice_ref')
    if (type(t) is not int or t!=world['clock'] or cue.get('source_actor')!=a or cue.get('private_to')!=a
        or cue.get('kind')!='performed_inspect' or cue.get('location')!=site or actor['body']['language']<.35
        or not ordinary_actor_visual_access(world,actor,site)):return False
    notices=[n for n in notices_present(world,site,t-1) if n['id']==ref]
    events=[e for e in world['public_history'] if e.get('actor')==a and e.get('clock')==t and e.get('action')=='INSPECT'
        and e.get('status')=='PERFORMED' and e.get('outcome')=='OWN_COURSE_STATEMENT_INSPECTED'
        and e.get('inspected_public_notice_ref')==ref and e.get('primary_occurrence_cue_ref')==cue.get('id')]
    if len(notices)!=1 or len(events)!=1:return False
    q=inspect_own_courses(world,actor,site,notices[0],at=t-1)
    return (q is not None and q['status']=='PERFORMED' and cue.get('own_course_statement')==q
        and cue.get('description')==description(q) and cue.get('modality')=='visual'
        and cue.get('tags')==['inspect','public_notice','own_course_inquiry'])


def received_course_history(world,actor,site,source_ref,*,at=None):
    """Historical own inspection available for a particular acquired course.

    Exact personal reception, not a world query masquerading as experience.
    A bounded source-local historical basis need not be currently perceived,
    consciously recollected, trusted, or the determining reason for choice.
    """
    from .artifact_activity import _received_path
    from .practical_inquiry import notices_present
    a=actor['id'];now=world['clock'] if at is None else at;rows=[]
    if at is None and world['positions'].get(a)!=site:return []
    if type(now) is not int or not 0<=now<=world['clock']:return []
    for c in world.get('cues',[]):
        t=c.get('clock');ref=c.get('public_notice_ref')
        if (type(t) is not int or not 0<=now-t<=30 or c.get('location')!=site
            or c.get('private_to')!=a or c.get('source_actor')!=a or c.get('kind')!='performed_inspect'
            or c.get('modality')!='visual' or c.get('tags')!=['inspect','public_notice','own_course_inquiry']
            or 'own_course_statement' not in c or not _received_path(actor,c['id'],'INSPECT')):continue
        paths=[p for p in actor['evidence_paths'] if c['id'] in p.get('received_cue_refs',[]) and p.get('own_action')=='INSPECT']
        path,=paths
        parts=[p for p in actor['participation_history'] if p.get('actor')==a and p.get('event_ref')==path['event']
            and p.get('experience_ref')==path['experience_ref'] and p.get('own_attempted_operation')=='INSPECT'
            and p.get('own_status')=='PERFORMED' and p.get('experienced_clock')==t and c['id'] in p.get('received_cue_refs',[])]
        if len(parts)!=1 or parts[0]['id']!=stable_id('participation',{'actor':a,'event':path['event'],'experience':path['experience_ref'],'operation':'INSPECT'}):continue
        events=[e for e in world['public_history'] if e.get('actor')==a and e.get('clock')==t and e.get('action')=='INSPECT'
            and e.get('status')=='PERFORMED' and e.get('outcome')=='OWN_COURSE_STATEMENT_INSPECTED'
            and e.get('inspected_public_notice_ref')==ref and e.get('primary_occurrence_cue_ref')==c['id']]
        notices=[n for n in notices_present(world,site,t-1) if n['id']==ref]
        if len(events)!=1 or len(notices)!=1:continue
        q=inspect_own_courses(world,actor,site,notices[0],at=t-1)
        if (q is None or q['status']!='PERFORMED' or q!=c['own_course_statement'] or c.get('description')!=description(q)
            or path['event']!=stable_id('objective',{'world':world['id'],'summary':{**events[0],'own_course_statement_analyst_only':q}})):continue
        for item in q['courses']:
            if item['source_ref']!=source_ref:continue
            rows.append({'statement_cue_ref':c['id'],'statement_event_ref':path['event'],
                'statement_experience_ref':path['experience_ref'],'statement_participation_ref':parts[0]['id'],
                'inspected_at_clock':t,'course':copy(item),'not_current_perception_or_motive':True})
    # Repeated inspection of one settled course does not create more courses.
    unique={}
    for r in sorted(rows,key=lambda q:(q['inspected_at_clock'],q['statement_cue_ref'])):
        unique[r['course']['elected_course_ref']]=r
    return sorted(unique.values(),key=lambda q:(q['course']['end_clock'],q['course']['elected_course_ref']))[-8:]


def received_predecessor_remunerated_courses(world,actor,option):
    """An earlier actually received paid course may solicit a later window.

    Both institutional envelopes must qualify independently. Neither the
    expiration of the predecessor nor the new registration fabricates a
    memory, a current assent, payment, or the actor's knowledge of its causes.
    """
    from .labor_dependency import qualified_remunerated_period_source
    aid=actor['id'];site=option.get('location');ref=option.get('source_ref')
    now=world['clock'];opening=option.get('remunerated_period_basis')
    if (option.get('actor')!=aid or world['positions'].get(aid)!=site
        or option.get('operation')!='SING' or type(opening) is not dict
        or opening.get('clock')!=now or option.get('start_clock')!=now):return []
    registry=world.get('routine_source_registry',{});target=registry.get(ref,{})
    scope=qualified_remunerated_period_source(world,ref)
    if not scope or not target['from_clock']<=now<target['through_clock']:return []
    def identity(b):
        return tuple(b.get(k) for k in ('actor','site','operation','project_ref','regime_ref','contract_ref'))
    identity_now=identity(opening)
    if identity(scope['registration_basis'])!=identity_now or opening.get('project_ref')!=option.get('project_ref'):return []
    out=[]
    # Candidate sources are restricted to the already personally received
    # statement. Never enumerate others' private history into the packet.
    refs=set()
    for cue in world.get('cues',[]):
        clock=cue.get('clock')
        if (cue.get('private_to')==aid and cue.get('source_actor')==aid and cue.get('location')==site
                and type(clock) is int and 0<=now-clock<=30 and cue.get('kind')=='performed_inspect'
                and type(cue.get('own_course_statement')) is dict):
            refs.update(row.get('source_ref') for row in cue['own_course_statement'].get('courses',[])
                        if type(row) is dict and row.get('operation')=='SING' and type(row.get('source_ref')) is str)
    for prior in sorted(refs):
        if prior==ref:continue
        source=registry.get(prior,{})
        if (source.get('actor')!=aid or source.get('location')!=site
                or type(source.get('through_clock')) is not int or source['through_clock']>target['from_clock']):continue
        previous=qualified_remunerated_period_source(world,prior)
        if not previous or identity(previous['registration_basis'])!=identity_now:continue
        for receipt in received_course_history(world,actor,site,prior):
            course=receipt['course'];d=course.get('own_material_delivery',{})
            if (course.get('status')!='ELECTED_AND_ALLOCATED' or course.get('operation')!='SING'
                or course.get('end_clock',now)>target['from_clock']
                or type(d) is not dict or set(d)!={'wage_due_sourcefree_model','actual_paid_model','wage_arrears'}):continue
            out.append({'received_predecessor_course':receipt,'relation':'DISTINCT_WINDOW_SAME_ACCEPTED_CULTURAL_UNDERTAKING',
                        'current_window_ref':ref,'not_current_permission_payment_or_required_choice':True})
    return sorted(out,key=lambda q:(q['received_predecessor_course']['course']['end_clock'],
        q['received_predecessor_course']['course']['elected_course_ref']))[-8:]


def statement_desk_alternatives(constitution,access):
    """Presence only: no access to the private record before chosen inquiry."""
    from .organism import eligible
    a=constitution.actor;now=access.world_clock;site=access.location;ref=notice_ref(site)
    if (a!=access.actor or now!=constitution.clock or constitution.body['language']<.35
        or not eligible(constitution.body,'INSPECT')[0]):return []
    rows=[c for c in access.cues if c.get('kind')=='public_notice_visible'
          and c.get('public_notice_ref')==ref and c.get('clock')==now and c.get('location')==site
          and c.get('id')=='public_notice_visible:'+ref+':'+str(now) and c.get('modality')=='visual'
          and c.get('public_content_not_yet_experienced') is True]
    if len(rows)!=1:return []
    c=rows[0]
    return [{'option_id':stable_id('own_course_statement_inspection',{'actor':a,'clock':now,'presence':c['id']}),
        'actor':a,'as_of_clock':now,'operation':'INSPECT','project_id':None,
        'grounds_status':'ACTOR_ACCESSIBLE_COURSE_STATEMENT_DESK','binding_status':'PRESENT_DESK_NOT_PRIVATE_CONTENT',
        'notice_presence_ref':c['id'],'world_request':{'operation':'INSPECT','addressed_party_ref':None,'material_object_ref':ref},
        'anticipated_difference':None,'beneficiary_as_apprehended':None,'priority':None,
        'not_actor_self_account':True,'not_world_outcome':True}]


def is_statement_desk(world,ref):
    return type(ref) is str and any(_desk(world,s)==ref for s in world['sites'])


def statement_revision_basis(actor,experience,event_ref,routine_ref):
    """An own selected inspection can concern only courses actually reported.

    Admission and future standing additionally requalify the world occurrence.
    No generic analyst history is substituted for this personally lived basis.
    """
    from .artifact_activity import _received_path
    a=actor['id'];t=experience.get('clock');site=experience.get('location');sel=experience.get('own_practical_selection') or {}
    if (experience.get('actor')!=a or experience.get('own_action')!='INSPECT'
        or experience.get('status')!='PERFORMED' or experience.get('participated') is not True
        or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT' or sel.get('actor')!=a or type(t) is not int):return None
    cues=[c for c in experience.get('perceived_cues',[]) if 'own_course_statement' in c]
    if len(cues)!=1:return None
    c=cues[0];q=c['own_course_statement'];presence='public_notice_visible:'+notice_ref(site)+':'+str(t-1)
    option=stable_id('own_course_statement_inspection',{'actor':a,'clock':t-1,'presence':presence})
    if (sel.get('selected_course_statement_presence_ref')!=presence or sel.get('option_id')!=option
        or c.get('private_to')!=a or c.get('source_actor')!=a or c.get('location')!=site or c.get('clock')!=t
        or q.get('actor')!=a or q.get('as_of_clock')!=t-1 or q.get('notice_ref')!=notice_ref(site)
        or not _received_path(actor,c['id'],'INSPECT')):return None
    paths=[p for p in actor['evidence_paths'] if p.get('event')==event_ref and p.get('experience_ref')==experience['ref']
        and p.get('practical_option_ref')==option and c['id'] in p.get('received_cue_refs',[])]
    if len(paths)!=1:return None
    items=[x for x in q['courses'] if x['source_ref']==routine_ref]
    if not items:return None
    item=max(items,key=lambda x:(x['end_clock'],x['elected_course_ref']))
    return {'statement_cue_ref':c['id'],'statement_event_ref':event_ref,'statement_experience_ref':experience['ref'],
        'statement_participation_ref':stable_id('participation',{'actor':a,'event':event_ref,'experience':experience['ref'],'operation':'INSPECT'}),
        'inspected_at_clock':t,'course':copy(item),'not_current_perception_or_motive':True}


def _paired_remunerated_course(own,related):
    """A received paid course with distinct own practice or particular care.

    Co-occurrence or contrast can become an ingredient of interpretation;
    neither imposes motive, a causal diagnosis, or the recipient's experience.
    """
    if type(own) is not dict or type(related) is not dict:return False
    a=own.get('course',{});b=related.get('course',{});d=b.get('own_material_delivery',{})
    if (a.get('operation') not in ('SING','FEED') or b.get('operation')!='SING'
        or a.get('status')!='ELECTED_AND_ALLOCATED' or b.get('status')!='ELECTED_AND_ALLOCATED'
        or a.get('source_ref')==b.get('source_ref')
        or type(d) is not dict or set(d)!={'wage_due_sourcefree_model','actual_paid_model','wage_arrears'}
        or any(type(v) not in (int,float) for v in d.values())
        or not all(0<=v<1e12 for v in d.values()) or d['wage_due_sourcefree_model']<=0):return False
    if a['operation']=='SING':
        if (a.get('period_ref')==b.get('period_ref') or type(a.get('supported_practice_hours')) not in (int,float)
                or not 0<a['supported_practice_hours']<1e12 or 'own_material_delivery' in a):return False
    else:
        food=a.get('own_material_delivery',{});recipient=a.get('own_care_recipient_ref')
        if (type(recipient) is not str or not recipient or type(food) is not dict
                or set(food)!={'requested_food_units','consumed_food_units'}
                or any(type(v) not in (int,float) for v in food.values())
                or not 0<=food['consumed_food_units']<=food['requested_food_units']<1e12
                or food['requested_food_units']<=0):return False
    from decimal import Decimal
    if Decimal(str(d['actual_paid_model']))+Decimal(str(d['wage_arrears']))!=Decimal(str(d['wage_due_sourcefree_model'])):return False
    return all(own.get(k)==related.get(k) for k in
        ('statement_cue_ref','statement_event_ref','statement_experience_ref',
         'statement_participation_ref','inspected_at_clock','not_current_perception_or_motive'))


def statement_revision_variants(actor,experience,event_ref,routine_ref):
    """Offer the original own-course basis and distinct optional integrations.

    Exact two-course receipt, already in the same personally inspected
    statement. No new memory owner, actual daily events or future payment.
    """
    own=statement_revision_basis(actor,experience,event_ref,routine_ref)
    if own is None:return []
    out=[own]
    cue,=[c for c in experience['perceived_cues'] if c.get('id')==own['statement_cue_ref']]
    seen=set()
    for item in reversed(cue['own_course_statement']['courses']):
        related={**own,'course':copy(item)}
        key=item.get('source_ref')
        if key in seen or not _paired_remunerated_course(own,related):continue
        seen.add(key)
        out.append({**own,'related_received_remunerated_course':related})
        if len(out)>=5:break
    return out


def statement_revision_standing(world,actor,revision):
    basis=revision.get('basis',{});q=basis.get('own_course_statement_basis')
    if q is None:return True
    a=actor['id'];site=basis.get('location');t=revision.get('clock');routine=basis.get('routine_ref')
    if (type(q) is not dict or type(t) is not int or q.get('inspected_at_clock')!=t or q.get('statement_event_ref')!=revision.get('event_ref')
        or basis.get('actor')!=a or q.get('course',{}).get('source_ref')!=routine):return False
    # Reconstruct at the original selected inquiry, not today's available cues.
    own={k:v for k,v in q.items() if k!='related_received_remunerated_course'}
    if own not in received_course_history(world,actor,site,routine,at=t):return False
    if 'related_received_remunerated_course' in q:
        related=q['related_received_remunerated_course']
        if (not _paired_remunerated_course(own,related)
            or related not in received_course_history(world,actor,site,related['course']['source_ref'],at=t)):return False
    presence='public_notice_visible:'+notice_ref(site)+':'+str(t-1)
    option=stable_id('own_course_statement_inspection',{'actor':a,'clock':t-1,'presence':presence})
    paths=[p for p in actor.get('evidence_paths',[]) if p.get('event')==q['statement_event_ref'] and p.get('experience_ref')==q['statement_experience_ref']
        and p.get('own_action')=='INSPECT' and p.get('practical_option_ref')==option and q['statement_cue_ref'] in p.get('received_cue_refs',[])]
    return len(paths)==1 and (basis.get('own_attempt') or {}).get('option_ref')==option
