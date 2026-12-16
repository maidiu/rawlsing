"""Controlled same-operation target root, using exact B126 bank/reopen excerpts."""
from types import SimpleNamespace
import pytest
from B140_CONTROLLED_CONTEXTUAL_COURT import proposal,validation,D,L,C
from B125_SEMANTIC_ORIGINATION import digest,freeze
from B126_SEMANTIC_CONTINUATION import _validate_history,_reopen
from B140_CONTEXTUAL_CONTINUATION import _seed_local
from mastra.families import Held

@pytest.fixture(autouse=True)
def controlled_owner(monkeypatch):
    import B125_SEMANTIC_ORIGINATION as origin
    import B126_SEMANTIC_CONTINUATION as continuation
    monkeypatch.setattr(origin,'read_cut',lambda study:study.cut)
    def no_scan(study,**opts):
        assert opts==dict(budget=0,bridge_budget=0,higher_budget=0)
        return dict(cut=study.cut['cut'],signals=[],held=[],coverage=[],attempted=0,cursors={},bridge_coverage={'remaining':0},higher_coverage=[],remaining=0)
    monkeypatch.setattr(origin,'originate',no_scan)
    monkeypatch.setattr(continuation,'adjudicate',lambda study,active:study.assessment(active))

class Target:
    calls=0
    def __init__(self):
        self.cut=dict(cut='target-cut',basis='target-basis',domains=L,pins=[(('Z','A'),'target-pin')],meanings={'Z':'m1','A':'m2'})
        self.read=(C.target_pin,((('left','red'),9),))
    def _scientific_panel(self,panel):return self.read
    def assessment(self,active):
        # Independent explicit fixture count order: local A then Z.
        return dict(grade='OBSERVED_FULL_CASE_DESCRIPTIVE_ONLY',observed_n=9,request=None,
            rivals=[dict(id=r['id'],status='PREDICTION_CONTRADICTED',claims=[
                dict(status='PREDICTION_SURVIVES',denominator=9,numerator=2),
                dict(status='PREDICTION_CONTRADICTED',denominator=9,numerator=1)]) for r in active])

def inputs():
    t=Target();q=SimpleNamespace(study=t,panel=('Z','A'),correspondence=C);p=proposal()
    r=dict(parent='source-history',source_cut='foreign-cut',revision=dict(proposal=p,proposal_digest=digest(p),
        validation_pin=freeze(t.read[0]),validation_correspondence=freeze(C),validation=validation(p),model_receipt={'status':'source receipt'}))
    return t,q,dict(r,id=digest(r))

def test_root_reopens_via_incumbent_record_grammar():
    t,q,r=inputs();root,=_seed_local(q,tuple(D),D,r,t.read)
    assert root['basis']==digest(t.cut['basis']) and root['parent'] is None
    assert root['contextual_transfer']['source_history']=='source-history'
    assert root['contextual_transfer']['source_model_receipt']=={'status':'source receipt'} and root['model_receipt'] is None
    assert root['solicitation']['presented']==[] and root['origin']['signals']==[]
    assert _validate_history([root])==root['id']
    assert _reopen(t,root,t.cut)[0]==root['active'] and t.calls==0
    with pytest.raises(Held,match='meaning or basis'):_reopen(t,root,dict(t.cut,basis='different'))

@pytest.mark.parametrize('mode',['digest','panel','count','calls'])
def test_root_refuses_changed_grounds(mode):
    t,q,r=inputs();original=t.read
    if mode=='digest':r['revision']['proposal_digest']='forged'
    elif mode=='panel':t.read=(('different',),original[1])
    else:
        base=t.assessment
        def changed(active):
            a=base(active)
            if mode=='count':a['rivals'][0]['claims'][0]['numerator']=8
            else:t.calls+=1
            return a
        t.assessment=changed
    with pytest.raises(Held):_seed_local(q,tuple(D),D,r,original)
