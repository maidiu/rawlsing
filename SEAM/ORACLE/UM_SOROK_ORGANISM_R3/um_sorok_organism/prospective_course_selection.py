"""Actor-local semantic election of prospective aggregate courses.

A derived option is not a motive, current action, promise or actual future
performance. Existing psychic composition gates options before semantic
choice; the existing period owner alone settles material support.
"""
from .types import copy, stable_id, digest
from .constitution import actor_access, materialize, compose
from .release_course_election import (release_course_options, company_course_options,
    resolve_release_course_election, resolve_company_course_election)
from .released_care_time import course_slot
from .semantics import HeuristicSemanticProvider

TASK='prospective_course_election'


def prospective_course_packet(world,actor,days):
    situated=compose(materialize(actor,world),actor_access(actor,world))
    surviving={o['action']:o for o in situated.candidate_actions}
    offered=[]
    for scope,options in [('RELEASE',release_course_options(world,actor,days)),
                          ('ORDINARY_COMPANY',company_course_options(world,actor,days))]:
        for q in options:
            o=surviving.get(q['operation'])
            if not o or not any(p['project_id']==q['project_ref'] for p in o.get('project_courses',[])):continue
            offered.append({'scope':scope,'option':copy(q),
                            'psychodynamic_status':o.get('psychodynamic_status','NO_RECORDED_OPPOSED_CURRENT'),
                            'opposed_currents':copy(o.get('opposed_currents',{}))})
    return {'actor':{'id':actor['id'],'role':actor['role'],'body':copy(actor['body'])},
            'clock':world['clock'],'days':days,'options':offered,
            'no_future_material_support_or_counterpart_assent_inferred':True,
            'not_individually_observed_future_actions':True}


def elect_prospective_courses(world,actor,days,semantic):
    packet=prospective_course_packet(world,actor,days)
    available={q['option']['option_id']:q for q in packet['options']}
    if len(available)!=len(packet['options']):raise ValueError('PROSPECTIVE_DUPLICATE_OPTION')
    if not available:
        selected=[];grade='NO_ISSUED_COURSES'
    elif isinstance(semantic.provider,HeuristicSemanticProvider):
        selected=[];grade='HEURISTIC_ABSTENTION_NO_LLM'
    else:
        response=semantic.proposal(TASK,copy(packet))
        if set(response)!={'task','selected_option_ids'} or response['task']!=TASK:raise ValueError('PROSPECTIVE_INVALID_RESPONSE')
        selected=response['selected_option_ids'];grade='INJECTED_SEMANTIC_PROVIDER_ELECTION'
        if type(selected) is not list or len(selected)>8 or any(type(x) is not str for x in selected) or len(set(selected))!=len(selected):raise ValueError('PROSPECTIVE_INVALID_SELECTION')
        if any(x not in available for x in selected):raise ValueError('PROSPECTIVE_UNISSUED_OPTION')
    rows=[];slots=set();sources=set()
    for ref in selected:
        q=available[ref]
        resolver=resolve_release_course_election if q['scope']=='RELEASE' else resolve_company_course_election
        row,=resolver(world,actor,days,[ref]);slot=course_slot(row)
        if slot in slots or row['source_ref'] in sources:raise ValueError('PROSPECTIVE_DUPLICATE_COURSE')
        slots.add(slot);sources.add(row['source_ref']);rows.append(row)
    receipt={'actor':actor['id'],'clock':world['clock'],'days':days,'packet_digest':digest(packet),
             'issued_options':copy(packet['options']),'selected_option_ids':copy(selected),'grade':grade,
             'not_actor_attested_self_report_or_performance':True}
    receipt['id']=stable_id('prospective_policy_election',receipt)
    return rows,receipt


def elect_period_courses(world,actors,days,baseline,actor_ids,semantic):
    """One immutable entry cut; other actors' choices never enter a packet."""
    if type(actor_ids) is not list or len(actor_ids)>16 or any(type(a) is not str or a not in actors for a in actor_ids) or len(set(actor_ids))!=len(actor_ids):raise ValueError('PROSPECTIVE_INVALID_ACTORS')
    rows=copy(baseline or []);receipts=[];sources={p['source_ref'] for p in rows}
    for aid in sorted(actor_ids):
        chosen,receipt=elect_prospective_courses(world,actors[aid],days,semantic)
        # Externally authored baseline may still model care and obligations.
        # It cannot supply a policy-issued course for the electing actor.
        issued_sources={q['option']['source_ref'] for q in receipt['issued_options']}
        # Also reject externally supplied eligible but inhibited course sources.
        issued_sources.update(q['source_ref'] for q in release_course_options(world,actors[aid],days)+company_course_options(world,actors[aid],days))
        if any(p['actor']==aid and p['source_ref'] in issued_sources for p in rows):raise ValueError('PROSPECTIVE_BASELINE_DUPLICATES_POLICY_DOMAIN')
        for p in chosen:
            if p['source_ref'] in sources:raise ValueError('PROSPECTIVE_DUPLICATE_SOURCE')
            sources.add(p['source_ref']);rows.append(p)
        receipts.append(receipt)
    return rows,receipts
