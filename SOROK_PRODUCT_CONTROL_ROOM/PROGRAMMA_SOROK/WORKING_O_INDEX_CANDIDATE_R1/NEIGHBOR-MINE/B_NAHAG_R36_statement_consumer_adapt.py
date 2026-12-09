"""Requalify statement-origin method at existing routine-revision offer and admission."""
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
change('historical_routine_reorganization.py','fab225a172048fb066db044eace85dffbaa6524b',[
('def available_methods(actor,basis):','def available_methods(actor,basis,*,world=None):'),
('                or not method_standing(actor,f)):continue','                or not method_world_standing(world,actor,f)):continue'),
])
change('routine_sources.py','4fca2af3b28b91a65ef6ed3916bc600c14c8723e',[
('def possible_routine_revisions(actor,experience,event_ref):','def possible_routine_revisions(actor,experience,event_ref,*,world=None):'),
('methods=available_methods(actor,basis)','methods=available_methods(actor,basis,world=world)'),
('def admit_routine_revision(actor,experience,event_ref,candidate):','def admit_routine_revision(actor,experience,event_ref,candidate,*,world=None):'),
('offers=possible_routine_revisions(actor,experience,event_ref)','offers=possible_routine_revisions(actor,experience,event_ref,world=world)'),
])
change('development.py','6ad22ed1b6fbae1dcb9d99ebdc505f9b77d5f465',[
('admit_routine_revision(actor,experience,event_ref,c)','admit_routine_revision(actor,experience,event_ref,c,world=world)'),
])
change('runtime.py','7dc0354dda853669ea4d7cd781bdecbeb53abd43',[
('if (routine_revisions:=possible_routine_revisions(\n                       actors[aid],experience,objective_ref))','if (routine_revisions:=possible_routine_revisions(\n                       actors[aid],experience,objective_ref,world=world))'),
])
