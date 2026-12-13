import json,sys
from copy import deepcopy
from um_sorok_organism import expectation_afterlife as e
from um_sorok_organism.types import digest
a=json.load(open(sys.argv[1]));initial=digest(a)
if initial!='7682999454b595d9a9ca41aae727a45dbdab0b7f108d19713bd7abe88e3ec8a7':raise ValueError('wrong actor')
rs=sorted([r for x in a['expectations'] for r in x.get('course_value_revisions',[])],key=lambda r:r['basis']['clock'])
carriers=lambda:[(x,f) for x in a['expectations'] for f in x.get('affective_organizations',[]) if f.get('basis',{}).get('singing_course_context')]
def view(c):
 return [e._course_revision_prefix(a,x,f,before_clock=c) for x,f in carriers()]
def ck(b,msg):
 if not b:raise ValueError(msg)
rows=[]
for r in rs:
 c=r['basis']['clock'];before=view(c);after=view(c+1)
 ck(sum(map(len,after))==sum(map(len,before))+1,'strict cutoff')
 ck(r['id'] not in {x['id'] for prefix in before for x in prefix} and r['id'] in {x['id'] for prefix in after for x in prefix},'boundary')
 rows.append({'clock':c,'before':digest(before),'after':digest(after)})
base=view(None);base_source=e.exercised_affect_source_rows(a,'home',92)
# Duplicate receipt, altered dependency, and later revision deletion tested
# on the same owner identity. No cache survives a separate call.
path=a['evidence_paths'];ev=rs[1]['basis']['related_exercised_affect_use']['event_ref'];first=next(x for x in path if x['event']==ev)
a['evidence_paths']=path+[deepcopy(first)];rows.append({'duplicate_path':digest(view(None))});ck(sum(map(len,view(None)))==1,'duplicate receipt accepted');a['evidence_paths']=path;ck(view(None)==base,'duplicate restore')
u=rs[1]['basis']['related_exercised_affect_use'];old=u['as_of_clock'];u['as_of_clock']=old+1;rows.append({'changed_cutoff':digest(view(None))});ck(sum(map(len,view(None)))==1,'wrong as-of accepted');u['as_of_clock']=old;ck(view(None)==base,'cutoff restore')
# Returned source rows are mutable caller-owned objects; mutating an old
# result cannot authorize or poison a later independent read.
old_digest=digest(base_source);base_source[0]['id']='forged';ck(digest(e.exercised_affect_source_rows(a,'home',92))==old_digest,'returned object poisoned next read')
ck(digest(a)==initial,'source mutated');ck(not hasattr(e,'_course_read_scope') or e._course_read_scope.get() is None,'scope escaped')
print(json.dumps(rows,sort_keys=True,indent=2))
