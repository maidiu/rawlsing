from B133_SEMANTIC_MODEL_PROPOSER import ModelProposer,ProposalHeld,receipt_for
from hashlib import sha256

calls=[];bank=[];decisions=[]
async def transport(q):
    calls.append(q)
    assert q['prompt'].split('\nPacket:\n',1)[1]=='{"task":"test"}'
    return dict(text='{"rivals":[]}',model='reported-model',usage={'completion_tokens':3})
def authorize(d):
    decisions.append(d)
    return 'test-only-decision'
def build(**opts):
    return ModelProposer(transport,model='requested-model',provider='test-provider',series='controlled-1',
        authorize=opts.pop('authorize',authorize),receipt_sink=opts.pop('sink',bank.append),
        max_calls=opts.pop('max_calls',1),**opts)
p=build();prompt='{"task":"test"}';answer=p(prompt);r=receipt_for(p,prompt,answer)
assert len(calls)==1 and len(bank)==2 and decisions[0]==decisions[1]
assert r['reported_model']=='reported-model' and r['mode']=='INJECTED_TRANSPORT'
assert not r['empirical_authority'] and r['reported_usage']=={'completion_tokens':3}
for f in (lambda:p(prompt),lambda:receipt_for(p,prompt,answer+' '),lambda:receipt_for(p,prompt+' ',answer),
          lambda:build(authorize=lambda d:None)(prompt),lambda:build(max_prompt_bytes=1)(prompt),
          lambda:build(max_output_tokens=2)(prompt),lambda:build(max_output_bytes=1)(prompt)):
    try:f()
    except ProposalHeld:pass
    else:raise AssertionError('negative control accepted')
assert len(calls)==3
p=build(authorize=lambda d:None)
try:p(prompt)
except ProposalHeld:pass
assert p.attempts==0
seen=[]
def revoked(d):
    seen.append(d);return 'grant' if len(seen)==1 else None
try:build(authorize=revoked)(prompt)
except ProposalHeld:pass
else:raise AssertionError('revoked response accepted')
assert bank[-1]['reason']=='AUTHORIZATION_RECHECK_FAILED'
before=len(calls)
def failing_sink(r):raise OSError('sink unavailable')
try:build(sink=failing_sink)(prompt)
except OSError:pass
else:raise AssertionError('failed sink accepted')
assert len(calls)==before
p=ModelProposer(lambda q:(_ for _ in ()).throw(TimeoutError('secret')),model='m',provider='test',series='controlled-timeout',
    authorize=authorize,receipt_sink=bank.append,max_calls=1)
try:p(prompt)
except TimeoutError:pass
else:raise AssertionError('timeout accepted')
assert bank[-1]['status']=='TRANSPORT_ATTEMPT_UNSETTLED' and bank[-1]['external_usage']=='UNKNOWN'
assert 'secret' not in str(bank[-1]);assert p.attempts==1
assert receipt_for(lambda x:answer,prompt,answer)['status']=='CALLBACK_RESPONSE_UNATTRIBUTED'
print('exact prompt/response receipt, injected mode, 10 bounded refusal/revocation/sink/timeout controls PASS')
