from copy import deepcopy
from hashlib import sha256
from types import SimpleNamespace as N
import json
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C124_FORWARD_RECIPIENT import formation_contexts
from C117_COMPOUND_FORMATION_INQUIRY import _prompt,_verify_context_receipt
from B125_SEMANTIC_ORIGINATION import encode
from test_C145_MATERIAL_CHALLENGE_CONTINUITY import controlled_family


def context(monkeypatch,prior):
    f=controlled_family(monkeypatch,prior)
    f.recipe_readings=((N(state='MAPPED_RECIPE_COMPATIBLE'),N(state='MAPPED_RECIPE_CONTRADICTED')),
                       (N(state='MAPPED_RECIPE_COMPATIBLE'),))
    return dict(formation_contexts(f))['b']


def prompt_args():
    return (dict(cut='same',domains={'Y':('0','1')},meanings={'Y':'priority'}),
            N(id='b'),N(stock={'voucher':0}),dict(record_id='frozen'),[],
            dict(rivals=[dict(name='one'),dict(name='two')]),
            dict(rivals=[dict(status='PREDICTION_SURVIVES')],proof='not model input'))


def receipt(prompt):
    d=dict(purpose='SCIENTIFIC_CONJECTURE_ONLY',packet_sha256=sha256(prompt.encode()).hexdigest())
    return dict(descriptor=d,request_sha256=sha256(encode(d).encode()).hexdigest(),
                status='CANDIDATE_TEXT_RETURNED_NOT_EMPIRICAL_WARRANT',empirical_authority=False,world_write=False)


def test_changed_independent_history_changes_actual_model_prompt(monkeypatch):
    a=context(monkeypatch,'COMPATIBLE');b=context(monkeypatch,'CONTRADICTED')
    assert a['recipe_history']==b['recipe_history']
    assert a['material_path_clear'] and not b['material_path_clear']
    assert a['material_history'][0][3]==b['material_history'][0][3]=='a'
    assert all(x[2]!='q' for x in a['recipe_history'])
    p,pc=_prompt(*prompt_args(),a);q,qc=_prompt(*prompt_args(),b)
    x,y=map(json.loads,(p,q))
    assert x['empirical']==y['empirical'] and pc!=qc and p!=q
    assert x['material'].pop('historical_challenges')==json.loads(pc)
    assert y['material'].pop('historical_challenges')==json.loads(qc)
    assert x==y
    j=N(model_receipt=encode(receipt(p)),material_context=pc)
    _verify_context_receipt(j,p)
    j.material_context=qc
    with pytest.raises(DiscoveryHold):_verify_context_receipt(j,q)
    _verify_context_receipt(N(model_receipt=encode(receipt(q))),q)


def test_context_bound_parent_and_receipt_adverse(monkeypatch):
    a=context(monkeypatch,'UNRESOLVED')
    assert not a['material_path_clear']
    p,_=_prompt(*prompt_args(),a)
    for bad in (dict(a,parent='other'),dict(a,grade='ACTUAL_HISTORY')):
        with pytest.raises(DiscoveryHold):_prompt(*prompt_args(),bad)
    for k,v in (('world_write',True),('empirical_authority',True),('status','AUTHORIZED_INTENT_NOT_DISPATCHED'),
                ('request_sha256','changed'),('descriptor',{})):
        rec=receipt(p);rec[k]=v
        with pytest.raises(DiscoveryHold):_verify_context_receipt(N(model_receipt=encode(rec)),p)
    with pytest.raises(DiscoveryHold):_verify_context_receipt(N(model_receipt='[]'),p)
    generic,ctx=_prompt(*prompt_args(),None)
    assert ctx=='' and 'historical_challenges' not in json.loads(generic)['material']
