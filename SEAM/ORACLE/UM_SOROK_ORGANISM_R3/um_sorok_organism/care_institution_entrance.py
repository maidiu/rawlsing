"""First own care-arrangement activity from actually encountered public terms.

The posted roster is explicitly public, not a projection of private authority.
A particular guardian and child can encounter an available arrangement without
an authored care-arrangement project. The independent world still settles it.
"""
from .types import GRADE, stable_id, copy
from .dependent_care import programs, received_care_offer_alternatives, _base
from .practical_inquiry import notices_present
from .organism import eligible


def public_terms(program, providers):
    if (type(providers) is not list or not providers or len(set(providers))!=len(providers)
        or not set(providers)<=set(program['providers'])):raise ValueError('CARE_ENTRANCE_INVALID_PUBLIC_PROVIDERS')
    return ['public_dependent_care','care_program:'+program['id'],
            'care_duration:'+str(program['duration'])]+['care_provider:'+p for p in sorted(providers)]


def _posted(world,site,at):
    # Explicit public notice opt-in, not every institution's registry.
    candidates=[n for n in notices_present(world,site,at) if 'public_dependent_care' in n.get('public_terms',[])]
    if not candidates:return []
    ps=programs(world);out=[]
    for n in candidates:
        p=ps.get(n.get('origin_rule_ref'));terms=n['public_terms']
        if p is None or p['site']!=site:raise ValueError('CARE_ENTRANCE_UNQUALIFIED_NOTICE')
        providers=[t.split(':',1)[1] for t in terms if isinstance(t,str) and t.startswith('care_provider:')]
        if terms!=public_terms(p,providers) or type(n.get('public_text')) is not str:raise ValueError('CARE_ENTRANCE_UNQUALIFIED_TERMS')
        out.append((n,p,providers))
    if len({n['id'] for n,p,v in out})!=len(out):raise ValueError('CARE_ENTRANCE_AMBIGUOUS_NOTICE')
    return out


def _own_read(world,actor,notice):
    from .artifact_activity import _received_path
    a=actor['id'];now=world['clock'];site=notice['location'];out=[]
    for e in world.get('public_history',[]):
        t=e.get('clock');ref=e.get('primary_occurrence_cue_ref')
        if (type(t) is not int or not 0<=now-t<=30 or e.get('actor')!=a or e.get('action')!='INSPECT'
            or e.get('status')!='PERFORMED' or e.get('outcome')!='PUBLIC_NOTICE_INSPECTED' or e.get('inspected_public_notice_ref')!=notice['id']):continue
        if not any(n==notice for n,p,v in _posted(world,site,t-1)):continue
        cues=[c for c in world['cues'] if c['id']==ref and c.get('source_actor')==a and c.get('private_to')==a and c.get('clock')==t
            and c.get('location')==site and c.get('kind')=='performed_inspect' and c.get('modality')=='visual' and c.get('public_notice_ref')==notice['id']
            and c.get('tags')==['inspect','public_notice']+notice['public_terms'] and c.get('description')==notice['public_text']]
        if len(cues)!=1 or not _received_path(actor,ref,'INSPECT'):continue
        paths=[p for p in actor.get('evidence_paths',[]) if ref in p.get('received_cue_refs',[]) and p.get('own_action')=='INSPECT']
        if len(paths)!=1 or paths[0].get('event')!=stable_id('objective',{'world':world['id'],'summary':e}):continue
        out.append((t,ref))
    return max(out,default=(None,None))[1]


def care_entrance_options(world,actor,access):
    a=actor['id'];now=world['clock'];site=access.location
    if (a!=access.actor or now!=access.world_clock or site!=world['positions'].get(a)
        or actor['role']!='adult' or actor['body']['language']<.35):return []
    from .world import visible_notice_alternatives
    present={c.get('source_actor') for c in access.cues if c.get('kind')=='coactor_present'}
    visible={q['world_request']['material_object_ref']:q for q in visible_notice_alternatives(world,actor,access)}
    out=[]
    for n,p,providers in _posted(world,site,now):
        receipt=_own_read(world,actor,n)
        if receipt is None and n['id'] in visible:
            q=copy(visible[n['id']]);q.update(grounds_status='ACTOR_LOCAL_CARE_NOTICE_ENTRANCE',binding_status='PRESENT_CARE_NOTICE_NOT_CONTENT')
            out.append(q)
        if receipt is None or not eligible(actor['body'],'OFFER_DEPENDENT_CARE')[0]:continue
        for child in sorted(present-{None,a}):
            base=_base(world,child)
            if base is None or a not in base['caregivers'] or not base['first_clock']<=now<=base['last_clock']:continue
            for other in sorted(set(providers)&present-set(base['caregivers'])-{child}):
                q={'actor':a,'as_of_clock':now,'operation':'OFFER_DEPENDENT_CARE','project_id':None,
                    'grounds_status':'ACTOR_LOCAL_DEPENDENT_CARE_COURSE','binding_status':'OWN_INSPECTED_PUBLIC_CARE_TERMS_NOT_ASSENT',
                    'care_notice_cue_ref':receipt,'public_care_terms':copy(n['public_terms']),
                    'world_request':{'operation':'OFFER_DEPENDENT_CARE','addressed_party_ref':other,'material_object_ref':child},
                    'anticipated_difference':None,'beneficiary_as_apprehended':None,'priority':None,
                    'not_actor_self_account':True,'not_world_outcome':True,'source_grade':GRADE}
                q['option_id']=stable_id('care_entrance_option',q);out.append(q)
    if any(c.get('kind')=='dependent_care_offer' for c in access.cues):
        for op in ('ACCEPT_DEPENDENT_CARE','DECLINE_DEPENDENT_CARE'):
            out.extend(received_care_offer_alternatives(world,actor,access,op))
    return out[:24]


def opportunity_rows(world,actor,access):
    # One particular received offer is one opportunity, not a separate focal
    # slot for its YES and NO alternatives. Otherwise attention could silently
    # favor assent merely by iteration order.
    grouped={}
    for q in care_entrance_options(world,actor,access):
        ref=q.get('care_offer_cue_ref',q['option_id'])
        grouped.setdefault(ref,[]).append(q)
    return [{'id':'care_entrance:'+ref,'kind':'actor_care_entrance_opportunity','clock':access.world_clock,
             'location':access.location,'modality':'practical','tags':['care_entrance']+[q['operation'].lower() for q in options],
             'operations':[q['operation'] for q in options],'care_entrance_options':options} for ref,options in grouped.items()]


def projected_alternatives(constitution,access,operation):
    return [copy(q) for c in access.cues if c.get('kind')=='actor_care_entrance_opportunity'
            and c.get('clock')==access.world_clock and c.get('location')==access.location
            for q in c['care_entrance_options'] if q['operation']==operation and q['actor']==constitution.actor]
