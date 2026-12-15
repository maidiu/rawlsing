"""Real R37 life packets through native exact mock wire compilers.
No provider connection, no source edit, no external model or cost.
"""
import io,json
from unittest.mock import patch
from native_boundary import arm,receipts
from proposal import project_work_care_analyst_receipts
from um_sorok_organism.types import canonical,copy
from um_sorok_organism.model_provider import OpenAICompatibleJSONProvider
from um_sorok_organism.live_psychological_llm import ExplicitJSONLLMProvider,expand_actor_wire_request
from um_sorok_organism.inference_handoffs import InferenceProfile

def ck(c,m):
    if not c:raise AssertionError(m)

def test_wire(task,packet,variant):
    expected=copy(packet);received=[];chosen=None
    if task=='actor_attempt':
        options=packet['practical_options'];ix=next(i for i,q in enumerate(options) if q['operation']=='WORK')
        chosen=options[ix]['option_id']
    indexed=variant=='deepseek_profiled'
    def respond(wire):
        if variant=='plain':
            body=json.loads(wire['messages'][-1]['content']);decoded=body['packet']
        else:
            body=json.loads(wire['messages'][-1]['content']);decoded=expand_actor_wire_request(body)['actor_source_packet']
        ck(decoded==expected,(variant,task,'not reversible to supplied packet'))
        received.append({'wire_bytes':len(canonical(wire).encode()),'objective_receipts':len(list(receipts(decoded))),
            'disclosed_claim_digest':any('material_claim_digest' in r for _,x in receipts(decoded) for r in x['settlements'])})
        if task=='development':out={'task':task,**({'decisions':[]} if indexed else {'candidates':[]})}
        else:out={'task':task,**({'selection':{'roster':'practical_options','index':ix}} if indexed else {'practical_option_id':chosen})}
        return {'choices':[{'finish_reason':'stop','message':{'content':json.dumps(out)}}]}
    if variant=='plain':
        provider=OpenAICompatibleJSONProvider('offline-fixture','not-a-key','https://offline.invalid/v1/chat/completions')
        def local_urlopen(request,timeout):return io.BytesIO(json.dumps(respond(json.loads(request.data))).encode())
        with patch('urllib.request.urlopen',side_effect=local_urlopen):out=provider.propose(task,packet)
    else:
        kw={}
        if indexed:
            profile=InferenceProfile('DEEPSEEK','deepseek-flash','https://api.deepseek.com/chat/completions','DEEPSEEK_CHAT',
                effort='max',thinking='enabled',actor_attempt_scaffold=True,development_scaffold=True,live_situated_reuse=True)
            kw={'inference_profile':profile,'model':profile.model,'endpoint':profile.endpoint,'completion_token_limit':1024,'completion_limit_field':'max_tokens'}
        else:kw={'model':'offline-fixture','endpoint':'https://offline.invalid/v1/chat/completions'}
        provider=ExplicitJSONLLMProvider(**kw,api_key='not-a-key',allow_private_actor_data=True,transport=respond,
            compact_task_prompt=True,compact_exact_packet=variant!='explicit_full',compact_structured_packet=variant!='explicit_full')
        out=provider.propose(task,packet)
    ck(len(received)==1,(variant,task,received))
    ck(out.get('practical_option_id')==chosen if task=='actor_attempt' else out.get('candidates')==[],out)
    ck(packet==expected,'packet mutated')
    return {'variant':variant,'task':task,**received[0],'chosen_option':chosen}

def run():
    rows=[]
    for balance in (100.,.375,0.):
        packets={}
        def hook(p):
            if list(receipts(p)):
                task='development' if 'actor_forms' in p else 'actor_attempt'
                ck(task not in packets,'duplicate later packet');packets[task]=copy(p)
            return p
        arm(balance,hook);ck(set(packets)=={'actor_attempt','development'},packets.keys())
        for task,raw in sorted(packets.items()):
            projected=project_work_care_analyst_receipts(raw)
            for variant in ('plain','explicit_full','explicit_compact','deepseek_profiled'):
                a=test_wire(task,raw,variant);b=test_wire(task,projected,variant)
                ck(a['objective_receipts']==(1 if task=='actor_attempt' else 2) and a['disclosed_claim_digest'],a)
                ck(b['objective_receipts']==0 and not b['disclosed_claim_digest'],b)
                ck(a['chosen_option']==b['chosen_option'],(a,b))
                rows.append({'balance':balance,'raw':a,'projected':b,'wire_bytes_saved':a['wire_bytes']-b['wire_bytes']})
    return rows

if __name__=='__main__':print(json.dumps(run(),indent=2,sort_keys=True))
