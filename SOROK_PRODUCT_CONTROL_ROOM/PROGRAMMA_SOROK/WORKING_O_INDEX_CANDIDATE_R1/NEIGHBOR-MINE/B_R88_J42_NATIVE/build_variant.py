"""Disposable extension of historical scope conservation to relocated typed history."""
from pathlib import Path
import shutil,hashlib,sys
root=Path(__file__).resolve().parent;src=Path(sys.argv[1]).resolve();dst=root/'source'
if dst==src:raise ValueError('owner checkout forbidden')
if not dst.exists():shutil.copytree(src,dst)
p=dst/'um_sorok_organism'/'relational_metabolism.py';s=p.read_text();sha=hashlib.sha1(f'blob {len(s.encode())}\0'.encode()+s.encode()).hexdigest()
if sha!='d640860331d592ea493d9e13cbf850515cd0d28c':raise ValueError(('not J40 variant',sha))
old="    target=actor.get('forms',{}).get(effect.get('target'),{});scope=target.get('scope',{})\n    recipient=scope.get('counterpart')"
new="    target=actor.get('forms',{}).get(effect.get('target'),{});scope=scope_at_unique_event_cut(actor,target,event)\n    if scope is None:return None\n    recipient=scope.get('counterpart')"
if s.count(old)!=1:raise ValueError('lifecycle scope anchor drift')
s=s.replace(old,new)
a=s.index('def _cross_context_feed_basis(');b=s.index('def _care_relocation_received_cue_basis(',a)
q=s[a:b];old="    f=actor.get('forms',{}).get(target,{})\n    if (f.get('actor')!=actor['id']"
new="    f=actor.get('forms',{}).get(target,{})\n    scope=scope_at_unique_event_cut(actor,f,event)\n    if (f.get('actor')!=actor['id']"
if q.count(old)!=1:raise ValueError('relocation form anchor drift')
q=q.replace(old,new).replace("or f.get('enables')!=['FEED'] or f.get('scope')!={'locations':[site],'counterpart':recipient}","or f.get('enables')!=['FEED'] or scope!={'locations':[site],'counterpart':recipient}")
old="    form_basis={k:copy(f.get(k)) for k in ('id','actor','kind','origin','evidence','enables','content','scope')}\n    return"
if q.count(old)!=1:raise ValueError('relocation digest anchor drift')
q=q.replace(old,old.replace('\n    return',"\n    form_basis['scope']=scope\n    return"))
p.write_text(s[:a]+q+s[b:])
d=(root.parent/'B_R88_J41_NATIVE'/'driver.py').read_text();old="require(len(m)==(0 if decision=='scope_change' else 1),('later scope',m))";new="require(len(m)==1,('later scope',m));require(m[0]['locations']==['workshop'] and m[0]['cue_terms']==['material_food_given'],'historical relocation retained');f=deepcopy(a);ev=f['forms']['local_feeding']['origin'][0];f['evidence_paths']=[x for x in f['evidence_paths'] if x.get('event')!=ev];require(not qualified_motifs(f),'local source cut')"
if d.count(old)!=1:raise ValueError('driver anchor drift')
(root/'driver.py').write_text(d.replace(old,new))
