"""Actual obstruction/reopening projected native nonempty wire and receipt inspection.
Reuses the exact B reopening fixture derivative, not native source edits.
"""
import hashlib,json,tempfile
from pathlib import Path
from um_sorok_organism.types import copy
from um_sorok_organism.live_psychological_llm import ExplicitJSONLLMProvider,expand_actor_wire_request
from um_sorok_organism.inference_handoffs import InferenceProfile
p=Path(__file__).with_name('native_reopening_afterlife.py');raw=p.read_bytes()
if hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()!='a3a70bb3c5633d762d0b8e64ea4773759cda4ad2':raise RuntimeError('B fixture derivative mismatch')
base={'__file__':__file__,'__name__':'base_fixture'}
exec(compile(raw.decode().split("ns={'__name__':'reopening_derivative'",1)[0],str(p),'exec'),base)
PROFILE=InferenceProfile('DEEPSEEK','deepseek-flash','https://api.deepseek.com/chat/completions','DEEPSEEK_CHAT',effort='max',thinking='enabled',actor_attempt_scaffold=True,development_scaffold=True,live_situated_reuse=True)
AUDIT=[];WIRE=[]
def ck(v,m):
    if not v:raise AssertionError(m)
def walk(x,path=()):
    if isinstance(x,dict):
        yield path,x
        for k,v in x.items():yield from walk(v,path+(k,))
    elif isinstance(x,list):
        for i,v in enumerate(x):yield from walk(v,path+(i,))
def inspect_packet(mode,stage,task,p):
    all_rows=list(walk(p));markers={}
    for path,v in all_rows:
        if v.get('audit_only_details_withheld') is True:
            ck(set(v)=={'id','audit_only_details_withheld'},('unexpected marker',path))
            key=path[-1];markers[key]=markers.get(key,0)+1
        if v.get('not_actor_accessible_account_or_current_work_permission') is True or v.get('not_actor_knowledge_of_hidden_cause') is True:
            ck(not any(k in v for k in ('settlements','obstruction_digest','material_claim_digest')),('full analyst receipt',path,sorted(v)))
    AUDIT.append({'mode':mode,'stage':stage,'task':task,'markers':markers})
def native_mock_wire(mode,stage,task,p,q):
    original=copy(p);candidates=q['candidates']
    def transport(w):
        decoded=expand_actor_wire_request(json.loads(w['messages'][-1]['content']))['actor_source_packet']
        ck(decoded==original,'wire mismatch')
        inspect_packet(mode,stage,'mock_wire',decoded)
        WIRE.append({'mode':mode,'stage':stage,'kinds':[c['kind'] for c in candidates]})
        return {'choices':[{'finish_reason':'stop','message':{'content':json.dumps({'task':task,'decisions':[{'candidate':c} for c in candidates]})}}]}
    provider=ExplicitJSONLLMProvider(inference_profile=PROFILE,model=PROFILE.model,endpoint=PROFILE.endpoint,api_key='not-a-key',allow_private_actor_data=True,transport=transport,compact_task_prompt=True,compact_exact_packet=True,compact_structured_packet=True,completion_token_limit=1024,completion_limit_field='max_tokens')
    result=provider.propose(task,p)
    ck(result['candidates']==candidates and p==original,'candidate or packet changed')
    return result
base['subst']("        svc=ValidatingSemanticService(CallbackLLMProvider(policy))\n        rt=ConstitutiveRuntime(str(path),semantic=svc)\n        try:\n            w=blank_world();w['accounts']['workshop_steward']=0. if mode=='unpaid' else 100.","""        def audit_policy(task,p):
            q=policy(task,p)
            if task in ('actor_attempt','development') and p['actor']['id']=='mother':
                stage='reopening' if state.get('reopening') else 'obstruction' if state.get('obstruction') else 'terminal_care' if state.get('terminal_care') else 'ordinary'
                inspect_packet(mode,stage,task,p)
                if task=='development' and stage in ('obstruction','reopening'):
                    return native_mock_wire(mode,stage,task,p,q)
            return q
        svc=ValidatingSemanticService(CallbackLLMProvider(audit_policy))
        rt=ConstitutiveRuntime(str(path),semantic=svc)
        try:
            w=blank_world();w['accounts']['workshop_steward']=0. if mode=='unpaid' else 100.""")
ns={'__name__':'wire_derivative','RESULTS':[],'inspect_packet':inspect_packet,'native_mock_wire':native_mock_wire}
exec(compile(base['s'],str(base['p']),'exec'),ns)
for mode in ('obstruction_reopening','obstruction_reopening_decline'):
    with tempfile.TemporaryDirectory() as d:ns['WorkCareLife']().recurrent_arm(Path(d)/'life.db',mode)
a,b=ns['RESULTS']
for k in ('before','blocked_world','after'):ck(a[k]==b[k],('material divergence',k))
ck(len(WIRE)==4,WIRE)
ck([q['kinds'] for q in WIRE]==[['ADD_FORM'],['REVALUE_RELATION'],['ADD_FORM'],[]],WIRE)
keys={k for r in AUDIT for k in r['markers']}
ck(keys=={'objective_settlements','objective_work_obstruction','objective_work_reopening'},keys)
print(json.dumps({'life':ns['RESULTS'],'wire':WIRE,'audited_packets':len(AUDIT),'typed_marker_maxima':{k:max(r['markers'].get(k,0) for r in AUDIT) for k in sorted(keys)}},indent=2,sort_keys=True))
