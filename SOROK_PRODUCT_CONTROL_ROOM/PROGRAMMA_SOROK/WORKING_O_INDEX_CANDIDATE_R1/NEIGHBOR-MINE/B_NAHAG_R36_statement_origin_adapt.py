"""Detached C71+AG104 proof: exact actor-selected statement origin of regulation.
Only existing statement, reflective-regulation and routine owners; no new store.
"""
import hashlib,sys
from pathlib import Path
base=Path(sys.argv[1])/'um_sorok_organism'
def change(file,sha,edits):
 f=base/file;b=f.read_bytes();git=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
 if git!=sha:raise ValueError('SOURCE_ID '+file+' '+git)
 s=b.decode()
 for old,new in edits:
  if s.count(old)!=1:raise ValueError('ANCHOR '+file+' '+old[:80])
  s=s.replace(old,new)
 f.write_text(s)
change('historical_routine_reorganization.py','7e24beba77e6bc6308613e6cd423d152bd75dbba',[
("def _source_rows(a, event, experience, clock, location):",'''def _statement_origin_actor_standing(a, revision, episode, path):
    """The retained selected desk inquiry is not a project or a world report.

    Actor-local ancestry only. World issuance and later actual application
    independently requalify the exact statement via its existing owner.
    """
    from .prospective_course_statement import notice_ref
    b=revision.get('basis') or {};q=b.get('own_course_statement_basis');own=b.get('own_attempt') or {}
    if type(q) is not dict:return False
    t=b.get('clock');site=b.get('location');aid=_aid(a)
    if type(t) is not int or t<1 or type(site) is not str:return False
    presence='public_notice_visible:'+notice_ref(site)+':'+str(t-1)
    option=stable_id('own_course_statement_inspection',{'actor':aid,'clock':t-1,'presence':presence})
    cue=q.get('statement_cue_ref');e=b.get('event_ref');x=b.get('experience_ref')
    if (own.get('operation')!='INSPECT' or own.get('status')!='PERFORMED' or own.get('selected_project_refs')!=[]
            or own.get('option_ref')!=option or path.get('practical_option_ref')!=option
            or path.get('selected_project_refs')!=[] or episode.get('selected_project_refs')!=[]
            or episode.get('selected_practical_option_ref')!=option
            or type(cue) is not str or cue not in path.get('received_cue_refs',[])
            or cue not in episode.get('received_sign_refs',[])
            or q.get('inspected_at_clock')!=t or q.get('statement_event_ref')!=e
            or q.get('statement_experience_ref')!=x or q.get('course',{}).get('source_ref')!=b.get('routine_ref')
            or q.get('not_current_perception_or_motive') is not True):return False
    signs=[s for s in episode.get('personally_perceived_sign_sources',[]) if s.get('cue_ref')==cue
           and s.get('kind')=='performed_inspect' and s.get('source_actor')==aid]
    parts=[p for p in _get(a,'participation_history',[]) if p.get('actor')==aid and p.get('event_ref')==e
           and p.get('experience_ref')==x and p.get('own_attempted_operation')=='INSPECT'
           and p.get('own_status')=='PERFORMED' and p.get('experienced_clock')==t
           and cue in p.get('received_cue_refs',[])]
    return (len(signs)==len(parts)==1 and parts[0]['id']==q.get('statement_participation_ref')
            ==stable_id('participation',{'actor':aid,'event':e,'experience':x,'operation':'INSPECT'}))


def _statement_source_world_standing(world,a,b):
    """Legacy actor-source rows unchanged; actual statement sources require world."""
    r=_one([r for _,r in _routines(a) if r['id']==b.get('revised_routine_ref')])
    rev=_one([q for q in (r or {}).get('revisions',[]) if q['id']==b.get('revision_ref')])
    if rev is None:return False
    if rev.get('basis',{}).get('own_course_statement_basis') is None:return True
    if world is None or not isinstance(a,dict):return False
    source=world.get('routine_source_registry',{}).get(r['id'],{})
    if source.get('actor')!=_aid(a) or sum(q==rev for q in source.get('revisions',[]))!=1:return False
    from .prospective_course_statement import statement_revision_standing
    try:return statement_revision_standing(world,a,rev)
    except (KeyError,ValueError,TypeError):return False


def method_world_standing(world,a,form,seen=()):
    """Statement-origin descendants retain actor-local AND actual world ancestry."""
    b=form.get('routine_reorganization_basis') or {}
    if not method_standing(a,form) or form['id'] in seen or not _statement_source_world_standing(world,a,b):return False
    parent=b.get('prior_method_ref')
    if parent is None:return True
    old=_get(a,'forms',{}).get(parent)
    return bool(old and method_world_standing(world,a,old,(*seen,form['id'])))


def _source_rows(a, event, experience, clock, location):'''),
("                    or own.get('status')!='PERFORMED' or not own.get('selected_project_refs')):continue", "                    or own.get('status')!='PERFORMED' or (not own.get('selected_project_refs') and b.get('own_course_statement_basis') is None)):continue"),
("                    or earlier[1].get('selected_project_refs')!=own['selected_project_refs']):continue", "                    or earlier[1].get('selected_project_refs')!=own['selected_project_refs']):continue\n            if b.get('own_course_statement_basis') is not None and not _statement_origin_actor_standing(a,rev,*earlier):continue"),
("def possible_regulatory_methods(actor,experience,event_ref):", "def possible_regulatory_methods(actor,experience,event_ref,*,world=None):"),
("        if b['revision_ref'] in existing:continue", "        if b['revision_ref'] in existing or not _statement_source_world_standing(world,actor,b):continue"),
("            if not f or f.get('lifecycle')!='ACTIVE' or not method_standing(actor,f):continue", "            if not f or f.get('lifecycle')!='ACTIVE' or not method_world_standing(world,actor,f):continue"),
("def qualify_method(actor,experience,event_ref,proposal):", "def qualify_method(actor,experience,event_ref,proposal,*,world=None):"),
("    offer=_one([q for q in possible_regulatory_methods(actor,experience,event_ref)", "    offer=_one([q for q in possible_regulatory_methods(actor,experience,event_ref,world=world)"),
])
change('reflective_regulation.py','eb5e3910f291fa6fc1ad1ef11e924442868d962d',[
("                                  allowed_actions):", "                                  allowed_actions,*,world=None):"),
("        method_basis=qualify_method(actor,experience,event_ref,proposal)","        method_basis=qualify_method(actor,experience,event_ref,proposal,world=world)"),
])
change('development.py','43c1ce49485a44f2c5619739e2230544be8c0567',[
("def admit(actor,experience,event_ref,candidates,*,issued_trial=None,", "def admit(actor,experience,event_ref,candidates,*,world=None,issued_trial=None,"),
("def _admit_in_place(actor,experience,event_ref,candidates,*,issued_relation_revisions=", "def _admit_in_place(actor,experience,event_ref,candidates,*,world=None,issued_relation_revisions="),
("result=_admit_in_place(candidate_actor,experience,event_ref,candidates,issued_relation_revisions=", "result=_admit_in_place(candidate_actor,experience,event_ref,candidates,world=world,issued_relation_revisions="),
("receipt=acquire_reflective_regulation(actor,experience,event_ref,c,ACTIONS)", "receipt=acquire_reflective_regulation(actor,experience,event_ref,c,ACTIONS,world=world)"),
])
change('runtime.py','50085a5b916e7e4845aa1af8666e5a130c8809b0',[
("if (regulatory_methods:=possible_regulatory_methods(actors[aid],experience,objective_ref)) else {}),", "if (regulatory_methods:=possible_regulatory_methods(actors[aid],experience,objective_ref,world=world)) else {}),"),
("                                    issued_trial=issued_trial,issued_relation_revisions=", "                                    world=world,issued_trial=issued_trial,issued_relation_revisions="),
])
change('routine_sources.py','c6de15614cd6f14e8fd244c027ce90b9552ed9aa',[
("    # This is internal analyst provenance, not a new visible actor cue.\n    src.setdefault('revisions',[]).append(copy(rev))", """    if rev.get('regulatory_method_ref') is not None:
        from .historical_routine_reorganization import method_world_standing
        form=actor.get('forms',{}).get(rev['regulatory_method_ref'])
        if not form or not method_world_standing(world,actor,form):raise ValueError('LIVED_ROUTINE_METHOD_WORLD_BASIS_DIVERGENCE')
    # This is internal analyst provenance, not a new visible actor cue.
    src.setdefault('revisions',[]).append(copy(rev))"""),
])
