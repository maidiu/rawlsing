from dataclasses import replace
import hashlib
import json
import pytest
from B165_STRUCTURAL_EXPERIENCE import Alignment, _build
from B166_STRUCTURAL_RECONSTRUCTION import Reconstruction, _challenge
from test_B164_STRUCTURAL_RECEIVING import fixture
from test_B165_STRUCTURAL_EXPERIENCE import result


def setup():
    p,r,_=fixture()
    a=result(p,r,{'low receipt':'SUPPORTED_ONLY','high receipt':'COUNTERSUPPORTED_ONLY'},'a')
    al=Alignment(p.identity,(a.identity,),'aligned')
    d=lambda obj:hashlib.sha256(json.dumps(obj,sort_keys=True).encode()).hexdigest()
    e=_build(p,(a,),al,(al,),ValueError,d,None)
    # Rename both candidates and reorder arms. Preserve their prediction vectors
    # only under the new plan's explicit experiment order.
    nd=replace(p.design,abduction='revised',experiments=p.design.experiments[::-1])
    support=tuple(('new '+n,fits,tuple((v[::-1],w) for v,w in rows)) for n,fits,rows in p.outcome_support)
    new=replace(p,design=nd,outcome_support=support,identity='new plan')
    rec=Reconstruction(e.identity,nd.abduction,new.identity,'independently aligned experimental semantics')
    return e,p,new,rec


def test_changed_family_retains_old_outcome_resistance_under_reordered_arms():
    e,p,new,rec=setup()
    candidates,live,status=_challenge(e,p,new,rec,(rec,),ValueError)
    assert live==('new switch',) and status=='ONE_REMAINING_WITHIN_DESIGN'
    assert candidates[0][-1]=='RECEIVED_OUTCOME_INCOMPATIBLE'
    assert candidates[1][4][0][0]==((False,),(True,))


def test_no_escape_by_omitting_or_changing_experiment_semantics():
    e,p,new,rec=setup()
    for experiments in (new.design.experiments[:1],(replace(new.design.experiments[0],setting=False),new.design.experiments[1]),
                        (replace(new.design.experiments[0],probes=('different',)),new.design.experiments[1])):
        bad=replace(new,design=replace(new.design,experiments=experiments))
        with pytest.raises(ValueError,match='settings'): _challenge(e,p,bad,rec,(rec,),ValueError)


def test_changed_baseline_and_unadmitted_reconstruction_refused():
    e,p,new,rec=setup()
    for bad in (replace(new,snapshot='different'),replace(new,design=replace(new.design,abduction=p.design.abduction))):
        adjusted=replace(rec,successor_abduction=bad.design.abduction)
        with pytest.raises(ValueError,match='baseline'): _challenge(e,p,bad,adjusted,(adjusted,),ValueError)
    with pytest.raises(ValueError): _challenge(e,p,new,rec,(),ValueError)
    with pytest.raises(ValueError): _challenge(e,p,new,replace(rec,predecessor_experience='different'),(rec,),ValueError)


def test_new_family_can_be_entirely_defeated_without_deleting_old_experience():
    e,p,new,rec=setup()
    bad=replace(new,outcome_support=(new.outcome_support[0],replace_rows(new.outcome_support[0])))
    _,live,status=_challenge(e,p,bad,rec,(rec,),ValueError)
    assert live==() and status=='ALL_MODELED_MECHANISMS_DEFEATED'
    assert e.surviving==('switch',)


def replace_rows(candidate):
    return ('another rival',candidate[1],candidate[2])
