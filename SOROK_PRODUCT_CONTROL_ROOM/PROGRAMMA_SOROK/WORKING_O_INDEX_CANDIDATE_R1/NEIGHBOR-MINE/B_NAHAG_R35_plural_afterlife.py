"""Extend exact earlier compound witness without changing organism code."""
import hashlib,sys
from pathlib import Path
base=Path(sys.argv[1]).read_bytes()
if hashlib.sha256(base).hexdigest()!='23bce88111c0b3f274f12d4de18e30811387fc16808298ff3ac3acc6f831256e':raise ValueError('BASE_SCRIPT_SHA')
s=base.decode()
def replace(old,new):
    global s
    if s.count(old)!=1:raise ValueError('AMBIGUOUS_REPLACE '+old[:80])
    s=s.replace(old,new)
replace("        if task=='actor_attempt':\n            for q", """        if task=='actor_attempt':
            if ctl['phase']=='form' and p['actor']['id']=='mother':
                refs={'plural':['own-meals','care-through-meals'],'reverse':['care-through-meals','own-meals'],'other':['care-through-meals'],'none':[]}.get(mode)
                if refs is not None:return {'task':task,'action':'EAT',**({'project_ids':refs} if refs else {})}
            for q""")
replace("'id':'own-meals','object':'own nourishment','means':['EAT'],'status':'active'},{'id':'recovery'", "'id':'own-meals','object':'own nourishment','means':['EAT'],'status':'active'},{'id':'care-through-meals','object':'remain able to provide care','means':['EAT'],'status':'active'},{'id':'recovery'")
replace("            actor=r.ledger.actor('mother')[1];forms=[", "            actor=r.ledger.actor('mother')[1];focal={'body':deepcopy(actor['body']),'food':r.ledger.world()[1]['holdings']['mother']['food'],'path':deepcopy(actor['evidence_paths'][-1]),'histories':{p['id']:deepcopy(p.get('operational_history',[])) for p in actor['projects'] if p['id'] in ('own-meals','care-through-meals')}};forms=[")
replace("return {'later_course':last", "return {'focal':focal,'later_course':last")
start=s.index('results=[arm(stock,mode)')
s=s[:start]+'''results=[arm(0,mode) for mode in ('single','plural','reverse','other','none','abstain')]
for row in results:
    mode=row['mode'];expected=mode=='single'
    T.assertEqual(bool(row['forms']),expected)
    T.assertEqual(bool(row['new_revision']),expected)
    T.assertEqual(bool(row['offers']),mode in ('single','abstain'))
    T.assertEqual(row['later_course']['own_modeled_hours'],1. if expected else 2.)
    T.assertEqual(row['focal']['body'],results[0]['focal']['body'])
    T.assertEqual(row['focal']['food'],results[0]['focal']['food'])
print(json.dumps(results,sort_keys=True,indent=2))
'''
exec(compile(s,'<exact-derived-compound-witness>','exec'),{'__name__':'__main__'})
