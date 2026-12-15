"""Disposable C17 receiving trial for M1 4a0b1cd4 selected issued witness delta.
Preserve C17 scope/recontact and other later owners; never edit owner checkout.
"""
from pathlib import Path
import shutil,hashlib,sys
root=Path(__file__).resolve().parent;src=Path(sys.argv[1]).resolve();dst=root/'source'
if dst==src or dst.exists():raise ValueError('fresh disposable destination required')
rel='um_sorok_organism/'
def git(s):return hashlib.sha1(f'blob {len(s.encode())}\0'.encode()+s.encode()).hexdigest()
def replace(s,old,new):
    if s.count(old)!=1:raise ValueError(('source overlap',old[:100]))
    return s.replace(old,new,1)
s=(src/(rel+'slow_recurrence.py')).read_text();h=(src/(rel+'historical_formation.py')).read_text()
if git(s)!='2b4f3a4e797de30ec80868f921aaff428a08eae6' or git(h)!='1df36ccdb8e05d98e0ef0c551a0ccd278e96532e':raise ValueError('not exact C17')
s=replace(s,'def possible_symbolic_recognitions(actor,experience,event):','def possible_symbolic_recognitions(actor,experience,event,*,only_targets=None,sign_ref=None):')
s=replace(s,"        out.extend(symbolic_recognition_sources(actor,event,experience['ref'],q.get('spoken_text'),q.get('id')))\n    return out[:4]", """        if sign_ref is not None and q.get('id')!=sign_ref:continue
        out.extend(symbolic_recognition_sources(actor,event,experience['ref'],q.get('spoken_text'),q.get('id'),only_targets=only_targets))
    return out[:4] if sign_ref is None else out


def _selected_symbolic_recognition_matches(b,refs,fresh):
    \"\"\"Exact receipt and chosen targets, independent of the bounded roster.\"\"\"
    if (not isinstance(b,dict)
            or b.get('id')!=stable_id('symbolic_recognition_source',{k:v for k,v in b.items() if k!='id'})
            or not isinstance(b.get('targets'),list) or not 1<=len(b['targets'])<=4
            or any(not isinstance(q,dict) or not isinstance(q.get('form_ref'),str) for q in b['targets'])
            or not isinstance(refs,list) or not refs or any(not isinstance(r,str) for r in refs)
            or len(refs)!=len(set(refs))):return False
    targets={q['form_ref']:q for q in b['targets']}
    if len(targets)!=len(b['targets']) or not set(refs)<=targets.keys() or len(fresh)!=1:return False
    live=fresh[0]
    return ({k:v for k,v in live.items() if k not in ('id','targets')}==
            {k:v for k,v in b.items() if k not in ('id','targets')}
            and {q['form_ref']:q for q in live['targets']}=={ref:targets[ref] for ref in refs})


def _issued_basis(issued,ref):
    matches=[b for b in issued if isinstance(b,dict) and b.get('id')==ref]
    return matches[0] if len(matches)==1 else None


def requalify_issued_symbolic_recognition(actor,experience,event,issued,ref,source_refs):
    \"\"\"The runtime issuer owns the offer; local admission rechecks selection.

    Unchosen alternatives and unrelated earlier signs cannot displace a
    selected valid source. This does not create a new offer or authorize a
    world-severed selected form (runtime world ancestry gate remains).
    \"\"\"
    b=_issued_basis(issued,ref)
    if (not b or b.get('event_ref')!=event or b.get('experience_ref')!=experience.get('ref')
            or not isinstance(b.get('current_sign_ref'),str)
            or not isinstance(source_refs,list) or not source_refs
            or any(not isinstance(r,str) for r in source_refs)):return None
    fresh=possible_symbolic_recognitions(actor,experience,event,only_targets=set(source_refs),
                                         sign_ref=b['current_sign_ref'])
    return b if _selected_symbolic_recognition_matches(b,source_refs,fresh) else None""")
a=s.index('    if (not isinstance(b,dict)',s.index('def symbolic_recognition_standing('));z=s.index("    links=formation.get('reconstitutive_source_links',[])",a)
s=s[:a]+'''    if (not isinstance(b,dict) or b.get('event_ref')!=formation.get('event')
            or b.get('experience_ref')!=formation.get('experience_ref')):return False
    refs=formation.get('source_form_refs',[])
    if (not isinstance(refs,list) or not refs or any(not isinstance(ref,str) for ref in refs)):return False
    fresh=symbolic_recognition_sources(owner,b['event_ref'],b['experience_ref'],b.get('received_words'),
                                      b.get('current_sign_ref'),only_targets=set(refs))
    if not _selected_symbolic_recognition_matches(b,refs,fresh):return False
    targets={q['form_ref']:q for q in b['targets']}
'''+s[z:]
s=replace(s,'def symbolic_participation_standing(owner,form,formation):','''def requalify_issued_symbolic_participation(actor,experience,event,issued,ref):
    \"\"\"Exact issued witness; do not repeat a bounded offer search at admission.\"\"\"
    b=_issued_basis(issued,ref)
    if (not b or b.get('event_ref')!=event or b.get('experience_ref')!=experience.get('ref')
            or experience.get('actor')!=actor['id'] or experience.get('status')!='PERFORMED'
            or experience.get('participated') is not True):return None
    return b if symbolic_participation_sources(actor,event,experience['ref'],expected=b)==[b] else None


def symbolic_participation_standing(owner,form,formation):''')
h=replace(h,"""        from .slow_recurrence import possible_symbolic_participations
        symbolic_participation=_unique([q for q in possible_symbolic_participations(actor,experience,event_ref)
                            if q['id']==basis['symbolic_participation_basis_ref']])
        require(symbolic_participation is not None and symbolic_participation in issued_symbolic_participations,""","""        from .slow_recurrence import requalify_issued_symbolic_participation
        symbolic_participation=requalify_issued_symbolic_participation(actor,experience,event_ref,
                            issued_symbolic_participations,basis['symbolic_participation_basis_ref'])
        require(symbolic_participation is not None,""")
h=replace(h,"""        from .slow_recurrence import possible_symbolic_recognitions
        recognition=_unique([q for q in possible_symbolic_recognitions(actor,experience,event_ref)
                            if q['id']==basis['symbolic_recognition_basis_ref']])
        require(recognition is not None and recognition in issued_symbolic_recognitions,""","""        from .slow_recurrence import requalify_issued_symbolic_recognition
        recognition=requalify_issued_symbolic_recognition(actor,experience,event_ref,
                            issued_symbolic_recognitions,basis['symbolic_recognition_basis_ref'],source_refs)
        require(recognition is not None,""")
shutil.copytree(src,dst);(dst/(rel+'slow_recurrence.py')).write_text(s);(dst/(rel+'historical_formation.py')).write_text(h)
print(git(s),git(h))
