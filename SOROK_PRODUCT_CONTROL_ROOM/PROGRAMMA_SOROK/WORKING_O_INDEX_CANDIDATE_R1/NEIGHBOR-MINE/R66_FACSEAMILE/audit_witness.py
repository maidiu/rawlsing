"""Read-only independent audit of FAC26 recorded candidate traces. No history or model execution."""
import json,zipfile,hashlib,datetime as dt,sys
from collections import Counter,defaultdict
from pathlib import Path
p=Path(sys.argv[1]);z=zipfile.ZipFile(p);m=json.loads(z.read('MANIFEST26.json'));need=lambda ok,msg:None if ok else (_ for _ in ()).throw(ValueError(msg))
need(hashlib.file_digest(p.open('rb'),'sha256').hexdigest()=='c7d54fbd6184a2116ed35db5d62d8e20eaac4a669881875091b02efcc04e5430','ARCHIVE')
need(len(m)==31 and len(z.namelist())==len(set(z.namelist())) and set(z.namelist())==set(m)|{'MANIFEST26.json'} and z.testzip() is None,'MANIFEST')
for n,v in m.items():b=z.read(n);need(len(b)==v['bytes'] and hashlib.sha256(b).hexdigest()==v['sha256'],n)
agg=Counter();ages=defaultdict(list);examples={};by=[]
def key(e):return (e['clock'][0],e['clock'][1],int(e['id'][1:]))
for n in sorted(x for x in m if x.startswith('horizon26/') and '_central_' in x and '_SPEC_' not in x):
 v=json.loads(z.read(n));trace=v['trace'];idx={e['id']:e for e in trace};acts=defaultdict(list);seen=Counter();c=Counter()
 need(len(idx)==len(trace),'ID_UNIQUENESS')
 for e in trace:
  if e['kind']=='REL_ACT23':
   for b in e['basis']:acts[b].append(e)
 for e in trace:
  if e['kind']!='REL_FIELD23':continue
  c['fields']+=1;a=e['actor'];b=e['source'];q=e['projection26'];w=q['witness'];src=q['source_context'];read=e['read'];court=e['courts26'];changed=court['all_projected_factors_neutral']['course']!=read['course'];performed=bool(acts[e['id']]);c['neutral_changes']+=changed;c['neutral_changes_performed']+=changed and performed
  if not w:continue
  c['witness_fields']+=1;rec=idx[w['receipt']];sign=idx[w['sign']];field=idx[w['own_field']]
  need(rec['actor']==a and rec['source']==b and rec['basis']==[sign['id']] and sign['actor']==b and field['actor']==a and {w['receipt'],w['sign'],w['own_field']}<=set(e['basis']) and all(key(x)<key(e) for x in (rec,sign,field)), 'WITNESS_CHAIN')
  need(w['date']==rec['clock'][0],'WITNESS_DATE');age=(dt.date.fromisoformat(e['clock'][0])-dt.date.fromisoformat(w['date'])).days;need(age>=0,'AGE')
  k='original_context' if src else 'maternal' if a=='MARIAM' else 'other_fallback';ages[k].append(age);c[k]+=1
  seen[(a,b,w['receipt'])]+=1;c['repeat_use']+=seen[(a,b,w['receipt'])]>1
  if src:
   c['original_context_neutral_change']+=changed;c['original_context_neutral_change_performed']+=changed and performed
   for d in (30,90,365,730):
    if age>d:c[f'original_context_age_gt_{d}']+=1;c[f'original_context_changed_performed_age_gt_{d}']+=changed and performed
   if changed and performed:
    ex={'file':n,'field':e['id'],'actor':a,'source':b,'date':e['clock'][0],'witness_date':w['date'],'receipt':w['receipt'],'age_days':age,'selected':read['course'],'neutral':court['all_projected_factors_neutral']['course'],'act':acts[e['id']][0]['id']}
    if age>examples.get('oldest_original_context_performed_change',{}).get('age_days',-1):examples['oldest_original_context_performed_change']=ex
  if a=='MARIAM':
   # Explicit new maternal factor and existing head bonus share same head; dependency count, not proof of double-counted numerical effect.
   edge=any(f.get('adapted',{}).get('edge')=='PARTICULAR_JOIN' for f in q['edge_factors'])
   if edge:
    c['maternal_head_factor_fields']+=1;need(e['actual_head'] in idx,'HEAD')
    head=idx[e['actual_head']];need(head['actor']==a,'HEAD_OWNER')
    c['maternal_head_factor_changed']+=changed;c['maternal_head_factor_changed_performed']+=changed and performed
  # No conclusion about whether present sign, recall or omission is psychologically legitimate.
 c['unique_pair_receipts']=len(seen);agg.update(c);by.append({'file':n,'counts':dict(c)})
summary={k:{'n':len(v),'min':min(v),'median':sorted(v)[len(v)//2],'max':max(v)} for k,v in ages.items() if v}
need(agg['fields']==1995 and agg['witness_fields']==1895 and agg['original_context']==879 and agg['neutral_changes']==226 and agg['neutral_changes_performed']==80,'OWNER_COUNTS')
print(json.dumps({'scope':'Independent raw trace audit only; no source re-execution, calibrated threshold or new FAC trajectory. Ages are diagnostics, not mandatory expiry.','aggregate':dict(agg),'witness_age_days':summary,'examples':examples,'per_file':by},sort_keys=True,indent=2))
