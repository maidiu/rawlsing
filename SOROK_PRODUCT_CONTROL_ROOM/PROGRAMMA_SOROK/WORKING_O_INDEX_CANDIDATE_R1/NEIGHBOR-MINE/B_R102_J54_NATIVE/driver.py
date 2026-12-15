"""Native C29 remunerated-culture/care provider-boundary witness, no owner edits."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
from um_sorok_organism.semantics import CallbackLLMProvider
from tests.test_ag104r_remunerated_cultural_course import RemuneratedCulturalCourse

def require(ok,why):
    if not ok:raise RuntimeError(why)

def iterrows(x,p=()):
    if isinstance(x,dict):
        yield p,x
        for k,v in x.items():yield from iterrows(v,p+(k,))
    elif isinstance(x,list):
        for i,v in enumerate(x):yield from iterrows(v,p+(str(i),))

orig=CallbackLLMProvider.propose
for mode in ('wagecare_withhold','wagecare_decline'):
    seen={'actor_attempt':0,'development':0,'expression':0,'prospective_course_election':0}; private=[]; personal=[]
    def intercept(self,task,packet):
        if packet.get('actor',{}).get('id')=='a':
            for p,q in iterrows(packet):
                if 'objective_remunerated_acquisition' in q:
                    seen[task]=seen.get(task,0)+1
                    s=q['objective_remunerated_acquisition'];source=s.get('contribution',{})
                    private.append({'task':task,'path':'.'.join(p),'private_keys':sorted(k for k in source if k in ('claim_digest','allocation_ref','period_ref','contract_ref','dose_ref')),
                                    'receipt_marker':s.get('not_actor_causal_knowledge_or_current_contract') is True})
                    if q.get('work',{}).get('received_payment_amounts'):
                        personal.append(q['work']['received_payment_amounts'])
        return orig(self,task,packet)
    with TemporaryDirectory() as d, patch.object(CallbackLLMProvider,'propose',intercept):
        RemuneratedCulturalCourse().arm(Path(d)/'life.db',mode)
    if mode=='wagecare_withhold':
        require(seen['actor_attempt']>0,'actual later actor packet with native wage/care form')
        require(seen['development']>0,'actual later development packet')
        require(any(x['receipt_marker'] and len(x['private_keys'])>=3 for x in private),'typed audit detail not projected')
        require(bool(personal),'separate actor-local received payment amounts')
    else:require(not private,'declined formation lacks formed receipt')
    print(json.dumps({'mode':mode,'seen':seen,'private_path_examples':sorted({(x['task'],x['path'],','.join(x['private_keys'])) for x in private})[:12],
                      'personal_received_payment':bool(personal),'fixture_assertions_passed':True},sort_keys=True,separators=(',',':')),flush=True)
