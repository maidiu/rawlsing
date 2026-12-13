"""Personally received interruption of a particular collective undertaking.

An objective withheld allocation is not an experienced loss. Only an own
selected, performed inspection of the existing private course statement
can supply this bounded affective ingredient. No absent person's reason,
actual daily occurrence, or automatic revision follows.
"""
from math import isfinite
from .types import copy,digest,stable_id


def _one(rows):
    return rows[0] if len(rows)==1 else None


def interruption_scope(actor,routine_ref,site,clock):
    from .expectation_afterlife import _own_ensemble_affect_source
    aid=actor['id']
    pair=_one([(p,r) for p in actor.get('projects',[]) for r in p.get('recurrent_routines',[])
               if r.get('id')==routine_ref])
    if pair is None:return None
    project,r=pair;group=r.get('coactivity_group')
    if (r.get('actor')!=aid or r.get('project_ref')!=project['id'] or r.get('operation')!='SING'
            or r.get('location')!=site or type(clock) is not int
            or type(r.get('admitted_clock')) is not int or r['admitted_clock']>=clock
            or type(group) is not list or not 3<=len(group)<=5
            or any(type(m) is not str or not m for m in group)
            or group!=sorted(set(group)) or aid not in group):return None
    company=sorted(set(group)-{aid});xs=r.get('basis',{}).get('exercises',[])
    if (r.get('basis',{}).get('coactivity_group')!=group or len(xs)!=3
            or len({x.get('event_ref') for x in xs})!=3
            or len({x.get('ensemble_occurrence_ref') for x in xs})!=3):return None
    witnesses=[];last=-1
    for x in xs:
        p=_one([p for p in actor.get('evidence_paths',[]) if p.get('event')==x.get('event_ref')
                and p.get('experience_ref')==x.get('experience_ref')])
        e=_one([e for e in actor.get('lived_genesis_episodes',[]) if e.get('event_ref')==x.get('event_ref')
                and e.get('experience_ref')==x.get('experience_ref')])
        if not p or not e or p.get('routine_exercise_analytic_only')!=x:return None
        src=_own_ensemble_affect_source(actor,p,e)
        if (not src or src['company_refs']!=company or src['project_ref']!=project['id']
                or src['location']!=site or src['operation']!='SING'
                or not last<e['clock']<=r['admitted_clock']):return None
        last=e['clock'];witnesses.append({'episode_ref':e['id'],'source_digest':digest(src)})
    return {'project_ref':project['id'],'location':site,'company_refs':company,
            'founding_episode_witnesses':witnesses}


def interruption_kind(course):
    """Report only what one's own institution actually reports."""
    if course.get('operation')!='SING':return None
    if course.get('status')=='ELECTED_BUT_WITHHELD':return 'ELECTED_NOT_ALLOCATED'
    if course.get('status')!='ELECTED_AND_ALLOCATED':return None
    h=course.get('supported_practice_hours');a=course.get('allocated_modeled_hours')
    if type(h) not in (int,float) or type(a) not in (int,float) or not isfinite(h) or not isfinite(a) or not 0<=h<a:return None
    return 'ALLOCATED_WITHOUT_SUPPORT' if h==0 else 'PARTIALLY_SUPPORTED'


def local_interruption_source(actor,path,episode,statement):
    from .historical_routine_reorganization import _statement_origin_actor_standing,_episode
    from .prospective_course_statement import notice_ref
    aid=actor['id'];t=episode.get('clock');site=episode.get('location')
    course=statement.get('course',{});source=course.get('source_ref')
    if (type(t) is not int or t<1 or type(site) is not str
            or type(source) is not str or type(course.get('start_clock')) is not int
            or type(course.get('end_clock')) is not int
            or not course['start_clock']<course['end_clock']<t):return None
    kind=interruption_kind(course)
    if kind is None:return None
    scope=interruption_scope(actor,source,site,t)
    if scope is None:return None
    r=_one([r for p in actor.get('projects',[]) for r in p.get('recurrent_routines',[]) if r.get('id')==source])
    if (not r or not r['admitted_clock']<=course['start_clock']<course['end_clock']<=r['through_clock']):return None
    presence='public_notice_visible:'+notice_ref(site)+':'+str(t-1)
    option=stable_id('own_course_statement_inspection',{'actor':aid,'clock':t-1,'presence':presence})
    ep=_episode(actor,episode['event_ref'],episode['experience_ref'],'INSPECT',option)
    if not ep or ep!=(episode,path):return None
    b={'actor':aid,'clock':t,'location':site,'event_ref':episode['event_ref'],
       'experience_ref':episode['experience_ref'],'routine_ref':source,
       'own_course_statement_basis':statement,'own_attempt':{'operation':'INSPECT',
           'status':'PERFORMED','selected_project_refs':[],'option_ref':option}}
    if not _statement_origin_actor_standing(actor,{'basis':b},episode,path):return None
    row={'actor':aid,'statement':copy(statement),'scope':scope,'interruption_kind':kind,
         'not_daily_experience_other_intention_or_required_affect':True}
    return {'id':stable_id('own_collective_interruption',row),**row}


def world_interruption_standing(world,actor,row):
    from .prospective_course_statement import received_course_history
    from .routine_sources import LIVED_CLASS,_qualify_plural_course_anchors
    try:
        q=row['statement'];source=q['course']['source_ref'];t=q['inspected_at_clock']
        p=_one([p for p in actor.get('evidence_paths',[]) if p.get('event')==q['statement_event_ref']
                and p.get('experience_ref')==q['statement_experience_ref']])
        e=_one([e for e in actor.get('lived_genesis_episodes',[]) if e.get('event_ref')==q['statement_event_ref']
                and e.get('experience_ref')==q['statement_experience_ref']])
        if not p or not e or local_interruption_source(actor,p,e,q)!=row:return False
        r=_one([r for p in actor.get('projects',[]) for r in p.get('recurrent_routines',[]) if r.get('id')==source])
        src=world.get('routine_source_registry',{}).get(source,{})
        if (not r or src.get('id')!=source or src.get('actor')!=actor['id']
                or src.get('evidence_class')!=LIVED_CLASS or src.get('from_clock')!=r['admitted_clock']
                or src.get('through_clock')!=r['through_clock']
                or src.get('basis_event_refs')!=[x['event_ref'] for x in r['basis']['exercises']]
                or src.get('process',{}).get('coactivity_group')!=r['coactivity_group']
                or src.get('process',{}).get('routine_project_ref')!=r['project_ref']):return False
        _qualify_plural_course_anchors(world,r)
        return q in received_course_history(world,actor,row['scope']['location'],source,at=t)
    except (KeyError,TypeError,ValueError,ArithmeticError):return False


def conserve_interruption_sources(world,actor,experience,event_ref):
    """Freeze only newly and actually received own statement rows."""
    from .prospective_course_statement import received_course_history
    if experience.get('own_action')!='INSPECT' or experience.get('status')!='PERFORMED':return
    p=_one([p for p in actor.get('evidence_paths',[]) if p.get('event')==event_ref and p.get('experience_ref')==experience.get('ref')])
    e=_one([e for e in actor.get('lived_genesis_episodes',[]) if e.get('event_ref')==event_ref and e.get('experience_ref')==experience.get('ref')])
    if not p or not e:return
    cues=[c for c in experience.get('perceived_cues',[]) if 'own_course_statement' in c]
    if len(cues)!=1:return
    c=cues[0];t=experience['clock'];site=experience['location'];rows=[]
    for ref in sorted({q['source_ref'] for q in c['own_course_statement']['courses'] if interruption_kind(q)}):
        for q in received_course_history(world,actor,site,ref,at=t):
            if q['statement_event_ref']!=event_ref or q['statement_cue_ref']!=c['id']:continue
            row=local_interruption_source(actor,p,e,q)
            if row and world_interruption_standing(world,actor,row):rows.append(row)
    if rows:p['own_collective_interruption_sources']=rows


def qualified_interruption_refs(world,actor):
    return sorted({r['id'] for p in actor.get('evidence_paths',[])
                   for r in p.get('own_collective_interruption_sources',[])
                   if world_interruption_standing(world,actor,r)})
