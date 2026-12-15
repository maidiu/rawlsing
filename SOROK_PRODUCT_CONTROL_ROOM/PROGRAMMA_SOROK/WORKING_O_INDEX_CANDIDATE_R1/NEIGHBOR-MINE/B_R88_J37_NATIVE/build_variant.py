"""Disposable-only R88 J37 patch and driver derivation; never edits owner checkout."""
from pathlib import Path
import shutil,hashlib,sys
root=Path(__file__).resolve().parent
src=Path(sys.argv[1]).resolve(); dst=root/'source'
if src==dst:raise ValueError('source and disposable destination coincide')
if not dst.exists():shutil.copytree(src,dst)
p=dst/'um_sorok_organism'/'relational_metabolism.py'
s=p.read_text(); sha=hashlib.sha1(f'blob {len(s.encode())}\0'.encode()+s.encode()).hexdigest()
if sha!='5a6068369eae80d0ff4173e7e9ab3348e3c25448':raise ValueError(('not exact incumbent',sha))
helper=(root.parent/'B_R88_J33_COURT'/'proposal.py').read_text().split('def prior_feeding_basis_with_scope_cut')[0].split('from copy import deepcopy\n')[1].strip().replace('return deepcopy(','return copy(')
marker='def _prior_feeding_form_basis(actor, motif, target, before_event):'
s=s.replace(marker,helper+'\n\n\n'+marker,1)
old="    form_basis={k:copy(f.get(k)) for k in ('id','actor','kind','origin','evidence','enables','content','scope')}\n    return {'form_ref':target"
new="    form_basis={k:copy(f.get(k)) for k in ('id','actor','kind','origin','evidence','enables','content','scope')}\n    scope=scope_at_unique_event_cut(actor,f,before_event)\n    if scope is None:return None\n    form_basis['scope']=scope\n    return {'form_ref':target"
if s.count(old)!=1:raise ValueError('anchor drift')
p.write_text(s.replace(old,new))
d=(root.parent/'B_R88_J36_NATIVE'/'driver.py').read_text();old="require(len(m)==(0 if decision=='scope_change' else 1),('after scope change',m))";new="require(len(m)==1,('after scope change',m));require(m[0]['effects'][0]['mediated_action']==refunction,'refunction retained');f=deepcopy(a);ev=f['forms']['feeding']['origin'][0];f['evidence_paths']=[x for x in f['evidence_paths'] if x.get('event')!=ev];require(not qualified_motifs(f),'shared blocked-path cut');f=deepcopy(a);del f['forms']['feeding'];require(not qualified_motifs(f) if decision!='decline_refunction' else len(qualified_motifs(f))==1,'target form cut exact');require(a['forms']['feeding']['scope']['locations']==(['workshop'] if decision=='scope_change' else ['home']),'present scope preserved')"
if d.count(old)!=1:raise ValueError('driver anchor drift')
(root/'driver.py').write_text(d.replace(old,new))
