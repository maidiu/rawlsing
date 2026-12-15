from copy import deepcopy as copy
from pathlib import Path
import json
from proposal import project_work_care_analyst_receipts as project, project_work_care_without_receipt_identity as noid

def check(label, actual, expected):
    if actual!=expected:raise RuntimeError((label,actual,expected))
    print(label,repr(actual))

def packet(kind):
    rec={'id':'worldreceipt-'+kind,'source_ref':'same-basis','not_actor_accessible_account_or_current_work_permission':True,'settlements':[{'settlement_kind':kind,'material_claim_digest':kind+str(i),'material_claim_ref':i+1} for i in range(3)]}
    form={'id':'F','kind':'TENSION','content':'I need to care after work','historical_formation':{'event':'care3','work_care_basis':{'id':'same-basis','objective_settlements':rec,'prior_episode_refs':['w0','c0','w1','c1','w2']}}}
    return {'actor_forms':{'F':copy(form)},'situated':{'recruited':[copy(form)],'readset':['F','same-basis',rec['id']]},'options':[{'option_id':'native-selection','meaning':'care'}],'edge_evidence':{'historical_formation':copy(form['historical_formation'])},'received':[]}

p,u,t=map(packet,['PAID','UNPAID','PARTIAL_PAYMENT']);original=copy(p)
for x in (p,u,t):
    y=project(x);z=noid(x);text=json.dumps(y);txt2=json.dumps(z)
    check('hidden settlement class absent', 'settlement_kind' in text,False)
    check('raw material digest absent', 'material_claim_digest' in text,False)
    check('native option retained',y['options'],x['options'])
    check('ordinary historical basis retained',y['actor_forms']['F']['historical_formation']['work_care_basis']['prior_episode_refs'],['w0','c0','w1','c1','w2'])
    check('receipt handle absent in stricter variant','worldreceipt-' in txt2,False)
check('identity-preserving variant still distinguishable',project(p)==project(u),False)
check('strict typed projection makes matched hidden books identical',noid(p)==noid(u)==noid(t),True)
check('owner records unchanged',p,original)
know=copy(u);know['received']=[{'kind':'own_wage_receipt','actual_paid':0,'wage_unpaid':10}]
check('actually received wage knowledge survives',noid(know)['received'],know['received'])
check('actual wage receipt may differentiate same form',noid(know)==noid(u),False)
ordinary={'historical_formation':{'received_signs':[{'kind':'performed_speak','words':'work paid'}]},'objective_settlements':{'unrelated':'not H13'}}
check('unrelated historical record unchanged',project(ordinary),ordinary)
y=noid(p);y['options'][0]['meaning']='changed';check('projection cannot mutate owner packet',p,original)
