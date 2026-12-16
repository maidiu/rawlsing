from dataclasses import replace
import json
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import canonical
from B155_OBSERVATION_SCIENCE import ScienceHold
from B162_STRUCTURAL_ABDUCTION import *
from test_B155_OBSERVATION_SCIENCE import fixture
from test_B156_OBSERVATION_CONTINUATION import wire


def setup():
    q,f,ad,_,rows=fixture()
    probes=(Probe('stock condition','Recorded stock',canonical(['eq','stock',4]),'independent observation meaning'),Probe('authority condition','Recorded authority',canonical(['eq','control','guild']),'independent observation meaning'))
    s=StructuralInquiry(q,probes,'independently qualified structural question')
    p=dict(reason='Competing reproduction mechanisms',rivals=[
        dict(name='dependent',account='Hypothetical authorized control reproduces stock',inputs=['control'],equations=[dict(name='stock',meaning='stock consequence',expr=['node','control'])],outputs={'stock condition':'stock','authority condition':'control'}),
        dict(name='opposed',account='Hypothetical opposite relation',inputs=['control'],equations=[dict(name='stock',meaning='stock consequence',expr=['not',['node','control']])],outputs={'stock condition':'stock','authority condition':'control'})])
    return s,f,(*ad,*probes,s),p,rows


def test_conflict_does_not_select_mechanism_and_independent_correction(wire):
    s,f,ad,p,rows=setup();r=abduct(s,f,p,admitted=ad);a,b=map(json.loads,r.candidates)
    assert dict(r.probe_labels)=={'authority condition':'CONFLICTED','stock condition':'SUPPORTED_ONLY'}
    assert a['compatible']==b['compatible']==1
    assert dict(a['predicted'])['authority condition']==[True] and dict(b['predicted'])['authority condition']==[False]
    assert verify(r,f,admitted=ad)==r
    after=f.revoke(rows[1].id);new=abduct(s,after,p,admitted=ad);a,b=map(json.loads,new.candidates)
    assert a['compatible']==1 and b['compatible']==0
    assert b['closest_mismatches'] and r.packet==new.packet
    with pytest.raises(ScienceHold):verify(r,after,admitted=ad)


def test_unknown_is_not_negative_and_all_predictions_remain(wire):
    s,f,ad,p,rows=setup();after=f.revoke(rows[0].id).revoke(rows[1].id).revoke(rows[2].id)
    r=abduct(s,after,p,admitted=ad)
    assert all(v=='UNRESOLVED' for _,v in r.probe_labels)
    for a in map(json.loads,r.candidates):assert a['compatible']==2 and all(v==[False,True] for _,v in a['predicted'])
    with pytest.raises(ScienceHold,match='budget'):abduct(s,f,p,admitted=ad,assignment_cap=3)


def test_exact_admissions_and_no_cyclic_or_missing_outputs(wire):
    s,f,ad,p,rows=setup()
    for x in (s,s.probes[0],rows[0]):
        with pytest.raises(ScienceHold):abduct(s,f,p,admitted=tuple(y for y in ad if y!=x))
    p['rivals'][0]['equations'][0]['expr']=['node','stock']
    with pytest.raises(ScienceHold,match='cyclic'):abduct(s,f,p,admitted=ad)
    p['rivals'][0]['equations'][0]['expr']=['node','control'];del p['rivals'][0]['outputs']['stock condition']
    with pytest.raises(ScienceHold):abduct(s,f,p,admitted=ad)


def test_solicitation_retains_exact_model_and_observation_receipt(wire):
    s,f,ad,p,rows=setup();calls=[]
    def propose(raw):calls.append(json.loads(raw));return json.dumps(p)
    r,prompt,raw,receipt=solicit(s,f,propose,admitted=ad)
    assert len(calls)==1 and calls[0]['observation_pin']==r.observation_pin
    assert r.packet==canonical(json.loads(raw)) and json.loads(receipt)['empirical_authority'] is False
    assert verify(r,f,admitted=ad)==r
