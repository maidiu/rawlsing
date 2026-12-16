import asyncio
import pytest
from B133_SEMANTIC_MODEL_PROPOSER import ModelProposer,ProposalHeld,receipt_for,_hash

PROMPT='{"task":"controlled"}'
ANSWER='{"rivals":[],"reason":"controlled"}'

def setup(authorize=None,sink=None,transport=None,**opts):
    calls=[];bank=[];auth=[]
    def call(q):
        calls.append(q);return dict(text=ANSWER,model='controlled',usage={'completion_tokens':3})
    def grant(d):
        auth.append(d);return authorize(d) if authorize else 'grant'
    def store(r):
        bank.append(r)
        if sink:sink(r)
    p=ModelProposer(transport or call,model='m',provider='fixture',series='B139',authorize=grant,
        receipt_sink=store,max_calls=opts.pop('max_calls',1),**opts)
    return p,calls,bank,auth

def test_positive_exact_request_and_receipt():
    p,calls,bank,auth=setup()
    assert p(PROMPT)==ANSWER and len(auth)==3 and auth[0]==auth[1]==auth[2]
    d=auth[0];q=calls[0]
    assert q['prompt'].split('\nPacket:\n',1)[1]==PROMPT
    assert q['model']==d['model'] and q['max_output_tokens']==d['max_output_tokens']
    assert q['max_output_chars']==d['max_output_bytes'] and q['timeout_s']==d['timeout_s']
    assert len(calls)==1 and p.attempts==1 and len(bank)==2
    assert receipt_for(p,PROMPT,ANSWER)==bank[-1]
    with pytest.raises(ProposalHeld):p(PROMPT)
    with pytest.raises(ProposalHeld):receipt_for(p,PROMPT,ANSWER+' ')

@pytest.mark.parametrize('replacement,reason',[(None,'PREDISPATCH_AUTHORIZATION_RECHECK_FAILED'),('new','PREDISPATCH_AUTHORIZATION_CHANGED')])
def test_sink_revokes_grant_without_dispatch(replacement,reason):
    state=['grant']
    p,calls,bank,auth=setup(authorize=lambda d:state[0],sink=lambda r:state.__setitem__(0,replacement))
    with pytest.raises(ProposalHeld,match=reason):p(PROMPT)
    assert not calls and p.attempts==0 and len(auth)==2
    assert bank[-1]['status']=='AUTHORIZED_INTENT_NOT_DISPATCHED' and bank[-1]['external_usage']=='NOT_DISPATCHED_BY_WRAPPER'
    assert bank[-1]['descriptor']==auth[0]==auth[1]

@pytest.mark.parametrize('attr,value',[('model','changed'),('max_output_tokens',999),('timeout_s',1),('authorize',lambda d:'grant'),('transport',lambda q:None),('max_calls',32)])
def test_sink_changes_request_fields(attr,value):
    p,calls,bank,auth=setup(sink=lambda r:setattr(p,attr,value))
    with pytest.raises(ProposalHeld,match='PREDISPATCH_REQUEST_CHANGED'):p(PROMPT)
    assert not calls and p.attempts==0 and bank[-1]['descriptor']['model']=='m'

@pytest.mark.parametrize('when',[1,2])
def test_authorizer_mutates_configuration(when):
    n=[0]
    def auth(d):
        n[0]+=1
        if n[0]==when:p.max_output_bytes=999999
        return 'grant'
    p,calls,bank,_=setup(authorize=auth)
    with pytest.raises(ProposalHeld,match='PREDISPATCH_REQUEST_CHANGED'):p(PROMPT)
    assert not calls and p.attempts==0

def test_denied_and_sink_failure_never_dispatch():
    p,calls,bank,auth=setup(authorize=lambda d:None)
    with pytest.raises(ProposalHeld):p(PROMPT)
    assert not calls and not bank and p.attempts==0
    def fail(r):raise OSError('private detail')
    p,calls,bank,auth=setup(sink=fail)
    with pytest.raises(OSError):p(PROMPT)
    assert not calls and p.attempts==0

def test_returned_revocation_remains_refused_and_charged():
    grants=iter(('grant','grant','changed'))
    p,calls,bank,auth=setup(authorize=lambda d:next(grants))
    with pytest.raises(ProposalHeld,match='AUTHORIZATION_CHANGED'):p(PROMPT)
    assert len(calls)==1 and p.attempts==1 and len(auth)==3
    assert bank[-1]['status']=='RETURNED_RESPONSE_REFUSED' and bank[-1]['external_usage']=='TRANSPORT_REPORTED'

@pytest.mark.parametrize('opts,reason',[({'max_output_tokens':2},'OUTPUT_TOKEN_CAP'),({'max_output_bytes':1},'OUTPUT_BYTE_CAP')])
def test_output_caps_remain_charged(opts,reason):
    p,calls,bank,_=setup(**opts)
    with pytest.raises(ProposalHeld,match=reason):p(PROMPT)
    assert len(calls)==1 and p.attempts==1

def test_nested_call_refused_without_second_dispatch():
    nested=[]
    def sink(r):
        if r['status']=='AUTHORIZED_INTENT_NOT_DISPATCH_PROOF':
            with pytest.raises(ProposalHeld,match='already active'):p(PROMPT)
            nested.append(True)
    p,calls,bank,auth=setup(sink=sink)
    assert p(PROMPT)==ANSWER and len(calls)==1 and nested==[True]

@pytest.mark.parametrize('mode',['sync','async'])
def test_transport_failure_accounting(mode):
    def fail(q):raise TimeoutError('private detail')
    async def afail(q):return fail(q)
    p,calls,bank,auth=setup(transport=fail if mode=='sync' else afail)
    with pytest.raises(TimeoutError):p(PROMPT)
    assert p.attempts==1 and bank[-1]['external_usage']=='UNKNOWN' and 'private detail' not in str(bank[-1])

def test_async_wait_timeout():
    async def slow(q):await asyncio.sleep(1)
    p,calls,bank,auth=setup(transport=slow,timeout_s=0.001)
    with pytest.raises(TimeoutError):p(PROMPT)
    assert p.attempts==1 and bank[-1]['status']=='TRANSPORT_ATTEMPT_UNSETTLED'

@pytest.mark.parametrize('field,value',[('endpoint','https://other.invalid'),('model','changed'),('_api_key','replacement')])
def test_endpoint_field_changed_by_sink(field,value):
    class Endpoint:
        endpoint='https://fixture.invalid';model='m';timeout_s=30;_api_key='test-only-secret'
        async def __call__(self,q):raise AssertionError('must not dispatch')
    endpoint=Endpoint()
    p,calls,bank,auth=setup(transport=endpoint,sink=lambda r:setattr(endpoint,field,value))
    p._endpoint_hash=_hash(endpoint.endpoint)
    with pytest.raises(ProposalHeld,match='PREDISPATCH_REQUEST_CHANGED'):p(PROMPT)
    assert p.attempts==0 and bank[-1]['mode']=='EXPLICIT_ENDPOINT'
    assert 'test-only-secret' not in str(bank) and 'replacement' not in str(bank)
