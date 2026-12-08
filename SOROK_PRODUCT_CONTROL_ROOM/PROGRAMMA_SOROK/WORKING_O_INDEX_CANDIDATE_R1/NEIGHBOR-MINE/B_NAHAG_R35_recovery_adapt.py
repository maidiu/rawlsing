"""Disposable extension of exact B plural proof; only H10 recovery source reader."""
import hashlib,sys
from pathlib import Path
p=Path(sys.argv[1])/'um_sorok_organism'/'historical_recovery_formation.py'
b=p.read_bytes()
if hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!='ead7e0e342ebb02a660a365f0b6735de7593191d':raise ValueError('SOURCE_ID')
s=b.decode();old="""        path=_one([p for p in _get(a,'evidence_paths',[]) if p.get('event')==r['event_ref']
            and p.get('experience_ref')==r['experience_ref'] and p.get('routine_exercise_analytic_only')==r])"""
new="""        from .routine_sources import routine_exercises_on_path
        path=_one([p for p in _get(a,'evidence_paths',[]) if p.get('event')==r['event_ref']
            and p.get('experience_ref')==r['experience_ref']
            and sum(x==r for x in routine_exercises_on_path(a,p))==1])"""
if s.count(old)!=1:raise ValueError('ANCHOR')
p.write_text(s.replace(old,new))
