"""Detached C90 narrow unaddressed WORK plural formed-course receipt conservation."""
import hashlib,sys
from pathlib import Path
root=Path(sys.argv[1])/'um_sorok_organism'
def change(name,expected,edits):
 p=root/name;b=p.read_bytes();h=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
 if h!=expected:raise ValueError('SOURCE_ID '+name+' '+h)
 s=b.decode()
 for old,new in edits:
  if s.count(old)!=1:raise ValueError('ANCHOR '+name+' '+old[:80])
  s=s.replace(old,new)
 p.write_text(s)
change('runtime.py','c420aa0f392daf6a443193bf68378eb805d367b4',[
('''            formed_courses=[q for q in pre_event_formed_courses.get(aid,[])
                if personally_done and personally_done.get('status')=='PERFORMED'
                and own_selection['status']=='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
                and q['operation']==own and q['project_ref'] in own_selection.get('project_ids',
                    [own_selection.get('project_id')])]''','''            formed_refs=own_selection.get('project_ids',[own_selection.get('project_id')])
            formed_purpose=own_selection['status']
            formed_selection=actor_attempt.practical_selection if personally_done and actor_attempt is not None else {}
            plural_formed=(own=='WORK' and formed_purpose=='ACTOR_POLICY_SELECTED_MULTIPLE_PROJECT_COURSES'
                and 2<=len(formed_refs)<=8 and len(set(formed_refs))==len(formed_refs)
                and formed_selection.get('selected_project_refs')==formed_refs
                and formed_selection.get('world_request')=={'operation':'WORK','addressed_party_ref':None,'material_object_ref':None}
                and formed_selection.get('option_id')==stable_id('joint_practical_option',{'actor':aid,
                    'clock':formed_selection.get('as_of_clock'),'action':'WORK','projects':sorted(formed_refs)}))
            formed_courses=[({**q,'selected_project_refs':copy(formed_refs),'joint_option_ref':formed_selection['option_id']}
                if plural_formed else q) for q in pre_event_formed_courses.get(aid,[])
                if personally_done and personally_done.get('status')=='PERFORMED'
                and (formed_purpose=='ACTOR_POLICY_SELECTED_PROJECT_COURSE' or plural_formed)
                and q['operation']==own and q['project_ref'] in formed_refs]''')])
change('historical_formation.py','b51c60c0cc4850e61f161e05b2f695a225b3d283',[
('''        if (not path or path.get('purpose_status')!='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
                or path.get('selected_project_refs')!=ids or not path.get('practical_option_ref')
                or path['practical_option_ref']!=ep.get('selected_practical_option_ref')):continue
        for pid in ids:''','''        if (not path or path.get('selected_project_refs')!=ids or not path.get('practical_option_ref')
                or path['practical_option_ref']!=ep.get('selected_practical_option_ref')):continue
        purpose=path.get('purpose_status');plural=purpose=='ACTOR_POLICY_SELECTED_MULTIPLE_PROJECT_COURSES'
        if plural:
            # A selected set, not a list of merely available purposes. Only
            # the tested unaddressed, non-object WORK scope is generalized.
            if (op!='WORK' or type(ids) is not list or not 2<=len(ids)<=8
                    or any(type(x) is not str for x in ids) or len(set(ids))!=len(ids)
                    or ep.get('selected_addressed_party_ref') is not None or ep.get('selected_material_object_ref') is not None
                    or path['practical_option_ref']!=stable_id('joint_practical_option',{'actor':aid,'clock':ep['clock']-1,
                        'action':op,'projects':sorted(ids)}) or not performed_episode(view,ep)):continue
            complete=True
            for pid in ids:
                p=_unique([p for p in projects if p.get('id')==pid])
                if not p or op not in p.get('means',[]):complete=False;break
                own=_unique([a for a in p.get('operational_history',[]) if a.get('event')==ev
                    and a.get('project')==pid and a.get('operation')==op and a.get('performed_status')=='PERFORMED'
                    and a.get('selected_at_actor_attempt') is True and a.get('intent_attribution')==purpose])
                felt=_unique([a for a in p.get('lived_attempt_history',[]) if a.get('event')==ev
                    and a.get('project')==pid and a.get('attempted_operation')==op and a.get('felt')=='SOMATIC_ATTEMPT_ONLY'])
                if not own or not felt or not set(felt.get('accessible_cue_refs',[]))&set(path.get('received_cue_refs',[]))&set(ep.get('received_sign_refs',[])):
                    complete=False;break
            if not complete:continue
        elif purpose!='ACTOR_POLICY_SELECTED_PROJECT_COURSE':continue
        for pid in ids:'''),
("                    or w.get('not_policy_reason_or_self_knowledge') is not True):continue", "                    or w.get('not_policy_reason_or_self_knowledge') is not True\n                    or (plural and (w.get('selected_project_refs')!=ids or w.get('joint_option_ref')!=path['practical_option_ref']\n                        or w['at_choice_clock']!=ep['clock']-1))):continue"),
("and a.get('selected_at_actor_attempt') is True and a.get('intent_attribution')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE'])\n            felt=", "and a.get('selected_at_actor_attempt') is True and a.get('intent_attribution')==purpose])\n            felt=")])
