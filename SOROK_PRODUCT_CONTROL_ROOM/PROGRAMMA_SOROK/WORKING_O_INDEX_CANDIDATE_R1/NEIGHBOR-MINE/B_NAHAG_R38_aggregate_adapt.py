"""Detached R38 aggregate-origin project anchor using the existing exact historical owners."""
from pathlib import Path
import hashlib,sys
base=Path(sys.argv[1])/'um_sorok_organism'
def change(name,sha,edits):
 p=base/name;b=p.read_bytes();h=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
 if h!=sha:raise ValueError('SOURCE_ID '+name+' '+h)
 s=b.decode()
 for old,new in edits:
  if s.count(old)!=1:raise ValueError('ANCHOR '+name+' '+old[:80])
  s=s.replace(old,new)
 p.write_text(s)
change('ordinary_course_formation.py','615c27d98f7d06cbf5d3ac730e4b7edbe0751df8',[
 ("def supported_own_practice_sources(world,actor,period_ref,operation):\n    if operation not in OPERATIONS:return []\n    out=[]\n    for receipt in actor.get('practice_exposures',[]):\n        if receipt.get('operation')!=operation:continue", """def supported_own_practice_sources(world,actor,period_ref,operation,*,practice_ref=None):
    if operation not in OPERATIONS:return []
    periods=[p for p in world.get('historical_periods',[]) if p.get('id')==period_ref]
    if len(periods)!=1:return []
    period=periods[0];out=[]
    # Qualify only the exact prior period, not later descendants of it.
    # This is important when an aggregate-origin project itself recurs.
    for receipt in actor.get('practice_exposures',[]):
        if (receipt.get('operation')!=operation or (practice_ref is not None and receipt.get('id')!=practice_ref)
                or (receipt.get('start_clock'),receipt.get('end_clock'))!=(period.get('start'),period.get('end'))
                or receipt.get('id') not in period.get('qualified_aggregate_practice_refs',[])):continue"""),
 ("        return source in supported_own_practice_sources(world,actor,source['period_ref'],basis['operation'])", "        return source in supported_own_practice_sources(world,actor,source['period_ref'],basis['operation'],practice_ref=source['practice_ref'])"),
 ('''def cultural_ordinary_project_world_available(world,actor,project,location,clock):
    """One exact culture-grounded undertaking, with retained world standing.

    Projected availability is a disposable read, never a mutation of the
    actor's history. This first native-anchor join deliberately excludes
    aggregate-origin typed projects, whose ancestry can itself be recursive.
    """
    from .types import AccessibleEncounter
    ends=[e for e in actor.get('possible_ends',[]) if e.get('id')==project.get('possible_end_ref')]
    if len(ends)!=1:return False
    end=ends[0];basis=end.get('ordinary_course_end_basis') or {}
    if basis.get('source',{}).get('source_kind')!='PERSONALLY_LIVED_DROP_IN':return False
    if not ordinary_course_end_matches(actor,end) or not ordinary_course_world_standing(world,actor,basis):return False
    projected={**actor,'possible_ends':[{**end,'ordinary_course_source_unavailable':False}]}
    return ordinary_course_project_available(projected,project,AccessibleEncounter(actor['id'],clock,location,[],[],[]))''', '''def ordinary_typed_project_world_available(world,actor,project,location,clock):
    """Exact prior culture OR settled aggregate origin, never current permission.

    First verify local source, trial and uptake BEFORE traversing the world
    ancestry. Each recursive aggregate predecessor must end strictly before
    its own formative focal episode, trial and uptake, before this anchor.
    No historical meaning, daily episodes or new source store is inferred.
    """
    from .types import AccessibleEncounter
    ends=[e for e in actor.get('possible_ends',[]) if e.get('id')==project.get('possible_end_ref')]
    if len(ends)!=1 or type(clock) is not int:return False
    end=ends[0];basis=end.get('ordinary_course_end_basis') or {};source=basis.get('source') or {}
    if source.get('source_kind') not in (None,'PERSONALLY_LIVED_DROP_IN'):return False
    if (type(source.get('end_clock')) is not int or type(basis.get('origin_clock')) is not int
            or not source['end_clock']<basis['origin_clock']<=clock
            or not ordinary_course_end_matches(actor,end)):return False
    projected={**actor,'possible_ends':[{**end,'ordinary_course_source_unavailable':False}]}
    if not ordinary_course_project_available(projected,project,AccessibleEncounter(actor['id'],clock,location,[],[],[])):return False
    return ordinary_course_world_standing(world,actor,basis)


def cultural_ordinary_project_world_available(world,actor,project,location,clock):
    """Legacy narrower caller contract, using the same typed source owner."""
    ends=[e for e in actor.get('possible_ends',[]) if e.get('id')==project.get('possible_end_ref')]
    return (len(ends)==1 and (ends[0].get('ordinary_course_end_basis') or {}).get('source',{}).get('source_kind')=='PERSONALLY_LIVED_DROP_IN'
            and ordinary_typed_project_world_available(world,actor,project,location,clock))'''),
])
change('mediated_efficacy.py','e552896762bb8a88107100e7e5bcce8a4579ae54',[
 ('from .ordinary_course_formation import cultural_ordinary_project_world_available','from .ordinary_course_formation import ordinary_typed_project_world_available'),
 ('if cultural_ordinary_project_world_available(world,actor,p,site,a[\'clock\']-1):','if ordinary_typed_project_world_available(world,actor,p,site,a[\'clock\']-1):'),
])
change('routine_sources.py','7a20b7d00e6dfc66aa373ac1d802f875b600d500',[
 ('''    if any((e.get('ordinary_course_end_basis') or {}).get('source',{}).get('source_kind')=='PERSONALLY_LIVED_DROP_IN' for e in ends):
        from .ordinary_course_formation import cultural_ordinary_project_world_available
        if not cultural_ordinary_project_world_available(world,a,project,process['location'],world['clock']):
            return 'PARTICULAR_CULTURAL_PROJECT_SOURCE_UNAVAILABLE'
''','''    if ((project.get('takeup_evidence') or {}).get('ordinary_course_takeup_basis') is not None
            or any(e.get('ordinary_course_end_basis') is not None for e in ends)):
        from .ordinary_course_formation import ordinary_typed_project_world_available
        if not ordinary_typed_project_world_available(world,a,project,process['location'],world['clock']):
            return 'PARTICULAR_CULTURAL_PROJECT_SOURCE_UNAVAILABLE'
'''),
])
