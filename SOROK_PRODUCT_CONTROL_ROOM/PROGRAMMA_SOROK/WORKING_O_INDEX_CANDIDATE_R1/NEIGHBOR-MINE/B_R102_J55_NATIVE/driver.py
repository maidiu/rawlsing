"""Exact C29 + separately applied narrow projection variant; actual matched lives."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json,sys
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider
from um_sorok_organism.types import digest
from tests.test_ag104r_remunerated_cultural_course import RemuneratedCulturalCourse

def require(ok,why):
    if not ok:raise RuntimeError(why)

def dicts(x):
    if isinstance(x,dict):
        yield x
        for v in x.values():yield from dicts(v)
    elif isinstance(x,list):
        for v in x:yield from dicts(v)

orig=CallbackLLMProvider.propose; verify=ConstitutiveRuntime.verify
variant=sys.argv[1]=='variant'
for mode in ('wagecare_withhold','wagecare_both','wagecare_decline'):
    observed={'raw':0,'withheld':0,'personal':[],'native':None,'end':None}
    def intercept(self,task,packet):
        if packet.get('actor',{}).get('id')=='a':
            for q in dicts(packet):
                if 'objective_remunerated_acquisition' in q:
                    s=q['objective_remunerated_acquisition']
                    observed['raw']+=int('contribution' in s)
                    observed['withheld']+=int(s.get('audit_only_details_withheld') is True)
                    if q.get('work',{}).get('received_payment_amounts'):
                        observed['personal'].append(q['work']['received_payment_amounts'])
                if variant:require(q.get('not_actor_causal_knowledge_or_current_contract') is not True,'raw typed analyst receipt in actual model packet')
        return orig(self,task,packet)
    def end(self,*args,**kw):
        out=verify(self,*args,**kw);a=self.ledger.actor('a')[1];w=self.ledger.world()[1]
        b=(a['forms'].get('wage-care',{}).get('historical_formation') or {}).get('work_care_basis')
        if b:
            receipt=b['objective_remunerated_acquisition'];require('contribution' in receipt,'native receipt must remain full')
            observed['native']=digest(receipt)
        observed['end']={'actor':digest(a),'world':digest(w),'events':out['events'],'valid':out['valid']}
        return out
    with TemporaryDirectory() as d,patch.object(CallbackLLMProvider,'propose',intercept),patch.object(ConstitutiveRuntime,'verify',end):
        RemuneratedCulturalCourse().arm(Path(d)/'life.db',mode)
    require(observed['end']['valid'],'native ledger valid')
    formed=mode!='wagecare_decline'
    require(bool(observed['native'])==formed,'actual native acquired basis')
    require(bool(observed['personal'])==formed,'actual received personal pay conserved')
    require((observed['raw']==0 if variant else bool(observed['raw'])==formed),'actual typed receipt visibility')
    require(bool(observed['withheld'])==(variant and formed),'scoped projected view')
    print(json.dumps({'mode':mode,'raw':observed['raw'],'withheld':observed['withheld'],'personal':digest(observed['personal']),
                      'personal_rows':len(observed['personal']),'native':observed['native'],'end':observed['end']},sort_keys=True,separators=(',',':')),flush=True)
